"""Testa discrepâncias, zeros e lacunas no cruzamento com o GeoTIFF."""

import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import rasterio
import shapefile
from pyproj import CRS
from rasterio.transform import from_origin
from shapely.geometry import box

from src.exploration.prodes_digital import BIOMAS
from src.exploration.prodes_integral import executar


class ProdesIntegralTest(unittest.TestCase):
    def test_exporta_discrepancia_zero_cobertura_parcial_e_dados_ausentes(self):
        with TemporaryDirectory() as raiz:
            pasta = Path(raiz)
            referencia = pasta / "municipios.csv"
            codigos = [str(i) for i in range(1, 7)]
            referencia.write_text(
                "id_municipio,municipio,uf,inclusao_parcial\n"
                + "".join(f"{c},Município {c},MA,0\n" for c in codigos),
                encoding="utf-8",
            )
            malha = pasta / "malha.shp"
            with shapefile.Writer(str(malha)) as arquivo:
                arquivo.field("CD_MUN", "C")
                for codigo, inicio in [("1", 0), ("2", 2), ("3", 4), ("4", 6), ("6", 8)]:
                    geometria = box(inicio, 0, inicio + 2, 2)
                    arquivo.poly([list(reversed(geometria.exterior.coords))])
                    arquivo.record(codigo)
            malha.with_suffix(".prj").write_text(CRS.from_epsg(4674).to_wkt(), encoding="utf-8")

            raster = pasta / "mapa.tif"
            pixels = np.array([
                [23, 23, 100, 63, 23, 255, 255, 255, 100, 100],
                [23, 23, 100, 63, 23, 77, 255, 255, 100, 100],
            ], dtype=np.uint8)
            with rasterio.open(
                raster, "w", driver="GTiff", width=10, height=2, count=1, dtype="uint8",
                crs="EPSG:4674", transform=from_origin(0, 2, 1, 1), nodata=255,
            ) as mapa:
                mapa.write(pixels, 1)
            legenda = pasta / "mapa.qml"
            legenda.write_text(
                '<qgis><paletteEntry value="23" label="23 d2023"/>'
                '<paletteEntry value="63" label="63 r2023"/>'
                '<paletteEntry value="100" label="100 Vegetação"/></qgis>',
                encoding="utf-8",
            )
            for bioma in BIOMAS:
                (pasta / f"{bioma}.csv").write_text(
                    "CodIbge,incremento2023\n"
                    + ("1,0\n2,0\n3,1\n4,0\n5,0\n6,1\n" if bioma == "cerrado" else "")
                    + ("6,\n" if bioma == "amazonia" else ""),
                    encoding="utf-8",
                )

            args = argparse.Namespace(
                referencia=referencia, malha=malha, raster=raster, legenda=legenda,
                tabelas=pasta, saida=pasta, anos=[2023], municipio=None,
                limite_km2=0.1, limite_pct=10, cobertura_min_pct=99,
            )
            with patch.multiple(
                "src.exploration.prodes_integral", ALTURA_FAIXA=1, LARGURA_BLOCO=1
            ):
                executar(args)

            with (pasta / "prodes_integral.csv").open(encoding="utf-8") as saida:
                resultados = {linha["id_municipio"]: linha for linha in csv.DictReader(saida)}
            self.assertEqual(
                [linha["status"] for linha in resultados.values()],
                ["discrepancia", "dentro_da_tolerancia", "cobertura_raster_parcial",
                 "sem_dados_raster", "sem_malha", "sem_dados_tabela"],
            )
            self.assertAlmostEqual(float(resultados["1"]["delta_km2"]), 49_226.56, delta=1)
            self.assertEqual(resultados["1"]["delta_pct"], "")
            self.assertEqual(float(resultados["2"]["raster_km2"]), 0)
            self.assertAlmostEqual(float(resultados["3"]["cobertura_grade_pct"]), 50)
            self.assertEqual(resultados["4"]["raster_km2"], "")
            self.assertEqual(resultados["6"]["tabela_km2"], "")
            for arquivo, esperado in [
                ("prodes_integral_discrepancias.csv", ["1"]),
                ("prodes_integral_pendencias.csv", ["3", "4", "5", "6"]),
            ]:
                with (pasta / arquivo).open(encoding="utf-8") as saida:
                    self.assertEqual([l["id_municipio"] for l in csv.DictReader(saida)], esperado)
