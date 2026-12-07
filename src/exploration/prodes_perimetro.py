"""Compara as áreas do Prodes Digital de 2023 com as referências do IBGE."""

# Reprodução: ../../docs/profiling/prodes-perimetro.md#reprodução
import argparse
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import re
from statistics import median

from src.exploration.ibge_municipios import ods_rows
from src.exploration.prodes_digital import BIOMAS


def read_ibge(path):
    rows = ods_rows(path.read_bytes())
    header = next(rows)
    code_column = header.index("CD_MUN")
    records = {}
    for values in rows:
        if len(values) <= code_column or not re.fullmatch(r"[1-5][0-9]{6}", values[code_column]):
            continue
        code = values[code_column]
        if code in records:
            raise ValueError(f"Código duplicado no IBGE: {code}")
        records[code] = dict(zip(header, values))
    return records


def read_prodes(directory, codes):
    parts = defaultdict(dict)
    for biome in BIOMAS:
        with (directory / f"{biome}.csv").open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                code = row["CodIbge"]
                if code not in codes:
                    continue
                area = Decimal(row["AreaKm2"])
                if biome in parts[code] or not area.is_finite() or area <= 0:
                    raise ValueError(f"Área inválida ou código repetido: {biome}, {code}")
                parts[code][biome] = area
    return parts


def comparison(current, historical, parts):
    for code, municipality in current.items():
        area_total = Decimal(municipality["AREA_TOTAL"])
        area_inside = Decimal(municipality["AREA_INTEGRADA NA AMAZÔNIA"])
        area_2019 = Decimal(historical[code]["AREA_TOT"])
        biome_areas = parts.get(code, {})
        area_prodes = sum(biome_areas.values()) if biome_areas else None
        delta_total = (area_prodes / area_total - 1) * 100 if area_prodes is not None else None
        delta_2019 = (area_prodes / area_2019 - 1) * 100 if area_prodes is not None else None

        yield {
            "id_municipio": code,
            "municipio": municipality["NM_MUN"],
            "uf": municipality["SIGLA_UF"],
            "inclusao_parcial": int(area_inside < area_total),
            "biomas_prodes": "; ".join(biome_areas),
            "area_prodes_km2": area_prodes,
            "area_ibge_total_2022_km2": area_total,
            "area_ibge_interna_2022_km2": area_inside,
            "area_ibge_total_2019_km2": area_2019,
            "dif_prodes_total_2022_km2": area_prodes - area_total if area_prodes is not None else None,
            "dif_prodes_interna_2022_km2": area_prodes - area_inside if area_prodes is not None else None,
            "dif_prodes_total_2022_pct": delta_total,
            "dif_prodes_total_2019_pct": delta_2019,
            "revisar_acima_de_5pct_2022": int(delta_total is None or abs(delta_total) > 5),
            "revisar_acima_de_10pct_ambas": int(
                delta_total is None or (abs(delta_total) > 10 and abs(delta_2019) > 10)
            ),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diretorio_prodes", type=Path)
    parser.add_argument("ibge_2022", type=Path)
    parser.add_argument("ibge_2019", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()

    current = read_ibge(args.ibge_2022)
    historical = read_ibge(args.ibge_2019)
    results = sorted(
        comparison(current, historical, read_prodes(args.diretorio_prodes, current)),
        key=lambda row: (
            row["dif_prodes_total_2022_pct"] is not None,
            -abs(row["dif_prodes_total_2022_pct"] or 0),
            row["id_municipio"],
        ),
    )
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    with args.saida.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(
            {field: f"{value:.5f}" if isinstance(value, Decimal) else value for field, value in row.items()}
            for row in results
        )

    available = [row for row in results if row["area_prodes_km2"] is not None]
    print(f"Municípios com área disponível: {len(available)}/{len(results)}")
    abs_2022 = [abs(row["dif_prodes_total_2022_pct"]) for row in available]
    print(f"Diferença absoluta mediana em relação a 2022: {median(abs_2022):.2f}%")
    for threshold in (1, 5, 10):
        old = sum(abs(row["dif_prodes_total_2019_pct"]) > threshold for row in available)
        new = sum(delta > threshold for delta in abs_2022)
        print(f"Diferença acima de {threshold}%: {new} contra IBGE 2022; {old} contra IBGE 2019")
    partial = [row for row in available if row["inclusao_parcial"]]
    print(f"Parciais com área mais próxima do total do que da área interna: {sum(abs(row['dif_prodes_total_2022_km2']) < abs(row['dif_prodes_interna_2022_km2']) for row in partial)}/{len(partial)}")
    print(f"CSV: {args.saida}")


if __name__ == "__main__":
    main()
