"""Testes unitários dos cálculos analíticos e preservação de recortes (T06)."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.analise import calcular_analise


class AnaliseTest(unittest.TestCase):
    def test_calcular_analise_conservacao_sensibilidades_e_categorias(self):
        with TemporaryDirectory() as raiz:
            pasta = Path(raiz)
            base_ma = pasta / "base_municipio_ano.csv"
            base_rec = pasta / "base_credito_recortes_municipio_ano.csv"
            cob = pasta / "cobertura.csv"
            saida = pasta / "analise"

            base_ma.write_text(
                "id_municipio,municipio,uf,inclusao_parcial,ano,ordens_total,contratos_distintos,valor_contratado_brl,"
                "valor_custeio_brl,contratos_custeio,valor_investimento_brl,contratos_investimento,"
                "valor_comercializacao_brl,contratos_comercializacao,valor_industrializacao_brl,contratos_industrializacao,"
                "valor_outra_finalidade_brl,contratos_outra_finalidade,desmatamento_ano_km2,desmatamento_3a_anteriores_km2,"
                "exposto_3a_1km2,exposto_3a_10km2,exposto_ano_t_1km2,exposto_ano_t_10km2\n"
                "1400100,Boa Vista,RR,0,2013,2,1,300.00,100.00,1,200.00,1,0.00,0,0.00,0,0.00,0,2.0000,5.0000,1,0,1,0\n"
                "2102309,Buriti Bravo,MA,1,2020,1,1,100.00,100.00,1,0.00,0,0.00,0,0.00,0,0.00,0,12.0000,15.0000,1,1,1,1\n"
                "1500107,Abaetetuba,PA,0,2021,1,1,100.00,0.00,0,100.00,1,0.00,0,0.00,0,0.00,0,0.2000,0.4000,0,0,0,0\n",
                encoding="utf-8",
            )
            base_rec.write_text(
                "id_municipio,municipio,uf,inclusao_parcial,ano,finalidade,cd_categ_emitente,porte_produtor,segmento_if,"
                "ordens,contratos_distintos,valor_contratado_brl,desmatamento_ano_km2,desmatamento_3a_anteriores_km2,"
                "exposto_3a_1km2,exposto_3a_10km2,exposto_ano_t_1km2,exposto_ano_t_10km2\n"
                "1400100,Boa Vista,RR,0,2013,Custeio,5555,Todas Categorias de Produtores Rurais,BANCO PÚBLICO,1,1,100.00,2.0000,5.0000,1,0,1,0\n"
                "1400100,Boa Vista,RR,0,2013,Investimento,8888,Repasse a Cooperativa Central de Crédito,BANCO PRIVADO,1,1,200.00,2.0000,5.0000,1,0,1,0\n"
                "2102309,Buriti Bravo,MA,1,2020,Custeio,2222,Pequeno Produtor Rural,BANCO PÚBLICO,1,1,100.00,12.0000,15.0000,1,1,1,1\n"
                "1500107,Abaetetuba,PA,0,2021,Investimento,4444,Grande Produtor Rural,COOPERATIVA DE CRÉDITO,1,1,100.00,0.2000,0.4000,0,0,0,0\n",
                encoding="utf-8",
            )
            cob.write_text(
                "ano,escopo,ordens,contratos_distintos,valor_universo_brl,ordens_1_mun_amz_legal,valor_1_mun_amz_legal_brl,"
                "ordens_1_mun_fora_amz_legal,valor_1_mun_fora_amz_legal_brl,ordens_codigo_ibge_invalido,valor_codigo_ibge_invalido_brl,"
                "ordens_sem_complemento,valor_sem_complemento_brl,ordens_multiplos_municipios,valor_multiplos_municipios_brl,"
                "ordens_multiplas_linhas_comp,valor_se_juncao_bruta_brl,excesso_juncao_bruta_brl\n"
                "2013,BRASIL,10,8,1000.00,2,300.00,3,300.00,0,0.00,5,400.00,0,0.00,0,1000.00,0.00\n"
                "2013,9_UFS_AMZ_LEGAL,5,4,500.00,2,300.00,0,0.00,0,0.00,3,200.00,0,0.00,0,500.00,0.00\n",
                encoding="utf-8",
            )

            resumo = calcular_analise(base_ma, base_rec, cob, saida)

            tot = resumo["totais_2013_2023"]
            self.assertEqual(tot["valor_localizado_772_brl"], "500.00")
            self.assertEqual(tot["valor_localizado_751_brl"], "400.00")
            self.assertEqual(tot["exposicao_772"]["exposto_3a_1km2"]["pct"], "80.00")
            self.assertEqual(tot["exposicao_751"]["exposto_3a_1km2"]["pct"], "75.00")
            self.assertEqual(tot["exposicao_772"]["exposto_3a_10km2"]["pct"], "20.00")
            self.assertEqual(tot["exposicao_751"]["exposto_3a_10km2"]["pct"], "0.00")

            self.assertEqual(resumo["subperiodo_2020_2023"]["valor_localizado_772_brl"], "200.00")
            self.assertEqual(resumo["subperiodo_2020_2023"]["exposicao_772_pct"]["exposto_3a_1km2"], "50.00")

            portes = {r["cd_categ_emitente"] for r in resumo["recorte_porte"]}
            self.assertEqual(portes, {"5555", "8888", "2222", "4444"})
            self.assertEqual(resumo["top10_municipios"][0]["id_municipio"], "1400100")

            with (saida / "evolucao_anual_2013_2023.csv").open(encoding="utf-8") as stream:
                evol = list(csv.DictReader(stream))
            self.assertEqual(evol[0]["pct_sem_comp_9_ufs"], "40.00")
