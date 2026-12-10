"""Exportação e validação de dados estáticos para o painel HTML/JS (app/data/).

Reprodução: ../docs/etl.md#etapa-painel
"""

import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path
import shutil

import shapefile
from shapely.geometry import mapping, shape

from src.aquisicao import write_atomic

LIMITE_GEOJSON_BYTES = 2 * 1024 * 1024
CENTAVOS_ESPERADOS_2013_2023 = 19276354050639
PORTES_ORDEM_CANONICA = ("4444", "3333", "2222", "8888", "7777", "5555")
REGRAS_CHAVES = (
    ("exposto_3a_1km2", "t-3..t-1 ≥ 1 km² (Principal)"),
    ("exposto_3a_10km2", "t-3..t-1 ≥ 10 km² (Sensibilidade)"),
    ("exposto_ano_t_1km2", "Ano t ≥ 1 km² (Sensibilidade)"),
    ("exposto_ano_t_10km2", "Ano t ≥ 10 km² (Sensibilidade)"),
)


def valor_para_centavos(texto):
    """Converte string monetária em reais para centavos inteiros exatos."""
    return int((Decimal(str(texto).strip()) * Decimal("100")).to_integral_exact())


def _arredondar_coords(obj, casas):
    if isinstance(obj, (list, tuple)):
        if obj and isinstance(obj[0], (int, float)):
            return [round(float(obj[0]), casas), round(float(obj[1]), casas)]
        return [_arredondar_coords(item, casas) for item in obj]
    return obj


def _geometria_para_geojson(geom, casas):
    dados = mapping(geom)
    return {
        "type": dados["type"],
        "coordinates": _arredondar_coords(dados["coordinates"], casas),
    }


def simplificar_malha_geojson(caminho_shp, municipios_meta, tolerancia=0.01, casas=4):
    """Lê shapefile IBGE, simplifica topologia e gera FeatureCollection compacta."""
    if not caminho_shp.is_file():
        raise FileNotFoundError(f"Malha municipal ausente: {caminho_shp}")

    features = []
    codigos_encontrados = set()

    with shapefile.Reader(str(caminho_shp)) as leitor:
        nomes_campos = [campo[0] for campo in leitor.fields[1:]]
        if "CD_MUN" not in nomes_campos:
            raise ValueError(f"Campo CD_MUN ausente em {caminho_shp}")
        idx_cd = nomes_campos.index("CD_MUN")

        for sr in leitor.iterShapeRecords():
            codigo = str(sr.record[idx_cd]).strip()
            if codigo not in municipios_meta:
                raise ValueError(f"Código IBGE inesperado na malha: {codigo}")
            if codigo in codigos_encontrados:
                raise ValueError(f"Código IBGE duplicado na malha: {codigo}")
            codigos_encontrados.add(codigo)

            geom = shape(sr.shape.__geo_interface__)
            if geom.is_empty:
                raise ValueError(f"Geometria vazia na malha para {codigo}")

            simplificada = geom.simplify(tolerancia, preserve_topology=True) if tolerancia > 0 else geom
            if simplificada.is_empty:
                simplificada = geom

            meta = municipios_meta[codigo]
            features.append({
                "type": "Feature",
                "properties": {
                    "id": codigo,
                    "nome": meta["municipio"],
                    "uf": meta["uf"],
                    "inclusao_parcial": int(meta["inclusao_parcial"]),
                },
                "geometry": _geometria_para_geojson(simplificada, casas),
            })

    faltantes = set(municipios_meta) - codigos_encontrados
    if faltantes:
        raise ValueError(f"Municípios ausentes na malha ({len(faltantes)}): {sorted(faltantes)[:5]}")

    features.sort(key=lambda item: item["properties"]["id"])
    return {"type": "FeatureCollection", "features": features}


