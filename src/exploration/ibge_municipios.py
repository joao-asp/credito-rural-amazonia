"""Compara as edições da Amazônia Legal e confere os códigos nas DTBs.

Reprodução: ../../docs/logs/2026-12-07-ibge.md.
"""
# Reprodução: ../../docs/logs/2026-12-07-ibge.md#reprodução
# Decisão: ../../docs/adr/0002-lista-municipal-amazonia-legal.md
import argparse
from decimal import Decimal
from io import BytesIO
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

TABLE = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
OFFICE = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
EDITIONS = {2014: (2, 3), 2019: (4, 5), 2020: (4, 5), 2021: (4, 5), 2022: (0, 5), 2024: (0, 1)}


def ods_rows(data):
    with ZipFile(BytesIO(data)) as archive:
        document = ET.fromstring(archive.read("content.xml"))
    first_sheet = document.find(f".//{TABLE}table")
    for row in first_sheet.iter(f"{TABLE}table-row"):
        values = []
        for cell in row:
            if cell.tag not in {f"{TABLE}table-cell", f"{TABLE}covered-table-cell"}:
                continue
            paragraphs = cell.findall(f"{TEXT}p")
            text = " ".join("".join(p.itertext()) for p in paragraphs).strip()
            value = cell.get(f"{OFFICE}value", text)
            repeat = min(int(cell.get(f"{TABLE}number-columns-repeated", 1)), 16)
            values.extend([value] * repeat)
        yield values


def municipal_codes(rows, code_column, name_column):
    municipalities = {}
    for row in rows:
        if len(row) <= max(code_column, name_column):
            continue
        code, name = row[code_column], row[name_column].strip()
        if re.fullmatch(r"[1-5][0-9]{6}", code):
            if code in municipalities or not name:
                raise ValueError(f"Código duplicado ou sem nome: {code}")
            municipalities[code] = name
    return municipalities


def dtb_2013(path):
    import xlrd

    with ZipFile(path) as archive:
        data = archive.read("dtb_2013_municipio.xls")
    sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
    rows = ([str(value) for value in sheet.row_values(i)] for i in range(sheet.nrows))
    return municipal_codes(rows, 7, 8)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    root = cli.parse_args().directory
    editions = {}
    previous = {}
    for year, columns in EDITIONS.items():
        current = municipal_codes(ods_rows((root / f"{year}.ods").read_bytes()), *columns)
        editions[year] = current
        print(f"Amazônia Legal {year}: {len(current)} códigos")
        if previous:
            print("  Entraram:", [(key, current[key]) for key in sorted(current.keys() - previous.keys())])
            print("  Saíram:", [(key, previous[key]) for key in sorted(previous.keys() - current.keys())])
        previous = current

    with ZipFile(root / "dtb2023.zip") as archive:
        dtb23 = municipal_codes(ods_rows(archive.read("DTB_2023/RELATORIO_DTB_BRASIL_MUNICIPIO.ods")), 7, 8)
    reference = editions[2022].keys()
    for year, national in ((2013, dtb_2013(root / "dtb2013.zip")), (2023, dtb23)):
        print(f"DTB {year}: {len(national)} códigos")
        print("  Ausentes da referência de 2022:", sorted(reference - national.keys()))

    rows_2022 = ods_rows((root / "2022.ods").read_bytes())
    partial = [row[0] for row in rows_2022 if len(row) > 8 and row[0] in reference
               and Decimal(row[8]) < 100]
    print(f"Municípios parcialmente inseridos em 2022: {len(partial)}")
    print("  Códigos:", ", ".join(sorted(partial)))


if __name__ == "__main__":
    main()
