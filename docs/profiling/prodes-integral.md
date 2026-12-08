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

Para automatizar aquisição e diagnóstico em um só comando, use a [etapa integral da pipeline](../etl.md#diagnóstico-integral-de-2023).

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

## Controles com o GeoTIFF oficial

Em 08/12/2026, o piloto de 2023 rodou em 27,6 segundos. Todos os quatro municípios tiveram 100% da área rasterizada com pixels reconhecidos e dentro da extensão da grade. A comparação usa os limiares exploratórios da seção anterior.

| Município | Prodes Digital (km²) | Prodes Brasil (km²) | Diferença raster − tabela (km²) | Resultado |
| --- | ---: | ---: | ---: | --- |
| Buriti Bravo (MA) | 37,90 | 37,8645 | −0,0355 | Dentro da tolerância |
| Presidente Dutra (MA) | 0,50 | 0,3235 | −0,1765 | Discrepância |
| Presidente Juscelino (MA) | 1,10 | 1,2561 | +0,1561 | Discrepância |
| Apiacás (MT) | 57,60 | 64,7417 | +7,1417 | Discrepância |

O controle de Buriti Bravo ficou a 0,029 km² da [medida vetorial anterior](prodes-buriti-bravo.md). Os três casos sinalizados pela [triagem por imagens](prodes-amostra-2023.md) também ultrapassaram a tolerância no GeoTIFF. A diferença em Apiacás continua sendo uma discrepância entre produtos e edições na malha de 2022. Sua causa segue aberta.

## Resultado dos 772 municípios em 2023

A leitura integral do GeoTIFF oficial levou 10 min 21 s. Dos 772 municípios, **626** ficaram dentro da tolerância, **127** ultrapassaram o limite e **19** ficaram como pendência de cobertura. Entre os 753 comparáveis, 16,9% ultrapassaram o limite. Dos 21 municípios parcialmente incluídos na Amazônia Legal, seis ultrapassaram o limite e 15 ficaram dentro da tolerância.

As 19 pendências têm áreas medidas. Em 17, menos de 99% dos pixels do município dentro da grade tinham classificação reconhecida. Em Mâncio Lima (AC) e Uiramutã (RR), a fração classificada dentro da grade superou 99%, mas parte do contorno ficou além da extensão do GeoTIFF. Essa triagem de cobertura depende da extensão e das classes da grade e ainda requer interpretação do monitoramento.

| Maiores diferenças absolutas | Prodes Digital (km²) | Prodes Brasil (km²) | Diferença raster − tabela (km²) |
| --- | ---: | ---: | ---: |
| Bonfim (RR) | 5,80 | 115,78 | +109,98 |
| Boa Vista (RR) | 0,00 | 79,19 | +79,19 |
| Alto Alegre (RR) | 12,00 | 62,71 | +50,71 |

Em 111 dos 127 casos sinalizados, a área no raster foi maior. Entre os 753 comparáveis, 29 tinham zero na tabela e valor positivo no raster, considerando qualquer área positiva. A mediana da diferença absoluta foi de 0,0528 km². As áreas somadas nesses 753 municípios foram 13.767,23 km² no raster e 13.230,50 km² na tabela. O agregado exclui as 19 pendências e serve como conferência entre produtos.

O padrão indica que a escolha da fonte pode mudar a classificação de municípios em regras de exposição baseadas na presença de desmatamento. O [cruzamento dos três maiores casos](prodes-roraima.md) atribui praticamente toda a diferença à vegetação não florestal. Antes de adotar uma fonte, revise as pendências de cobertura e verifique a comparabilidade de 2013 a 2023, considerando que o histórico não florestal foi predominantemente bienal até 2018. [Registro da execução real](../logs/2026-12-08-prodes-execucao-2023.md).

## Verificações

O teste automatizado cobre limites de bloco, classe de resíduos, código fora da legenda, NoData, zero verdadeiro, divergência, município sem geometria e linha tabular incompleta. O comando também foi executado duas vezes com a malha real do IBGE e um raster sintético local. Produziu 772 linhas e três CSVs idênticos nas duas rodadas. Na execução oficial, conferimos os 772 códigos contra a referência, a classificação e a ordenação dos CSVs e a coincidência das quatro medidas com o piloto. A série de 2013 a 2023 segue por executar.
