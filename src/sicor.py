"""Aquisição retomável e geração da base analítica Sicor + Prodes (2013–2023).

Reprodução: ../docs/etl.md · Metodologia: ../docs/adr/0004-fonte-universo-e-chaves-sicor.md
e ../docs/adr/0005-definicao-exposicao-desmatamento.md.
"""

from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import file_digest
from io import StringIO
import json
from pathlib import Path
import shutil
import subprocess

from src.aquisicao import write_atomic
from src.exploration.prodes_digital import BIOMAS
from src.exploration.sicor_cobertura_2023 import (
    CLASSES_COBERTURA,
    UFS_AMAZONIA_LEGAL,
    UF_POR_CODIGO_IBGE,
    auditar_dominio,
    carregar_municipios_amz,
    carregar_municipios_brasil,
    iter_csv_dicts,
    parse_decimal,
)

ANOS_ANALISE = tuple(range(2013, 2024))
ANOS_PRODES = tuple(range(2010, 2024))
SICOR_DADOS_BASE = "https://www.bcb.gov.br/htms/sicor/DadosBrutos/"
SICOR_DOMINIO_BASE = "https://www.bcb.gov.br/htms/sicor/"

DOMINIOS_SICOR = {
    "CategoriaEmitente.csv": SICOR_DOMINIO_BASE + "CategoriaEmitente.csv",
    "Empreendimento.csv": SICOR_DOMINIO_BASE + "Empreendimento.csv",
    "FonteRecursos.csv": SICOR_DOMINIO_BASE + "FonteRecursos.csv",
    "SICOR_LISTA_IFS.csv": SICOR_DADOS_BASE + "SICOR_LISTA_IFS.csv",
}
COMPLEMENTO_NOME = "SICOR_COMPLEMENTO_OPERACAO_BASICA.gz"
COMPLEMENTO_URL = SICOR_DADOS_BASE + COMPLEMENTO_NOME
FINALIDADES_PRINCIPAIS = ("Custeio", "Investimento", "Comercialização", "Industrialização")


def operacao_nome(ano):
    return f"SICOR_OPERACAO_BASICA_ESTADO_{ano}.gz"


def operacao_url(ano):
    return SICOR_DADOS_BASE + operacao_nome(ano)


def _ler_last_modified(headers_path):
    if not headers_path.is_file():
        return ""
    ultimo = ""
    for line in headers_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.lower().startswith("last-modified:"):
            ultimo = line.split(":", 1)[1].strip()
    return ultimo


def _sha256_arquivo(path):
    with path.open("rb") as entrada:
        return file_digest(entrada, "sha256").hexdigest()


