"""Explica os maiores desvios de Roraima. Ver docs/profiling/prodes-roraima.md."""

import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np
import rasterio
import shapefile
from pyproj import CRS, Transformer
from shapely import make_valid, total_bounds, transform, union_all
from shapely.geometry import box, shape

from src.aquisicao import write_atomic
from src.exploration.prodes_integral import (
    ler_legenda, ler_malha, ler_tabela, medir_municipios, pesos_por_linha,
)

MUNICIPIOS = {"1400050": "Alto Alegre", "1400100": "Boa Vista", "1400159": "Bonfim"}
ANO = 2023
EDICAO = "v20261119"


def ler_geojson(arquivo, reprojetar, ano=ANO, uf=None):
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    feicoes = dados["features"]
    if dados["type"] != "FeatureCollection" or dados["numberMatched"] != len(feicoes):
        raise ValueError(f"Resposta WFS incompleta: {arquivo}")
    if any(f["properties"]["year"] != ano for f in feicoes):
        raise ValueError(f"Resposta WFS com ano inesperado: {arquivo}")
    if uf is not None and any(f["properties"]["state"] != uf for f in feicoes):
        raise ValueError(f"Resposta WFS com UF inesperada: {arquivo}")
    return [transform(make_valid(shape(f["geometry"])), reprojetar, interleaved=False)
            for f in feicoes]


def ler_shapefile(arquivo, crs, recorte):
    origem = CRS.from_wkt(arquivo.with_suffix(".prj").read_text(encoding="utf-8-sig"))
    reprojetar = Transformer.from_crs(origem, crs, always_xy=True).transform
    formas = []
    with shapefile.Reader(str(arquivo)) as camada:
        for linha in camada.iterRecords(fields=["year", "state"]):
            if linha["year"] != ANO or linha["state"] != "RR":
                continue
            geometria = transform(
                make_valid(shape(camada.shape(linha.oid).__geo_interface__)),
                reprojetar, interleaved=False,
            )
            if recorte.intersects(geometria):
                formas.append(geometria)
    return formas


def analisar(args):
    tabela, _ = ler_tabela(args.tabelas, MUNICIPIOS, [ANO])
    with rasterio.open(args.raster) as raster:
        municipios = ler_malha(args.malha, MUNICIPIOS, raster.crs)
        if municipios.keys() != MUNICIPIOS.keys():
            raise ValueError("A malha deve conter todos os três municípios.")
        reprojetar = Transformer.from_crs(4326, raster.crs, always_xy=True).transform
        recorte = box(*total_bounds(list(municipios.values())))
        camadas = {
            "floresta_bioma": ler_geojson(args.entradas / "prodes-amazon-nb.geojson", reprojetar),
            "floresta_legal": ler_geojson(args.entradas / "prodes-legal-amz-rr.geojson", reprojetar),
        }
        for nome, tipo in [("nao_floresta", "nf"), ("poligonos_pequenos", "smaller_than_625ha")]:
            arquivo = args.entradas / tipo / f"yearly_deforestation_{tipo}_biome_amazonia_{EDICAO}.shp"
            camadas[nome] = ler_shapefile(arquivo, raster.crs, recorte)
        for nome, feicoes in camadas.items():
            print(f"{nome}: {len(feicoes)} feições no recorte ou no entorno", flush=True)

        classes, codigos = ler_legenda(args.legenda, [ANO])
        lookup = np.zeros(np.iinfo(np.dtype(raster.dtypes[0])).max + 1, dtype=bool)
        lookup[list(classes)] = True
        pesos, projetar_area = pesos_por_linha(raster)
        geometrias = {}
        for codigo, municipio in municipios.items():
            antigo = json.loads((args.entradas / f"{codigo}-2019.geojson").read_text(encoding="utf-8"))
            [feicao] = antigo["features"]
            if feicao["properties"]["codarea"] != codigo:
                raise ValueError(f"Código incorreto na malha de 2019: {codigo}")
            limites = {
                "malha_2019": transform(
                    make_valid(shape(feicao["geometry"])), reprojetar, interleaved=False
                ),
                "malha_2022": municipio,
            }
            for nome, feicoes in camadas.items():
                limites[nome] = union_all([
                    geometria.intersection(municipio) for geometria in feicoes
                    if municipio.intersects(geometria)
                ])
            limites["uniao_bioma_nf_pequenos"] = union_all([
                limites["floresta_bioma"], limites["nao_floresta"], limites["poligonos_pequenos"],
            ])
            geometrias.update({f"{codigo}/{nome}": g for nome, g in limites.items()})

        medidas = medir_municipios(
            raster, {k: g for k, g in geometrias.items() if not g.is_empty}, pesos, lookup, codigos
        )
    saida = io.StringIO(newline="")
    w = csv.writer(saida, lineterminator="\n")
    w.writerow(["id_municipio", "municipio", "recorte", "tabela_total_km2",
                "area_vetorial_km2", "raster_d2023_intersecao_km2"])
    for chave, geometria in sorted(geometrias.items()):
        codigo, nome = chave.split("/")
        area = transform(geometria, projetar_area, interleaved=False).area / 1e6
        incremento = medidas[chave][2] if chave in medidas else 0
        w.writerow([codigo, MUNICIPIOS[codigo], nome, tabela[codigo, ANO],
                    f"{area:.8f}", f"{incremento:.8f}"])
    write_atomic(args.saida, saida.getvalue().encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for nome in ("entradas", "malha", "raster", "legenda", "tabelas", "saida"):
        parser.add_argument(f"--{nome}", type=Path, required=True)
    analisar(parser.parse_args())


if __name__ == "__main__":
    main()
