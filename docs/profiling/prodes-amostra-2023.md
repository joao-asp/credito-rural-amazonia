# Amostra aleatória do Prodes Brasil em 2023

O teste compara a soma tabular do Prodes Digital com o mapa consolidado do Prodes Brasil no contorno municipal do IBGE de 2022. O objetivo é identificar diferenças que merecem revisão antes de integrar a medida ao Sicor. [Metodologia](../metodologia.md#tratamento-dos-municípios-parcialmente-incluídos) · [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md) · [Piloto vetorial](prodes-biomas-2023.md) · [Log da sessão](../logs/2026-12-08-prodes-amostra.md).

## Sorteio e critério de triagem

A lista foi ordenada por código IBGE. Usamos a semente `20231208` para sortear, sem reposição, três municípios parcialmente incluídos, três integralmente incluídos com mais de um bioma na tabela e seis integralmente incluídos com um único bioma. Buriti Bravo (MA), que já tem [medida vetorial](prodes-buriti-bravo.md), entra como controle fora do sorteio. A composição prioriza situações territoriais diferentes. As contagens desta amostra não estimam a frequência de divergências nos 772 municípios.

Para cada município, o script solicita duas imagens do mesmo recorte, em 1.024 e 2.048 pixels por lado. Ele lê na [legenda do serviço WMS do INPE](https://terrabrasilis.dpi.inpe.br/geoserver/prodes-brasil-nb/wms?service=WMS&version=1.3.0&request=GetLegendGraphic&format=application%2Fjson&layer=prodes_brasil) a cor exclusiva de `d2023`, seleciona os pixels dessa cor cujo centro cai dentro do contorno e mede sua área em EPSG:6933. O cálculo não inclui a classe de resíduos `r2023`. Os atalhos de renderização e a resolução das imagens podem afetar a medida, sobretudo em polígonos pequenos. A fração de pixels opacos serve para detectar falhas da imagem. A cobertura de monitoramento exige análise das classes de origem.

Para sinalizar casos nesta triagem, comparamos a diferença absoluta entre a tabela e a imagem de 2.048 pixels com o maior de três valores: 0,1 km², 10% do total tabular e duas vezes a diferença entre as duas resoluções. Esse critério é exploratório. Valores dentro da tolerância ainda podem divergir, especialmente quando as duas resoluções dão áreas diferentes. Os casos sinalizados precisam de conferência com o GeoTIFF original.

## Resultados

Dos 12 municípios sorteados, **3 passaram do limite de triagem** e 9 ficaram dentro dele. Todas as imagens tiveram pelo menos 99% da área municipal com pixels opacos. O controle de Buriti Bravo deu 37,8464 km² no WMS de 2.048 pixels, ante 37,8934 km² no teste vetorial anterior, diferença de 0,0470 km².

| Município | Tabela (km²) | Imagem 1.024 (km²) | Imagem 2.048 (km²) | Diferença entre imagem 2.048 e tabela (km²) |
| --- | ---: | ---: | ---: | ---: |
| Apiacás (MT) | 57,60 | 64,78 | 65,42 | +7,82 |
| Presidente Dutra (MA) | 0,50 | 0,33 | 0,32 | −0,18 |
| Presidente Juscelino (MA) | 1,10 | 1,26 | 1,26 | +0,16 |

Apiacás é a prioridade para a conferência com o GeoTIFF. A diferença é maior que a variação entre as duas resoluções, mas este teste não identifica sua causa. A primeira checagem deve isolar as diferenças de edição e classes dos produtos e revisar os limites municipais históricos.

## Acesso ao produto consolidado e escala

- O serviço WCS do INPE rejeitou até um recorte de 64 × 64 pixels, reportando limite de leitura de 292,97 MB. A imagem WMS retornou em PNG e permitiu o piloto.
- O [catálogo do INPE](https://terrabrasilis.dpi.inpe.br/geonetwork/srv/eng/catalog.search#/metadata/fe02f2bf-2cc0-49d5-ab72-a3954f997408) lista a [edição nacional de 20/10/2026](https://terrabrasilis.dpi.inpe.br/download/dataset/brasil-prodes/raster/prodes_brasil_2025_v20261020.zip). O cabeçalho registra 2.029.472.619 bytes. A leitura de apenas 65.536 bytes do índice confirmou que o GeoTIFF de 2.777.727.489 bytes está compactado em Deflate no ZIP. O servidor aceita intervalos de bytes, mas isso não dá acesso direto aos blocos do TIFF interno sem descompactar o fluxo. Reserve pelo menos 4,81 GB para manter o ZIP e o TIFF extraído, além de espaço para malhas e saídas.
- A comparação de **incremento de desmatamento** para os 772 foi executada localmente com os valores originais do GeoTIFF e a malha municipal de 2022 em 2023. [Resultados](prodes-integral.md#resultado-dos-772-municípios-em-2023). A checagem anterior de **área do território** cobre os 772 e aponta 39 diferenças acima de 5% frente ao IBGE 2022. São medições distintas. No CSV `prodes_discrepancias_area_2023.csv`, filtre `revisar_acima_de_5pct_2022 = 1` para reproduzir `prodes_area_revisar_2023.csv`. [Diagnóstico das áreas](prodes-perimetro.md).

## Reprodução

Use Python 3.11 com `numpy==2.4.6`, `pyproj==3.7.2`, `rasterio==1.4.4` e `shapely==2.2.0`. O [script](../../src/exploration/prodes_amostra.py) usa a [tabela de áreas](prodes-perimetro.md) como lista de sorteio, os [CSVs do Prodes Digital](prodes-digital.md#reprodução) para consulta dos valores anuais e a [API de malhas do IBGE](https://servicodados.ibge.gov.br/api/docs/malhas?versao=3) para obter os contornos. As imagens, a legenda e as malhas ficam no diretório de amostras e podem ser reutilizadas em outra execução.

```sh
python -m src.exploration.prodes_amostra \
  data/processed/prodes_discrepancias_area_2023.csv data/raw/prodes/2023 \
  data/samples/prodes/amostra-2023 data/processed/prodes_amostra_2023.csv
```

A saída `data/processed/prodes_amostra_2023.csv` mantém todos os municípios, os valores das duas resoluções, as diferenças, a tolerância e os status. A saída `data/processed/prodes_amostra_2023_discrepancias.csv` contém somente as linhas sinalizadas, ordenadas pela diferença absoluta.

O [diagnóstico integral](prodes-integral.md) permite conferir os três casos sinalizados com o GeoTIFF original e ampliar a checagem aos 772.
