"""Testes unitários da exportação e integridade do painel estático (T07)."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import shapefile
from shapely.geometry import box

from pipeline import main as pipeline_main
from src.painel import (
    CENTAVOS_ESPERADOS_2013_2023,
    LIMITE_GEOJSON_BYTES,
    exportar_painel,
    validar_painel,
)


def _criar_malha_sintetica(caminho_shp, codigos_e_caixas):
    with shapefile.Writer(str(caminho_shp)) as w:
        w.field("CD_MUN", "C", size=7)
        for codigo, (xmin, ymin, xmax, ymax) in codigos_e_caixas:
            geom = box(xmin, ymin, xmax, ymax)
            w.poly([list(reversed(geom.exterior.coords))])
            w.record(codigo)


class PainelTest(unittest.TestCase):
    def test_exportar_e_validar_painel_sintetico(self):
        with TemporaryDirectory() as raiz:
            pasta = Path(raiz)
            proc = pasta / "processed"
            proc.mkdir()
            malha = pasta / "malha.shp"
            app_dir = pasta / "app"
            nota = pasta / "nota.md"
            fig_dir = pasta / "figuras"
            fig_dir.mkdir()
            (fig_dir / "01_evolucao_valor_e_cobertura.png").write_bytes(b"png1")
            (fig_dir / "02_exposicao_sensibilidades_anual.png").write_bytes(b"png2")
            nota.write_text("# Título\n![G1](figuras/01_evolucao_valor_e_cobertura.png)\n", encoding="utf-8")

            _criar_malha_sintetica(
                malha,
                [
                    ("1400100", (0, 0, 1, 1)),
                    ("2102309", (1, 0, 2, 1)),
                    ("1500107", (2, 0, 3, 1)),
                ],
            )

            (proc / "base_municipio_ano.csv").write_text(
                "id_municipio,municipio,uf,inclusao_parcial,ano,ordens_total,contratos_distintos,valor_contratado_brl,"
                "valor_custeio_brl,contratos_custeio,valor_investimento_brl,contratos_investimento,"
                "valor_comercializacao_brl,contratos_comercializacao,valor_industrializacao_brl,contratos_industrializacao,"
                "valor_outra_finalidade_brl,contratos_outra_finalidade,desmatamento_ano_km2,desmatamento_3a_anteriores_km2,"
                "exposto_3a_1km2,exposto_3a_10km2,exposto_ano_t_1km2,exposto_ano_t_10km2\n"
                "1400100,Boa Vista,RR,0,2013,2,1,200.50,100.25,1,100.25,1,0.00,0,0.00,0,0.00,0,2.0000,5.0000,1,0,1,0\n"
                "2102309,Buriti Bravo,MA,1,2020,1,1,100.25,100.25,1,0.00,0,0.00,0,0.00,0,0.00,0,12.0000,15.0000,1,1,1,1\n"
                "1500107,Abaetetuba,PA,0,2021,1,1,99.25,0.00,0,99.25,1,0.00,0,0.00,0,0.00,0,0.2000,0.4000,0,0,0,0\n",
                encoding="utf-8",
            )
            (proc / "base_credito_recortes_municipio_ano.csv").write_text(
                "id_municipio,municipio,uf,inclusao_parcial,ano,finalidade,cd_categ_emitente,porte_produtor,segmento_if,"
                "ordens,contratos_distintos,valor_contratado_brl,desmatamento_ano_km2,desmatamento_3a_anteriores_km2,"
                "exposto_3a_1km2,exposto_3a_10km2,exposto_ano_t_1km2,exposto_ano_t_10km2\n"
                "1400100,Boa Vista,RR,0,2013,Custeio,5555,Todas Categorias,BANCO PÚBLICO,1,1,100.25,2.0000,5.0000,1,0,1,0\n"
                "1400100,Boa Vista,RR,0,2013,Investimento,8888,Repasse Central,BANCO PRIVADO,1,1,100.25,2.0000,5.0000,1,0,1,0\n"
                "2102309,Buriti Bravo,MA,1,2020,Custeio,7777,Repasse Singular,COOPERATIVA DE CRÉDITO,1,1,100.25,12.0000,15.0000,1,1,1,1\n"
                "1500107,Abaetetuba,PA,0,2021,Investimento,4444,Grande Produtor Rural,BANCO COOPERATIVO,1,1,99.25,0.2000,0.4000,0,0,0,0\n",
                encoding="utf-8",
            )
            (proc / "cobertura_sicor_anual_2013_2023.csv").write_text(
                "ano,escopo,ordens,contratos_distintos,valor_universo_brl,ordens_1_mun_amz_legal,valor_1_mun_amz_legal_brl,"
                "ordens_1_mun_fora_amz_legal,valor_1_mun_fora_amz_legal_brl,ordens_codigo_ibge_invalido,valor_codigo_ibge_invalido_brl,"
                "ordens_sem_complemento,valor_sem_complemento_brl,ordens_multiplos_municipios,valor_multiplos_municipios_brl,"
                "ordens_multiplas_linhas_comp,valor_se_juncao_bruta_brl,excesso_juncao_bruta_brl\n"
                "2013,9_UFS_AMZ_LEGAL,5,4,500.00,2,200.50,0,0.00,0,0.00,3,299.50,0,0.00,0,500.00,0.00\n",
                encoding="utf-8",
            )

            resumo = exportar_painel(
                proc,
                malha,
                app_dir / "data",
                caminho_nota=nota,
                pasta_figuras=fig_dir,
                tolerancia=0.01,
            )
            self.assertEqual(resumo["municipios"], 3)
            self.assertEqual(resumo["municipios_parciais"], 1)
            self.assertEqual(resumo["total_valor_centavos"], 40000)

            validado = validar_painel(app_dir, esperar_completo=False)
            self.assertEqual(validado["total_valor_centavos"], 40000)
            self.assertEqual(validado["parciais"], 1)
            self.assertIn("./data/figuras/01_evolucao_valor_e_cobertura.png", (app_dir / "data/nota_analitica.md").read_text(encoding="utf-8"))

            # Teste negativo: corrupção de centavos deve falhar
            dados_path = app_dir / "data/painel_dados.json"
            corrompido = json.loads(dados_path.read_text(encoding="utf-8"))
            corrompido["recortes"][0][7] += 1
            dados_path.write_text(json.dumps(corrompido), encoding="utf-8")
            with self.assertRaises(ValueError):
                validar_painel(app_dir, esperar_completo=False)

    def test_app_versionado_completo_no_repositorio(self):
        raiz = Path(__file__).resolve().parent.parent
        app_dir = raiz / "app"
        resumo = validar_painel(app_dir, esperar_completo=True)
        self.assertEqual(resumo["municipios"], 772)
        self.assertEqual(resumo["parciais"], 21)
        self.assertLess(resumo["geojson_bytes"], LIMITE_GEOJSON_BYTES)
        self.assertEqual(resumo["total_valor_centavos"], CENTAVOS_ESPERADOS_2013_2023)

    def test_pipeline_etapa_painel_exige_base_analitica(self):
        with TemporaryDirectory() as raiz:
            with patch("sys.argv", ["pipeline.py", "--dados", raiz, "--etapa", "painel", "--offline"]):
                with self.assertRaises(SystemExit) as ctx:
                    pipeline_main()
                self.assertEqual(ctx.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
