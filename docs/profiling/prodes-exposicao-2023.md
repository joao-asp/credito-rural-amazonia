# Piloto de exposição de 2023 em Roraima

Para os **15 municípios de Roraima**, testamos uma classificação para o crédito de 2023 usando a perda mapeada entre **2020 e 2022** e um limiar provisório de **1 km²**. Roraima é o recorte inicial porque a [investigação dos maiores desvios](prodes-roraima.md) mostrou que incluir o lavrado pode mudar o valor medido. A regra permanece exploratória. [Metodologia](../metodologia.md#pontos-a-validar-e-aprovar) · [Log](../logs/2026-12-08-prodes-exposicao.md).

## Regra em teste

Usamos os contornos municipais completos do IBGE 2022 e recortamos duas camadas oficiais do INPE. A primeira regra mede somente o incremento florestal. A segunda mede a união do incremento florestal com o não florestal no mesmo período. A operação de união conta uma área comum uma vez, inclusive quando aparece em mais de um ano. As áreas são medidas no sistema de áreas equivalentes EPSG:6933. O corte de 1 km² se aplica à soma espacial das perdas no intervalo inteiro.

`exposto` indica que a perda mapeada atingiu o limiar. `abaixo_do_limiar_mapeado` indica que a perda registrada na camada ficou abaixo de 1 km². A disponibilidade dos arquivos estaduais nos três anos foi conferida. Falta verificar a cobertura efetiva do monitoramento em cada município antes de interpretar uma área abaixo do limiar como ausência de exposição. Um arquivo estadual ausente ou incompleto invalida a execução. [Relatório do INPE sobre o histórico não florestal](https://data.inpe.br/biomasbr/wp-content/uploads/sites/3/2026/04/Disponibilizacao-da-serie-historica-de-supressao-da-vegetacao-em-areas-originalmente-constituidas-por-fitofisionomias-nao-florestais-no-bioma-Amazonia.pdf#page=12).

## Resultado

| Regra | Municípios acima ou no limiar, de 15 |
| --- | ---: |
| Perda florestal | 14 |
| Perda de vegetação nativa, por união das duas camadas | 15 |

**Normandia** foi o único município que cruzou o limiar ao incluir a camada não florestal. A camada florestal registrou 0 km² e a união registrou **24,17 km²** na janela. **Boa Vista** teve **2,04 km²** de perda florestal e **204,94 km²** na união. Seu rótulo ficou acima do limiar nas duas regras. O caso ilustra a diferença entre mudar a medida de área e mudar a classificação.

A tabela ainda não contém contratação nem valores do Sicor. A variação na parcela de crédito exposto depende do valor contratado em cada município e do universo usado no denominador. A extrapolação aos 772 municípios e aos anos de mapeamento histórico bienal fica em aberto. Para a primeira junção, cruze o código IBGE de 2023 com os dados de crédito verificados e preserve as lacunas de cobertura.

## Reprodução

Use as [dependências do diagnóstico integral](../etl.md#diagnóstico-integral-de-2023), a referência municipal e a malha IBGE 2022. O shapefile de incremento não florestal é o mesmo [arquivo do estudo em Roraima](prodes-roraima.md#reprodução), versão de 19/11/2026. Para as camadas florestais de 2020, 2021 e 2022, filtre o [WFS público do INPE](https://terrabrasilis.dpi.inpe.br/geoserver/prodes-legal-amz/wfs?service=WFS&version=2.0.0&request=GetCapabilities) por estado e ano.

```sh
pasta=data/raw/prodes/roraima/exposicao-2023
mkdir -p "$pasta"
for ano in 2020 2021 2022; do
  curl -fLsS --max-time 55 --max-filesize 12000000 -G \
    'https://terrabrasilis.dpi.inpe.br/geoserver/prodes-legal-amz/wfs' \
    --data 'service=WFS&version=2.0.0&request=GetFeature&typeNames=prodes-legal-amz:yearly_deforestation&srsName=EPSG:4326&outputFormat=application/json&count=5000&propertyName=geom,year,state' \
    --data-urlencode "cql_filter=state = 'RR' AND year = $ano" \
    -o "$pasta/floresta-$ano.geojson"
done
python3 -m src.exploration.prodes_exposicao_rr
```

O [script](../../src/exploration/prodes_exposicao_rr.py) verifica que a contagem das feições recebidas coincide com a do serviço, que os registros são da UF e do ano pedidos e que a malha contém os 15 municípios. Gera `data/processed/prodes_exposicao_rr_2023.csv`. Use `--limiar-km2` com `--saida` para guardar uma comparação alternativa em arquivo separado.
