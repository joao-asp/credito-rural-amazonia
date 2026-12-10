# Base analítica 2013–2023 — validação integral

Resumo da execução integral de `python3 -B pipeline.py --etapa base-analitica --offline` em **09/12/2026** (`649,94 s`, ~10 min 50 s no macOS Apple Silicon), processando **23.336.853** ordens no Brasil e **24.611.947** linhas no complemento do Sicor, cruzadas com os incrementos florestais do Prodes Digital (`2010–2023`) para os **772 municípios** da Amazônia Legal.

[Pipeline central](../../pipeline.py) · [Módulo Sicor](../../src/sicor.py) · [ADR-0004](../adr/0004-fonte-universo-e-chaves-sicor.md) · [ADR-0005](../adr/0005-definicao-exposicao-desmatamento.md) · [Dicionário](../dicionario.md) · [Log da sessão](../logs/2026-12-09-base-analitica-2013-2023.md).

## 1. Conservação monetária e integridade das chaves

- **`base_municipio_ano.csv`:** `8.492` linhas (`772 municípios × 11 anos`), com zeros explícitos nos pares sem crédito localizado. Soma total de `valor_contratado_brl`: **R$ 192.763.540.506,39**. Soma das 5 colunas de finalidade: **R$ 192.763.540.506,39** (exata ao centavo).
- **`base_credito_recortes_municipio_ano.csv`:** `55.260` linhas no grão `município × ano × finalidade × porte × segmento_if`. Soma total de `valor_contratado_brl`: **R$ 192.763.540.506,39** (exata ao centavo).
- **Duplicidades e erros de chave em todos os 11 anos:** `0` chaves duplicadas na operação, `0` valores ausentes ou inválidos, `0` divergências entre `CD_ESTADO` e UF do código IBGE, e **`R$ 0,00` de excesso em junção bruta** (relação `0..1` confirmada no complemento de `2013` a `2023`).
- **Manifesto de origem:** registrado em `data/processed/manifesto_sicor.json` com URL, tamanho em bytes, `Last-Modified` e `SHA-256` dos 16 arquivos usados (`11` anuais, `1` complemento e `4` domínios).

## 2. Cobertura anual do Sicor (2013–2023)

| Ano | Ordens Brasil | Valor Brasil (R$) | % sem comp. (Brasil) | Valor 9 UFs (R$) | % sem comp. (9 UFs) | Mun. Amz. c/ créd. | Ordens Amz. Legal | Contratos Amz. Legal | Valor Amz. Legal (R$) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2013 | 2.804.700 | 139.385.985.532,04 | 46,11% | 19.391.227.388,06 | 37,68% | 766/772 | 236.092 | 153.722 | 11.952.641.255,98 |
| 2014 | 2.584.658 | 164.430.882.804,87 | 45,53% | 25.076.103.729,90 | 37,56% | 757/772 | 243.970 | 160.165 | 15.488.569.493,64 |
| 2015 | 2.330.146 | 154.138.386.259,89 | 47,50% | 22.375.120.096,93 | 36,18% | 745/772 | 197.571 | 135.211 | 14.130.493.890,82 |
| 2016 | 1.578.023 | 117.908.469.533,32 | 49,81% | 16.542.635.478,65 | 39,98% | 720/772 | 118.538 | 89.398 | 9.802.085.982,08 |
| 2017 | 2.109.583 | 167.034.153.370,91 | 51,68% | 27.062.958.176,35 | 43,36% | 729/772 | 163.305 | 125.002 | 15.119.069.118,16 |
| 2018 | 2.033.343 | 180.895.889.425,68 | 54,49% | 32.025.464.700,85 | 46,74% | 735/772 | 162.863 | 122.986 | 16.826.172.580,34 |
| 2019 | 1.860.969 | 178.967.484.746,59 | 60,61% | 33.061.943.138,88 | 52,78% | 729/772 | 136.202 | 99.971 | 15.348.658.465,98 |
| 2020 | 1.924.962 | 207.057.466.341,00 | 58,54% | 40.416.490.598,09 | 55,49% | 727/772 | 151.536 | 118.999 | 17.658.033.393,20 |
| 2021 | 1.989.546 | 295.212.141.252,01 | 63,68% | 63.129.362.999,99 | 61,66% | 735/772 | 160.964 | 131.902 | 23.828.505.557,20 |
| 2022 | 1.991.445 | 363.010.459.049,27 | 64,87% | 77.250.192.369,62 | 66,43% | 746/772 | 152.463 | 130.402 | 25.302.486.175,50 |
| 2023 | 2.129.478 | 406.621.344.339,05 | 66,65% | 89.405.937.121,99 | 68,46% | 750/772 | 155.640 | 126.682 | 27.306.824.593,49 |

