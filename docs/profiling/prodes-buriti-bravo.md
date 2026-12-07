# Prodes em Buriti Bravo em 2023

Comparamos o incremento anual do Prodes Cerrado nos limites de Buriti Bravo (MA, código IBGE 2102309), usando a malha municipal e o limite da Amazônia Legal de 2022. Primeiro medimos os polígonos no município inteiro. Depois medimos os mesmos polígonos somente na parte do município que fica na Amazônia Legal. Ver [regra territorial](../metodologia.md#tratamento-dos-municípios-parcialmente-incluídos), [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md) e [log da conferência](../logs/2026-12-07-prodes-buriti-bravo.md).

| Medida | Município inteiro | Parte dentro da Amazônia Legal | Parte fora da Amazônia Legal |
| --- | ---: | ---: | ---: |
| Área dos polígonos do Prodes Cerrado de 2023 | 37,8934 km² | 0,4134 km² | 37,4800 km² |
| Área territorial do município medida no teste | 1.582,6692 km² | 95,6954 km² | — |

Os **37,8934 km²** coincidem com os **37,9 km²** que a tabela do Prodes Digital Cerrado informa para Buriti Bravo, na precisão de uma casa decimal. O [painel Amazônia Legal](../logs/2026-12-07-prodes-painel.md) exibe **0,38 km²**, próximo dos **0,4134 km²** do recorte interno do teste. Cada produto tem sua edição, geometria e metodologia. A aproximação do valor do painel ajuda a interpretar a diferença, mas a equivalência entre as duas medidas internas segue sem confirmação. No piloto, cerca de **99%** do incremento mapeado pelo Cerrado está fora do limite legal, porém dentro do município. [Dados tabulares do Prodes Digital](prodes-digital.md) · [Metadados da camada vetorial de incremento do Cerrado](https://terrabrasilis.dpi.inpe.br/geonetwork/srv/eng/catalog.search#/metadata/6b621182-93d6-4a83-b5db-ae53a621276d).

O [guia histórico do Prodes Digital](https://www.dpi.inpe.br/prodesdigital/municipios.html) usa malha municipal de 2007 e cobre dados até 2018. A [nota do INPE sobre limites](https://data.inpe.br/biomasbr/wp-content/uploads/sites/3/2026/04/Consideracoes-sobre-os-limites-utilizados-pelo-programa-PRODES-INPE-na-Amazonia-Cerrado-e-Pantanal-e-suas-areas-de-sobreposicao.pdf#page=8) distingue os recortes dos produtos e descreve sobreposições. A documentação consultada deixa em aberto a edição da malha da tabela de 2023 e como as linhas de biomas diferentes se encaixam. O resultado deste piloto sustenta o uso do valor tabular em Buriti Bravo em 2023. A adoção da tabela para o conjunto completo depende de checar municípios com múltiplos biomas e discrepâncias persistentes. [Lista de discrepâncias](prodes-perimetro.md#casos-prioritários).

## Reprodução

Arquivos locais ignorados pelo Git em `data/samples/prodes/buriti-bravo/`.

| Arquivo | Fonte e filtro | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `municipio-2022.geojson` | [API de Malhas IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/municipios/2102309?formato=application/vnd.geo%2Bjson&qualidade=maxima&periodo=2022) | 12.214 | `7108c25ea9085f63712c1769af619ecfd09a482e23a73bb3548631b3367d5304` |
| `amazonia-legal-2022.zip` | [IBGE, limite oficial da edição 2022](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/amazonia_legal/2022/Limites_Amazonia_Legal_2022_shp.zip) | 2.704.049 | `62a7ce72e6efbb4a5db4548a71990c2db01ef72896c030db30c264c8fc6926b1` |
| `cerrado-2023.geojson` | [INPE, serviço vetorial do Cerrado](https://terrabrasilis.dpi.inpe.br/geoserver/prodes-cerrado-nb/wfs?service=WFS&version=2.0.0&request=GetCapabilities), consulta abaixo | 415.939 | `5302182cc1ada6add74c7f6014f85b15c3e7b7f825abc1603470fc5f98895731` |

Consulta pública que retornou 355 polígonos no entorno do município em 07/12/2026. As respostas futuras podem mudar com atualizações da fonte.

```sh
curl --fail --silent --show-error --location --get --max-time 30 --max-filesize 12000000 \
  'https://terrabrasilis.dpi.inpe.br/geoserver/prodes-cerrado-nb/wfs' \
  --data 'service=WFS&version=2.0.0&request=GetFeature&typeNames=prodes-cerrado-nb:yearly_deforestation&srsName=EPSG:4326&outputFormat=application/json&count=5000' \
  --data-urlencode "cql_filter=year = 2023 AND BBOX(geom,-44.0775,-6.0067,-43.5853,-5.5478,'EPSG:4674')" \
  --output data/samples/prodes/buriti-bravo/cerrado-2023.geojson
```

Baixe os dois arquivos do IBGE pelos links e extraia o ZIP no mesmo diretório. Em ambiente Python 3.11 com `pyproj==3.7.2`, `pyshp==3.1.11` e `shapely==2.2.0`, rode o [script de conferência](../../src/exploration/prodes_buriti.py) a partir da raiz do repositório.

```sh
python -m src.exploration.prodes_buriti \
  data/samples/prodes/buriti-bravo/municipio-2022.geojson \
  data/samples/prodes/buriti-bravo/Limites_Amazonia_Legal_2022.shp \
  data/samples/prodes/buriti-bravo/cerrado-2023.geojson
```

O script projeta as geometrias no sistema de áreas equivalentes EPSG:6933, dissolve os polígonos para contar cada trecho uma vez e mede as interseções. O mesmo código calcula a área territorial dos dois contornos como controle.
