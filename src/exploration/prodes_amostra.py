"""Compara o Prodes Digital com imagens do Prodes Brasil. Ver docs/profiling/prodes-amostra-2023.md."""

import argparse
import csv
import json
import random
import subprocess
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.errors import NotGeoreferencedWarning
from rasterio.features import geometry_mask
from rasterio.transform import from_bounds
from shapely import make_valid
from shapely.geometry import shape

WMS = "https://terrabrasilis.dpi.inpe.br/geoserver/prodes-brasil-nb/wms"
IBGE = "https://servicodados.ibge.gov.br/api/v3/malhas/municipios"
PROJETAR = Transformer.from_crs("EPSG:4674", "EPSG:6933", always_xy=True)
RESOLUCOES = (1024, 2048)


def baixar(base, parametros, caminho):
    if not caminho.exists():
        temporario = caminho.with_suffix(caminho.suffix + ".part")
        subprocess.run([
            "curl", "-fsSL", "--max-time", "45", "--retry", "1", "--retry-max-time", "65",
            "--max-filesize", "8000000", "-o", str(temporario), f"{base}?{urlencode(parametros)}",
        ], check=True)
        temporario.replace(caminho)


def sorteio(territorio):
    rng = random.Random(20231208)
    linhas = sorted(territorio, key=lambda linha: linha["id_municipio"])
    parcial = [linha for linha in linhas if linha["inclusao_parcial"] == "1"]
    multibioma = [linha for linha in linhas if linha["inclusao_parcial"] == "0"
                  and ";" in linha["biomas_prodes"]]
    demais = [linha for linha in linhas if linha["inclusao_parcial"] == "0"
              and ";" not in linha["biomas_prodes"]]
    return [(grupo, linha) for grupo, universo, n in [
        ("parcial", parcial, 3), ("multibioma_integral", multibioma, 3),
        ("um_bioma_integral", demais, 6),
    ] for linha in rng.sample(universo, n)]


def medir_imagem(caminho, geometria, limites, cor, n):
    oeste, sul, leste, norte = limites
    grade = from_bounds(*limites, n, n)
    dentro = geometry_mask([geometria], (n, n), grade, invert=True)
    # A extensão informada na requisição WMS fornece a referência espacial da imagem.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", NotGeoreferencedWarning)
        mapa = rasterio.open(caminho)
    with mapa:
        if mapa.driver != "PNG" or mapa.shape != (n, n):
            raise ValueError("O WMS devolveu um arquivo inesperado.")
        if mapa.count == 1:
            paleta = mapa.colormap(1)
            classes = [i for i, rgba in paleta.items() if rgba[:3] == cor and rgba[3] == 255]
            pixel = mapa.read(1)
            classe = np.isin(pixel, classes)
            opaco = np.isin(pixel, [i for i, rgba in paleta.items() if rgba[3] == 255])
        elif mapa.count in (3, 4):
            classe = (mapa.read((1, 2, 3)) == np.array(cor)[:, None, None]).all(axis=0)
            opaco = mapa.read(4) == 255 if mapa.count == 4 else mapa.dataset_mask() == 255
        else:
            raise ValueError("Formato de cores inesperado no WMS.")
    if not (opaco & dentro).any():
        raise ValueError("Imagem sem pixels válidos dentro do município.")

    latitudes = np.linspace(norte, sul, n + 1)
    _, alturas = PROJETAR.transform(np.full(n + 1, oeste), latitudes)
    xs, _ = PROJETAR.transform([oeste, leste], [0, 0])
    areas = np.abs(np.diff(alturas)) * abs(xs[1] - xs[0]) / n
    pesos = (opaco & dentro).sum(axis=1)
    desmatamento = ((opaco & dentro & classe).sum(axis=1) @ areas) / 1e6
    cobertura = (pesos @ areas) / (dentro.sum(axis=1) @ areas)
    return float(desmatamento), float(cobertura)


