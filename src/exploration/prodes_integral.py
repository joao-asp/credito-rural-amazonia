"""Compara o GeoTIFF do Prodes Brasil com o Prodes Digital por município e ano.

Reprodução: docs/profiling/prodes-integral.md
"""

import argparse
import csv
import io
import math
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import rasterio
import shapefile
from pyproj import CRS, Transformer
from rasterio.errors import WindowError
from rasterio.features import geometry_mask, geometry_window
from rasterio.windows import Window
from shapely import STRtree, get_parts, make_valid, prepare, total_bounds, transform
from shapely.geometry import box, shape

from src.aquisicao import write_atomic
from src.exploration.prodes_digital import BIOMAS

ALTURA_FAIXA = 128
LARGURA_BLOCO = 1024
DADOS = Path(__file__).resolve().parents[2] / "data"
EDICAO = "prodes_brasil_2025_v20261020"
CAMPOS = (
    "id_municipio", "municipio", "uf", "inclusao_parcial", "ano", "biomas_prodes",
    "tabela_km2", "raster_km2", "delta_km2", "delta_pct", "tolerancia_km2",
    "area_malha_km2", "area_grade_km2", "area_classificada_km2",
    "cobertura_grade_pct", "extrapola_grade", "status",
)


def ler_referencia(arquivo):
    with arquivo.open(encoding="utf-8-sig", newline="") as stream:
        linhas = list(csv.DictReader(stream))
    referencia = {linha["id_municipio"]: linha for linha in linhas}
    if not linhas or len(referencia) != len(linhas):
        raise ValueError("A referência municipal está vazia ou tem códigos repetidos.")
    return referencia


def ler_malha(arquivo, referencia, crs_destino):
    origem = CRS.from_wkt(arquivo.with_suffix(".prj").read_text(encoding="utf-8-sig"))
    reprojetar = Transformer.from_crs(origem, crs_destino, always_xy=True).transform
    geometrias = {}
    with shapefile.Reader(str(arquivo)) as malha:
        for registro in malha.iterShapeRecords(fields=["CD_MUN"]):
            codigo = str(registro.record["CD_MUN"]).strip()
            if codigo not in referencia:
                continue
            if codigo in geometrias:
                raise ValueError(f"Código repetido na malha do IBGE: {codigo}")
            geometria = make_valid(shape(registro.shape.__geo_interface__))
            if geometria.is_empty or geometria.area <= 0:
                raise ValueError(f"Geometria municipal sem área: {codigo}")
            geometrias[codigo] = transform(geometria, reprojetar, interleaved=False)
    return geometrias


def ler_legenda(arquivo, anos):
    classes_validas = {}
    incrementos = {}
    for classe in ET.parse(arquivo).iter("paletteEntry"):
        if int(classe.get("alpha", "255")) == 0:
            continue
        codigo = int(classe.attrib["value"])
        rotulo = classe.attrib["label"].split()[-1]
        if codigo in classes_validas or rotulo in incrementos:
            raise ValueError(f"Entrada repetida na legenda: {codigo}, {rotulo}")
        classes_validas[codigo] = rotulo
        if rotulo.startswith("d") and rotulo[1:].isdigit():
            incrementos[rotulo] = codigo
    faltantes = [ano for ano in anos if f"d{ano}" not in incrementos]
    if faltantes:
        raise ValueError(f"A legenda QML não define incrementos para: {faltantes}")
    return tuple(classes_validas), {ano: incrementos[f"d{ano}"] for ano in anos}


def ler_tabela(diretorio, referencia, anos):
    totais = defaultdict(float)
    indisponiveis = set()
    biomas = defaultdict(list)
    colunas = {ano: f"incremento{ano}" for ano in anos}
    for bioma in BIOMAS:
        vistos = set()
        with (diretorio / f"{bioma}.csv").open(encoding="utf-8-sig", newline="") as stream:
            leitor = csv.DictReader(stream)
            if not {"CodIbge", *colunas.values()} <= set(leitor.fieldnames or ()):
                raise ValueError(f"Campos obrigatórios ausentes em {bioma}.csv")
            for linha in leitor:
                codigo = linha["CodIbge"].strip()
                if codigo not in referencia:
                    continue
                if codigo in vistos:
                    raise ValueError(f"Código repetido em {bioma}.csv: {codigo}")
                vistos.add(codigo)
                biomas[codigo].append(bioma)
                for ano, coluna in colunas.items():
                    chave = (codigo, ano)
                    texto = (linha[coluna] or "").strip()
                    if not texto:
                        indisponiveis.add(chave)
                        continue
                    valor = float(texto)
                    if not math.isfinite(valor) or valor < 0:
                        raise ValueError(f"Incremento inválido em {bioma}: {codigo}, {ano}")
                    totais[chave] += valor
    return {chave: valor for chave, valor in totais.items() if chave not in indisponiveis}, biomas


