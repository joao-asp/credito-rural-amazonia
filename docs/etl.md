# Aquisição e reprodução da análise

A [pipeline central](../pipeline.py) adquire as fontes públicas, verifica seus SHA-256, transforma os registros e grava CSVs. O [módulo de aquisição](../src/aquisicao.py) registra URLs, edições e checksums. O mesmo comando roda sobre uma pasta de dados local ou sobre o disco de uma máquina Linux remota. [Proposta de processamento local e remoto](adr/0001-processamento-local-e-remoto.md) · [Metodologia](metodologia.md#processamento-e-fontes) · [Registro da implementação](logs/2026-12-08-etl.md).

## Teste rápido para quem clona

Com Python 3.11 ou superior e `curl` disponíveis, rode da raiz do repositório:

```sh
python3 pipeline.py --etapa prodes-tabular
```

No Windows, use `py -3 pipeline.py --etapa prodes-tabular`. A primeira execução baixa a planilha de 2022 do IBGE e os seis CSVs da edição 2023 do Prodes Digital, cerca de 1,34 MB no total. A saída tem uma referência de 772 municípios e 9.911 linhas de incremento de 2013 a 2023, mantendo uma linha por município, bioma e ano. A separação por bioma preserva as diferenças entre as fontes para investigação. [Diagnóstico das tabelas](profiling/prodes-digital.md) · [Diferenças identificadas em Roraima](profiling/prodes-roraima.md).

| Saída | Conteúdo |
| --- | --- |
| `data/processed/municipios_amazonia_legal.csv` | Código IBGE, nome, UF e indicador de inclusão parcial. |
| `data/processed/prodes_digital_municipio_bioma_ano.csv` | Código, ano, bioma e incremento em km². Uma célula vazia indica valor ausente na origem. |

A execução usa os arquivos verificados que já existem. `--offline` impede downloads e acusa a primeira entrada ausente. `--somente-extrair` prepara os arquivos brutos para inspeção. O comando anterior, `python3 pipeline.py`, continua gerando apenas a referência municipal.

## Base analítica completa (2013–2023)

Para gerar a base analítica final (`base_municipio_ano.csv` e `base_credito_recortes_municipio_ano.csv`) integrando IBGE, Prodes Digital (`2010–2023`) e Sicor (`2013–2023`):

```sh
python3 -B pipeline.py --etapa base-analitica --baixar-sicor
```

A opção `--baixar-sicor` autoriza a transferência retomável dos microdados do Banco Central (`11` arquivos anuais `2013–2023` somando ~598 MB, `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz` de ~457 MB e `4` CSVs de domínio em `data/raw/sicor/`). O pipeline grava o `Last-Modified` e o `SHA-256` efetivos em `data/processed/manifesto_sicor.json` ([ADR-0004](adr/0004-fonte-universo-e-chaves-sicor.md)). Com os arquivos já no disco, execute em modo offline (`~10 min 50 s` no Apple Silicon):

```sh
python3 -B pipeline.py --etapa base-analitica --offline
```

Saídas gravadas em `data/processed/`: `base_municipio_ano.csv` (`8.492` linhas), `base_credito_recortes_municipio_ano.csv` (`55.260` linhas), `cobertura_sicor_anual_2013_2023.csv`, `validacao_sicor_2013_2023.json` e `manifesto_sicor.json`. [Dicionário](dicionario.md) · [Validação integral](profiling/base-analitica-2013-2023.md).

## Etapa painel

Para gerar e atualizar os dados compactos do painel estático em `app/data/` a partir da base analítica e da malha IBGE 2022 (`Mun_Amazonia_Legal_2022.shp`):

```sh
python3 pipeline.py --etapa painel --offline
```

A etapa executada por [src/painel.py](../src/painel.py) simplifica a geometria dos 772 municípios (`tolerancia=0.01`, preservação topológica, abaixo de `2 MB`), converte valores monetários para centavos inteiros exatos e exporta `app/data/municipios_amazonia_legal.geojson`, `app/data/painel_dados.json`, `app/data/nota_analitica.md` e as figuras PNG citadas na nota.

Para validar a integridade de `app/` sem depender dos dados brutos grandes (mesmo comando executado pelo CI em [.github/workflows/ci-pages.yml](../.github/workflows/ci-pages.yml)):

```sh
python3 -m src.painel --validar app
```

O servidor estático local pode ser conferido com `python3 -m http.server --directory app`, usando caminhos relativos (`./data/...`) compatíveis com a publicação no GitHub Pages (`actions/deploy-pages`). [Registro da implementação](logs/2026-12-09-painel-e-ci.md).

## Diagnóstico integral de 2023

Instale as dependências geográficas no ambiente Python com `python3 -m pip install -r requirements-prodes.txt`. Se já tiver o GeoTIFF e a legenda na [estrutura documentada](profiling/prodes-integral.md#dados-necessários), rode:

```sh
python3 pipeline.py --etapa prodes-integral --offline
```

Para uma máquina vazia, o comando abaixo adquire as fontes, confirma as edições, extrai a malha municipal e o raster, e roda o mesmo diagnóstico. O ZIP nacional tem 2,03 GB. Com o GeoTIFF extraído, a malha e os arquivos auxiliares, reserve pelo menos 5 GB no disco de dados. A execução integral de 2023 com o raster pronto levou 10 min 21 s no Mac usado no case.

```sh
python3 pipeline.py --etapa prodes-integral --baixar-raster
```

O ZIP já verificado é reutilizado e um download interrompido pode ser retomado com o mesmo comando. Se a máquina desligar e deixar um diretório `.zip.lock`, confira que não há outro download em execução antes de remover só essa trava. O arquivo `.zip.part` guarda os bytes recebidos. Quando um arquivo existente tiver SHA-256 divergente, a execução avisa e o preserva. Para avaliar outra edição, use outro diretório com `--dados` e registre a nova versão da fonte.

Para um teste curto com os dados grandes já no disco, acrescente `--municipio 2102309`. O resultado do piloto é salvo em `data/processed/prodes_integral_piloto_etl/`. A execução integral grava os resultados completos, discrepâncias e pendências em `data/processed/prodes_integral/`. [Como ler as três planilhas](profiling/prodes-integral.md#como-ler-o-resultado).

## Execução em uma máquina na nuvem

A demonstração leve pode rodar no próprio computador do avaliador. Se ele preferir uma máquina Linux ou já tiver uma disponível na nuvem, pode clonar o repositório lá e usar o mesmo comando. O parâmetro `--dados` aponta para um diretório do disco da máquina, por exemplo `/mnt/dados-case`. A máquina baixa suas próprias cópias das fontes públicas. Os arquivos do candidato permanecem no computador do candidato.

Também é possível construir o container e montar a pasta de dados do computador que executa o Docker:

```sh
mkdir -p data
docker build -t credito-rural-etl:local .
docker run --rm --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$(pwd)/data,dst=/dados" credito-rural-etl:local
```

No PowerShell, use `src=${PWD}/data` no argumento `--mount` e omita a opção `--user`. O container roda o teste leve por padrão. Para reproduzir o diagnóstico integral, acrescente `--etapa prodes-integral --baixar-raster` ao fim do comando. Para usar um cache preenchido, acrescente `--etapa prodes-tabular --offline`. Os dados persistem no diretório montado. [Documentação de volumes montados do Docker](https://docs.docker.com/engine/storage/bind-mounts/).

A imagem leva o código e as bibliotecas. O [contexto do build](../.dockerignore) exclui os arquivos de dados, o PDF do case e as configurações locais. A execução das etapas atuais dispensa credenciais de dados e opera sobre fontes públicas oficiais. Custos e configuração de uma eventual máquina remota dependem do ambiente escolhido.
