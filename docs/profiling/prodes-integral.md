# Comparação integral do Prodes por município e ano

O [script](../../src/exploration/prodes_integral.py) mede o incremento de desmatamento na grade original do Prodes Brasil e compara com a soma da tabela Prodes Digital. O recorte padrão contém todos os 772 municípios da lista do IBGE e o ano de 2023. A [triagem por imagens](prodes-amostra-2023.md) definiu os casos iniciais de conferência. [Metodologia](../metodologia.md#tratamento-dos-municípios-parcialmente-incluídos) · [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md) · [Log](../logs/2026-12-08-prodes-integral.md).

## Dados necessários

- Lista `data/processed/municipios_amazonia_legal.csv`, gerada por `python3 pipeline.py`. [Reprodução da referência](../../README.md#reprodução).
- [Malha IBGE 2022](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/amazonia_legal/2022/Mun_Amazonia_Legal_2022_shp.zip). Extraia os arquivos em `data/raw/ibge/malha-2022/`. Conferimos os 772 códigos na malha e a geometria do território inteiro de Buriti Bravo.
- [GeoTIFF e legenda do Prodes Brasil](https://terrabrasilis.dpi.inpe.br/download/dataset/brasil-prodes/raster/prodes_brasil_2025_v20261020.zip). Extraia `prodes_brasil_2025_v20261020.tif` e o `.qml` da mesma edição em `data/raw/prodes/brasil/`. O ZIP tem cerca de 2,03 GB e o TIFF extraído cerca de 2,78 GB. O cabeçalho do arquivo oficial confirma banda de oito bits, SIRGAS 2000 e armazenamento por linhas.
- Seis CSVs do [Prodes Digital em `data/raw/prodes/2023/`](prodes-digital.md#reprodução), obtidos do INPE.

## Execução

No macOS e no Linux, use `python3`. No Windows, use `py -3` no lugar de `python3`. Se o ambiente Python 3.11 ainda precisar das dependências:

```sh
python3 -m pip install numpy==2.4.6 pyproj==3.7.2 rasterio==1.4.4 shapely==2.2.0 pyshp==3.1.11
```

Para baixar e extrair o GeoTIFF no macOS ou no Linux, execute na raiz do projeto:

```sh
pasta=data/raw/prodes/brasil
edicao=prodes_brasil_2025_v20261020
mkdir -p "$pasta"
curl -fL -C - -o "$pasta/$edicao.zip.part" \
  "https://terrabrasilis.dpi.inpe.br/download/dataset/brasil-prodes/raster/$edicao.zip" &&
  mv "$pasta/$edicao.zip.part" "$pasta/$edicao.zip" &&
  unzip -n "$pasta/$edicao.zip" "$edicao.tif" "$edicao.qml" -d "$pasta"
```

O parâmetro `-C -` usa o trecho já gravado se o download for interrompido. Com os dados nos caminhos acima, rode na raiz do projeto:

```sh
python3 -m src.exploration.prodes_integral
```

Para conferir primeiro Buriti Bravo e os três municípios sinalizados, use uma pasta separada para preservar o resultado integral:

```sh
python3 -m src.exploration.prodes_integral --municipio 2102309 5100805 2109106 2109205 --saida data/processed/prodes_integral_piloto
```

Para verificar toda a série em uma leitura do mosaico:

```sh
python3 -m src.exploration.prodes_integral --anos 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 --saida data/processed/prodes_integral_serie
```

O comando aceita caminhos alternativos por `--referencia`, `--malha`, `--raster`, `--legenda`, `--tabelas` e `--saida`. Consulte `--help`.

## Como ler o resultado

O script varre faixas do TIFF e atribui a área dos pixels pelo centro dentro do contorno municipal, com pesos de área em EPSG:6933. Lê a classe anual `dAAAA` da legenda do arquivo e mantém a comparação com o Prodes Digital como referência. A legenda oficial da edição registra `d2023 = 23`. Resíduos `rAAAA` ficam fora do incremento. A atribuição nos limites segue a resolução nativa.

Em cada linha, `delta_km2` é a área do raster menos a da tabela. `delta_pct` fica em branco quando a tabela tem zero. O script sinaliza diferenças absolutas acima do maior entre 0,1 km² e 10% do total tabular. Os valores são ajustáveis com `--limite-km2` e `--limite-pct` e servem à triagem. Por padrão, a classificação exige que o município caiba na extensão do raster e que pelo menos 99% da área rasterizada tenha pixels com máscara válida e reconhecidos na legenda. `--cobertura-min-pct` muda esse limiar. A cobertura da grade mede disponibilidade de pixels classificados. A interpretação da cobertura do monitoramento continua dependente das classes e das notas do INPE.

A pasta padrão `data/processed/prodes_integral/` recebe:

| Planilha | Conteúdo |
| --- | --- |
| `prodes_integral.csv` | Todos os municípios e anos solicitados, com valores, diferença, tolerância, cobertura e status. |
| `prodes_integral_discrepancias.csv` | Comparações com cobertura suficiente e diferença acima da tolerância, ordenadas pelo valor absoluto. |
| `prodes_integral_pendencias.csv` | Linhas com cobertura parcial, ausência de malha, ausência no raster ou dado tabular incompleto. |

O campo vazio indica falta de medida. O zero no raster indica que a área classificada medida não contém pixels de incremento daquele ano. O zero só entra como comparação completa quando a cobertura atende ao critério.

## Verificações

O teste automatizado cobre limites de bloco, classe de resíduos, código fora da legenda, NoData, zero verdadeiro, divergência, município sem geometria e linha tabular incompleta. O comando também foi executado duas vezes com a malha real do IBGE e um raster sintético local. Produziu 772 linhas e três CSVs idênticos nas duas rodadas. O GeoTIFF nacional completo e o tempo de processamento real seguem por testar.
