"""Diagnóstico em streaming de domínios, cobertura municipal de 2023 e piloto de Roraima no Sicor.

Reprodução: ../../docs/profiling/sicor-2023.md
"""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
import gzip
import json
from pathlib import Path

from src.exploration.prodes_digital import BIOMAS

UF_POR_CODIGO_IBGE = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
    "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL",
    "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP", "41": "PR",
    "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF",
}
UFS_AMAZONIA_LEGAL = {"AC", "AM", "AP", "MA", "MT", "PA", "RO", "RR", "TO"}
CLASSES_COBERTURA = (
    "1_mun_amz_legal",
    "1_mun_fora_amz_legal",
    "codigo_ibge_invalido",
    "sem_complemento",
    "multiplos_municipios",
)


def _decode_line(raw_line, is_first):
    try:
        text = raw_line.decode("utf-8")
    except UnicodeDecodeError:
        text = raw_line.decode("latin-1")
    if is_first and text.startswith("\ufeff"):
        text = text[1:]
    return text


def iter_csv_dicts(path, delimiter=";"):
    """Lê CSV (plano ou .gz) em streaming com fallback utf-8 -> latin-1."""
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rb") as stream:
        lines = (_decode_line(line, idx == 0) for idx, line in enumerate(stream))
        reader = csv.reader(lines, delimiter=delimiter)
        header = next(reader, None)
        if header is None:
            return
        header[0] = header[0].lstrip("#")
        for row in reader:
            if not row:
                continue
            yield {col: (row[i].strip() if i < len(row) else "") for i, col in enumerate(header)}


def parse_decimal(texto):
    if not texto:
        return None
    try:
        valor = Decimal(texto.replace(",", "."))
    except InvalidOperation:
        return None
    return valor if valor.is_finite() else None


def auditar_dominio(path, campo_chave, campo_rotulo):
    """Inspeciona um CSV de domínio procurando rótulos conflitantes ou vazios."""
    linhas = 0
    rotulos_por_codigo = defaultdict(set)
    registros_por_codigo = defaultdict(list)
    codigos_vazios = 0
    for row in iter_csv_dicts(path):
        linhas += 1
        codigo = row.get(campo_chave, "")
        rotulo = row.get(campo_rotulo, "")
        if not codigo:
            codigos_vazios += 1
            continue
        rotulos_por_codigo[codigo].add(rotulo)
        if "DATA_INICIO" in row or "DATA_FIM" in row:
            registros_por_codigo[codigo].append({
                "rotulo": rotulo,
                "data_inicio": row.get("DATA_INICIO", ""),
                "data_fim": row.get("DATA_FIM", ""),
            })

    conflitos = {c: sorted(r) for c, r in rotulos_por_codigo.items() if len(r) > 1}
    com_vazio = sorted(c for c, r in rotulos_por_codigo.items() if "" in r)
    sem_vazio = {
        c: next(iter(r - {""}))
        for c, r in rotulos_por_codigo.items()
        if len(r - {""}) == 1
    }
    apenas_vazio = {c for c, r in rotulos_por_codigo.items() if r == {""}}

    resumo = {
        "arquivo": path.name,
        "linhas": linhas,
        "codigos_distintos": len(rotulos_por_codigo),
        "codigos_vazios": codigos_vazios,
        "codigos_multiplas_linhas": sum(1 for v in registros_por_codigo.values() if len(v) > 1),
        "codigos_com_mais_de_um_rotulo": len(conflitos),
        "exemplos_conflito": dict(list(conflitos.items())[:10]),
        "codigos_com_rotulo_vazio": len(com_vazio),
        "exemplos_rotulo_vazio": com_vazio[:10],
    }
    if registros_por_codigo:
        resumo["vigencias_amostra"] = {
            c: registros_por_codigo[c]
            for c in sorted(registros_por_codigo)
            if c in {"5555", "7777", "8888", "2222", "3333", "4444"}
        }
    return resumo, sem_vazio, conflitos, apenas_vazio


def carregar_municipios_amz(path):
    municipios = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            municipios[row["id_municipio"].strip()] = {
                "municipio": row["municipio"].strip(),
                "uf": row["uf"].strip(),
                "inclusao_parcial": int(row["inclusao_parcial"]),
            }
    return municipios


