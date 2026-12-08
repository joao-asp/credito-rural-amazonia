"""Compara áreas por bioma e sem dupla contagem. Ver docs/profiling/prodes-biomas-2023.md."""

import argparse
import csv
import json
from pathlib import Path

from pyproj import Transformer
from shapely import make_valid, transform, union_all
from shapely.geometry import shape


def incremento_tabular(arquivo, codigo):
    with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
        [linha] = [linha for linha in csv.DictReader(entrada) if linha["CodIbge"] == codigo]
    return float(linha["incremento2023"])


def recortar_incrementos(arquivo, territorio, projetar):
    fonte = json.loads(arquivo.read_text(encoding="utf-8"))
    feicoes = fonte["features"]
    if fonte["type"] != "FeatureCollection" or fonte["numberMatched"] != len(feicoes):
        raise ValueError(f"Resposta WFS incompleta: {arquivo}")
    if any(feicao["properties"]["year"] != 2023 for feicao in feicoes):
        raise ValueError(f"Resposta WFS contém ano diferente de 2023: {arquivo}")

    geometrias = [make_valid(shape(feicao["geometry"])) for feicao in feicoes]
    projetadas = transform(geometrias, projetar, interleaved=False)
    return union_all(projetadas).intersection(territorio), len(feicoes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("amostra", type=Path)
    parser.add_argument("tabelas", type=Path)
    parser.add_argument("biomas", nargs=2, choices=("amazonia", "cerrado", "pantanal"))
    args = parser.parse_args()
    if args.biomas[0] == args.biomas[1]:
        parser.error("Informe dois biomas distintos.")

    malha = json.loads((args.amostra / "municipio.geojson").read_text(encoding="utf-8"))
    [municipio] = malha["features"]
    codigo = municipio["properties"]["codarea"]
    projetar = Transformer.from_crs("EPSG:4674", "EPSG:6933", always_xy=True).transform
    territorio = transform(make_valid(shape(municipio["geometry"])), projetar, interleaved=False)

    recortes = []
    soma_tabela = 0.0
    print(f"Município {codigo}, área {territorio.area / 1e6:.4f} km²")
    print("bioma,feicoes_no_entorno,incremento_vetorial_km2,incremento_tabular_km2")
    for bioma in args.biomas:
        recorte, quantidade = recortar_incrementos(
            args.amostra / f"{bioma}.geojson", territorio, projetar
        )
        tabela = incremento_tabular(args.tabelas / f"{bioma}.csv", codigo)
        print(f"{bioma},{quantidade},{recorte.area / 1e6:.4f},{tabela:.1f}")
        recortes.append(recorte)
        soma_tabela += tabela

    a, b = recortes
    print(f"Soma vetorial: {(a.area + b.area) / 1e6:.4f} km²")
    print(f"Sobreposição vetorial: {a.intersection(b).area / 1e6:.4f} km²")
    print(f"União vetorial: {a.union(b).area / 1e6:.4f} km²")
    print(f"Soma tabular: {soma_tabela:.1f} km²")


if __name__ == "__main__":
    main()
