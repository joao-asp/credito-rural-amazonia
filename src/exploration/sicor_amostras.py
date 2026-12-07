"""Inspeciona prefixos públicos do Sicor e salva projeções locais sem chaves.

Reprodução: ../../docs/profiling/sicor.md.
"""
# Reprodução: ../../docs/profiling/sicor.md#reprodução-e-dados-efetivamente-acessados
# Sessão: ../../docs/logs/2026-12-07-sicor.md
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import zlib


YEARS = (2013, 2018, 2023)


def read_csv(path, checksums, headers):
    data = path.read_bytes()
    checksums[path.name] = sha256(data).hexdigest()
    if path.suffix == ".gz":
        decoder = zlib.decompressobj(wbits=31)
        data = decoder.decompress(data)
        if not decoder.eof:
            data = data.rsplit(b"\n", 1)[0]
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    reader = csv.DictReader(io.StringIO(text), delimiter=";")
    reader.fieldnames = [name.lstrip("#") for name in reader.fieldnames]
    headers[path.name] = reader.fieldnames
    rows = [{key: value.strip() for key, value in row.items()} for row in reader]
    return rows


def index_domain(rows, key, field):
    values = defaultdict(set)
    for row in rows:
        values[row[key]].add(row[field])
    return {code: next(iter(labels)) for code, labels in values.items() if len(labels) == 1}


def key(row):
    return row["REF_BACEN"], row["NU_ORDEM"]


def duplicate_rows(rows):
    return len(rows) - len({key(row) for row in rows})


def money(value):
    return Decimal(value.replace(",", "."))


def write_sample(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inputs", type=Path)
    cli.add_argument("samples", type=Path)
    args = cli.parse_args()
    args.samples.mkdir(parents=True, exist_ok=True)
    checksums = {}
    headers = {}

    def load(filename):
        return read_csv(args.inputs / filename, checksums, headers)

    category_rows = load("CategoriaEmitente.csv")
    institution_rows = load("SICOR_LISTA_IFS.csv")
    purpose_rows = load("Empreendimento.csv")
    category = index_domain(category_rows, "CODIGO", "DESCRICAO")
    institution = index_domain(institution_rows, "CNPJ_IF", "SEGMENTO_IF")
    purpose = index_domain(purpose_rows, "CODIGO", "FINALIDADE")

    municipal = load("SICOR_COMPLEMENTO_OPERACAO_BASICA.gz")
    municipal_keys = {key(row) for row in municipal}
    municipal_codes = list(dict.fromkeys(row["CD_IBGE_MUNICIPIO"] for row in municipal))
    write_sample(args.samples / "sicor_complemento_municipios_prefixo.csv",
                 [{"codigo_municipio_sicor": code} for code in municipal_codes[:30]])

    metrics = {}
    selection = []
    for year in YEARS:
        rows = load(f"SICOR_OPERACAO_BASICA_ESTADO_{year}.gz")
        dates = [datetime.strptime(row["DT_EMISSAO"], "%d/%m/%Y").date() for row in rows]
        if any(date.year != year for date in dates):
            raise ValueError(f"Data de emissão fora do ano do arquivo {year}")
        metrics[year] = {
            "primeira_emissao": min(dates).isoformat(),
            "ultima_emissao": max(dates).isoformat(),
            "ordens": len(rows),
            "referencias": len({row["REF_BACEN"] for row in rows}),
            "duplicadas_chave": duplicate_rows(rows),
            "uf": dict(Counter(row["CD_ESTADO"] for row in rows)),
            "categoria": dict(Counter(row["CD_CATEG_EMITENTE"] for row in rows)),
            "finalidade": dict(Counter(purpose.get(row["CD_EMPREENDIMENTO"], "") for row in rows)),
            "segmento_if": dict(Counter(institution.get(row["CNPJ_IF"], "") for row in rows)),
            "valor_vazio": sum(not row["VL_PARC_CREDITO"] for row in rows),
            "ordens_com_chave_no_prefixo_complementar": sum(key(row) in municipal_keys for row in rows),
        }
        groups = {}
        for row in rows:
            example = {
                "ano_emissao": year,
                "uf": row["CD_ESTADO"],
                "categoria_emitente": category.get(row["CD_CATEG_EMITENTE"], ""),
                "finalidade": purpose.get(row["CD_EMPREENDIMENTO"], ""),
                "segmento_if": institution.get(row["CNPJ_IF"], ""),
                "valor_parcela_brl": str(money(row["VL_PARC_CREDITO"])) if row["VL_PARC_CREDITO"] else "",
            }
            group = tuple(example[name] for name in ("uf", "categoria_emitente", "finalidade", "segmento_if"))
            groups.setdefault(group, example)
        selection.extend(list(groups.values())[:30])
    write_sample(args.samples / "sicor_operacoes_prefixos.csv", selection)
    print(json.dumps({
        "operacoes": metrics,
        "complemento": {
            "ordens": len(municipal),
            "duplicadas_chave": duplicate_rows(municipal),
            "municipio_vazio": sum(not row["CD_IBGE_MUNICIPIO"] for row in municipal),
            "comprimentos_municipio": dict(Counter(len(row["CD_IBGE_MUNICIPIO"]) for row in municipal)),
        },
        "rotulos_categoria": category,
        "segmentos_cadastro_if": dict(Counter(row["SEGMENTO_IF"] for row in institution_rows)),
        "finalidades_empreendimento": dict(Counter(row["FINALIDADE"] for row in purpose_rows)),
        "sha256": checksums,
        "cabecalhos": headers,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
