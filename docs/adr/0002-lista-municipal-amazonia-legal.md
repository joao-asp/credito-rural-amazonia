# ADR-0002 — Lista municipal da Amazônia Legal

- Identificador: ADR-0002
- Data do registro: 2026-12-07
- Status: aprovada para a composição da lista
- Responsável: João Augusto de Souza Paranhos

## Pergunta e resposta

**A lista de municípios da Amazônia Legal é a mesma entre 2013 e 2023?**

**Sim, nas fontes verificadas.** As cinco edições temáticas comparadas (2014, 2019, 2020, 2021 e 2022) contêm exatamente os mesmos **772 códigos municipais**, sem entradas ou saídas. Os 772 códigos constam nas Divisões Territoriais Brasileiras (DTBs) de 2013 e 2023. A comparação indica estabilidade da composição nas edições disponíveis. Os limites de cada município e os anos sem edição temática própria exigem evidência específica.

## Contexto e problema

A [metodologia](../metodologia.md#lista-de-municípios) usa uma lista de referência para identificar quais municípios pertencem ao recorte do case. Essa lista permite verificar a cobertura de Sicor e Prodes em cada ano de 2013 a 2023.

## Alternativas consideradas

- Manter uma lista por edição e aplicar uma regra de correspondência aos anos sem edição temática.
- Usar a edição mais recente do IBGE para toda a série.
- Fixar para toda a série uma edição compatível com os códigos observados no período.

## Critérios de avaliação

Identidade dos códigos municipais entre as edições, existência dos códigos nas DTBs dos anos inicial e final, disponibilidade de uma indicação de inclusão parcial e facilidade de reproduzir a seleção.

## Decisão

Usar a **lista da Amazônia Legal do IBGE, edição 2022, com 772 municípios**, como referência fixa para 2013–2023. Identificar municípios pelo código IBGE e preservar a marca dos 21 municípios maranhenses parcialmente incluídos na Amazônia Legal.

## Justificativa técnica verificável

A edição de 2022 fornece os mesmos códigos das quatro edições anteriores comparadas e permite identificar a inclusão parcial pelo percentual de área. A edição de 2024 tem um código adicional, `5101837` (Boa Esperança do Norte, MT), ausente na DTB de 2023. Uma lista fixa de 2022 permite verificar a cobertura anual com o mesmo conjunto de códigos.

## Evidências utilizadas

O [registro da comparação e da reprodução](../logs/2026-12-07-ibge.md#reprodução) apresenta entradas e saídas por edição, as fontes e os passos de reprodução. A verificação por código foi executada com o [script de comparação do IBGE](../../src/exploration/ibge_municipios.py).

## Consequências e riscos

Os 772 códigos definem os municípios esperados para a análise. O mapa e a junção de desmatamento ainda precisam respeitar a versão e o perímetro de cada fonte. A interpretação dos 21 casos parciais requer verificar se o Prodes cobre o município inteiro ou a parte dentro da Amazônia Legal. A DTB confirma a existência dos códigos nos anos de ponta e as listas temáticas verificam a composição nas edições publicadas que foram analisadas.

## Condições para reconsideração

Rever a lista se aparecer uma edição histórica com entradas ou saídas dentro do período, ou se as fontes analíticas trouxerem códigos incompatíveis cuja reconciliação exija rever o conjunto de municípios.

## Aprovação humana

João Augusto de Souza Paranhos solicitou em 07/12/2026 o registro desta escolha técnica após a conferência dos códigos. A aprovação abrange a composição da lista. O tratamento analítico foi aprovado em decisão própria. [ADR-0003](0003-municipios-parcialmente-incluidos.md).

## Para a apresentação

> Usamos uma lista fixa de 772 municípios da Amazônia Legal para 2013–2023. Comparamos as cinco edições históricas disponíveis de 2014 a 2022 e encontramos os mesmos códigos em todas. Os 772 municípios também constam nas divisões territoriais de 2013 e 2023.

A [pipeline central](../../pipeline.py) implementa a geração do CSV de referência. Consulte os [comandos de reprodução](../../README.md#reprodução) e o [registro de validação](../logs/2026-12-07-pipeline-municipal.md).
