"""Aquisição dos arquivos públicos fixados para o case. Ver docs/etl.md."""

from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote, urlencode
from zipfile import ZipFile

IBGE_BASE = (
    "https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/"
    "amazonia_legal/2022/"
)
INPE_TABULAR = "https://www.dpi.inpe.br/prodesdigital/tabelatxt.php"
EDICAO_RASTER = "prodes_brasil_2025_v20261020"
NOME_MALHA = "Mun_Amazonia_Legal_2022"
IBGE_FILE = "Municipios_da_Amazonia_Legal_2022.ods"


@dataclass(frozen=True)
class Fonte:
    url: str
    sha256: str
    limite_bytes: int


IBGE = Fonte(
    IBGE_BASE + IBGE_FILE,
    "700d24accfa5839073ef124a6c328b874d8ee7688de41bc32b80109cb171f3a7",
    150_000,
)
MALHA = Fonte(
    IBGE_BASE + f"{NOME_MALHA}_shp.zip",
    "55a0ecbda44508e8a584a6859d2c18a3db109057f55358ddb94f63a8c10bd30a",
    55_540_190,
)
RASTER = Fonte(
    f"https://terrabrasilis.dpi.inpe.br/download/dataset/brasil-prodes/raster/{EDICAO_RASTER}.zip",
    "678fd61946d4bf304862caff1bd356847ba439e88080826b931913daa1f82bc4",
    2_029_472_619,
)
MEMBROS_MALHA = {
    "cpg": "3ad3031f5503a4404af825262ee8232cc04d4ea6683d42c5dd0a2f2a27ac9824",
    "dbf": "1f95939f150e2807c190cefa8cb3cba1ab2227f7c9094a49226a62009786a112",
    "prj": "b7fe68a2eb827ea974a1a995a73676e095a366b383a10a66c7498300d1c58153",
    "shp": "a996a6237291f0a31f94fb9c741d5ac48d3349cbd4bd24fddec15c11d3aec584",
    "shx": "28a943ad99cdcda236432f785f24f5dc6e39efa2c9cc09081d09d2a28a83a1a6",
}
MEMBROS_RASTER = {
    "tif": "9f2f1744819cd6464f603bd4b0fd9b8ddac60b81415756646a5906d3fa52d832",
    "qml": "37f52bdf0612940d0e232aa7c564c0a4765e531c1516a535f44d820221a8c8c1",
}
TABELAS_PRODES = {
    "amazonia": ("Amazônia", "77dbab263e5ab6998facedf881a1595bb4af812f51caeade8fd311f49d21489b"),
    "caatinga": ("Caatinga", "728a0ce6c035dc7ca27317fe7e57602db9a4a5ebaa261dedf97339cfe37809fc"),
    "cerrado": ("Cerrado", "6978bf334db3d15ea4acf8a2cd0df3fafb7834e8974081d9ee5faf0e9508e771"),
    "mata_atlantica": ("Mata Atlântica", "625dad84749509412ad3eb5fe7455a9bc31abe68ec0de15a9716f952ddef398d"),
    "pampa": ("Pampa", "5cb0e1076de12cdc306bc7236af96ddd10043a2302365287ef9f6cc4ccabab81"),
    "pantanal": ("Pantanal", "67816e4203b4cdbe8bde5e89f7f00e55997eada0b1e0d527526b07760cc2802e"),
}


def write_atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as temporary:
        pending = Path(temporary) / path.name
        pending.write_bytes(content)
        pending.replace(path)


def verificar(arquivo, esperado):
    with arquivo.open("rb") as entrada:
        obtido = file_digest(entrada, "sha256").hexdigest()
    if obtido != esperado:
        raise ValueError(f"SHA-256 divergente em {arquivo}. Preserve a cópia e use a edição registrada em docs/etl.md.")


