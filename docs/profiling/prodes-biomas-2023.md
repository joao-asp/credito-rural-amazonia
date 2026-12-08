# Conferência da soma por bioma em 2023

Testamos Cachoeira Grande (MA), porque as duas linhas do Prodes Digital têm incremento positivo, Lago do Junco (MA), por ter a maior discrepância de área persistente, e Juscimeira (MT), para incluir a combinação Cerrado–Pantanal. Usamos os limites municipais do IBGE e os polígonos de incremento anual dos produtos por bioma do TerraBrasilis. A [nota do INPE sobre sobreposição](https://data.inpe.br/biomasbr/wp-content/uploads/sites/3/2026/04/Consideracoes-sobre-os-limites-utilizados-pelo-programa-PRODES-INPE-na-Amazonia-Cerrado-e-Pantanal-e-suas-areas-de-sobreposicao.pdf#page=8) distingue esses produtos do produto florestal da Amazônia Legal. [Metodologia](../metodologia.md#tratamento-dos-municípios-parcialmente-incluídos) · [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md) · [Log da conferência](../logs/2026-12-08-prodes-biomas.md).

| Município e malha | Áreas por bioma no mapa (km²) | Sobreposição (km²) | União dos polígonos (km²) | Soma da tabela (km²) |
| --- | --- | ---: | ---: | ---: |
| Cachoeira Grande (2102374), 2022 | Amazônia 0,1459 + Cerrado 1,8694 | 0,0000 | 2,0153 | 2,5 |
| Cachoeira Grande, 2019 | Amazônia 0,1459 + Cerrado 2,1774 | 0,0000 | 2,3233 | 2,5 |
| Lago do Junco (2105807), 2022 | Amazônia 0 + Cerrado 0 | 0 | 0 | 0,0 |
| Juscimeira (5105200), 2022 | Cerrado 0,7050 + Pantanal 0 | 0 | 0,7050 | 0,7 |

Em **Cachoeira Grande**, as duas camadas vetoriais têm incremento positivo e a interseção tem área zero. A tabela soma **2,5 km²**, 24% acima dos **2,0153 km²** medidos com a malha de 2022. Usando os mesmos polígonos com a malha de 2019, a diferença cai de **0,4847** para **0,1767 km²**. Com o limite antigo, o Cerrado chega a **2,1774 km²**, que arredonda para os **2,2 km²** da tabela. A linha da Amazônia ainda difere (**0,1459** no mapa e **0,3 km²** na tabela). O teste mostra que a edição do limite municipal explica parte da diferença e deixa aberta a origem do restante.

Em **Lago do Junco**, as duas consultas completas retornaram zero polígonos no entorno em 2023. Em **Juscimeira**, só o Cerrado retornou polígonos no entorno. Esses testes permitem reconciliar os valores observados nesses casos. A ausência de polígonos em uma das camadas limita seu valor como teste de sobreposição. Um zero em uma consulta tampouco resolve, por si só, se o território foi observado integralmente.

A [soma direta da tabela](prodes-digital.md) segue sem validação para os 772 municípios na malha escolhida. Para o piloto município–ano, recomendamos avaliar a união dos polígonos dentro da malha IBGE de 2022, com cobertura identificada e uma única regra para definir quais produtos e classes entram. Falta testar a série 2013–2023, verificar o calendário e os critérios históricos de cada produto e comparar o custo dessa rota com o produto espacial consolidado do INPE. A escolha da fonte fica para revisão humana. [Discrepâncias territoriais](prodes-perimetro.md#casos-prioritários).

## Reprodução

Os recortes foram obtidos em 08/12/2026 e estão em `data/samples/prodes/biomas-2023/`, ignorado pelo Git. Para baixar o contorno de cada exemplo, use a [API de Malhas do IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/municipios/2102374?formato=application/vnd.geo%2Bjson&qualidade=maxima&periodo=2022), substitua código e período conforme a tabela acima e salve como `municipio.geojson`. Os dois testes de Cachoeira Grande usam a mesma amostra de incrementos, com uma caixa que cobre ambas as malhas.

| Bioma | Workspace WFS | Camada |
| --- | --- | --- |
| Amazônia | `prodes-amazon-nb` | `yearly_deforestation_biome` |
| Cerrado | `prodes-cerrado-nb` | `yearly_deforestation` |
| Pantanal | `prodes-pantanal-nb` | `yearly_deforestation` |

| Município | Caixa em coordenadas longitude/latitude |
| --- | --- |
| Cachoeira Grande | `-44.0894,-3.295,-43.7517,-2.8926` |
| Lago do Junco | `-45.090600,-4.687300,-44.835300,-4.383300` |
| Juscimeira | `-55.256300,-16.519800,-54.437900,-15.880500` |

Exemplo para obter o Cerrado em Cachoeira Grande. Crie o diretório de destino e troque workspace, camada, caixa e nome de saída para os outros casos.

```sh
curl --fail --silent --show-error --location --get --max-time 45 --max-filesize 8000000 \
  'https://terrabrasilis.dpi.inpe.br/geoserver/prodes-cerrado-nb/wfs' \
  --data 'service=WFS&version=2.0.0&request=GetFeature&typeNames=prodes-cerrado-nb:yearly_deforestation&srsName=EPSG:4326&outputFormat=application/json&count=500&propertyName=geom,year' \
  --data-urlencode "cql_filter=year = 2023 AND BBOX(geom,-44.0894,-3.295,-43.7517,-2.8926,'EPSG:4674')" \
  --output data/samples/prodes/biomas-2023/cachoeira-2022/cerrado.geojson
```

Use Python 3.11, `pyproj==3.7.2` e `shapely==2.2.0`. O [script](../../src/exploration/prodes_biomas.py) valida ano e completude da resposta WFS, reúne e recorta as geometrias de cada bioma, mede interseção e união em EPSG:6933 e compara as medidas com os [CSVs do Prodes Digital](prodes-digital.md#reprodução).

```sh
python -m src.exploration.prodes_biomas \
  data/samples/prodes/biomas-2023/cachoeira-2022 data/raw/prodes/2023 amazonia cerrado
```

Use os diretórios `cachoeira-2019`, `2105807` ou `5105200` para reproduzir as outras linhas. Para `5105200`, passe `cerrado pantanal`.

A [amostra aleatória com o mapa consolidado](prodes-amostra-2023.md) ampliou a comparação de incrementos para 12 municípios sorteados e um controle.