def carregar_municipios_brasil(diretorio_prodes):
    codigos = set()
    for bioma in BIOMAS:
        with (diretorio_prodes / f"{bioma}.csv").open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                codigo = (row.get("CodIbge") or "").strip()
                if len(codigo) == 7 and codigo.isdigit():
                    codigos.add(codigo)
    return codigos


def carregar_piloto_rr(path):
    piloto = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            piloto[row["id_municipio"].strip()] = row
    return piloto


def _nova_estatistica():
    return {
        "ordens": 0,
        "contratos": set(),
        "valor_brl": Decimal("0"),
        "valor_se_juncao_bruta_brl": Decimal("0"),
        "ordens_multiplas_linhas_comp": 0,
        "classes": {c: {"ordens": 0, "valor_brl": Decimal("0")} for c in CLASSES_COBERTURA},
    }


def _registrar_linha(bucket, ref, classe, valor, comp_linhas):
    bucket["ordens"] += 1
    if ref:
        bucket["contratos"].add(ref)
    bucket["valor_brl"] += valor
    fator = comp_linhas if comp_linhas > 1 else 1
    bucket["valor_se_juncao_bruta_brl"] += valor * fator
    if comp_linhas > 1:
        bucket["ordens_multiplas_linhas_comp"] += 1
    bucket["classes"][classe]["ordens"] += 1
    bucket["classes"][classe]["valor_brl"] += valor


def _fmt_money(valor):
    return f"{valor:.2f}"