def comparar(item, tabelas, cache, cor):
    grupo, linha = item
    codigo = linha["id_municipio"]
    biomas = linha["biomas_prodes"].split("; ")
    tabela = sum(tabelas[b][codigo] for b in biomas)
    resultado = {k: linha[k] for k in ("id_municipio", "municipio", "uf", "biomas_prodes")}
    resultado.update(grupo=grupo, tabela_km2=tabela)
    try:
        d = cache / codigo
        d.mkdir(exist_ok=True)
        malha = d / "municipio.geojson"
        baixar(f"{IBGE}/{codigo}", {
            "formato": "application/vnd.geo+json", "qualidade": "maxima", "periodo": "2022",
        }, malha)
        [feicao] = json.loads(malha.read_text(encoding="utf-8"))["features"]
        if feicao["properties"]["codarea"] != codigo:
            raise ValueError("Código da malha incorreto.")
        geometria = make_valid(shape(feicao["geometry"]))
        limites = tuple(x + margem for x, margem in zip(geometria.bounds, (-0.001, -0.001, 0.001, 0.001)))
        medidas = []
        for n in RESOLUCOES:
            imagem = d / f"mapa-{n}.png"
            baixar(WMS, {
                "service": "WMS", "version": "1.1.1", "request": "GetMap",
                "layers": "prodes_brasil", "styles": "", "srs": "EPSG:4674",
                "width": n, "height": n, "transparent": "true", "format": "image/png",
                "bbox": ",".join(map(str, limites)),
            }, imagem)
            medidas.append(medir_imagem(imagem, geometria, limites, cor, n))
        (baixa, _), (alta, opaca) = medidas
        limite = max(0.1, 0.1 * tabela, 2 * abs(alta - baixa))
        status = "imagem_parcial" if opaca < 0.99 else (
            "discrepancia" if abs(alta - tabela) > limite else "dentro_da_tolerancia"
        )
        resultado.update(
            mapa_1024_km2=round(baixa, 5), mapa_2048_km2=round(alta, 5),
            delta_km2=round(alta - tabela, 5), tolerancia_km2=round(limite, 5),
            fracao_opaca=round(opaca, 6), status=status, erro="",
        )
    except (OSError, ValueError, subprocess.CalledProcessError, rasterio.errors.RasterioError) as erro:
        resultado.update(status="falha_acesso_ou_medicao", erro=f"{type(erro).__name__}: {erro}")
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("territorio", type=Path)
    parser.add_argument("tabelas", type=Path)
    parser.add_argument("cache", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()

    with args.territorio.open(encoding="utf-8", newline="") as entrada:
        territorio = list(csv.DictReader(entrada))
    amostra = sorteio(territorio)
    controle = next(linha for linha in territorio if linha["id_municipio"] == "2102309")
    if all(linha["id_municipio"] != controle["id_municipio"] for _, linha in amostra):
        amostra.append(("controle_buriti_bravo", controle))
    tabelas = {}
    for arquivo in args.tabelas.glob("*.csv"):
        with arquivo.open(encoding="utf-8-sig", newline="") as entrada:
            validos = [l for l in csv.DictReader(entrada) if l["incremento2023"].strip()]
            tabelas[arquivo.stem] = {l["CodIbge"]: float(l["incremento2023"]) for l in validos}

    args.cache.mkdir(parents=True, exist_ok=True)
    legenda = args.cache / "legenda.json"
    baixar(WMS, {"service": "WMS", "version": "1.3.0", "request": "GetLegendGraphic",
                "format": "application/json", "layer": "prodes_brasil"}, legenda)
    [camada] = json.loads(legenda.read_text(encoding="utf-8"))["Legend"]
    [regra] = camada["rules"]
    entradas = regra["symbolizers"][0]["Raster"]["colormap"]["entries"]
    [classe] = [e for e in entradas if e["label"].endswith(" d2023")]
    hexadecimal = classe["color"]
    if sum(e["color"].lower() == hexadecimal.lower() for e in entradas) != 1:
        raise ValueError("Cor de d2023 não é exclusiva na legenda.")
    cor = tuple(bytes.fromhex(hexadecimal[1:]))
    with ThreadPoolExecutor(max_workers=4) as executor:
        resultados = list(executor.map(lambda item: comparar(item, tabelas, args.cache, cor), amostra))

    campos = ["id_municipio", "municipio", "uf", "biomas_prodes", "grupo", "tabela_km2",
              "mapa_1024_km2", "mapa_2048_km2", "delta_km2", "tolerancia_km2",
              "fracao_opaca", "status", "erro"]
    discrepancias = sorted(
        (r for r in resultados if r["status"] == "discrepancia"),
        key=lambda r: abs(r["delta_km2"]), reverse=True,
    )
    saida_discrepancias = args.saida.with_name(f"{args.saida.stem}_discrepancias.csv")
    for caminho, linhas in [(args.saida, resultados), (saida_discrepancias, discrepancias)]:
        with caminho.open("w", encoding="utf-8", newline="") as saida:
            escritor = csv.DictWriter(saida, campos)
            escritor.writeheader()
            escritor.writerows(linhas)
    for resultado in resultados:
        print(resultado["id_municipio"], resultado["municipio"], resultado["status"], flush=True)


if __name__ == "__main__":
    main()