def baixar(destino, fonte, offline, retomavel=False):
    if destino.is_file():
        verificar(destino, fonte.sha256)
        return
    if offline:
        raise ValueError(f"Arquivo ausente no modo offline: {destino}")
    curl = shutil.which("curl")
    if curl is None:
        raise ValueError(f"Instale o curl ou coloque o arquivo de origem em {destino}.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    comando = [
        curl, "--fail", "--location", "--connect-timeout", "20",
        "--speed-limit", "1024", "--speed-time", "90",
        "--max-filesize", str(fonte.limite_bytes), "--show-error",
    ]
    if not retomavel:
        with TemporaryDirectory(dir=destino.parent) as pasta:
            parcial = Path(pasta) / destino.name
            subprocess.run([*comando, "--silent", "--max-time", "60",
                            "--output", str(parcial), fonte.url], check=True)
            verificar(parcial, fonte.sha256)
            parcial.replace(destino)
        return

    bloqueio = destino.with_suffix(".zip.lock")
    try:
        bloqueio.mkdir()
    except FileExistsError as erro:
        raise ValueError(f"Já existe uma transferência registrada em {bloqueio}. Ver docs/etl.md.") from erro
    try:
        # Outro processo pode ter concluído entre o primeiro teste e a criação da trava.
        if destino.is_file():
            verificar(destino, fonte.sha256)
            return
        parcial = destino.with_suffix(".zip.part")
        for tentativa in range(3):
            if parcial.is_file() and parcial.stat().st_size >= fonte.limite_bytes:
                break
            execucao = subprocess.run(
                [*comando, "--continue-at", "-", "--progress-bar",
                 "--output", str(parcial), fonte.url],
                check=False,
            )
            if execucao.returncode == 0:
                break
            if tentativa == 2 or execucao.returncode not in {18, 28, 55, 56, 92}:
                execucao.check_returncode()
            print(f"Retomando a transferência de {destino.name}.", flush=True)
        verificar(parcial, fonte.sha256)
        parcial.replace(destino)
    finally:
        bloqueio.rmdir()


def extrair_zip(arquivo, diretorio, nome, membros):
    faltam = {}
    for extensao, sha in membros.items():
        destino = diretorio / f"{nome}.{extensao}"
        if destino.is_file():
            verificar(destino, sha)
        else:
            faltam[destino] = sha
    if not faltam:
        return
    diretorio.mkdir(parents=True, exist_ok=True)
    with ZipFile(arquivo) as pacote, TemporaryDirectory(dir=diretorio) as pasta:
        preparados = []
        for destino, sha in faltam.items():
            parcial = Path(pasta) / destino.name
            with pacote.open(destino.name) as entrada, parcial.open("wb") as saida:
                shutil.copyfileobj(entrada, saida, length=4 * 1024 * 1024)
            verificar(parcial, sha)
            preparados.append((parcial, destino))
        for parcial, destino in preparados:
            parcial.replace(destino)


def preparar_espacial(brutos, offline, baixar_raster):
    malha = brutos / "ibge/malha-2022"
    arquivo_malha = malha.parent / f"{NOME_MALHA}_shp.zip"
    raster = brutos / "prodes/brasil"
    arquivo_raster = raster / f"{EDICAO_RASTER}.zip"
    raster_extraido = all((raster / f"{EDICAO_RASTER}.{ext}").is_file() for ext in MEMBROS_RASTER)
    if not raster_extraido and not arquivo_raster.is_file() and (offline or not baixar_raster):
        raise ValueError(
            f"GeoTIFF ausente em {raster}. Use --baixar-raster para autorizar "
            "o download público de 2,03 GB ou coloque o ZIP ou o TIFF e seu QML no diretório."
        )
    if not all((malha / f"{NOME_MALHA}.{ext}").is_file() for ext in MEMBROS_MALHA):
        baixar(arquivo_malha, MALHA, offline, retomavel=True)
    extrair_zip(arquivo_malha, malha, NOME_MALHA, MEMBROS_MALHA)

    if not raster_extraido:
        baixar(arquivo_raster, RASTER, offline, retomavel=True)
    extrair_zip(arquivo_raster, raster, EDICAO_RASTER, MEMBROS_RASTER)
    return malha / f"{NOME_MALHA}.shp", raster / f"{EDICAO_RASTER}.tif", raster / f"{EDICAO_RASTER}.qml"


def preparar_tabelas_prodes(diretorio, offline):
    for nome, (rotulo, sha) in TABELAS_PRODES.items():
        query = urlencode({
            "ano": 2023, "estado": "", "bioma": rotulo,
            "ordem": "municipio", "type": "tabela", "output": "txt",
        }, quote_via=quote)
        baixar(diretorio / f"{nome}.csv", Fonte(f"{INPE_TABULAR}?{query}", sha, 1_000_000), offline)