def executar(operacao_path, complemento_path, dominios_dir, municipios_path, prodes_dir, piloto_rr_path, saida_dir):
    saida_dir.mkdir(parents=True, exist_ok=True)

    # 1. Domínios
    res_emp, mapa_emp, confl_emp, _ = auditar_dominio(dominios_dir / "Empreendimento.csv", "CODIGO", "FINALIDADE")
    res_cat, mapa_cat, confl_cat, _ = auditar_dominio(dominios_dir / "CategoriaEmitente.csv", "CODIGO", "DESCRICAO")
    res_ifs, mapa_ifs, confl_ifs, ifs_vazio = auditar_dominio(dominios_dir / "SICOR_LISTA_IFS.csv", "CNPJ_IF", "SEGMENTO_IF")
    fonte_path = dominios_dir / "FonteRecursos.csv"
    if fonte_path.is_file():
        res_fnt, mapa_fnt, _, _ = auditar_dominio(fonte_path, "CD_FONTE_RECURSO" if False else "CODIGO", "DESCRICAO")
    else:
        res_fnt, mapa_fnt = None, {}

    municipios_amz = carregar_municipios_amz(municipios_path)
    municipios_br = carregar_municipios_brasil(prodes_dir) | set(municipios_amz)
    piloto_rr = carregar_piloto_rr(piloto_rr_path)

    # Passada 1: coletar chaves de 2023 em streaming
    chaves_2023 = set()
    linhas_op_p1 = 0
    sem_chave_op = 0
    duplicadas_op = 0
    for row in iter_csv_dicts(operacao_path):
        linhas_op_p1 += 1
        ref = row.get("REF_BACEN", "")
        ordem = row.get("NU_ORDEM", "")
        if not ref or not ordem:
            sem_chave_op += 1
            continue
        chave = f"{ref}\t{ordem}"
        if chave in chaves_2023:
            duplicadas_op += 1
        else:
            chaves_2023.add(chave)

    # Passada 2: varrer complemento completo em streaming mantendo apenas chaves de 2023
    linhas_comp_total = 0
    linhas_comp_casadas_2023 = 0
    comp_count = {}
    comp_mun = {}
    comp_muns_multi = {}
    for row in iter_csv_dicts(complemento_path):
        linhas_comp_total += 1
        ref = row.get("REF_BACEN", "")
        ordem = row.get("NU_ORDEM", "")
        if not ref or not ordem:
            continue
        chave = f"{ref}\t{ordem}"
        if chave not in chaves_2023:
            continue
        linhas_comp_casadas_2023 += 1
        mun = row.get("CD_IBGE_MUNICIPIO", "")
        comp_count[chave] = comp_count.get(chave, 0) + 1
        if chave not in comp_mun:
            comp_mun[chave] = mun
        elif comp_mun[chave] != mun:
            if chave not in comp_muns_multi:
                comp_muns_multi[chave] = {comp_mun[chave], mun}
            else:
                comp_muns_multi[chave].add(mun)

    del chaves_2023

    # Passada 3: agregar métricas de 2023
    brasil = _nova_estatistica()
    por_uf_fonte = defaultdict(_nova_estatistica)
    valores_ausentes = 0
    valores_invalidos = 0
    codigos_invalidos_detalhe = defaultdict(lambda: {"ordens": 0, "valor_brl": Decimal("0")})
    uf_divergente_ibge = {"ordens": 0, "valor_brl": Decimal("0"), "exemplos": []}

    # Recorte Amazônia Legal (772 municípios)
    amz_ordens = 0
    amz_contratos = set()
    amz_valor_brl = Decimal("0")
    amz_valor_se_juncao_bruta = Decimal("0")
    amz_multi_comp = 0
    amz_parcial_ordens = 0
    amz_parcial_contratos = set()
    amz_parcial_valor_brl = Decimal("0")
    amz_por_mun = defaultdict(lambda: {"ordens": 0, "contratos": set(), "valor_brl": Decimal("0")})

    dim_finalidade = defaultdict(lambda: {"ordens": 0, "contratos": set(), "valor_brl": Decimal("0")})
    dim_porte = defaultdict(lambda: {"ordens": 0, "contratos": set(), "valor_brl": Decimal("0")})
    dim_segmento = defaultdict(lambda: {"ordens": 0, "contratos": set(), "valor_brl": Decimal("0")})

    contrato_ordens_amz = Counter()
    contrato_finalidades_amz = defaultdict(set)
    contrato_municipios_amz = defaultdict(set)
    contrato_portes_amz = defaultdict(set)
    contrato_segmentos_amz = defaultdict(set)

    # Piloto Roraima (UF == RR e os 15 municípios de RR)
    rr_uf_ordens = 0
    rr_uf_contratos = set()
    rr_uf_valor_brl = Decimal("0")
    rr_uf_classes = {c: {"ordens": 0, "valor_brl": Decimal("0")} for c in CLASSES_COBERTURA}
    rr_muns = defaultdict(lambda: {"ordens": 0, "contratos": set(), "valor_brl": Decimal("0")})

    # Viés sem complemento nas 9 UFs da Amazônia Legal por porte e segmento de IF
    def _novo_vies():
        return {"ordens_total": 0, "valor_total_brl": Decimal("0"), "ordens_sem_complemento": 0, "valor_sem_complemento_brl": Decimal("0")}

    vies_9ufs_porte = defaultdict(_novo_vies)
    vies_9ufs_segmento = defaultdict(_novo_vies)
    vies_9ufs_fonte = defaultdict(_novo_vies)
    brasil_fontes = defaultdict(_novo_vies)

    for row in iter_csv_dicts(operacao_path):
        ref = row.get("REF_BACEN", "")
        ordem = row.get("NU_ORDEM", "")
        uf = row.get("CD_ESTADO", "")
        fonte = row.get("CD_FONTE_RECURSO", "")
        val_txt = row.get("VL_PARC_CREDITO", "")
        valor = parse_decimal(val_txt)
        if valor is None:
            if not val_txt:
                valores_ausentes += 1
            else:
                valores_invalidos += 1
            valor = Decimal("0")

        chave = f"{ref}\t{ordem}" if ref and ordem else ""
        n_comp = comp_count.get(chave, 0) if chave else 0
        if n_comp == 0:
            classe = "sem_complemento"
            mun = ""
        elif chave in comp_muns_multi:
            classe = "multiplos_municipios"
            mun = ""
        else:
            mun = comp_mun[chave]
            if mun in municipios_amz:
                classe = "1_mun_amz_legal"
            elif len(mun) == 7 and mun.isdigit() and mun in municipios_br:
                classe = "1_mun_fora_amz_legal"
            else:
                classe = "codigo_ibge_invalido"
                codigos_invalidos_detalhe[mun]["ordens"] += 1
                codigos_invalidos_detalhe[mun]["valor_brl"] += valor

        if classe in ("1_mun_amz_legal", "1_mun_fora_amz_legal"):
            uf_ibge = UF_POR_CODIGO_IBGE.get(mun[:2], "")
            if uf and uf_ibge and uf != uf_ibge:
                uf_divergente_ibge["ordens"] += 1
                uf_divergente_ibge["valor_brl"] += valor
                if len(uf_divergente_ibge["exemplos"]) < 10:
                    uf_divergente_ibge["exemplos"].append({
                        "cd_estado": uf, "mun_ibge": mun, "uf_ibge": uf_ibge, "valor_brl": _fmt_money(valor),
                    })

        _registrar_linha(brasil, ref, classe, valor, n_comp)
        _registrar_linha(por_uf_fonte[(uf, fonte)], ref, classe, valor, n_comp)

        brasil_fontes[fonte]["ordens_total"] += 1
        brasil_fontes[fonte]["valor_total_brl"] += valor
        if classe == "sem_complemento":
            brasil_fontes[fonte]["ordens_sem_complemento"] += 1
            brasil_fontes[fonte]["valor_sem_complemento_brl"] += valor

        if uf in UFS_AMAZONIA_LEGAL or classe == "1_mun_amz_legal":
            cd_cat = row.get("CD_CATEG_EMITENTE", "")
            if cd_cat in confl_cat:
                rot_porte = f"{cd_cat}|CONFLITO"
            elif cd_cat in mapa_cat:
                rot_porte = f"{cd_cat}|{mapa_cat[cd_cat]}"
            elif not cd_cat:
                rot_porte = "|AUSENTE_CODIGO"
            else:
                rot_porte = f"{cd_cat}|NAO_MAPEADO"

            cnpj_if = row.get("CNPJ_IF", "")
            if not cnpj_if:
                rot_seg = "AUSENTE_CNPJ_IF"
            elif cnpj_if in confl_ifs:
                rot_seg = f"CONFLITO:{cnpj_if}"
            elif cnpj_if in mapa_ifs:
                rot_seg = mapa_ifs[cnpj_if]
            elif cnpj_if in ifs_vazio:
                rot_seg = "SEGMENTO_VAZIO_NO_CADASTRO"
            else:
                rot_seg = "CNPJ_NAO_ENCONTRADO"

            if uf in UFS_AMAZONIA_LEGAL:
                for b_map, chave_b in ((vies_9ufs_porte, rot_porte), (vies_9ufs_segmento, rot_seg), (vies_9ufs_fonte, fonte)):
                    b_map[chave_b]["ordens_total"] += 1
                    b_map[chave_b]["valor_total_brl"] += valor
                    if classe == "sem_complemento":
                        b_map[chave_b]["ordens_sem_complemento"] += 1
                        b_map[chave_b]["valor_sem_complemento_brl"] += valor

        if uf == "RR":
            rr_uf_ordens += 1
            if ref:
                rr_uf_contratos.add(ref)
            rr_uf_valor_brl += valor
            rr_uf_classes[classe]["ordens"] += 1
            rr_uf_classes[classe]["valor_brl"] += valor

        if classe == "1_mun_amz_legal":
            amz_ordens += 1
            if ref:
                amz_contratos.add(ref)
            amz_valor_brl += valor
            amz_valor_se_juncao_bruta += valor * (n_comp if n_comp > 1 else 1)
            if n_comp > 1:
                amz_multi_comp += 1

            info_mun = municipios_amz[mun]
            if info_mun["inclusao_parcial"] == 1:
                amz_parcial_ordens += 1
                if ref:
                    amz_parcial_contratos.add(ref)
                amz_parcial_valor_brl += valor

            m_bucket = amz_por_mun[mun]
            m_bucket["ordens"] += 1
            if ref:
                m_bucket["contratos"].add(ref)
            m_bucket["valor_brl"] += valor

            # Dimensões obrigatórias
            cd_emp = row.get("CD_EMPREENDIMENTO", "")
            if cd_emp in confl_emp:
                rot_fin = f"CONFLITO:{cd_emp}"
            elif cd_emp in mapa_emp:
                rot_fin = mapa_emp[cd_emp]
            elif not cd_emp:
                rot_fin = "AUSENTE_CODIGO"
            else:
                rot_fin = f"NAO_MAPEADO:{cd_emp}"

            for dim_map, chave_dim in ((dim_finalidade, rot_fin), (dim_porte, rot_porte), (dim_segmento, rot_seg)):
                dim_map[chave_dim]["ordens"] += 1
                if ref:
                    dim_map[chave_dim]["contratos"].add(ref)
                dim_map[chave_dim]["valor_brl"] += valor

            if ref:
                contrato_ordens_amz[ref] += 1
                contrato_finalidades_amz[ref].add(rot_fin)
                contrato_municipios_amz[ref].add(mun)
                contrato_portes_amz[ref].add(rot_porte)
                contrato_segmentos_amz[ref].add(rot_seg)

            if mun in piloto_rr:
                rr_muns[mun]["ordens"] += 1
                if ref:
                    rr_muns[mun]["contratos"].add(ref)
                rr_muns[mun]["valor_brl"] += valor

    # 2. Exportar cobertura por UF e fonte
    uf_fonte_csv = saida_dir / "sicor_2023_cobertura_uf_fonte.csv"
    with uf_fonte_csv.open("w", encoding="utf-8", newline="") as stream:
        cols = [
            "uf", "cd_fonte_recurso", "ordens", "contratos_distintos", "valor_universo_brl",
            "ordens_1_mun_amz_legal", "valor_1_mun_amz_legal_brl",
            "ordens_1_mun_fora_amz_legal", "valor_1_mun_fora_amz_legal_brl",
            "ordens_codigo_ibge_invalido", "valor_codigo_ibge_invalido_brl",
            "ordens_sem_complemento", "valor_sem_complemento_brl",
            "ordens_multiplos_municipios", "valor_multiplos_municipios_brl",
            "ordens_multiplas_linhas_comp", "valor_se_juncao_bruta_brl", "excesso_juncao_bruta_brl",
        ]
        writer = csv.DictWriter(stream, fieldnames=cols)
        writer.writeheader()
        for (uf, fonte), b in sorted(por_uf_fonte.items()):
            writer.writerow({
                "uf": uf,
                "cd_fonte_recurso": fonte,
                "ordens": b["ordens"],
                "contratos_distintos": len(b["contratos"]),
                "valor_universo_brl": _fmt_money(b["valor_brl"]),
                "ordens_1_mun_amz_legal": b["classes"]["1_mun_amz_legal"]["ordens"],
                "valor_1_mun_amz_legal_brl": _fmt_money(b["classes"]["1_mun_amz_legal"]["valor_brl"]),
                "ordens_1_mun_fora_amz_legal": b["classes"]["1_mun_fora_amz_legal"]["ordens"],
                "valor_1_mun_fora_amz_legal_brl": _fmt_money(b["classes"]["1_mun_fora_amz_legal"]["valor_brl"]),
                "ordens_codigo_ibge_invalido": b["classes"]["codigo_ibge_invalido"]["ordens"],
                "valor_codigo_ibge_invalido_brl": _fmt_money(b["classes"]["codigo_ibge_invalido"]["valor_brl"]),
                "ordens_sem_complemento": b["classes"]["sem_complemento"]["ordens"],
                "valor_sem_complemento_brl": _fmt_money(b["classes"]["sem_complemento"]["valor_brl"]),
                "ordens_multiplos_municipios": b["classes"]["multiplos_municipios"]["ordens"],
                "valor_multiplos_municipios_brl": _fmt_money(b["classes"]["multiplos_municipios"]["valor_brl"]),
                "ordens_multiplas_linhas_comp": b["ordens_multiplas_linhas_comp"],
                "valor_se_juncao_bruta_brl": _fmt_money(b["valor_se_juncao_bruta_brl"]),
                "excesso_juncao_bruta_brl": _fmt_money(b["valor_se_juncao_bruta_brl"] - b["valor_brl"]),
            })

    # Exportar municípios da Amazônia Legal
    amz_csv = saida_dir / "sicor_2023_amazonia_legal_municipios.csv"
    with amz_csv.open("w", encoding="utf-8", newline="") as stream:
        cols = ["id_municipio", "municipio", "uf", "inclusao_parcial", "ordens", "contratos_distintos", "valor_brl"]
        writer = csv.DictWriter(stream, fieldnames=cols)
        writer.writeheader()
        for mun in sorted(municipios_amz):
            info = municipios_amz[mun]
            b = amz_por_mun[mun]
            writer.writerow({
                "id_municipio": mun,
                "municipio": info["municipio"],
                "uf": info["uf"],
                "inclusao_parcial": info["inclusao_parcial"],
                "ordens": b["ordens"],
                "contratos_distintos": len(b["contratos"]),
                "valor_brl": _fmt_money(b["valor_brl"]),
            })

    # Piloto Roraima 2023
    rr_csv = saida_dir / "sicor_2023_piloto_roraima_exposicao.csv"
    rr_floresta_valor = Decimal("0")
    rr_floresta_contratos = set()
    rr_nativa_valor = Decimal("0")
    rr_nativa_contratos = set()
    rr_muda_valor = Decimal("0")
    rr_muda_contratos = set()
    rr_total_valor = Decimal("0")
    rr_total_contratos = set()
    rr_total_ordens = 0
    rr_normandia = None

    with rr_csv.open("w", encoding="utf-8", newline="") as stream:
        cols = [
            "id_municipio", "municipio", "ordens", "contratos_distintos", "valor_brl",
            "exposicao_florestal_piloto", "exposicao_nativa_piloto", "muda_classificacao_mapeada",
        ]
        writer = csv.DictWriter(stream, fieldnames=cols)
        writer.writeheader()
        for mun in sorted(piloto_rr):
            p = piloto_rr[mun]
            b = rr_muns[mun]
            rr_total_ordens += b["ordens"]
            rr_total_valor += b["valor_brl"]
            rr_total_contratos |= b["contratos"]
            if p["exposicao_florestal_piloto"] == "exposto":
                rr_floresta_valor += b["valor_brl"]
                rr_floresta_contratos |= b["contratos"]
            if p["exposicao_nativa_piloto"] == "exposto":
                rr_nativa_valor += b["valor_brl"]
                rr_nativa_contratos |= b["contratos"]
            if p["muda_classificacao_mapeada"] == "1":
                rr_muda_valor += b["valor_brl"]
                rr_muda_contratos |= b["contratos"]
            row_out = {
                "id_municipio": mun,
                "municipio": p["municipio"],
                "ordens": b["ordens"],
                "contratos_distintos": len(b["contratos"]),
                "valor_brl": _fmt_money(b["valor_brl"]),
                "exposicao_florestal_piloto": p["exposicao_florestal_piloto"],
                "exposicao_nativa_piloto": p["exposicao_nativa_piloto"],
                "muda_classificacao_mapeada": p["muda_classificacao_mapeada"],
            }
            if mun == "1400407":
                rr_normandia = row_out
            writer.writerow(row_out)

    contratos_exclusivos_mudanca = rr_muda_contratos - rr_floresta_contratos

    def _serializar_dimensao(dim_map):
        return {
            k: {
                "ordens": v["ordens"],
                "contratos_distintos": len(v["contratos"]),
                "valor_brl": _fmt_money(v["valor_brl"]),
            }
            for k, v in sorted(dim_map.items(), key=lambda item: (-item[1]["valor_brl"], item[0]))
        }

    def _serializar_vies(vies_map, incluir_fonte=False):
        saida = {}
        for k, v in sorted(vies_map.items(), key=lambda item: (-item[1]["valor_total_brl"], item[0])):
            tot = v["valor_total_brl"]
            sc = v["valor_sem_complemento_brl"]
            item = {
                "ordens_total": v["ordens_total"],
                "ordens_sem_complemento": v["ordens_sem_complemento"],
                "pct_ordens_sem_complemento": f"{(Decimal(v['ordens_sem_complemento']) / Decimal(v['ordens_total']) * 100):.2f}" if v["ordens_total"] else "0.00",
                "valor_total_brl": _fmt_money(tot),
                "valor_sem_complemento_brl": _fmt_money(sc),
                "pct_valor_sem_complemento": f"{(sc / tot * 100):.2f}" if tot else "0.00",
            }
            if incluir_fonte:
                item["descricao_fonte"] = mapa_fnt.get(k, "")
            saida[k] = item
        return saida

    resumo = {
        "dominios": {
            "empreendimento": res_emp,
            "categoria_emitente": res_cat,
            "lista_ifs": res_ifs,
            "fonte_recursos": res_fnt,
        },
        "arquivos_sicor_2023": {
            "linhas_operacao": linhas_op_p1,
            "linhas_sem_chave_operacao": sem_chave_op,
            "chaves_duplicadas_operacao": duplicadas_op,
            "valores_ausentes": valores_ausentes,
            "valores_invalidos": valores_invalidos,
            "linhas_complemento_total": linhas_comp_total,
            "linhas_complemento_casadas_2023": linhas_comp_casadas_2023,
            "ordens_2023_com_complemento": len(comp_count),
        },
        "brasil_2023": {
            "ordens": brasil["ordens"],
            "contratos_distintos": len(brasil["contratos"]),
            "valor_universo_brl": _fmt_money(brasil["valor_brl"]),
            "ordens_multiplas_linhas_comp": brasil["ordens_multiplas_linhas_comp"],
            "valor_se_juncao_bruta_brl": _fmt_money(brasil["valor_se_juncao_bruta_brl"]),
            "excesso_juncao_bruta_brl": _fmt_money(brasil["valor_se_juncao_bruta_brl"] - brasil["valor_brl"]),
            "classes": {
                c: {
                    "ordens": brasil["classes"][c]["ordens"],
                    "valor_brl": _fmt_money(brasil["classes"][c]["valor_brl"]),
                }
                for c in CLASSES_COBERTURA
            },
            "codigos_ibge_invalidos_detalhe": {
                k: {"ordens": v["ordens"], "valor_brl": _fmt_money(v["valor_brl"])}
                for k, v in sorted(codigos_invalidos_detalhe.items())
            },
            "uf_operacao_divergente_ibge": {
                "ordens": uf_divergente_ibge["ordens"],
                "valor_brl": _fmt_money(uf_divergente_ibge["valor_brl"]),
                "exemplos": uf_divergente_ibge["exemplos"],
            },
            "fontes_recurso_por_valor": _serializar_vies(brasil_fontes, incluir_fonte=True),
        },
        "vies_cobertura_9_ufs_amazonia_legal": {
            "por_porte_produtor": _serializar_vies(vies_9ufs_porte),
            "por_segmento_if": _serializar_vies(vies_9ufs_segmento),
            "por_fonte_recurso": _serializar_vies(vies_9ufs_fonte, incluir_fonte=True),
        },
        "amazonia_legal_2023": {
            "municipios_na_lista": len(municipios_amz),
            "municipios_com_credito": sum(1 for m in municipios_amz if amz_por_mun[m]["ordens"] > 0),
            "ordens": amz_ordens,
            "contratos_distintos": len(amz_contratos),
            "valor_brl": _fmt_money(amz_valor_brl),
            "ordens_multiplas_linhas_comp": amz_multi_comp,
            "valor_se_juncao_bruta_brl": _fmt_money(amz_valor_se_juncao_bruta),
            "excesso_juncao_bruta_brl": _fmt_money(amz_valor_se_juncao_bruta - amz_valor_brl),
            "municipios_parciais_21": {
                "ordens": amz_parcial_ordens,
                "contratos_distintos": len(amz_parcial_contratos),
                "valor_brl": _fmt_money(amz_parcial_valor_brl),
            },
            "dimensoes": {
                "finalidade": _serializar_dimensao(dim_finalidade),
                "porte_produtor": _serializar_dimensao(dim_porte),
                "segmento_if": _serializar_dimensao(dim_segmento),
            },
            "contratos_multiplos": {
                "mais_de_uma_ordem": sum(1 for n in contrato_ordens_amz.values() if n > 1),
                "mais_de_uma_finalidade": sum(1 for s in contrato_finalidades_amz.values() if len(s) > 1),
                "mais_de_um_municipio": sum(1 for s in contrato_municipios_amz.values() if len(s) > 1),
                "mais_de_um_porte": sum(1 for s in contrato_portes_amz.values() if len(s) > 1),
                "mais_de_um_segmento_if": sum(1 for s in contrato_segmentos_amz.values() if len(s) > 1),
            },
        },
        "piloto_roraima_2023": {
            "uf_rr_todas_operacoes": {
                "ordens": rr_uf_ordens,
                "contratos_distintos": len(rr_uf_contratos),
                "valor_brl": _fmt_money(rr_uf_valor_brl),
                "classes": {
                    c: {"ordens": rr_uf_classes[c]["ordens"], "valor_brl": _fmt_money(rr_uf_classes[c]["valor_brl"])}
                    for c in CLASSES_COBERTURA
                },
            },
            "municipios_15_localizados": {
                "ordens": rr_total_ordens,
                "contratos_distintos": len(rr_total_contratos),
                "valor_brl": _fmt_money(rr_total_valor),
                "regra_so_floresta": {
                    "valor_exposto_brl": _fmt_money(rr_floresta_valor),
                    "pct_valor_exposto": f"{(rr_floresta_valor / rr_total_valor * 100):.4f}" if rr_total_valor else "0.0000",
                    "contratos_expostos": len(rr_floresta_contratos),
                },
                "regra_floresta_mais_nao_florestal": {
                    "valor_exposto_brl": _fmt_money(rr_nativa_valor),
                    "pct_valor_exposto": f"{(rr_nativa_valor / rr_total_valor * 100):.4f}" if rr_total_valor else "0.0000",
                    "contratos_expostos": len(rr_nativa_contratos),
                },
                "mudanca_entre_regras": {
                    "valor_mudou_brl": _fmt_money(rr_muda_valor),
                    "diferenca_pct_pontos": f"{((rr_nativa_valor - rr_floresta_valor) / rr_total_valor * 100):.4f}" if rr_total_valor else "0.0000",
                    "contratos_no_municipio_que_muda": len(rr_muda_contratos),
                    "contratos_que_mudam_no_total_rr": len(contratos_exclusivos_mudanca),
                    "normandia_1400407": rr_normandia,
                },
            },
        },
    }

    resumo_json = saida_dir / "sicor_2023_resumo.json"
    resumo_json.write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    return resumo


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--operacao", type=Path, default=Path("data/raw/sicor/SICOR_OPERACAO_BASICA_ESTADO_2023.gz"))
    cli.add_argument("--complemento", type=Path, default=Path("data/raw/sicor/SICOR_COMPLEMENTO_OPERACAO_BASICA.gz"))
    cli.add_argument("--dominios", type=Path, default=Path("data/raw/sicor/dominios"))
    cli.add_argument("--municipios", type=Path, default=Path("data/processed/municipios_amazonia_legal.csv"))
    cli.add_argument("--prodes-tabelas", type=Path, default=Path("data/raw/prodes/2023"))
    cli.add_argument("--piloto-rr", type=Path, default=Path("data/processed/prodes_exposicao_rr_2023.csv"))
    cli.add_argument("--saida", type=Path, default=Path("data/processed/sicor_2023"))
    args = cli.parse_args(argv)

    resumo = executar(
        args.operacao, args.complemento, args.dominios,
        args.municipios, args.prodes_tabelas, args.piloto_rr, args.saida,
    )
    print(json.dumps({
        "brasil_2023": resumo["brasil_2023"],
        "amazonia_legal_2023": {
            k: resumo["amazonia_legal_2023"][k]
            for k in ("municipios_com_credito", "ordens", "contratos_distintos", "valor_brl",
                      "excesso_juncao_bruta_brl", "municipios_parciais_21", "contratos_multiplos")
        },
        "piloto_roraima_2023": resumo["piloto_roraima_2023"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
