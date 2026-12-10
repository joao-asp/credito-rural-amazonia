"""Testes sintéticos da aquisição e geração da base analítica 2013–2023."""

import csv
import gzip
import json
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src.exploration.prodes_digital import BIOMAS
from src.sicor import ANOS_PRODES, gerar_base_analitica, operacao_nome, preparar_sicor


def _gz_write(path, text):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as stream:
        stream.write(text)


class BaseAnaliticaTest(unittest.TestCase):
    def test_preparar_sicor_exige_autorizacao_e_gera_manifesto(self):
        with TemporaryDirectory() as raiz:
            brutos = Path(raiz) / "raw"
            with self.assertRaisesRegex(ValueError, "--baixar-sicor"):
                preparar_sicor(brutos, offline=False, baixar_sicor=False, anos=(2023,))

            def simular(comando, check):
                parcial = Path(comando[comando.index("--output") + 1])
                headers = Path(comando[comando.index("-D") + 1])
                headers.write_text("HTTP/2 200\nlast-modified: Wed, 09 Dec 2026 14:11:34 GMT\n", encoding="utf-8")
                parcial.write_bytes(b"dados publicos")
                return CompletedProcess(comando, 0)

            with patch("src.sicor.shutil.which", return_value="curl"), patch(
                "src.sicor.subprocess.run", side_effect=simular
            ):
                pasta_sicor, pasta_dom, manifesto = preparar_sicor(
                    brutos, offline=False, baixar_sicor=True, anos=(2023,)
                )
            self.assertTrue((pasta_sicor / operacao_nome(2023)).is_file())
            self.assertTrue((pasta_dom / "FonteRecursos.csv").is_file())
            self.assertEqual(len(manifesto), 6)
            self.assertEqual(manifesto[-1]["last_modified"], "Wed, 09 Dec 2026 14:11:34 GMT")

    def test_gerar_base_analitica_conservacao_categorias_e_sensibilidades(self):
        with TemporaryDirectory() as raiz:
            pasta = Path(raiz)
            sicor_dir = pasta / "sicor"
            dom_dir = sicor_dir / "dominios"
            prodes_dir = pasta / "prodes"
            proc_dir = pasta / "processed"
            dom_dir.mkdir(parents=True)
            prodes_dir.mkdir(parents=True)

            (dom_dir / "Empreendimento.csv").write_text(
                "#CODIGO;DATA_INICIO;DATA_FIM;FINALIDADE\n"
                "E1;01/01/2013;;Custeio\n"
                "E2;01/01/2013;;Investimento\n",
                encoding="utf-8",
            )
            (dom_dir / "CategoriaEmitente.csv").write_text(
                "#CODIGO;DESCRICAO;DATA_INICIO;DATA_FIM\n"
                "2222;Pequeno Produtor Rural;01/01/2013;\n"
                "5555;Todas Categorias de Produtores Rurais;01/06/2012;06/01/2013\n"
                "7777;Repasse a Cooperativa Singular de Crédito;01/01/2013;31/08/2018\n",
                encoding="utf-8",
            )
            (dom_dir / "SICOR_LISTA_IFS.csv").write_text(
                "#CNPJ_IF;NOME_IF;SEGMENTO_IF\n"
                "00000000;BANCO A;BANCO PÚBLICO\n"
                "11111111;FINANCEIRA B;\n",
                encoding="utf-8",
            )
            (dom_dir / "FonteRecursos.csv").write_text(
                "#CODIGO;DESCRICAO;DATA_INICIO;DATA_FIM\n"
                "0300;POUPANÇA RURAL EQUALIZADA;01/01/2013;31/12/2099\n"
                "0430;LCA NÃO CONTROLADA;01/01/2013;31/12/2099\n",
                encoding="utf-8",
            )

            referencia = pasta / "municipios.csv"
            referencia.write_text(
                "id_municipio,municipio,uf,inclusao_parcial\n"
                "1400100,Boa Vista,RR,0\n"
                "1500107,Abaetetuba,PA,0\n"
                "2102309,Buriti Bravo,MA,1\n",
                encoding="utf-8",
            )

            cols_prodes = ["CodIbge"] + [f"incremento{a}" for a in ANOS_PRODES]
            for bioma in BIOMAS:
                linhas = [",".join(cols_prodes)]
                if bioma == "amazonia":
                    # 1400100: soma 2010..2012 = 1.5 (>=1 e <10); em 2013 = 0.5 (<1)
                    vals_14 = ["1400100"] + ["0.5" if a in (2010, 2011, 2012, 2013) else "0.0" for a in ANOS_PRODES]
                    # 1500107: soma 2010..2012 = 12.0 (>=10); em 2014 = 11.0 (>=10)
                    vals_15 = ["1500107"] + ["4.0" if a in (2010, 2011, 2012) else ("11.0" if a == 2014 else "0.0") for a in ANOS_PRODES]
                    linhas.extend([",".join(vals_14), ",".join(vals_15)])
                elif bioma == "cerrado":
                    # 2102309 (parcial): soma 2010..2012 = 0.0; em 2013 = 10.0 (>=10)
                    vals_21 = ["2102309"] + ["10.0" if a == 2013 else "0.0" for a in ANOS_PRODES]
                    vals_35 = ["3550308"] + ["0.0" for _ in ANOS_PRODES]
                    linhas.extend([",".join(vals_21), ",".join(vals_35)])
                (prodes_dir / f"{bioma}.csv").write_text("\n".join(linhas) + "\n", encoding="utf-8")

            _gz_write(
                sicor_dir / operacao_nome(2013),
                "REF_BACEN;NU_ORDEM;CNPJ_IF;DT_EMISSAO;CD_CATEG_EMITENTE;CD_FONTE_RECURSO;CD_ESTADO;CD_EMPREENDIMENTO;VL_PARC_CREDITO\n"
                "C1;1;00000000;02/01/2013;5555;0300;RR;E1;100,10\n"
                "C1;2;11111111;03/01/2013;7777;0300;MA;E2;200,20\n"
                "C2;1;99999999;04/01/2013;2222;0430;PA;E1;50,00\n",
            )
            _gz_write(
                sicor_dir / operacao_nome(2014),
                "REF_BACEN;NU_ORDEM;CNPJ_IF;DT_EMISSAO;CD_CATEG_EMITENTE;CD_FONTE_RECURSO;CD_ESTADO;CD_EMPREENDIMENTO;VL_PARC_CREDITO\n"
                "C3;1;00000000;05/01/2014;2222;0300;PA;E2;300,00\n",
            )
            _gz_write(
                sicor_dir / "SICOR_COMPLEMENTO_OPERACAO_BASICA.gz",
                "REF_BACEN;NU_ORDEM;CD_IBGE_MUNICIPIO\n"
                "C1;1;1400100\n"
                "C1;2;2102309\n"
                "C3;1;1500107\n",
            )

            validacao = gerar_base_analitica(
                sicor_dir, dom_dir, prodes_dir, referencia, proc_dir,
                manifesto_sicor=[{"arquivo": "teste"}], anos=(2013, 2014), lote_anos=1,
            )

            self.assertEqual(validacao["linhas_base_municipio_ano"], 6)
            self.assertEqual(validacao["serie_2013_2023"]["valor_localizado_772_brl"], "600.30")
            self.assertEqual(validacao["serie_2013_2023"]["valor_localizado_751_brl"], "400.10")
            self.assertEqual(validacao["por_ano"]["2013"]["nove_ufs_pct_valor_sem_complemento"], "14.27")
            self.assertEqual(validacao["por_ano"]["2013"]["contratos_multi_municipio"], 1)
            self.assertEqual(validacao["por_ano"]["2013"]["contratos_multi_finalidade"], 1)

            with (proc_dir / "base_municipio_ano.csv").open(encoding="utf-8") as stream:
                rows_ma = list(csv.DictReader(stream))
            self.assertEqual(len(rows_ma), 6)
            pa_2013 = next(r for r in rows_ma if r["id_municipio"] == "1500107" and r["ano"] == "2013")
            self.assertEqual(pa_2013["valor_contratado_brl"], "0.00")
            self.assertEqual(pa_2013["exposto_3a_10km2"], "1")
            self.assertEqual(pa_2013["exposto_ano_t_1km2"], "0")

            ma_2013 = next(r for r in rows_ma if r["id_municipio"] == "2102309" and r["ano"] == "2013")
            self.assertEqual(ma_2013["exposto_3a_1km2"], "0")
            self.assertEqual(ma_2013["exposto_ano_t_10km2"], "1")

            with (proc_dir / "base_credito_recortes_municipio_ano.csv").open(encoding="utf-8") as stream:
                rows_rec = list(csv.DictReader(stream))
            portes = {r["cd_categ_emitente"] for r in rows_rec}
            segs = {r["segmento_if"] for r in rows_rec}
            self.assertEqual(portes, {"5555", "7777", "2222"})
            self.assertIn("SEGMENTO_VAZIO_NO_CADASTRO", segs)
            self.assertTrue((proc_dir / "manifesto_sicor.json").is_file())
            self.assertTrue(json.loads((proc_dir / "validacao_sicor_2013_2023.json").read_text(encoding="utf-8")))
