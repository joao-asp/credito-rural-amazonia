# ADR-0005 — Definição operacional de exposição ao desmatamento recente

- Identificador: ADR-0005
- Data do registro: 2026-12-09
- Status: aprovada
- Responsável pela aprovação: João Augusto de Souza Paranhos

## Contexto e problema

O case exige medir a parcela do crédito rural (2013–2023) destinada a municípios da Amazônia Legal com desmatamento recente, justificar janela e limiar e executar análise de sensibilidade. A investigação do Prodes revelou que:
1. Os CSVs do Prodes Digital (edição 2023) medem perda florestal municipal anual de `2001` a `2023` em todos os 6 biomas, cobrindo os 772 municípios do [ADR-0002](0002-lista-municipal-amazonia-legal.md) e o município inteiro dos 21 casos parciais ([ADR-0003](0003-municipios-parcialmente-incluidos.md)), incluindo `incremento2010`, `incremento2011` e `incremento2012` sem valores ausentes;
2. A comparação espacial com o GeoTIFF oficial em 2023 mostrou que incluir vegetação nativa não florestal (lavrado/savana) altera fortemente áreas em Roraima, mas o mapeamento histórico não florestal foi predominantemente bienal até 2018;
3. No piloto de Roraima em 2023 com limiar `≥ 1,0 km²` na janela `2020–2022`, `99,9993%` do crédito localizado (`14` de `15` municípios) ficou classificado como exposto na regra florestal e `100,0000%` na união com não florestal (`+R$ 3.000,00` de Normandia).

## Alternativas consideradas

1. Usar o GeoTIFF raster com vegetação não florestal para toda a série 2013–2023 (inconsistente na frequência bienal histórica até 2018 e muito mais pesado computacionalmente).
2. Usar apenas `≥ 1,0 km²` em janela móvel de 3 anos sem sensibilidade de limiar/janela (arrisca classificar quase todos os municípios com alguma perda como expostos).
3. **Usar o Prodes Digital (perda florestal anual) na série principal com janela de 3 anos anteriores (`t-3..t-1`) e limiar `≥ 1,0 km²`, acompanhado de sensibilidades explícitas de limiar/janela e recorte territorial.**

## Decisão

1. **Fonte de desmatamento principal (2013–2023):** somar os incrementos anuais de perda florestal do Prodes Digital (edição 2023) por município em todos os biomas (`incremento2010` a `incremento2023`), preservando o diagnóstico de vegetação não florestal de 2023/Roraima em [docs/limitacoes.md](../limitacoes.md) e [prodes-roraima.md](../profiling/prodes-roraima.md).
2. **Definição principal de exposição (`exposto_3a_1km2`):** município é classificado como exposto no ano `t` quando a soma do desmatamento nos **3 anos anteriores** (`t-3` a `t-1`) é **maior ou igual a 1,0 km²** (`desmatamento_3a_anteriores_km2 >= 1.0`). Usar `2010–2012` evita deixar `2013–2015` sem classificação e assegura que o desmatamento preceda o ano de contratação.
3. **Análises de sensibilidade obrigatórias:**
   - **Limiar e janela alternativos:** calcular e comparar na mesma base:
     - `exposto_3a_10km2`: soma de `t-3..t-1 >= 10,0 km²` (verifica o efeito de um corte mais restritivo, já que `≥ 1,0 km²` em 3 anos classifica ~83–86% dos 772 municípios);
     - `exposto_ano_t_1km2`: desmatamento no **ano corrente `t >= 1,0 km²`**;
     - `exposto_ano_t_10km2`: desmatamento no **ano corrente `t >= 10,0 km²`**.
   - **Recorte territorial ([ADR-0003](0003-municipios-parcialmente-incluidos.md)):** recalcular os indicadores excluindo os 21 municípios parcialmente incluídos no Maranhão (`751` municípios com `inclusao_parcial = 0`).

## Evidências utilizadas

- [Diagnóstico do Prodes Digital](../profiling/prodes-digital.md) e [piloto de Buriti Bravo](../profiling/prodes-buriti-bravo.md).
- [Investigação de Roraima](../profiling/prodes-roraima.md) e [piloto de exposição 2023](../profiling/prodes-exposicao-2023.md).
- [Diagnóstico Sicor 2023 + piloto de Roraima](../profiling/sicor-2023.md#4-piloto-de-exposição-em-roraima-2023).
- Verificação direta da completude de `incremento2010..incremento2023` nos 6 CSVs do Prodes Digital em 09/12/2026 (`0` ausências para os 772 municípios).

## Consequências e riscos

A inclusão de `2010–2012` garante série completa 2013–2023 sem lacunas, mas nos biomas não amazônicos (como o Cerrado) o INPE aplicou divisão bienal até 2012, e o ano Prodes (agosto–julho) difere do ano civil dos contratos. A escolha exclusiva da camada florestal mantém comparabilidade interanual, porém subestima perdas recentes em áreas de lavrado/campo nativo (como Normandia/RR). Todas essas limitações ficam registradas em [docs/limitacoes.md](../limitacoes.md).

## Aprovação humana

Aprovada por João Augusto de Souza Paranhos em 09/12/2026.
