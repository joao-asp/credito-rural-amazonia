"""Controles offline da integridade e retomada de arquivos públicos."""

from hashlib import sha256
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from src.aquisicao import Fonte, baixar, extrair_zip


class AquisicaoTest(TestCase):
    def test_retoma_parcial_e_so_publica_apos_validar(self):
        conteudo = b"origem oficial"
        fonte = Fonte("https://example.test/mapa.zip", sha256(conteudo).hexdigest(), len(conteudo))
        with TemporaryDirectory() as pasta:
            destino = Path(pasta) / "mapa.zip"
            parcial = destino.with_suffix(".zip.part")

            def simular(comando, check):
                self.assertIn("--continue-at", comando)
                self.assertFalse(destino.exists())
                if not parcial.exists():
                    parcial.write_bytes(conteudo[:5])
                    return CompletedProcess(comando, 18)
                self.assertEqual(parcial.read_bytes(), conteudo[:5])
                with parcial.open("ab") as saida:
                    saida.write(conteudo[5:])
                return CompletedProcess(comando, 0)

            with patch("src.aquisicao.shutil.which", return_value="curl"), patch(
                "src.aquisicao.subprocess.run", side_effect=simular
            ) as download:
                baixar(destino, fonte, offline=False, retomavel=True)
                baixar(destino, fonte, offline=True, retomavel=True)
                self.assertEqual(download.call_count, 2)
            self.assertEqual(destino.read_bytes(), conteudo)
            self.assertFalse(parcial.exists())

    def test_zip_com_membro_divergente_nao_publica_o_conjunto(self):
        with TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            pacote = raiz / "mapa.zip"
            with ZipFile(pacote, "w") as arquivo:
                arquivo.writestr("mapa.tif", b"raster oficial")
                arquivo.writestr("mapa.qml", b"legenda incorreta")
            membros = {
                "tif": sha256(b"raster oficial").hexdigest(),
                "qml": sha256(b"legenda oficial").hexdigest(),
            }
            with self.assertRaisesRegex(ValueError, "SHA-256 divergente"):
                extrair_zip(pacote, raiz / "dados", "mapa", membros)
            self.assertFalse(list((raiz / "dados").glob("mapa.*")))
