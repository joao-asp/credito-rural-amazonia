# ADR-0003 — Tratamento dos municípios parcialmente incluídos

- Identificador: ADR-0003
- Data do registro: 2026-12-07
- Status: aprovada, com validação da cobertura territorial do Prodes pendente
- Responsável pela aprovação: João Augusto de Souza Paranhos

## Contexto e problema

A [lista municipal de referência do IBGE](0002-lista-municipal-amazonia-legal.md) inclui 772 municípios, dos quais 21 no Maranhão têm apenas parte do território dentro da Amazônia Legal. A análise precisa comparar crédito e desmatamento na mesma unidade espacial. A posição da sede municipal é uma informação separada da proporção de área dentro da Amazônia Legal. [Metodologia](../metodologia.md#tratamento-dos-municípios-parcialmente-incluídos).

## Alternativas consideradas

- Usar o município inteiro nos 772 municípios e repetir a análise sem os 21 parcialmente incluídos.
- Restringir a análise principal aos 751 municípios integralmente incluídos.
- Recortar ambos os indicadores na fronteira da Amazônia Legal, quando houver informação espacial suficiente. O limite pode atravessar distritos.
- Ratear o valor do crédito pela proporção da área municipal dentro da Amazônia Legal. Esse rateio exigiria supor uma distribuição uniforme do crédito no território.

## Critérios de avaliação

Compatibilidade entre as áreas medidas pelo Sicor e pelo Prodes, cobertura da lista oficial, capacidade de reproduzir a classificação e possibilidade de medir o efeito da escolha sobre o resultado.

## Decisão

- **Análise principal.** Manter os 772 municípios da lista do IBGE de 2022 e usar o município inteiro como unidade para crédito e desmatamento. Aplicar a regra desde que o produto e a agregação do Prodes usados cubram o mesmo perímetro municipal. Validar a cobertura e a agregação dos biomas antes da junção final.
- **Sensibilidade territorial.** Recalcular a mesma medida de exposição para os 751 municípios integralmente incluídos, usando `inclusao_parcial = 0` na referência do IBGE. Excluir os 21 casos parciais de ambos os lados do indicador, independentemente da localização da sede. Manter as demais regras de cálculo e apresentar as duas parcelas, seus denominadores em reais e a diferença em pontos percentuais.

## Justificativa técnica verificável

O [complemento do Sicor](../schemas/sicor.md) permite localizar a operação por código IBGE. Esse nível de informação não identifica o distrito ou o lado do limite da Amazônia Legal em que o crédito foi aplicado. Usar o território municipal para as duas medidas mantém a unidade comparável. Repetir o cálculo com os municípios integralmente incluídos permite medir o efeito da aproximação.

## Evidências utilizadas

- [Comparação da lista do IBGE](../logs/2026-12-07-ibge.md) e [pipeline municipal](../../README.md#reprodução) para conferir a composição do recorte e a marca de inclusão parcial.
- [Diagnóstico do Prodes Digital](../profiling/prodes-digital.md#municípios-parcialmente-incluídos) e [conferência do TerraBrasilis](../logs/2026-12-07-prodes-painel.md) para o contraste observado em Buriti Bravo (MA).
- [Piloto espacial em Buriti Bravo em 2023](../profiling/prodes-buriti-bravo.md) para conferir o incremento no município inteiro e na parte dentro da Amazônia Legal.
- [Conferência espacial da soma por bioma](../profiling/prodes-biomas-2023.md) para verificar diferenças entre malhas e a presença de dupla contagem nas amostras.
- [Amostra aleatória com o mapa consolidado](../profiling/prodes-amostra-2023.md) para priorizar diferenças de incremento que precisam de conferência na malha de 2022.
- [Diagnóstico integral do Prodes em 2023](../profiling/prodes-integral.md#resultado-dos-772-municípios-em-2023), executado na malha de 2022 para toda a lista municipal. Dos 21 municípios parcialmente incluídos, seis ultrapassaram o limiar exploratório de diferença.
- [Diagnóstico de Roraima](../profiling/prodes-roraima.md), que separa o efeito das malhas de 2019 e 2022 da diferença entre as classes florestal e não florestal.
- [Registro da aprovação e da verificação](../logs/2026-12-07-tratamento-municipios-parciais.md).

## Consequências e riscos

A análise principal descreve exposição **nos municípios da lista**. Nos 21 casos parciais, ela inclui o que ocorreu na parte de fora do limite da Amazônia Legal. A análise de sensibilidade quantificará a influência desses municípios. O total de municípios com crédito observável pode ser menor e depende das verificações de cobertura.

## Condições para reconsideração

Se o Prodes disponível cobrir apenas a parte interna dos municípios parciais, apresentar a evidência e revisar a análise principal antes de calcular o indicador para os 772. Rever a regra se surgir uma fonte reprodutível que localize ambos os indicadores dentro do limite oficial para o mesmo universo e período.

## Aprovação humana

João Augusto de Souza Paranhos aprovou em 07/12/2026 o uso do município inteiro na análise principal, condicionado à cobertura territorial equivalente no Prodes, e o teste de sensibilidade com os 751 municípios integralmente incluídos.

## Para a apresentação

> A unidade de análise é o município. Usamos os 772 da lista do IBGE na análise principal e repetimos a estimativa com os 751 integralmente incluídos para medir a influência do recorte territorial.
