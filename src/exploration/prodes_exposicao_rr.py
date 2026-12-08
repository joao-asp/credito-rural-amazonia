"""Testa a exposição de 2023 em Roraima. Ver docs/profiling/prodes-exposicao-2023.md."""

import argparse
import csv
from collections import defaultdict
from io import StringIO
import math
from pathlib import Path

import shapefile
from pyproj import CRS, Transformer
from shapely import STRtree, make_valid, transform, union_all
from shapely.geometry import shape

from src.aquisicao import write_atomic
from src.exploration.prodes_integral import ler_malha, ler_referencia
from src.exploration.prodes_roraima import ler_geojson

ANOS = (2020, 2021, 2022)
CRS_AREA = CRS.from_epsg(6933)
DADOS = Path(__file__).resolve().parents[2] / "data"


def ler_nao_floresta(arquivo):
    crs = CRS.from_wkt(arquivo.with_suffix(".prj").read_text(encoding="utf-8-sig"))
    projetar = Transformer.from_crs(crs, CRS_AREA, always_xy=True).transform
    por_ano = defaultdict(list)
    with shapefile.Reader(str(arquivo)) as fonte:
        for registro in fonte.iterRecords(fields=["year", "state"]):
            ano = registro["year"]
            if ano in ANOS and registro["state"] == "RR":
                geometria = make_valid(shape(fonte.shape(registro.oid).__geo_interface__))
                por_ano[ano].append(transform(geometria, projetar, interleaved=False))
    return por_ano


def recorte_unico(municipio, indice):
    return union_all([municipio.intersection(indice.geometries[i])
                      for i in indice.query(municipio, predicate="intersects")])


def classificar(area, limiar):
    return "exposto" if area >= limiar else "abaixo_do_limiar_mapeado"


def executar(dados, limiar, saida):
    referencia = ler_referencia(dados / "processed/municipios_amazonia_legal.csv")
    roraima = {codigo: linha for codigo, linha in referencia.items() if linha["uf"] == "RR"}
    if len(roraima) != 15:
        raise ValueError("O piloto precisa dos 15 municípios de Roraima.")
    malha = ler_malha(
        dados / "raw/ibge/malha-2022/Mun_Amazonia_Legal_2022.shp", roraima, CRS_AREA
    )
    if malha.keys() != roraima.keys():
        raise ValueError("Faltam geometrias do IBGE para o piloto.")

    serie = dados / "raw/prodes/roraima"
    projetar = Transformer.from_crs(4326, CRS_AREA, always_xy=True).transform
    floresta = {
        ano: ler_geojson(serie / "exposicao-2023" / f"floresta-{ano}.geojson", projetar, ano, "RR")
        for ano in ANOS
    }
    nao_floresta = ler_nao_floresta(
        serie / "nf/yearly_deforestation_nf_biome_amazonia_v20261119.shp"
    )
    for ano in ANOS:
        if not floresta[ano] or not nao_floresta[ano]:
            raise ValueError(f"Faltam feições de uma das camadas de Roraima em {ano}.")
        print(f"{ano}: {len(floresta[ano])} feições florestais e {len(nao_floresta[ano])} não florestais.")

    indice_f = STRtree([g for ano in ANOS for g in floresta[ano]])
    indice_nf = STRtree([g for ano in ANOS for g in nao_floresta[ano]])
    conteudo = StringIO(newline="")
    csv_saida = csv.writer(conteudo, lineterminator="\n")
    csv_saida.writerow([
        "id_municipio", "municipio", "uf", "ano_credito", "janela_inicio", "janela_fim",
        "limiar_km2", "perda_florestal_km2", "perda_nao_florestal_km2", "perda_nativa_uniao_km2",
        "exposicao_florestal_piloto", "exposicao_nativa_piloto", "muda_classificacao_mapeada",
    ])
    for codigo, geom in sorted(malha.items()):
        f = recorte_unico(geom, indice_f)
        nf = recorte_unico(geom, indice_nf)
        florestal, nao_florestal, nativa = (g.area / 1e6 for g in (f, nf, f.union(nf)))
        classe_f = classificar(florestal, limiar)
        classe_n = classificar(nativa, limiar)
        csv_saida.writerow([
            codigo, roraima[codigo]["municipio"], "RR", 2023, ANOS[0], ANOS[-1], limiar,
            f"{florestal:.8f}", f"{nao_florestal:.8f}", f"{nativa:.8f}",
            classe_f, classe_n, int(classe_f != classe_n),
        ])

    write_atomic(saida, conteudo.getvalue().encode("utf-8"))
    print(f"{len(malha)} municípios gravados em {saida}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, default=DADOS)
    parser.add_argument("--limiar-km2", type=float, default=1)
    parser.add_argument("--saida", type=Path)
    args = parser.parse_args()
    if not math.isfinite(args.limiar_km2) or args.limiar_km2 <= 0:
        parser.error("O limiar de área deve ser finito e positivo.")
    saida = args.saida or args.dados / "processed/prodes_exposicao_rr_2023.csv"
    executar(args.dados, args.limiar_km2, saida)


if __name__ == "__main__":
    main()