def pesos_por_linha(raster):
    projetar = Transformer.from_crs(raster.crs, 6933, always_xy=True)
    oeste, norte = raster.transform.c, raster.transform.f
    leste = oeste + raster.transform.a
    latitudes = norte + np.arange(raster.height + 1) * raster.transform.e
    _, alturas = projetar.transform(np.full_like(latitudes, oeste), latitudes)
    xs, _ = projetar.transform([oeste, leste], [0, 0])
    return np.abs(np.diff(alturas)) * abs(xs[1] - xs[0]) / 1e6, projetar.transform


def medir_municipios(raster, geometrias, pesos, classes, codigos):
    """Varre as faixas do GeoTIFF uma vez, com memória limitada pela altura da faixa."""
    chaves = sorted(geometrias)
    formas = [geometrias[codigo] for codigo in chaves]
    areas = np.zeros((len(chaves), 2 + len(codigos)))
    if not chaves:
        return {}

    indice = STRtree(formas)
    prepare(indice.geometries)
    try:
        janela = geometry_window(raster, [box(*total_bounds(formas))])
    except WindowError:
        return dict(zip(chaves, areas))

    inicio_x, fim_x = int(janela.col_off), int(janela.col_off + janela.width)
    inicio_y, fim_y = int(janela.row_off), int(janela.row_off + janela.height)
    for y in range(inicio_y, fim_y, ALTURA_FAIXA):
        if (y - inicio_y) % (256 * ALTURA_FAIXA) == 0:
            print(f"Linhas da grade: {y - inicio_y}/{fim_y - inicio_y}", file=sys.stderr, flush=True)
        altura = min(ALTURA_FAIXA, fim_y - y)
        pesos_faixa = pesos[y:y + altura]
        faixa = Window(inicio_x, y, fim_x - inicio_x, altura)
        if not len(indice.query(box(*raster.window_bounds(faixa)), predicate="intersects")):
            continue
        pixels = raster.read(1, masked=True, window=faixa)
        validos = ~np.ma.getmaskarray(pixels) & classes[pixels.data]

        for x in range(inicio_x, fim_x, LARGURA_BLOCO):
            largura = min(LARGURA_BLOCO, fim_x - x)
            bloco = Window(x, y, largura, altura)
            quadrante = box(*raster.window_bounds(bloco))
            candidatos = indice.query(quadrante, predicate="intersects")
            if not len(candidatos):
                continue
            colunas = slice(x - inicio_x, x - inicio_x + largura)
            dados_bloco = pixels.data[:, colunas]
            classificados_bloco = validos[:, colunas]
            grade = raster.window_transform(bloco)

            for posicao in candidatos:
                geometria = formas[posicao]
                dentro = True
                if not geometria.covers(quadrante):
                    partes = [
                        parte for parte in get_parts(geometria.intersection(quadrante))
                        if parte.geom_type in ("Polygon", "MultiPolygon") and not parte.is_empty
                    ]
                    if not partes:
                        continue
                    dentro = geometry_mask(partes, (altura, largura), grade, invert=True)
                areas[posicao, 0] += (
                    pesos_faixa.sum() * largura if dentro is True else dentro.sum(axis=1) @ pesos_faixa
                )
                classificados = dentro & classificados_bloco
                areas[posicao, 1] += classificados.sum(axis=1) @ pesos_faixa
                for coluna, codigo in enumerate(codigos.values(), 2):
                    incremento = classificados & (dados_bloco == codigo)
                    areas[posicao, coluna] += incremento.sum(axis=1) @ pesos_faixa
    return dict(zip(chaves, areas))


def comparar(tabela, raster, cobertura_grade, extrapola, args):
    if raster is None:
        return None, None, None, "sem_dados_raster"
    if tabela is None:
        return None, None, None, "sem_dados_tabela"
    delta = raster - tabela
    percentual = 100 * delta / tabela if tabela else None
    tolerancia = max(args.limite_km2, tabela * args.limite_pct / 100)
    if extrapola or cobertura_grade < args.cobertura_min_pct:
        status = "cobertura_raster_parcial"
    else:
        status = "discrepancia" if abs(delta) > tolerancia + 1e-10 else "dentro_da_tolerancia"
    return delta, percentual, tolerancia, status


def gravar_csv(arquivo, linhas):
    conteudo = io.StringIO(newline="")
    escritor = csv.writer(conteudo, lineterminator="\n")
    escritor.writerow(CAMPOS)
    for linha in linhas:
        escritor.writerow([
            f"{v:.8f}" if isinstance(v, float) else v for v in linha
        ])
    write_atomic(arquivo, conteudo.getvalue().encode("utf-8"))


