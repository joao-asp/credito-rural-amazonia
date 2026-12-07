"""Gera as tabelas do case. Instruções e saídas em README.md#reprodução."""

import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from src.exploration.ibge_municipios import municipal_codes, ods_rows


IBGE_FILE = "Municipios_da_Amazonia_Legal_2022.ods"
IBGE_URL = (
    "https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/"
    f"amazonia_legal/2022/{IBGE_FILE}"
)
IBGE_SHA256 = "700d24accfa5839073ef124a6c328b874d8ee7688de41bc32b80109cb171f3a7"


def write_atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as temporary:
        pending = Path(temporary) / path.name
        pending.write_bytes(content)
        pending.replace(path)


def read_ibge(path):
    cached = path.is_file()
    if cached:
        data = path.read_bytes()
    else:
        curl = shutil.which("curl")
        if curl is None:
            raise ValueError(f"Instale o curl ou disponibilize a planilha em {path}.")
        data = subprocess.check_output(
            [
                curl, "--fail", "--location", "--silent", "--show-error",
                "--max-time", "30", "--max-filesize", "150000", IBGE_URL,
            ]
        )

    if sha256(data).hexdigest() != IBGE_SHA256:
        raise ValueError("A planilha do IBGE diverge da edição de 2022 verificada.")

    if not cached:
        write_atomic(path, data)
    return data


def build_municipalities(data):
    rows = ods_rows(data)
    header = next(rows)
    code = header.index("CD_MUN")
    name = header.index("NM_MUN")
    state = header.index("SIGLA_UF")
    percentage = header.index("PORCENTAGEM_AMAZÔNIA")

    rows = list(rows)
    names = municipal_codes(rows, code, name)
    records = []
    for row in rows:
        if len(row) <= code or row[code] not in names:
            continue
        share = Decimal(row[percentage])
        if not 0 < share <= 100:
            raise ValueError(f"Percentual de área inválido para {row[code]}.")
        records.append((row[code], names[row[code]], row[state], int(share < 100)))

    partial = [uf for _, _, uf, included in records if included]
    if len(records) != 772 or len(partial) != 21 or set(partial) != {"MA"}:
        raise ValueError("A lista municipal diverge dos totais de referência do ADR-0002.")
    return sorted(records)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dados", type=Path, default=Path(__file__).resolve().parent / "data",
                     help="Pasta de fontes e resultados (padrão: data/ na raiz do repositório).")
    args = cli.parse_args()

    try:
        source = args.dados / "raw" / "ibge" / IBGE_FILE
        records = build_municipalities(read_ibge(source))
        target = args.dados / "processed" / "municipios_amazonia_legal.csv"
        content = StringIO(newline="")
        writer = csv.writer(content, lineterminator="\n")
        writer.writerow(("id_municipio", "municipio", "uf", "inclusao_parcial"))
        writer.writerows(records)
        write_atomic(target, content.getvalue().encode("utf-8"))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        cli.exit(1, f"Erro na etapa municipal: {error}\n")
    print(f"{len(records)} municípios gravados em {target}")


if __name__ == "__main__":
    main()
