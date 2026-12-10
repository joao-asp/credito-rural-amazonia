"""Gera as tabelas do case. Instruções e saídas em README.md#reprodução."""

import argparse
import csv
from decimal import Decimal, InvalidOperation
from io import StringIO
from pathlib import Path
import subprocess
from zipfile import BadZipFile

from src.aquisicao import (
    IBGE, IBGE_FILE, NOME_MALHA, baixar, preparar_espacial, preparar_tabelas_prodes, write_atomic,
)
from src.exploration.ibge_municipios import municipal_codes, ods_rows
from src.exploration.prodes_digital import BIOMAS, INCREMENTOS


def read_ibge(path, offline=False):
    baixar(path, IBGE, offline)
    return path.read_bytes()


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


def gravar_csv(caminho, colunas, linhas):
    content = StringIO(newline="")
    writer = csv.writer(content, lineterminator="\n")
    writer.writerow(colunas)
    writer.writerows(linhas)
    write_atomic(caminho, content.getvalue().encode("utf-8"))


def normalizar_prodes(diretorio, municipios):
    linhas = []
    for bioma in BIOMAS:
        codigos = set()
        with (diretorio / f"{bioma}.csv").open(encoding="utf-8-sig", newline="") as entrada:
            leitor = csv.DictReader(entrada)
            if not {"CodIbge", *INCREMENTOS} <= set(leitor.fieldnames or []):
                raise ValueError(f"Campos obrigatórios ausentes em {bioma}.csv")
            for linha in leitor:
                codigo = linha["CodIbge"].strip()
                if codigo not in municipios:
                    continue
                if codigo in codigos:
                    raise ValueError(f"Código repetido em {bioma}.csv: {codigo}")
                codigos.add(codigo)
                for coluna in INCREMENTOS:
                    texto = (linha[coluna] or "").strip()
                    area = Decimal(texto) if texto else None
                    if area is not None and (not area.is_finite() or area < 0):
                        raise ValueError(f"Incremento inválido: {codigo}, {bioma}, {coluna}")
                    linhas.append((codigo, int(coluna.removeprefix("incremento")), bioma, area))
    cobertura = {linha[0] for linha in linhas}
    if cobertura != municipios:
        raise ValueError(f"Códigos do IBGE ausentes nas tabelas do Prodes: {sorted(municipios - cobertura)}")
    return sorted(linhas)


def executar(args):
    brutos = args.dados / "raw"
    processados = args.dados / "processed"
    if args.etapa == "painel":
        from src.painel import exportar_painel

        raiz = Path(__file__).resolve().parent
        caminho_malha = brutos / "ibge" / "malha-2022" / f"{NOME_MALHA}.shp"
        resumo = exportar_painel(
            processados,
            caminho_malha,
            args.saida_painel,
            caminho_nota=raiz / "docs/nota_analitica.md",
            pasta_figuras=raiz / "docs/figuras",
        )
        print(
            f"Painel exportado em {args.saida_painel}: {resumo['municipios']} municípios "
            f"({resumo['municipios_parciais']} parciais), "
            f"GeoJSON={resumo['geojson_bytes'] / 1024:.1f} KB, "
            f"JSON={resumo['painel_dados_bytes'] / 1024:.1f} KB, "
            f"valor={resumo['total_valor_centavos'] / 100:.2f} BRL",
            flush=True,
        )
        return

    dados_ibge = read_ibge(brutos / "ibge" / IBGE_FILE, args.offline)
    tabelas = brutos / "prodes/2023"
    if args.etapa != "ibge":
        preparar_tabelas_prodes(tabelas, args.offline)
    if args.etapa == "prodes-integral":
        malha, raster, legenda = preparar_espacial(brutos, args.offline, args.baixar_raster)
    if args.etapa == "base-analitica":
        from src.sicor import gerar_base_analitica, preparar_sicor

        pasta_sicor, pasta_dominios, manifesto_sicor = preparar_sicor(
            brutos, args.offline, args.baixar_sicor
        )
    if args.somente_extrair:
        print(f"Entradas verificadas em {brutos}")
        return

    municipios = build_municipalities(dados_ibge)
    referencia = processados / "municipios_amazonia_legal.csv"
    gravar_csv(referencia, ("id_municipio", "municipio", "uf", "inclusao_parcial"), municipios)
    print(f"{len(municipios)} municípios gravados em {referencia}", flush=True)

    if args.etapa in ("prodes-tabular", "prodes-integral", "base-analitica"):
        linhas = normalizar_prodes(tabelas, {linha[0] for linha in municipios})
        saida = processados / "prodes_digital_municipio_bioma_ano.csv"
        gravar_csv(saida, ("id_municipio", "ano", "bioma", "incremento_km2"), linhas)
        print(f"{len(linhas)} linhas município–bioma–ano gravadas em {saida}", flush=True)

    if args.etapa == "base-analitica":
        validacao = gerar_base_analitica(
            pasta_sicor, pasta_dominios, tabelas, referencia, processados, manifesto_sicor
        )
        print(
            f"Base analítica gerada: {validacao['linhas_base_municipio_ano']} linhas município–ano "
            f"e {validacao['linhas_base_credito_recortes']} linhas de recortes em {processados}",
            flush=True,
        )

    if args.etapa == "prodes-integral":
        from src.exploration.prodes_integral import main as comparar

        comando = [
            "--referencia", str(referencia), "--malha", str(malha), "--raster", str(raster),
            "--legenda", str(legenda), "--tabelas", str(tabelas),
            "--saida", str(processados / ("prodes_integral_piloto_etl" if args.municipio else "prodes_integral")),
        ]
        if args.municipio:
            comando.extend(("--municipio", *args.municipio))
        comparar(comando)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dados", type=Path, default=Path(__file__).resolve().parent / "data",
                     help="Pasta de fontes e resultados (padrão: data/).")
    cli.add_argument(
        "--etapa",
        choices=("ibge", "prodes-tabular", "prodes-integral", "base-analitica", "painel"),
        default="ibge",
    )
    cli.add_argument("--offline", action="store_true", help="Usa apenas arquivos já baixados.")
    cli.add_argument("--somente-extrair", action="store_true", help="Prepara as entradas sem calcular os CSVs.")
    cli.add_argument("--baixar-raster", action="store_true", help="Autoriza o download do ZIP de 2,03 GB.")
    cli.add_argument("--baixar-sicor", action="store_true", help="Autoriza o download dos arquivos públicos do Sicor.")
    cli.add_argument("--municipio", nargs="+", help="Códigos IBGE para testar o Prodes integral em um recorte.")
    cli.add_argument(
        "--saida-painel",
        type=Path,
        default=Path(__file__).resolve().parent / "app/data",
        help="Pasta de saída dos dados leves do painel HTML/JS (padrão: app/data).",
    )
    args = cli.parse_args()
    if args.etapa != "prodes-integral" and (args.baixar_raster or args.municipio):
        cli.error("--baixar-raster e --municipio se aplicam a --etapa prodes-integral.")
    if args.etapa != "base-analitica" and args.baixar_sicor:
        cli.error("--baixar-sicor se aplica a --etapa base-analitica.")
    if args.offline and (args.baixar_raster or args.baixar_sicor):
        cli.error("Escolha --offline ou --baixar-raster/--baixar-sicor.")

    try:
        executar(args)
    except (OSError, ValueError, ImportError, InvalidOperation, BadZipFile, subprocess.CalledProcessError) as error:
        cli.exit(1, f"Erro na etapa {args.etapa}: {error}\n")


if __name__ == "__main__":
    main()
