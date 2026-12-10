# Metodologia em investigação

O alvo do case é uma descrição por município e ano de contratação na Amazônia Legal, de 2013 a 2023. A base deve combinar desmatamento anual com valor contratado e contagem de contratos desagregados ao menos por finalidade. A análise também exige porte do produtor e tipo de instituição.

## Lista de municípios

**A lista permaneceu a mesma nas edições verificadas.** O recorte usa os 772 códigos do IBGE da edição 2022 para a série de 2013 a 2023. As cinco edições de 2014 a 2022 comparadas têm os mesmos códigos, e todos constam nas DTBs de 2013 e 2023. [ADR e texto para a apresentação](adr/0002-lista-municipal-amazonia-legal.md#para-a-apresentação) · [Comparação e reprodução](logs/2026-12-07-ibge.md#reprodução) · [Script de comparação](../src/exploration/ibge_municipios.py).

## Tratamento dos municípios parcialmente incluídos

A análise principal usa crédito e desmatamento do município inteiro nos 772 municípios, após validar que o Prodes cobre o mesmo perímetro. O teste de sensibilidade mantém a definição de exposição e recalcula o indicador para os 751 municípios integralmente incluídos. Serão apresentados os dois resultados, seus denominadores e a diferença em pontos percentuais. O filtro usa a marca de inclusão parcial da lista do IBGE. [Decisão e justificativa](adr/0003-municipios-parcialmente-incluidos.md).

Em Buriti Bravo, o cruzamento espacial reproduziu o valor do Prodes Digital para o município inteiro em 2023. O piloto orienta a validação dos outros municípios e das combinações de biomas. [Resultado e reprodução](profiling/prodes-buriti-bravo.md).

A [checagem da soma por bioma](profiling/prodes-biomas-2023.md) encontrou, em Cachoeira Grande, um total tabular acima da área medida com a malha de 2022. A adoção de uma fonte para a base ainda depende de verificar o recorte e a série histórica.

Uma [amostra aleatória com o mapa consolidado](profiling/prodes-amostra-2023.md) sinalizou três divergências de incremento em 2023. O resultado serve para triagem. A conferência integral depende do GeoTIFF e da validação de cobertura.

O [diagnóstico integral do Prodes](profiling/prodes-integral.md#resultado-dos-772-municípios-em-2023) comparou os 772 municípios na grade original em 2023 e encontrou 127 discrepâncias e 19 pendências de cobertura. Os limites de discrepância e cobertura são parâmetros exploratórios.

A [investigação de Roraima](profiling/prodes-roraima.md) mostrou que a perda de vegetação não florestal explica os três maiores desvios de 2023. Para definir exposição ao desmatamento recente, a inclusão dessa vegetação exige tratar a frequência predominantemente bienal das observações até 2018.

## Processamento e fontes

A [proposta de processamento local e remoto](adr/0001-processamento-local-e-remoto.md) parte da [triagem de fontes](logs/2026-12-07-triagem-fontes.md). Para crédito, acompanhe o [diagnóstico integral do Sicor 2023](profiling/sicor-2023.md), o [diagnóstico amostral](profiling/sicor.md#reprodução-e-dados-efetivamente-acessados), o [script de 2023](../src/exploration/sicor_cobertura_2023.py) e os registros de investigação ([07/12](logs/2026-12-07-sicor.md) · [09/12 Etapa 1](logs/2026-12-09-sicor-etapa1.md) · [09/12 Cobertura 2023](logs/2026-12-09-sicor-2023-cobertura.md)).

O [guia de ETL](etl.md) descreve a aquisição verificável e a execução portátil do diagnóstico do Prodes, preservando a granularidade das tabelas candidatas.

O [piloto de exposição de 2023 em Roraima](profiling/prodes-exposicao-2023.md) testa a janela 2020–2022 e o limiar de 1 km². Mantendo esses parâmetros, a inclusão da vegetação não florestal mudou a classificação de Normandia. A regra e a cobertura municipal ainda estão em revisão.

## Pontos a validar e aprovar

- **Território.** Verificar se o produto do Prodes e a agregação por bioma cobrem o município inteiro, conforme o [recorte aprovado](#tratamento-dos-municípios-parcialmente-incluídos). Distinguir Amazônia Legal e bioma Amazônia.
- **Crédito.** Comparar o universo de operações contratadas com o efetivamente geocodificável. Estudar recursos públicos e privados, definição de contrato, eventuais linhas repetidas e completude de finalidade, porte e instituição. Documentar diferenças de acesso a informações complementares.
- **Tempo e exposição.** Verificar o calendário Prodes e o de contratação. Propor janela, limiar absoluto ou relativo e regra para os primeiros anos com histórico insuficiente. Testar pelo menos uma definição alternativa. Registrar as consequências de usar ano corrente ou anos anteriores.
- **Junções.** Medir chaves, cardinalidades, órfãos, duplicidades, perda de cobertura e conservação de valores e contratos. Considerar como lidar com operações associadas a mais de um município e categorias ausentes.
- **Indicador.** A proposta a avaliar é relacionar o valor contratado em municípios classificados como expostos ao valor contratado no universo elegível para cada recorte. Documentar numerador, denominador, peso da cobertura desconhecida e tratamento de denominadores nulos. As regras dependem da investigação e da revisão humana.
- **Comparabilidade.** Confrontar com os 36% da CPI para crédito subsidiado entre 2020 e 2024 com CAR identificado, medido por imóvel. Explicitar universo, período, unidade espacial, janela e definição de desmatamento e efeito da agregação municipal sobre a interpretação.

Registre as escolhas aprovadas em ADRs com evidência e links para suas verificações. Atualize o [Registro de qualidade dos dados e limitações da análise](limitacoes.md) com os efeitos observados e as verificações pendentes. O [dicionário](dicionario.md) consolida as definições operacionais após a aprovação.
