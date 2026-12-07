"""Reproduz o piloto de Buriti Bravo descrito em docs/profiling/prodes-buriti-bravo.md."""

import argparse
import json
from pathlib import Path

import shapefile
from pyproj import Transformer
from shapely import make_valid, transform
from shapely.geometry import shape
from shapely.ops import unary_union


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("municipio", type=Path)
    parser.add_argument("limite_amazonia", type=Path)
    parser.add_argument("incrementos", type=Path)
    args = parser.parse_args()

    municipio_geojson = json.loads(args.municipio.read_text(encoding="utf-8"))
    [municipio] = municipio_geojson["features"]
    if municipio["properties"]["codarea"] != "2102309":
        raise ValueError("A malha precisa ser de Buriti Bravo (2102309).")
    with shapefile.Reader(str(args.limite_amazonia)) as limites:
        amazonia = unary_union(
            [make_valid(shape(feicao.__geo_interface__)) for feicao in limites.shapes()]
        )

    consulta = json.loads(args.incrementos.read_text(encoding="utf-8"))
    feicoes = consulta["features"]
    if len(feicoes) != consulta["numberMatched"] or not feicoes:
        raise ValueError("A resposta precisa conter todas as feições do filtro.")
    if {feicao["properties"]["year"] for feicao in feicoes} != {2023}:
        raise ValueError("Os incrementos devem pertencer somente a 2023.")

    projetar = Transformer.from_crs("EPSG:4674", "EPSG:6933", always_xy=True).transform
    territorio = transform(make_valid(shape(municipio["geometry"])), projetar, interleaved=False)
    limite = transform(amazonia, projetar, interleaved=False)
    territorio_interno = territorio.intersection(limite)
    geometrias = [make_valid(shape(feicao["geometry"])) for feicao in feicoes]
    desmatamento = unary_union(transform(geometrias, projetar, interleaved=False))
    total = desmatamento.intersection(territorio).area
    interno = desmatamento.intersection(territorio_interno).area

    print(f"Polígonos retornados: {len(feicoes)}")
    print(f"Território municipal: {territorio.area / 1e6:.4f} km²")
    print(f"Território na Amazônia Legal: {territorio_interno.area / 1e6:.4f} km²")
    print(f"Incremento no município: {total / 1e6:.4f} km²")
    print(f"Incremento na parte interna: {interno / 1e6:.4f} km²")
    print(f"Incremento na parte externa: {(total - interno) / 1e6:.4f} km²")


if __name__ == "__main__":
    main()