## 3. Completude histórica e categorias especiais (Amazônia Legal)

- **Finalidade e segmento de IF:** preenchimento de **100%** em todos os 11 anos na Amazônia Legal (`0` códigos ausentes, `0` não mapeados e `0` CNPJs sem segmento).
- **Porte histórico (`5555`, `7777`, `8888`) preservado explicitamente:**
  - `5555` (“Todas Categorias de Produtores Rurais”): apenas em `2013` (`113` ordens, **R$ 982.150,16**).
  - `7777` (“Repasse a Cooperativa Singular de Crédito”): `2014` (`11` ordens, R$ 15.861.600,00), `2015` (`1` ordem, R$ 2.000.000,00), `2016` (`2` ordens, R$ 4.700.000,00) e `2017` (`1` ordem, R$ 2.400.000,00).
  - `8888` (“Repasse a Cooperativa Central de Crédito”): `2013` (`233` ordens, R$ 45.457.243,75), `2014` (`652` ordens, R$ 127.608.970,25) e `2015` (`382` ordens, R$ 103.847.082,23).
  - De `2018` a `2023`, 100% das ordens localizadas ficaram apenas em `2222`, `3333` e `4444`.
- **Contratos em múltiplos recortes:** ocorrem em todos os anos (ex.: contratos em >1 município variaram de `42` em 2013 a `569` em 2021 e `365` em 2023; em >1 finalidade, de `0` em 2021 a `123` em 2013 e `3` em 2023).

## 4. Municípios expostos e sensibilidade (772 vs. 751 municípios)

No acumulado **2013–2023**, os **772** municípios somaram **R$ 192.763.540.506,39** e os **751** integralmente incluídos somaram **R$ 190.968.978.488,54** (`99,07%` do valor; os 21 parciais somaram R$ 1,79 bilhão).

| Critério de exposição | Parcela exposta 2013–2023 (772 mun.) | Parcela exposta 2013–2023 (751 mun.) | Diferença (751 − 772) |
| --- | ---: | ---: | ---: |
| **Principal:** `t-3..t-1 ≥ 1,0 km²` (`exposto_3a_1km2`) | **97,08%** | **97,06%** | -0,02 p.p. |
| **Sensibilidade limiar:** `t-3..t-1 ≥ 10,0 km²` (`exposto_3a_10km2`) | **83,76%** | **83,64%** | -0,12 p.p. |
| **Sensibilidade janela:** `ano t ≥ 1,0 km²` (`exposto_ano_t_1km2`) | **92,08%** | **92,01%** | -0,07 p.p. |
| **Sensibilidade janela + limiar:** `ano t ≥ 10,0 km²` (`exposto_ano_t_10km2`) | **59,92%** | **59,79%** | -0,13 p.p. |

### Série anual de municípios expostos (de 772) e parcela do valor contratado

| Ano | `3a ≥ 1 km²` (mun. / %) | `3a ≥ 10 km²` (mun. / %) | `ano t ≥ 1 km²` (mun. / %) | `ano t ≥ 10 km²` (mun. / %) |
| --- | :---: | :---: | :---: | :---: |
| 2013 | 662 / 97,01% | 434 / 83,86% | 526 / 90,70% | 280 / 66,73% |
| 2014 | 643 / 96,64% | 409 / 82,73% | 543 / 92,24% | 260 / 58,53% |
| 2015 | 631 / 96,98% | 404 / 82,73% | 531 / 93,77% | 279 / 63,03% |
| 2016 | 642 / 97,62% | 416 / 84,44% | 533 / 93,03% | 248 / 55,57% |
| 2017 | 643 / 97,48% | 413 / 85,49% | 553 / 93,80% | 256 / 59,55% |
| 2018 | 645 / 97,29% | 411 / 85,69% | 514 / 89,92% | 256 / 55,04% |
| 2019 | 637 / 96,93% | 405 / 81,93% | 550 / 93,83% | 277 / 59,19% |
| 2020 | 640 / 96,64% | 414 / 80,91% | 559 / 91,58% | 271 / 57,43% |
| 2021 | 640 / 96,97% | 429 / 84,04% | 563 / 93,40% | 295 / 62,26% |
| 2022 | 650 / 97,43% | 433 / 84,82% | 527 / 91,28% | 282 / 60,18% |
| 2023 | 642 / 97,03% | 432 / 84,06% | 536 / 90,66% | 263 / 60,62% |