def _preparar_nota_markdown(texto):
    """Ajusta caminhos de figuras e links relativos de docs para funcionar dentro de app/."""
    substituicoes = (
        ("](figuras/", "](./data/figuras/"),
        ("[ADR-0002](adr/0002-lista-municipal-amazonia-legal.md)", "**ADR-0002**"),
        ("[ADR-0003](adr/0003-municipios-parcialmente-incluidos.md)", "**ADR-0003**"),
        ("[ADR-0004](adr/0004-fonte-universo-e-chaves-sicor.md)", "**ADR-0004**"),
        ("[ADR-0005](adr/0005-definicao-exposicao-desmatamento.md)", "**ADR-0005**"),
        ("[registro completo](limitacoes.md)", "`docs/limitacoes.md`"),
        ("[Tabelas e gráficos em `src/analise.py`](../src/analise.py)", "`src/analise.py`"),
        ("[Dicionário](dicionario.md)", "`docs/dicionario.md`"),
    )
    resultado = texto
    for antigo, novo in substituicoes:
        resultado = resultado.replace(antigo, novo)
    return resultado


def exportar_painel(
    pasta_processados,
    caminho_malha,
    pasta_saida,
    caminho_nota=None,
    pasta_figuras=None,
    tolerancia=0.01,
    casas=4,
    validar_limite_geojson=True,
):
    """Gera os artefatos leves em app/data/ a partir da base analítica e da malha IBGE."""
    base_mun_ano_path = pasta_processados / "base_municipio_ano.csv"
    base_recortes_path = pasta_processados / "base_credito_recortes_municipio_ano.csv"
    cobertura_path = pasta_processados / "cobertura_sicor_anual_2013_2023.csv"

    for caminho in (base_mun_ano_path, base_recortes_path, cobertura_path):
        if not caminho.is_file():
            raise FileNotFoundError(
                f"Entrada obrigatória ausente: {caminho}. Execute primeiro: python3 pipeline.py --etapa base-analitica"
            )

    municipios_meta = {}
    mun_ano_bruto = []
    anos_set = set()
    soma_mun_ano_centavos = 0

    with base_mun_ano_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            cod = row["id_municipio"].strip()
            parcial = int(row["inclusao_parcial"])
            municipios_meta[cod] = {
                "municipio": row["municipio"].strip(),
                "uf": row["uf"].strip(),
                "inclusao_parcial": parcial,
            }
            ano = int(row["ano"])
            anos_set.add(ano)
            bitmask = 0
            for idx_regra, (chave, _) in enumerate(REGRAS_CHAVES):
                if int(row[chave]):
                    bitmask |= 1 << idx_regra
            val_cent = valor_para_centavos(row["valor_contratado_brl"])
            soma_mun_ano_centavos += val_cent
            mun_ano_bruto.append({
                "id_municipio": cod,
                "ano": ano,
                "desm_ano": round(float(row["desmatamento_ano_km2"]), 4),
                "desm_3a": round(float(row["desmatamento_3a_anteriores_km2"]), 4),
                "bitmask": bitmask,
                "contratos": int(row["contratos_distintos"]),
                "ordens": int(row["ordens_total"]),
                "valor_centavos": val_cent,
            })

    if not anos_set:
        raise ValueError("Nenhuma linha encontrada em base_municipio_ano.csv")
    ano_min = min(anos_set)
    ano_max = max(anos_set)

    # Leitura dos recortes + contabilização para ordenação estável
    totais_finalidade = {}
    totais_segmento = {}
    portes_encontrados = {}
    recortes_bruto = []
    soma_recortes_centavos = 0

    with base_recortes_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            cod = row["id_municipio"].strip()
            if cod not in municipios_meta:
                raise ValueError(f"Município nos recortes ausente em base_municipio_ano: {cod}")
            ano = int(row["ano"])
            fin = row["finalidade"].strip() or "Não informada"
            cd_porte = row["cd_categ_emitente"].strip() or "AUSENTE"
            nome_porte = row["porte_produtor"].strip() or "Não informado"
            seg = row["segmento_if"].strip() or "SEM SEGMENTO"
            val_cent = valor_para_centavos(row["valor_contratado_brl"])
            soma_recortes_centavos += val_cent

            totais_finalidade[fin] = totais_finalidade.get(fin, 0) + val_cent
            totais_segmento[seg] = totais_segmento.get(seg, 0) + val_cent
            portes_encontrados[cd_porte] = nome_porte

            recortes_bruto.append((
                cod,
                ano,
                fin,
                cd_porte,
                seg,
                int(row["ordens"]),
                int(row["contratos_distintos"]),
                val_cent,
            ))

    if soma_mun_ano_centavos != soma_recortes_centavos:
        raise ValueError(
            f"Conservação de valor violada entre bases: mun_ano={soma_mun_ano_centavos} != recortes={soma_recortes_centavos}"
        )

    # Cobertura 9 UFs por ano
    cobertura_9_ufs = {}
    with cobertura_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["escopo"].strip() != "9_UFS_AMZ_LEGAL":
                continue
            ano_str = str(int(row["ano"]))
            univ_cent = valor_para_centavos(row["valor_universo_brl"])
            loc_cent = valor_para_centavos(row["valor_1_mun_amz_legal_brl"])
            sem_comp_cent = valor_para_centavos(row["valor_sem_complemento_brl"])
            pct_sem = round((sem_comp_cent / univ_cent) * 100.0, 2) if univ_cent else 0.0
            cobertura_9_ufs[ano_str] = {
                "ordens": int(row["ordens"]),
                "contratos": int(row["contratos_distintos"]),
                "valor_universo_centavos": univ_cent,
                "valor_localizado_amz_centavos": loc_cent,
                "valor_sem_complemento_centavos": sem_comp_cent,
                "pct_sem_complemento": pct_sem,
            }

    # Tabelas de índices compactas
    codigos_ordenados = sorted(municipios_meta)
    mun_idx = {cod: idx for idx, cod in enumerate(codigos_ordenados)}
    municipios_lista = [
        [
            cod,
            municipios_meta[cod]["municipio"],
            municipios_meta[cod]["uf"],
            municipios_meta[cod]["inclusao_parcial"],
        ]
        for cod in codigos_ordenados
    ]

    finalidades_lista = [k for k, _ in sorted(totais_finalidade.items(), key=lambda x: (-x[1], x[0]))]
    fin_idx = {k: idx for idx, k in enumerate(finalidades_lista)}

    portes_cods_ordenados = [c for c in PORTES_ORDEM_CANONICA if c in portes_encontrados]
    portes_cods_ordenados.extend(sorted(c for c in portes_encontrados if c not in PORTES_ORDEM_CANONICA))
    portes_lista = [[c, portes_encontrados[c]] for c in portes_cods_ordenados]
    porte_idx = {c: idx for idx, c in enumerate(portes_cods_ordenados)}

    segmentos_lista = [k for k, _ in sorted(totais_segmento.items(), key=lambda x: (-x[1], x[0]))]
    seg_idx = {k: idx for idx, k in enumerate(segmentos_lista)}

    mun_ano_compacto = [
        [
            mun_idx[item["id_municipio"]],
            item["ano"] - ano_min,
            item["desm_ano"],
            item["desm_3a"],
            item["bitmask"],
            item["contratos"],
            item["ordens"],
            item["valor_centavos"],
        ]
        for item in sorted(mun_ano_bruto, key=lambda x: (x["ano"], x["id_municipio"]))
    ]

    recortes_compacto = [
        [
            mun_idx[cod],
            ano - ano_min,
            fin_idx[fin],
            porte_idx[cd_porte],
            seg_idx[seg],
            ordens,
            contratos,
            val_cent,
        ]
        for cod, ano, fin, cd_porte, seg, ordens, contratos, val_cent in recortes_bruto
    ]

    # GeoJSON simplificado
    geojson = simplificar_malha_geojson(
        caminho_malha, municipios_meta, tolerancia=tolerancia, casas=casas
    )
    geojson_bytes = json.dumps(geojson, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if validar_limite_geojson and len(geojson_bytes) >= LIMITE_GEOJSON_BYTES:
        raise ValueError(
            f"GeoJSON excedeu o limite de 2 MB ({len(geojson_bytes)} bytes). Aumente a tolerância."
        )

    painel_dados = {
        "meta": {
            "ano_min": ano_min,
            "ano_max": ano_max,
            "total_municipios": len(municipios_lista),
            "municipios_parciais": sum(1 for m in municipios_lista if m[3] == 1),
            "total_valor_centavos": soma_mun_ano_centavos,
            "regras": [{"bit": idx, "chave": chave, "rotulo": rotulo} for idx, (chave, rotulo) in enumerate(REGRAS_CHAVES)],
        },
        "municipios": municipios_lista,
        "finalidades": finalidades_lista,
        "portes": portes_lista,
        "segmentos": segmentos_lista,
        "cobertura_9_ufs": cobertura_9_ufs,
        "mun_ano": mun_ano_compacto,
        "recortes": recortes_compacto,
    }
    painel_bytes = json.dumps(painel_dados, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    pasta_saida.mkdir(parents=True, exist_ok=True)
    geojson_path = pasta_saida / "municipios_amazonia_legal.geojson"
    dados_path = pasta_saida / "painel_dados.json"
    write_atomic(geojson_path, geojson_bytes)
    write_atomic(dados_path, painel_bytes)

    if caminho_nota is not None and caminho_nota.is_file():
        nota_md = _preparar_nota_markdown(caminho_nota.read_text(encoding="utf-8"))
        write_atomic(pasta_saida / "nota_analitica.md", nota_md.encode("utf-8"))

    if pasta_figuras is not None and pasta_figuras.is_dir():
        destino_figuras = pasta_saida / "figuras"
        destino_figuras.mkdir(parents=True, exist_ok=True)
        for nome_fig in (
            "01_evolucao_valor_e_cobertura.png",
            "02_exposicao_sensibilidades_anual.png",
        ):
            origem_fig = pasta_figuras / nome_fig
            if origem_fig.is_file():
                shutil.copy2(origem_fig, destino_figuras / nome_fig)

    return {
        "municipios": len(municipios_lista),
        "municipios_parciais": painel_dados["meta"]["municipios_parciais"],
        "mun_ano_linhas": len(mun_ano_compacto),
        "recortes_linhas": len(recortes_compacto),
        "total_valor_centavos": soma_mun_ano_centavos,
        "geojson_bytes": len(geojson_bytes),
        "painel_dados_bytes": len(painel_bytes),
    }


def validar_painel(pasta_app, esperar_completo=True):
    """Valida integridade dos arquivos estáticos e de dados do painel sem precisar dos brutos."""
    pasta_dados = pasta_app / "data"
    geojson_path = pasta_dados / "municipios_amazonia_legal.geojson"
    dados_path = pasta_dados / "painel_dados.json"

    for caminho in (geojson_path, dados_path):
        if not caminho.is_file():
            raise FileNotFoundError(f"Arquivo do painel ausente: {caminho}")

    if esperar_completo:
        for nome_asset in ("index.html", "styles.css", "app.js", "data/nota_analitica.md"):
            arq = pasta_app / nome_asset
            if not arq.is_file() or arq.stat().st_size == 0:
                raise ValueError(f"Asset obrigatório ausente ou vazio: {arq}")
            conteudo = arq.read_text(encoding="utf-8")
            if '"/data/' in conteudo or "'/data/" in conteudo or "file://" in conteudo:
                raise ValueError(f"Caminho absoluto proibido encontrado em {arq}")

    geojson_tamanho = geojson_path.stat().st_size
    if esperar_completo and geojson_tamanho >= LIMITE_GEOJSON_BYTES:
        raise ValueError(f"GeoJSON excedeu 2 MB: {geojson_tamanho} bytes")

    geojson = json.loads(geojson_path.read_text(encoding="utf-8"))
    features = geojson.get("features") or []
    ids_geo = set()
    parciais_geo = 0
    for feat in features:
        props = feat.get("properties") or {}
        cod = props.get("id")
        if not cod:
            raise ValueError("Feição GeoJSON sem properties.id")
        if cod in ids_geo:
            raise ValueError(f"Código IBGE duplicado no GeoJSON: {cod}")
        ids_geo.add(cod)
        if "inclusao_parcial" not in props:
            raise ValueError(f"Propriedade inclusao_parcial ausente no GeoJSON para {cod}")
        if int(props["inclusao_parcial"]) == 1:
            parciais_geo += 1
        geom_obj = shape(feat["geometry"])
        if geom_obj.is_empty:
            raise ValueError(f"Geometria vazia no GeoJSON para {cod}")

    dados = json.loads(dados_path.read_text(encoding="utf-8"))
    meta = dados["meta"]
    municipios = dados["municipios"]
    ids_json = {m[0] for m in municipios}
    if ids_geo != ids_json:
        raise ValueError("Conjunto de municípios diverge entre GeoJSON e painel_dados.json")

    soma_mun_ano = sum(int(item[7]) for item in dados["mun_ano"])
    soma_recortes = sum(int(item[7]) for item in dados["recortes"])
    if soma_mun_ano != meta["total_valor_centavos"] or soma_recortes != meta["total_valor_centavos"]:
        raise ValueError(
            f"Conservação de valor violada: meta={meta['total_valor_centavos']}, "
            f"mun_ano={soma_mun_ano}, recortes={soma_recortes}"
        )

    if esperar_completo:
        if len(ids_geo) != 772 or parciais_geo != 21:
            raise ValueError(f"Contagem territorial divergente: {len(ids_geo)} mun, {parciais_geo} parciais")
        if soma_recortes != CENTAVOS_ESPERADOS_2013_2023:
            raise ValueError(
                f"Total divergente da referência 2013-2023: {soma_recortes} != {CENTAVOS_ESPERADOS_2013_2023}"
            )
        portes_cods = {p[0] for p in dados["portes"]}
        for cod_hist in ("5555", "7777", "8888"):
            if cod_hist not in portes_cods:
                raise ValueError(f"Porte histórico {cod_hist} ausente em painel_dados.json")
        if len(dados["segmentos"]) != 6:
            raise ValueError(f"Esperados 6 segmentos de IF, encontrados {len(dados['segmentos'])}")

    return {
        "municipios": len(ids_geo),
        "parciais": parciais_geo,
        "geojson_bytes": geojson_tamanho,
        "total_valor_centavos": soma_recortes,
        "mun_ano_linhas": len(dados["mun_ano"]),
        "recortes_linhas": len(dados["recortes"]),
    }


def main(argv=None):
    raiz = Path(__file__).resolve().parent.parent
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--processados", type=Path, default=raiz / "data/processed")
    cli.add_argument(
        "--malha",
        type=Path,
        default=raiz / "data/raw/ibge/malha-2022/Mun_Amazonia_Legal_2022.shp",
    )
    cli.add_argument("--saida", type=Path, default=raiz / "app/data")
    cli.add_argument("--nota", type=Path, default=raiz / "docs/nota_analitica.md")
    cli.add_argument("--figuras", type=Path, default=raiz / "docs/figuras")
    cli.add_argument("--validar", type=Path, help="Valida uma pasta app/ pronta (sem gerar dados).")
    args = cli.parse_args(argv)

    if args.validar is not None:
        resumo = validar_painel(args.validar, esperar_completo=True)
        print(
            f"Painel válido em {args.validar}: {resumo['municipios']} municípios "
            f"({resumo['parciais']} parciais), GeoJSON={resumo['geojson_bytes'] / 1024:.1f} KB, "
            f"valor={resumo['total_valor_centavos'] / 100:.2f} BRL"
        )
        return

    resumo = exportar_painel(
        args.processados,
        args.malha,
        args.saida,
        caminho_nota=args.nota,
        pasta_figuras=args.figuras,
    )
    print(
        f"Painel exportado em {args.saida}: {resumo['municipios']} municípios, "
        f"GeoJSON={resumo['geojson_bytes'] / 1024:.1f} KB, "
        f"JSON={resumo['painel_dados_bytes'] / 1024:.1f} KB, "
        f"valor={resumo['total_valor_centavos'] / 100:.2f} BRL"
    )


if __name__ == "__main__":
    main()
