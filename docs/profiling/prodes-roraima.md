# Por que os valores do Prodes divergem em Roraima em 2023

A vegetação nativa **não florestal**, que em Roraima inclui formações abertas como o lavrado, explica praticamente toda a diferença nos três maiores desvios da [comparação dos 772 municípios](prodes-integral.md#resultado-dos-772-municípios-em-2023). O Prodes Digital coincide com a medida vetorial florestal à precisão publicada em Bonfim e Boa Vista, e fica próximo dela em Alto Alegre. O raster Prodes Brasil também incorpora pixels que coincidem com os polígonos da camada não florestal. [Nota do INPE sobre os dois produtos, pp. 7–8](https://data.inpe.br/biomasbr/wp-content/uploads/sites/3/2026/04/Consideracoes-sobre-os-limites-utilizados-pelo-programa-PRODES-INPE-na-Amazonia-Cerrado-e-Pantanal-e-suas-areas-de-sobreposicao.pdf#page=7) · [Log](../logs/2026-12-08-prodes-roraima.md) · [Metodologia](../metodologia.md#tratamento-dos-municípios-parcialmente-incluídos).

| Município | Prodes Digital (km²) | Vetor florestal (km²) | Raster na camada não florestal (km²) | Raster total (km²) |
| --- | ---: | ---: | ---: | ---: |
| Bonfim | 5,80 | 5,83 | 109,96 | 115,78 |
| Boa Vista | 0,00 | 0,00 | 79,19 | 79,19 |
| Alto Alegre | 12,00 | 12,30 | 50,44 | 62,71 |

Em Boa Vista, o zero tabular coincide com a ausência de polígonos florestais no município em 2023. Os 79,19 km² do raster ficam integralmente na camada não florestal. Em Bonfim e Alto Alegre, os pixels que coincidem com essa camada representam respectivamente 99,98% e 99,46% da diferença entre o raster e a tabela. A união dos recortes vetoriais deixa fora 0,103 km² em Bonfim e 0,232 km² em Alto Alegre. Diferenças de versão, limites dos polígonos e rasterização permanecem hipóteses para esse resíduo. O teste não identifica a transformação interna usada no Prodes Digital.

## Controles

- A troca da malha municipal IBGE de 2022 pela edição de 2019, neste teste via API de Malhas, alterou o valor do raster em menos de 0,005 km² em cada município.
- Os recortes florestais do bioma Amazônia e da Amazônia Legal deram a mesma área em cada município. Em Alto Alegre, 12,2964 km² vetoriais ficaram ligeiramente acima da tabela de 12 km², enquanto os pixels do raster dentro dessas feições somaram 12,0419 km².
- Os polígonos de 1 a 6,25 hectares totalizam 1,054 km² em Bonfim, 0,057 km² em Boa Vista e 4,438 km² em Alto Alegre. Nenhum centro de pixel identificado como `d2023` coincidiu com essa camada nos três recortes. Isso vale para as edições e a regra de centro do pixel do teste. [Nota do INPE sobre os polígonos pequenos](https://data.inpe.br/wp-content/uploads/2025/01/nota_tecnica_poligonos_entre_1_e_625_ha.pdf).

## Implicação para 2013–2023

O [relatório histórico do Prodes não florestal, pp. 12 e 24–25](https://data.inpe.br/biomasbr/wp-content/uploads/sites/3/2026/04/Disponibilizacao-da-serie-historica-de-supressao-da-vegetacao-em-areas-originalmente-constituidas-por-fitofisionomias-nao-florestais-no-bioma-Amazonia.pdf#page=12) descreve observações predominantemente bienais até 2018 e anuais a partir de 2019. Na edição vetorial de 19/11/2026, conferimos que Roraima tem feições não florestais em 2013, 2014, 2016, 2018 e em todos os anos de 2019 a 2023, com ausência em 2015 e 2017. Para a exposição ao desmatamento recente, é preciso decidir se a medida principal inclui vegetação não florestal e como representar anos sem observação anual comparável. Os 124 outros casos discrepantes ainda exigem investigação própria.

## Reprodução

No diretório `data/raw/prodes/roraima/`, obtenha:

- [ZIP de incremento não florestal, 41.840.591 bytes](https://terrabrasilis.dpi.inpe.br/download/dataset/amz-prodes/vector/yearly_deforestation_nf_biome_amazonia_v20261119.zip), extraído em `nf/`. SHA-256 do ZIP `6f9e16483d343a1d7ff65b73abe131e230dba662f2c5285d7832af1308f80b31`.
- [ZIP de polígonos pequenos, 67.600.725 bytes](https://terrabrasilis.dpi.inpe.br/download/dataset/amz-prodes/vector/yearly_deforestation_smaller_than_625ha_biome_amazonia_v20261119.zip), extraído em `smaller_than_625ha/`. SHA-256 do ZIP `42cd2b51863e9db8206707cbf237bf3d55a5b2f5c523f5af1f5f563afdebff5a`.
- Contornos municipais de 2019 via [API de Malhas IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/municipios/1400159?formato=application/vnd.geo%2Bjson&qualidade=maxima&periodo=2019), com os códigos `1400050`, `1400100` e `1400159`. Salve cada um como `CÓDIGO-2019.geojson`.
- Respostas WFS das camadas florestais obtidas com os comandos abaixo. A caixa contém os três municípios. Os 991 resultados de cada resposta foram validados antes do cruzamento.

```sh
pasta=data/raw/prodes/roraima
filtro="year = 2023 AND BBOX(geom,-64.23593,1.98963,-59.70982,3.75212,'EPSG:4674')"
curl -fLsS -G 'https://terrabrasilis.dpi.inpe.br/geoserver/prodes-amazon-nb/wfs' \
  --data 'service=WFS&version=2.0.0&request=GetFeature&typeNames=prodes-amazon-nb:yearly_deforestation_biome&srsName=EPSG:4326&outputFormat=application/json&count=5000&propertyName=geom,year' \
  --data-urlencode "cql_filter=$filtro" -o "$pasta/prodes-amazon-nb.geojson"
curl -fLsS -G 'https://terrabrasilis.dpi.inpe.br/geoserver/prodes-legal-amz/wfs' \
  --data 'service=WFS&version=2.0.0&request=GetFeature&typeNames=prodes-legal-amz:yearly_deforestation&srsName=EPSG:4326&outputFormat=application/json&count=5000&propertyName=geom,year' \
  --data-urlencode "cql_filter=state = 'RR' AND $filtro" -o "$pasta/prodes-legal-amz-rr.geojson"
```

O [script](../../src/exploration/prodes_roraima.py) usa as dependências e os dados da [comparação integral](prodes-integral.md#dados-necessários), intersecta cada camada com a malha de 2022 e mede a área vetorial e os pixels `d2023` coincidentes. A saída detalhada fica em `data/processed/prodes_roraima_discrepancias_2023.csv`.

```sh
python3 -m src.exploration.prodes_roraima \
  --entradas data/raw/prodes/roraima \
  --malha data/raw/ibge/malha-2022/Mun_Amazonia_Legal_2022.shp \
  --raster data/raw/prodes/brasil/prodes_brasil_2025_v20261020.tif \
  --legenda data/raw/prodes/brasil/prodes_brasil_2025_v20261020.qml \
  --tabelas data/raw/prodes/2023 \
  --saida data/processed/prodes_roraima_discrepancias_2023.csv
```

O [piloto de exposição de 2023](prodes-exposicao-2023.md) usa as perdas de 2020 a 2022 para medir como a escolha de vegetação afeta a classificação.