def _baixar_retomavel(destino, url, offline):
    if destino.is_file() and destino.stat().st_size > 0:
        return
    if offline:
        raise ValueError(f"Arquivo do Sicor ausente no modo offline: {destino}")
    curl = shutil.which("curl")
    if curl is None:
        raise ValueError(f"Instale o curl ou coloque o arquivo de origem em {destino}.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    headers = destino.with_name(f"{destino.name}.headers")
    parcial = destino.with_name(f"{destino.name}.part")
    bloqueio = destino.with_name(f"{destino.name}.lock")
    try:
        bloqueio.mkdir()
    except FileExistsError as erro:
        raise ValueError(f"Já existe transferência registrada em {bloqueio}.") from erro
    try:
        if destino.is_file() and destino.stat().st_size > 0:
            return
        comando = [
            curl, "--fail", "--location", "--connect-timeout", "20",
            "--speed-limit", "1024", "--speed-time", "90",
            "--continue-at", "-", "--show-error",
            "-D", str(headers), "--output", str(parcial), url,
        ]
        for tentativa in range(3):
            execucao = subprocess.run(comando, check=False)
            if execucao.returncode == 0:
                break
            if tentativa == 2 or execucao.returncode not in {18, 28, 55, 56, 92}:
                execucao.check_returncode()
            print(f"Retomando a transferência de {destino.name}.", flush=True)
        if not parcial.is_file() or parcial.stat().st_size == 0:
            raise ValueError(f"Download vazio para {destino.name}.")
        parcial.replace(destino)
    finally:
        bloqueio.rmdir()


def preparar_sicor(brutos, offline, baixar_sicor, anos=ANOS_ANALISE):
    """Garante os arquivos do Sicor no diretório bruto e devolve manifesto de origem."""
    pasta_sicor = brutos / "sicor"
    pasta_dominios = pasta_sicor / "dominios"

    recursos = []
    for nome, url in sorted(DOMINIOS_SICOR.items()):
        recursos.append((pasta_dominios / nome, url, False))
    for ano in anos:
        recursos.append((pasta_sicor / operacao_nome(ano), operacao_url(ano), True))
    recursos.append((pasta_sicor / COMPLEMENTO_NOME, COMPLEMENTO_URL, True))

    faltam_grandes = [dest for dest, _, grande in recursos if grande and not (dest.is_file() and dest.stat().st_size > 0)]
    if faltam_grandes and not offline and not baixar_sicor:
        nomes = ", ".join(p.name for p in faltam_grandes[:3])
        extra = f" (+{len(faltam_grandes) - 3})" if len(faltam_grandes) > 3 else ""
        raise ValueError(
            f"Arquivos do Sicor ausentes em {pasta_sicor}: {nomes}{extra}. "
            "Use --baixar-sicor para autorizar o download público ou --offline se já estiverem no disco."
        )

    manifesto = []
    for destino, url, _ in recursos:
        _baixar_retomavel(destino, url, offline)
        manifesto.append({
            "arquivo": destino.name,
            "caminho_relativo": str(destino),
            "url": url,
            "tamanho_bytes": destino.stat().st_size,
            "last_modified": _ler_last_modified(destino.with_name(f"{destino.name}.headers")),
            "sha256": _sha256_arquivo(destino),
        })
    return pasta_sicor, pasta_dominios, manifesto


def carregar_exposicao_prodes(diretorio_prodes, municipios_amz, anos=ANOS_ANALISE):
    """Soma incrementos florestais do Prodes Digital (2010–2023) e calcula exposição."""
    perdas = {mun: {ano: Decimal("0") for ano in ANOS_PRODES} for mun in municipios_amz}
    presentes = {mun: {ano: False for ano in ANOS_PRODES} for mun in municipios_amz}

    for bioma in BIOMAS:
        caminho = diretorio_prodes / f"{bioma}.csv"
        with caminho.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            for row in reader:
                codigo = (row.get("CodIbge") or "").strip()
                if codigo not in municipios_amz:
                    continue
                for ano in ANOS_PRODES:
                    txt = (row.get(f"incremento{ano}") or "").strip()
                    if not txt:
                        continue
                    valor = Decimal(txt)
                    if not valor.is_finite() or valor < 0:
                        raise ValueError(f"Incremento inválido no Prodes: {codigo}, {bioma}, {ano}")
                    perdas[codigo][ano] += valor
                    presentes[codigo][ano] = True

    exposicao = {}
    for mun in sorted(municipios_amz):
        for ano in anos:
            if not all(presentes[mun][a] for a in (ano - 3, ano - 2, ano - 1, ano)):
                raise ValueError(f"Série Prodes incompleta para {mun} em {ano}.")
            ano_km2 = perdas[mun][ano]
            janela_3a_km2 = perdas[mun][ano - 3] + perdas[mun][ano - 2] + perdas[mun][ano - 1]
            exposicao[(mun, ano)] = {
                "desmatamento_ano_km2": ano_km2,
                "desmatamento_3a_anteriores_km2": janela_3a_km2,
                "exposto_3a_1km2": int(janela_3a_km2 >= Decimal("1")),
                "exposto_3a_10km2": int(janela_3a_km2 >= Decimal("10")),
                "exposto_ano_t_1km2": int(ano_km2 >= Decimal("1")),
                "exposto_ano_t_10km2": int(ano_km2 >= Decimal("10")),
            }
    return exposicao


def _fmt_money(valor):
    return f"{valor:.2f}"


def _fmt_km2(valor):
    return f"{valor:.4f}"


def _gravar_csv(caminho, colunas, linhas):
    conteudo = StringIO(newline="")
    writer = csv.writer(conteudo, lineterminator="\n")
    writer.writerow(colunas)
    writer.writerows(linhas)
    write_atomic(caminho, conteudo.getvalue().encode("utf-8"))


def _nova_estatistica_cobertura():
    return {
        "ordens": 0,
        "contratos": set(),
        "valor_brl": Decimal("0"),
        "valor_se_juncao_bruta_brl": Decimal("0"),
        "ordens_multiplas_linhas_comp": 0,
        "classes": {c: {"ordens": 0, "valor_brl": Decimal("0")} for c in CLASSES_COBERTURA},
    }


def _registrar_cobertura(bucket, ref, classe, valor, n_comp):
    bucket["ordens"] += 1
    if ref:
        bucket["contratos"].add(ref)
    bucket["valor_brl"] += valor
    bucket["valor_se_juncao_bruta_brl"] += valor * (n_comp if n_comp > 1 else 1)
    if n_comp > 1:
        bucket["ordens_multiplas_linhas_comp"] += 1
    bucket["classes"][classe]["ordens"] += 1
    bucket["classes"][classe]["valor_brl"] += valor


def _resolver_finalidade(cd_emp, mapa_emp, confl_emp):
    if cd_emp in confl_emp:
        return f"CONFLITO:{cd_emp}"
    if cd_emp in mapa_emp:
        return mapa_emp[cd_emp]
    if not cd_emp:
        return "AUSENTE_CODIGO"
    return f"NAO_MAPEADO:{cd_emp}"


def _resolver_porte(cd_cat, mapa_cat, confl_cat):
    if cd_cat in confl_cat:
        return cd_cat, "CONFLITO"
    if cd_cat in mapa_cat:
        return cd_cat, mapa_cat[cd_cat]
    if not cd_cat:
        return "AUSENTE", "AUSENTE_CODIGO"
    return cd_cat, "NAO_MAPEADO"


def _resolver_segmento(cnpj_if, mapa_ifs, confl_ifs, ifs_vazio):
    if not cnpj_if:
        return "AUSENTE_CNPJ_IF"
    if cnpj_if in confl_ifs:
        return f"CONFLITO:{cnpj_if}"
    if cnpj_if in mapa_ifs:
        return mapa_ifs[cnpj_if]
    if cnpj_if in ifs_vazio:
        return "SEGMENTO_VAZIO_NO_CADASTRO"
    return "CNPJ_NAO_ENCONTRADO"


def gerar_base_analitica(
    pasta_sicor,
    pasta_dominios,
    diretorio_prodes,
    referencia_path,
    processados_dir,
    manifesto_sicor=None,
    anos=ANOS_ANALISE,
    lote_anos=4,
):
    """Processa Sicor (2013–2023) em streaming por lotes, cruza com Prodes e grava saídas."""
    processados_dir.mkdir(parents=True, exist_ok=True)
    municipios_amz = carregar_municipios_amz(referencia_path)
    municipios_br = carregar_municipios_brasil(diretorio_prodes) | set(municipios_amz)
    exposicao_prodes = carregar_exposicao_prodes(diretorio_prodes, municipios_amz, anos=anos)

    res_emp, mapa_emp, confl_emp, _ = auditar_dominio(pasta_dominios / "Empreendimento.csv", "CODIGO", "FINALIDADE")
    res_cat, mapa_cat, confl_cat, _ = auditar_dominio(pasta_dominios / "CategoriaEmitente.csv", "CODIGO", "DESCRICAO")
    res_ifs, mapa_ifs, confl_ifs, ifs_vazio = auditar_dominio(pasta_dominios / "SICOR_LISTA_IFS.csv", "CNPJ_IF", "SEGMENTO_IF")
    res_fnt, _, _, _ = auditar_dominio(pasta_dominios / "FonteRecursos.csv", "CODIGO", "DESCRICAO")

    complemento_path = pasta_sicor / COMPLEMENTO_NOME

    # Acumuladores finais
    mun_ano_agg = {
        (mun, ano): {
            "ordens": 0,
            "contratos": set(),
            "valor_brl": Decimal("0"),
            "fin_val": {f: Decimal("0") for f in (*FINALIDADES_PRINCIPAIS, "Outra/Ausente")},
            "fin_ctr": {f: set() for f in (*FINALIDADES_PRINCIPAIS, "Outra/Ausente")},
        }
        for mun in municipios_amz
        for ano in anos
    }
    recortes_agg = defaultdict(lambda: {"ordens": 0, "contratos": set(), "valor_brl": Decimal("0")})
    cobertura_rows = []
    validacao_anual = {}
    linhas_comp_total_obs = None

    for inicio in range(0, len(anos), lote_anos):
        lote = anos[inicio:inicio + lote_anos]

        # Passada 1 no lote: coletar chaves (REF_BACEN, NU_ORDEM)
        chaves_lote = set()
        op_stats_lote = {}
        for ano in lote:
            op_path = pasta_sicor / operacao_nome(ano)
            linhas_op = sem_chave = duplicadas_op = 0
            for row in iter_csv_dicts(op_path):
                linhas_op += 1
                ref = row.get("REF_BACEN", "")
                ordem = row.get("NU_ORDEM", "")
                if not ref or not ordem:
                    sem_chave += 1
                    continue
                chave = f"{ref}\t{ordem}"
                if chave in chaves_lote:
                    duplicadas_op += 1
                else:
                    chaves_lote.add(chave)
            op_stats_lote[ano] = {
                "linhas_operacao": linhas_op,
                "sem_chave": sem_chave,
                "chaves_duplicadas_operacao": duplicadas_op,
            }

        # Passada 2 no complemento: varrer uma única vez por lote
        comp_count = {}
        comp_mun = {}
        comp_muns_multi = {}
        linhas_comp_total = 0
        for row in iter_csv_dicts(complemento_path):
            linhas_comp_total += 1
            ref = row.get("REF_BACEN", "")
            ordem = row.get("NU_ORDEM", "")
            if not ref or not ordem:
                continue
            chave = f"{ref}\t{ordem}"
            if chave not in chaves_lote:
                continue
            mun = row.get("CD_IBGE_MUNICIPIO", "")
            comp_count[chave] = comp_count.get(chave, 0) + 1
            if chave not in comp_mun:
                comp_mun[chave] = mun
            elif comp_mun[chave] != mun:
                if chave not in comp_muns_multi:
                    comp_muns_multi[chave] = {comp_mun[chave], mun}
                else:
                    comp_muns_multi[chave].add(mun)
        linhas_comp_total_obs = linhas_comp_total
        del chaves_lote

        # Passada 3 no lote: agregar por ano
        for ano in lote:
            op_path = pasta_sicor / operacao_nome(ano)
            brasil = _nova_estatistica_cobertura()
            nove_ufs = _nova_estatistica_cobertura()
            valores_ausentes = valores_invalidos = 0
            uf_divergente = 0

            amz_ordens = 0
            amz_contratos = set()
            amz_valor_brl = Decimal("0")
            amz_muns_com_credito = set()
            dim_fin = defaultdict(lambda: {"ordens": 0, "valor_brl": Decimal("0")})
            dim_porte = defaultdict(lambda: {"ordens": 0, "valor_brl": Decimal("0")})
            dim_seg = defaultdict(lambda: {"ordens": 0, "valor_brl": Decimal("0")})

            ctr_ordens = Counter()
            ctr_fins = defaultdict(set)
            ctr_muns = defaultdict(set)

            for row in iter_csv_dicts(op_path):
                ref = row.get("REF_BACEN", "")
                ordem = row.get("NU_ORDEM", "")
                uf = row.get("CD_ESTADO", "")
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

                if classe in ("1_mun_amz_legal", "1_mun_fora_amz_legal"):
                    uf_ibge = UF_POR_CODIGO_IBGE.get(mun[:2], "")
                    if uf and uf_ibge and uf != uf_ibge:
                        uf_divergente += 1

                _registrar_cobertura(brasil, ref, classe, valor, n_comp)
                if uf in UFS_AMAZONIA_LEGAL:
                    _registrar_cobertura(nove_ufs, ref, classe, valor, n_comp)

                if classe != "1_mun_amz_legal":
                    continue

                finalidade = _resolver_finalidade(row.get("CD_EMPREENDIMENTO", ""), mapa_emp, confl_emp)
                cd_cat, porte = _resolver_porte(row.get("CD_CATEG_EMITENTE", ""), mapa_cat, confl_cat)
                segmento = _resolver_segmento(row.get("CNPJ_IF", ""), mapa_ifs, confl_ifs, ifs_vazio)

                amz_ordens += 1
                if ref:
                    amz_contratos.add(ref)
                amz_valor_brl += valor
                amz_muns_com_credito.add(mun)

                dim_fin[finalidade]["ordens"] += 1
                dim_fin[finalidade]["valor_brl"] += valor
                dim_porte[f"{cd_cat}|{porte}"]["ordens"] += 1
                dim_porte[f"{cd_cat}|{porte}"]["valor_brl"] += valor
                dim_seg[segmento]["ordens"] += 1
                dim_seg[segmento]["valor_brl"] += valor

                if ref:
                    ctr_ordens[ref] += 1
                    ctr_fins[ref].add(finalidade)
                    ctr_muns[ref].add(mun)

                ma = mun_ano_agg[(mun, ano)]
                ma["ordens"] += 1
                if ref:
                    ma["contratos"].add(ref)
                ma["valor_brl"] += valor
                fin_col = finalidade if finalidade in FINALIDADES_PRINCIPAIS else "Outra/Ausente"
                ma["fin_val"][fin_col] += valor
                if ref:
                    ma["fin_ctr"][fin_col].add(ref)

                rec_key = (mun, ano, finalidade, cd_cat, porte, segmento)
                rec = recortes_agg[rec_key]
                rec["ordens"] += 1
                if ref:
                    rec["contratos"].add(ref)
                rec["valor_brl"] += valor

            for escopo, b in (("BRASIL", brasil), ("9_UFS_AMZ_LEGAL", nove_ufs)):
                cobertura_rows.append((
                    ano,
                    escopo,
                    b["ordens"],
                    len(b["contratos"]),
                    _fmt_money(b["valor_brl"]),
                    b["classes"]["1_mun_amz_legal"]["ordens"],
                    _fmt_money(b["classes"]["1_mun_amz_legal"]["valor_brl"]),
                    b["classes"]["1_mun_fora_amz_legal"]["ordens"],
                    _fmt_money(b["classes"]["1_mun_fora_amz_legal"]["valor_brl"]),
                    b["classes"]["codigo_ibge_invalido"]["ordens"],
                    _fmt_money(b["classes"]["codigo_ibge_invalido"]["valor_brl"]),
                    b["classes"]["sem_complemento"]["ordens"],
                    _fmt_money(b["classes"]["sem_complemento"]["valor_brl"]),
                    b["classes"]["multiplos_municipios"]["ordens"],
                    _fmt_money(b["classes"]["multiplos_municipios"]["valor_brl"]),
                    b["ordens_multiplas_linhas_comp"],
                    _fmt_money(b["valor_se_juncao_bruta_brl"]),
                    _fmt_money(b["valor_se_juncao_bruta_brl"] - b["valor_brl"]),
                ))

            # Checagem de conservação de valor no ano
            soma_mun_ano = sum(mun_ano_agg[(m, ano)]["valor_brl"] for m in municipios_amz)
            soma_recortes = sum(v["valor_brl"] for (_, a, *_), v in recortes_agg.items() if a == ano)
            if soma_mun_ano != amz_valor_brl or soma_recortes != amz_valor_brl:
                raise ValueError(
                    f"Divergência de conservação monetária em {ano}: "
                    f"amz={amz_valor_brl}, mun_ano={soma_mun_ano}, recortes={soma_recortes}"
                )

            validacao_anual[str(ano)] = {
                **op_stats_lote[ano],
                "valores_ausentes": valores_ausentes,
                "valores_invalidos": valores_invalidos,
                "uf_divergente_ibge": uf_divergente,
                "brasil_ordens": brasil["ordens"],
                "brasil_contratos": len(brasil["contratos"]),
                "brasil_valor_brl": _fmt_money(brasil["valor_brl"]),
                "brasil_pct_valor_sem_complemento": (
                    f"{(brasil['classes']['sem_complemento']['valor_brl'] / brasil['valor_brl'] * 100):.2f}"
                    if brasil["valor_brl"] else "0.00"
                ),
                "nove_ufs_valor_brl": _fmt_money(nove_ufs["valor_brl"]),
                "nove_ufs_pct_valor_sem_complemento": (
                    f"{(nove_ufs['classes']['sem_complemento']['valor_brl'] / nove_ufs['valor_brl'] * 100):.2f}"
                    if nove_ufs["valor_brl"] else "0.00"
                ),
                "amz_legal_municipios_com_credito": len(amz_muns_com_credito),
                "amz_legal_ordens": amz_ordens,
                "amz_legal_contratos": len(amz_contratos),
                "amz_legal_valor_brl": _fmt_money(amz_valor_brl),
                "excesso_juncao_bruta_brasil_brl": _fmt_money(brasil["valor_se_juncao_bruta_brl"] - brasil["valor_brl"]),
                "excesso_juncao_bruta_9_ufs_brl": _fmt_money(nove_ufs["valor_se_juncao_bruta_brl"] - nove_ufs["valor_brl"]),
                "contratos_multi_ordem": sum(1 for n in ctr_ordens.values() if n > 1),
                "contratos_multi_municipio": sum(1 for s in ctr_muns.values() if len(s) > 1),
                "contratos_multi_finalidade": sum(1 for s in ctr_fins.values() if len(s) > 1),
                "dimensoes_amz_legal": {
                    "finalidade": {k: {"ordens": v["ordens"], "valor_brl": _fmt_money(v["valor_brl"])} for k, v in sorted(dim_fin.items())},
                    "porte": {k: {"ordens": v["ordens"], "valor_brl": _fmt_money(v["valor_brl"])} for k, v in sorted(dim_porte.items())},
                    "segmento_if": {k: {"ordens": v["ordens"], "valor_brl": _fmt_money(v["valor_brl"])} for k, v in sorted(dim_seg.items())},
                },
            }

    # Gravar base_municipio_ano.csv (grade completa 772 x 11 anos = 8.492 linhas)
    mun_ano_cols = (
        "id_municipio", "municipio", "uf", "inclusao_parcial", "ano",
        "ordens_total", "contratos_distintos", "valor_contratado_brl",
        "valor_custeio_brl", "contratos_custeio",
        "valor_investimento_brl", "contratos_investimento",
        "valor_comercializacao_brl", "contratos_comercializacao",
        "valor_industrializacao_brl", "contratos_industrializacao",
        "valor_outra_finalidade_brl", "contratos_outra_finalidade",
        "desmatamento_ano_km2", "desmatamento_3a_anteriores_km2",
        "exposto_3a_1km2", "exposto_3a_10km2", "exposto_ano_t_1km2", "exposto_ano_t_10km2",
    )
    mun_ano_linhas = []
    for ano in anos:
        for mun in sorted(municipios_amz):
            info = municipios_amz[mun]
            ma = mun_ano_agg[(mun, ano)]
            exp = exposicao_prodes[(mun, ano)]
            mun_ano_linhas.append((
                mun, info["municipio"], info["uf"], info["inclusao_parcial"], ano,
                ma["ordens"], len(ma["contratos"]), _fmt_money(ma["valor_brl"]),
                _fmt_money(ma["fin_val"]["Custeio"]), len(ma["fin_ctr"]["Custeio"]),
                _fmt_money(ma["fin_val"]["Investimento"]), len(ma["fin_ctr"]["Investimento"]),
                _fmt_money(ma["fin_val"]["Comercialização"]), len(ma["fin_ctr"]["Comercialização"]),
                _fmt_money(ma["fin_val"]["Industrialização"]), len(ma["fin_ctr"]["Industrialização"]),
                _fmt_money(ma["fin_val"]["Outra/Ausente"]), len(ma["fin_ctr"]["Outra/Ausente"]),
                _fmt_km2(exp["desmatamento_ano_km2"]),
                _fmt_km2(exp["desmatamento_3a_anteriores_km2"]),
                exp["exposto_3a_1km2"], exp["exposto_3a_10km2"],
                exp["exposto_ano_t_1km2"], exp["exposto_ano_t_10km2"],
            ))
    _gravar_csv(processados_dir / "base_municipio_ano.csv", mun_ano_cols, mun_ano_linhas)

    # Gravar base_credito_recortes_municipio_ano.csv
    recortes_cols = (
        "id_municipio", "municipio", "uf", "inclusao_parcial", "ano",
        "finalidade", "cd_categ_emitente", "porte_produtor", "segmento_if",
        "ordens", "contratos_distintos", "valor_contratado_brl",
        "desmatamento_ano_km2", "desmatamento_3a_anteriores_km2",
        "exposto_3a_1km2", "exposto_3a_10km2", "exposto_ano_t_1km2", "exposto_ano_t_10km2",
    )
    recortes_linhas = []
    for (mun, ano, fin, cd_cat, porte, seg), rec in sorted(
        recortes_agg.items(), key=lambda item: (item[0][1], item[0][0], item[0][2], item[0][3], item[0][5])
    ):
        info = municipios_amz[mun]
        exp = exposicao_prodes[(mun, ano)]
        recortes_linhas.append((
            mun, info["municipio"], info["uf"], info["inclusao_parcial"], ano,
            fin, cd_cat, porte, seg,
            rec["ordens"], len(rec["contratos"]), _fmt_money(rec["valor_brl"]),
            _fmt_km2(exp["desmatamento_ano_km2"]),
            _fmt_km2(exp["desmatamento_3a_anteriores_km2"]),
            exp["exposto_3a_1km2"], exp["exposto_3a_10km2"],
            exp["exposto_ano_t_1km2"], exp["exposto_ano_t_10km2"],
        ))
    _gravar_csv(processados_dir / "base_credito_recortes_municipio_ano.csv", recortes_cols, recortes_linhas)

    # Gravar cobertura_sicor_anual_2013_2023.csv
    cob_cols = (
        "ano", "escopo", "ordens", "contratos_distintos", "valor_universo_brl",
        "ordens_1_mun_amz_legal", "valor_1_mun_amz_legal_brl",
        "ordens_1_mun_fora_amz_legal", "valor_1_mun_fora_amz_legal_brl",
        "ordens_codigo_ibge_invalido", "valor_codigo_ibge_invalido_brl",
        "ordens_sem_complemento", "valor_sem_complemento_brl",
        "ordens_multiplos_municipios", "valor_multiplos_municipios_brl",
        "ordens_multiplas_linhas_comp", "valor_se_juncao_bruta_brl", "excesso_juncao_bruta_brl",
    )
    _gravar_csv(processados_dir / "cobertura_sicor_anual_2013_2023.csv", cob_cols, cobertura_rows)

    # Resumo de exposição anual e sensibilidades (772 vs 751 e 4 critérios)
    regras_exp = ("exposto_3a_1km2", "exposto_3a_10km2", "exposto_ano_t_1km2", "exposto_ano_t_10km2")
    exposicao_anual = {}
    totais_serie_772 = {r: Decimal("0") for r in regras_exp}
    totais_serie_751 = {r: Decimal("0") for r in regras_exp}
    denom_serie_772 = Decimal("0")
    denom_serie_751 = Decimal("0")

    for ano in anos:
        d772 = Decimal("0")
        d751 = Decimal("0")
        exp_772 = {r: Decimal("0") for r in regras_exp}
        exp_751 = {r: Decimal("0") for r in regras_exp}
        muns_exp = {r: 0 for r in regras_exp}
        for mun, info in municipios_amz.items():
            val = mun_ano_agg[(mun, ano)]["valor_brl"]
            exp = exposicao_prodes[(mun, ano)]
            d772 += val
            if info["inclusao_parcial"] == 0:
                d751 += val
            for r in regras_exp:
                if exp[r]:
                    muns_exp[r] += 1
                    exp_772[r] += val
                    if info["inclusao_parcial"] == 0:
                        exp_751[r] += val
        denom_serie_772 += d772
        denom_serie_751 += d751
        for r in regras_exp:
            totais_serie_772[r] += exp_772[r]
            totais_serie_751[r] += exp_751[r]

        exposicao_anual[str(ano)] = {
            "municipios_expostos_772": muns_exp,
            "valor_total_772_brl": _fmt_money(d772),
            "valor_total_751_brl": _fmt_money(d751),
            "parcela_exposta_772_pct": {
                r: f"{(exp_772[r] / d772 * 100):.2f}" if d772 else "0.00" for r in regras_exp
            },
            "parcela_exposta_751_pct": {
                r: f"{(exp_751[r] / d751 * 100):.2f}" if d751 else "0.00" for r in regras_exp
            },
        }

    validacao = {
        "anos": list(anos),
        "linhas_base_municipio_ano": len(mun_ano_linhas),
        "linhas_base_credito_recortes": len(recortes_linhas),
        "linhas_complemento_total": linhas_comp_total_obs,
        "dominios": {
            "empreendimento": res_emp,
            "categoria_emitente": res_cat,
            "lista_ifs": res_ifs,
            "fonte_recursos": res_fnt,
        },
        "serie_2013_2023": {
            "valor_localizado_772_brl": _fmt_money(denom_serie_772),
            "valor_localizado_751_brl": _fmt_money(denom_serie_751),
            "parcela_exposta_772_pct": {
                r: f"{(totais_serie_772[r] / denom_serie_772 * 100):.2f}" if denom_serie_772 else "0.00"
                for r in regras_exp
            },
            "parcela_exposta_751_pct": {
                r: f"{(totais_serie_751[r] / denom_serie_751 * 100):.2f}" if denom_serie_751 else "0.00"
                for r in regras_exp
            },
        },
        "por_ano": validacao_anual,
        "exposicao_e_sensibilidade_por_ano": exposicao_anual,
    }
    write_atomic(
        processados_dir / "validacao_sicor_2013_2023.json",
        json.dumps(validacao, ensure_ascii=False, indent=2).encode("utf-8"),
    )
    if manifesto_sicor is not None:
        write_atomic(
            processados_dir / "manifesto_sicor.json",
            json.dumps(manifesto_sicor, ensure_ascii=False, indent=2).encode("utf-8"),
        )
    return validacao