def executar(args):
    referencia = ler_referencia(args.referencia)
    if args.municipio:
        faltantes = set(args.municipio) - referencia.keys()
        if faltantes:
            raise ValueError(f"Códigos fora da referência: {sorted(faltantes)}")
        referencia = {codigo: referencia[codigo] for codigo in set(args.municipio)}

    anos = sorted(set(args.anos))
    classes, codigos = ler_legenda(args.legenda, anos)
    tabela, biomas = ler_tabela(args.tabelas, referencia, anos)
    resultados = []
    with rasterio.open(args.raster) as raster:
        tipo = np.dtype(raster.dtypes[0])
        if (raster.driver != "GTiff" or raster.count != 1 or tipo.kind != "u" or tipo.itemsize > 2
                or raster.crs is None or raster.crs.to_epsg() not in (4674, 4326)
                or not raster.transform.is_rectilinear or raster.transform.b or raster.transform.d
                or raster.transform.a <= 0 or raster.transform.e >= 0):
            raise ValueError("Use GeoTIFF categórico de banda única, uint8/uint16 e grade norte acima em SIRGAS 2000 ou WGS 84.")
        if not all(0 <= valor <= np.iinfo(tipo).max for valor in classes):
            raise ValueError("A legenda possui código incompatível com o tipo do GeoTIFF.")
        if raster.nodata in codigos.values():
            raise ValueError("Uma classe anual da legenda coincide com o NoData do GeoTIFF.")
        lookup = np.zeros(np.iinfo(tipo).max + 1, dtype=bool)
        lookup[list(classes)] = True
        geometrias = ler_malha(args.malha, referencia, raster.crs)
        pesos, projetar = pesos_por_linha(raster)
        extensao = box(*raster.bounds)
        print(f"Medindo a grade original para {len(geometrias)} municípios...", flush=True)
        medicoes = medir_municipios(raster, geometrias, pesos, lookup, codigos)
        for codigo in sorted(referencia):
            municipio = referencia[codigo]
            geometria = geometrias.get(codigo)
            area_malha = area_grade = area_classificada = cobertura = extrapola = None
            incrementos = {}
            if geometria is not None:
                area_malha = transform(geometria, projetar, interleaved=False).area / 1e6
                extrapola = int(not extensao.covers(geometria))
                area_grade, area_classificada, *incrementos_anuais = map(float, medicoes[codigo])
                incrementos = dict(zip(anos, incrementos_anuais))
                cobertura = 100 * area_classificada / area_grade if area_grade else None

            for ano in anos:
                valor_tabela = tabela.get((codigo, ano))
                valor_raster = incrementos.get(ano) if area_classificada else None
                delta, pct, tolerancia, status = comparar(
                    valor_tabela, valor_raster, cobertura, extrapola, args
                )
                if geometria is None:
                    status = "sem_malha"
                resultados.append((
                    codigo, municipio["municipio"], municipio["uf"], municipio["inclusao_parcial"],
                    ano, "; ".join(biomas[codigo]), valor_tabela, valor_raster, delta, pct, tolerancia,
                    area_malha, area_grade, area_classificada, cobertura, extrapola, status,
                ))

    discrepancias = sorted(
        (linha for linha in resultados if linha[-1] == "discrepancia"),
        key=lambda linha: (-abs(linha[8]), linha[0], linha[4]),
    )
    pendencias = [linha for linha in resultados if linha[-1] not in {
        "discrepancia", "dentro_da_tolerancia",
    }]
    for nome, linhas in [
        ("prodes_integral", resultados), ("prodes_integral_discrepancias", discrepancias),
        ("prodes_integral_pendencias", pendencias),
    ]:
        gravar_csv(args.saida / f"{nome}.csv", linhas)
    print(dict(Counter(linha[-1] for linha in resultados)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--referencia", type=Path, default=DADOS / "processed/municipios_amazonia_legal.csv",
                        help="CSV com os códigos do recorte.")
    parser.add_argument("--malha", type=Path, default=DADOS / "raw/ibge/malha-2022/Mun_Amazonia_Legal_2022.shp",
                        help="Shapefile municipal descompactado do IBGE.")
    parser.add_argument("--raster", type=Path, default=DADOS / f"raw/prodes/brasil/{EDICAO}.tif",
                        help="GeoTIFF original do Prodes Brasil.")
    parser.add_argument("--legenda", type=Path, default=DADOS / f"raw/prodes/brasil/{EDICAO}.qml",
                        help="QML que acompanha o GeoTIFF.")
    parser.add_argument("--tabelas", type=Path, default=DADOS / "raw/prodes/2023",
                        help="Diretório com os seis CSVs do Prodes Digital.")
    parser.add_argument("--saida", type=Path, default=DADOS / "processed/prodes_integral",
                        help="Diretório das planilhas geradas.")
    parser.add_argument("--anos", type=int, nargs="+", default=[2023], help="Anos da comparação, padrão 2023.")
    parser.add_argument("--municipio", nargs="+", help="Códigos IBGE para um piloto. O padrão usa a referência inteira.")
    parser.add_argument("--limite-km2", type=float, default=0.1)
    parser.add_argument("--limite-pct", type=float, default=10.0)
    parser.add_argument("--cobertura-min-pct", type=float, default=99.0)
    args = parser.parse_args(argv)
    if (any(not math.isfinite(v) or v < 0 for v in (args.limite_km2, args.limite_pct))
            or not 0 <= args.cobertura_min_pct <= 100):
        parser.error("Os limites devem ser finitos e não negativos. Cobertura deve estar entre 0 e 100.")
    try:
        executar(args)
    except (OSError, ValueError, KeyError, ET.ParseError, shapefile.ShapefileException) as erro:
        parser.exit(1, f"Falha na comparação: {erro}\n")


if __name__ == "__main__":
    main()
