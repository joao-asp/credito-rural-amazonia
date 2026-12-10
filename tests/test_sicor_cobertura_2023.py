"""Testes sintéticos do diagnóstico em streaming do Sicor 2023."""

import csv
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.exploration.prodes_digital import BIOMAS
from src.exploration.sicor_cobertura_2023 import executar


def _gz_write(path, text):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as stream:
        stream.write(text)


class SicorCobertura2023Test(unittest.TestCase):
    def test_dominios_cinco_classes_juncao_bruta_e_piloto_rr(self):
        with TemporaryDirectory() as raiz:
            pasta = Path(raiz)
            dominios = pasta / "dominios"
            dominios.mkdir()
            (dominios / "Empreendimento.csv").write_text(
                "#CODIGO;DATA_INICIO;DATA_FIM;FINALIDADE\n"
                "E1;01/01/2013;;Custeio\n"
                "E2;01/01/2013;;Investimento\n"
                "E_CONFLITO;01/01/2013;31/12/2015;Custeio\n"
                "E_CONFLITO;01/01/2016;;Investimento\n",
                encoding="utf-8",
            )
            (dominios / "CategoriaEmitente.csv").write_text(
                "#CODIGO;DESCRICAO;DATA_INICIO;DATA_FIM\n"
                "2222;Pequeno Produtor Rural;01/01/2013;\n"
                "5555;Todas Categorias de Produtores Rurais;01/06/2012;06/01/2013\n",
                encoding="utf-8",
            )
            (dominios / "SICOR_LISTA_IFS.csv").write_text(
                "#CNPJ_IF;NOME_IF;SEGMENTO_IF\n"
                "00000000;BANCO A;BANCO PÚBLICO\n"
                "11111111;FINANCEIRA B;\n",
                encoding="utf-8",
            )
            (dominios / "FonteRecursos.csv").write_text(
                "#CODIGO;DESCRICAO;DATA_INICIO;DATA_FIM\n"
                "0101;FUNDO CONSTITUCIONAL;01/01/2013;31/12/2099\n"
                "0505;BNDES;01/01/2013;31/12/2099\n",
                encoding="utf-8",
            )

            municipios = pasta / "municipios.csv"
            municipios.write_text(
                "id_municipio,municipio,uf,inclusao_parcial\n"
                "1400100,Boa Vista,RR,0\n"
                "1400407,Normandia,RR,0\n"
                "2102309,Buriti Bravo,MA,1\n",
                encoding="utf-8",
            )

            prodes = pasta / "prodes"
            prodes.mkdir()
            for bioma in BIOMAS:
                conteudo = "CodIbge,incremento2023\n"
                if bioma == "amazonia":
                    conteudo += "1400100,1\n1400407,0\n"
                elif bioma == "cerrado":
                    conteudo += "2102309,2\n3550308,0\n"
                (prodes / f"{bioma}.csv").write_text(conteudo, encoding="utf-8")

            piloto = pasta / "piloto_rr.csv"
            piloto.write_text(
                "id_municipio,municipio,exposicao_florestal_piloto,exposicao_nativa_piloto,muda_classificacao_mapeada\n"
                "1400100,Boa Vista,exposto,exposto,0\n"
                "1400407,Normandia,abaixo_do_limiar_mapeado,exposto,1\n",
                encoding="utf-8",
            )

            op_path = pasta / "op_2023.gz"
            _gz_write(
                op_path,
                "REF_BACEN;NU_ORDEM;CNPJ_IF;DT_EMISSAO;CD_CATEG_EMITENTE;CD_FONTE_RECURSO;CD_ESTADO;CD_EMPREENDIMENTO;VL_PARC_CREDITO\n"
                # Contrato C1: duas ordens na Amz Legal (Normandia e Boa Vista), duas finalidades, 2 linhas no comp em Normandia
                "C1;1;00000000;02/01/2023;2222;0101;RR;E1;100,10\n"
                "C1;2;11111111;03/01/2023;5555;0101;RR;E2;200,20\n"
                # Contrato C2: exclusivo de Normandia (Amz Legal), muda de classificacao
                "C2;1;00000000;04/01/2023;2222;0101;RR;E1;50,00\n"
                # Contrato C3: municipio parcial (MA)
                "C3;1;99999999;05/01/2023;2222;0101;MA;E_CONFLITO;30,00\n"
                # Contrato C4: fora da Amz Legal (SP)
                "C4;1;00000000;05/01/2023;2222;0303;SP;E1;400,00\n"
                # Contrato C5: codigo IBGE invalido
                "C5;1;00000000;05/01/2023;2222;0303;SP;E1;25,00\n"
                # Contrato C6: sem complemento
                "C6;1;00000000;05/01/2023;2222;0505;RR;E1;10,00\n"
                # Contrato C7: multiplos municipios no complemento
                "C7;1;00000000;05/01/2023;2222;0101;RR;E1;15,00\n",
            )

            comp_path = pasta / "complemento.gz"
            _gz_write(
                comp_path,
                "REF_BACEN;NU_ORDEM;CD_IBGE_MUNICIPIO\n"
                "C1;1;1400407\n"
                "C1;1;1400407\n"
                "C1;2;1400100\n"
                "C2;1;1400407\n"
                "C3;1;2102309\n"
                "C4;1;3550308\n"
                "C5;1;9999999\n"
                "C7;1;1400100\n"
                "C7;1;1400407\n"
                "OUTRO_ANO;1;1400100\n",
            )

            saida = pasta / "saida"
            resumo = executar(op_path, comp_path, dominios, municipios, prodes, piloto, saida)

            self.assertEqual(resumo["dominios"]["empreendimento"]["codigos_com_mais_de_um_rotulo"], 1)
            self.assertEqual(resumo["dominios"]["lista_ifs"]["codigos_com_rotulo_vazio"], 1)

            br = resumo["brasil_2023"]
            self.assertEqual(br["ordens"], 8)
            self.assertEqual(br["contratos_distintos"], 7)
            self.assertEqual(br["valor_universo_brl"], "830.30")
            self.assertEqual(br["ordens_multiplas_linhas_comp"], 2)
            self.assertEqual(br["excesso_juncao_bruta_brl"], "115.10")
            self.assertEqual(br["classes"]["1_mun_amz_legal"]["valor_brl"], "380.30")
            self.assertEqual(br["classes"]["1_mun_fora_amz_legal"]["valor_brl"], "400.00")
            self.assertEqual(br["classes"]["codigo_ibge_invalido"]["valor_brl"], "25.00")
            self.assertEqual(br["classes"]["sem_complemento"]["valor_brl"], "10.00")
            self.assertEqual(br["classes"]["multiplos_municipios"]["valor_brl"], "15.00")

            amz = resumo["amazonia_legal_2023"]
            self.assertEqual(amz["ordens"], 4)
            self.assertEqual(amz["contratos_distintos"], 3)
            self.assertEqual(amz["valor_brl"], "380.30")
            self.assertEqual(amz["municipios_parciais_21"]["valor_brl"], "30.00")
            self.assertEqual(amz["contratos_multiplos"]["mais_de_uma_finalidade"], 1)
            self.assertEqual(amz["contratos_multiplos"]["mais_de_um_municipio"], 1)
            self.assertEqual(amz["dimensoes"]["porte_produtor"]["5555|Todas Categorias de Produtores Rurais"]["valor_brl"], "200.20")
            self.assertEqual(amz["dimensoes"]["segmento_if"]["SEGMENTO_VAZIO_NO_CADASTRO"]["valor_brl"], "200.20")
            self.assertEqual(amz["dimensoes"]["segmento_if"]["CNPJ_NAO_ENCONTRADO"]["valor_brl"], "30.00")

            rr = resumo["piloto_roraima_2023"]["municipios_15_localizados"]
            self.assertEqual(rr["valor_brl"], "350.30")
            self.assertEqual(rr["contratos_distintos"], 2)
            self.assertEqual(rr["regra_so_floresta"]["valor_exposto_brl"], "200.20")
            self.assertEqual(rr["regra_so_floresta"]["contratos_expostos"], 1)
            self.assertEqual(rr["regra_floresta_mais_nao_florestal"]["valor_exposto_brl"], "350.30")
            self.assertEqual(rr["regra_floresta_mais_nao_florestal"]["contratos_expostos"], 2)
            # C1 ja estava exposto via Boa Vista; apenas C2 muda no total estadual, mas todo o R$ de Normandia muda
            self.assertEqual(rr["mudanca_entre_regras"]["valor_mudou_brl"], "150.10")
            self.assertEqual(rr["mudanca_entre_regras"]["contratos_no_municipio_que_muda"], 2)
            self.assertEqual(rr["mudanca_entre_regras"]["contratos_que_mudam_no_total_rr"], 1)

            with (saida / "sicor_2023_cobertura_uf_fonte.csv").open(encoding="utf-8") as stream:
                linhas = list(csv.DictReader(stream))
            self.assertEqual(len(linhas), 4)

            vies = resumo["vies_cobertura_9_ufs_amazonia_legal"]
            self.assertEqual(vies["por_porte_produtor"]["2222|Pequeno Produtor Rural"]["valor_sem_complemento_brl"], "10.00")
            self.assertEqual(vies["por_segmento_if"]["BANCO PÚBLICO"]["valor_sem_complemento_brl"], "10.00")
