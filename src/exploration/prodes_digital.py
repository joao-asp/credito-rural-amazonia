"""Compara a edição 2023 do Prodes Digital com a referência municipal do IBGE."""

# Reprodução: ../../docs/profiling/prodes-digital.md#reprodução
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path


BIOMAS = ("amazonia", "caatinga", "cerrado", "mata_atlantica", "pampa", "pantanal")
INCREMENTOS = tuple(f"incremento{ano}" for ano in range(2013, 2024))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diretorio_prodes", type=Path)
    parser.add_argument("referencia_ibge", type=Path)
    args = parser.parse_args()

    with args.referencia_ibge.open(encoding="utf-8", newline="") as stream:
        referencia = {row["id_municipio"]: row for row in csv.DictReader(stream)}

    partes = defaultdict(list)
    for bioma in BIOMAS:
        seen = set()
        matches = missing = negative = 0
        with (args.diretorio_prodes / f"{bioma}.csv").open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            expected = {"CodIbge", "Bioma", "AreaKm2", *INCREMENTOS}
            if not expected.issubset(reader.fieldnames or []):
                raise ValueError(f"{bioma}: campos ausentes: {sorted(expected - set(reader.fieldnames or []))}")
            for row in reader:
                code = row["CodIbge"]
                if code in seen:
                    raise ValueError(f"{bioma}: código repetido: {code}")
                seen.add(code)
                if code not in referencia:
                    continue
                matches += 1
                values = [row[column] for column in INCREMENTOS]
                missing += sum(not value or not value.strip() for value in values)
                negative += sum(Decimal(value) < 0 for value in values if value and value.strip())
                partes[code].append((row["Bioma"], row["AreaKm2"], row["incremento2023"]))
        print(f"{bioma}: {len(seen)} códigos; {matches} do recorte; {missing} ausências; {negative} negativos")

    print(f"Cobertura: {len(partes)}/{len(referencia)} códigos")
    print("Códigos ausentes:", sorted(referencia.keys() - partes.keys()))
    print("Municípios em mais de um bioma:", sum(len(linhas) > 1 for linhas in partes.values()))
    print("Municípios parciais com dados:", sum(referencia[code]["inclusao_parcial"] == "1" for code in partes))
    for code in ("2100402", "2102309", "2111078"):
        print(code, referencia[code]["municipio"], partes.get(code, []))


if __name__ == "__main__":
    main()
