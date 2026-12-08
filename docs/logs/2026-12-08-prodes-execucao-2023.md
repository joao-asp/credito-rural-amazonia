# 08/12/2026 — Comparação integral do Prodes de 2023

Executamos o [script](../../src/exploration/prodes_integral.py) com `python3 -B -m src.exploration.prodes_integral --municipio 2102309 5100805 2109106 2109205 --saida data/processed/prodes_integral_piloto` e, depois, com `python3 -B -m src.exploration.prodes_integral --anos 2023`. O piloto levou 27,6 segundos. A execução integral levou 10 min 21 s no macOS, usando o GeoTIFF nacional de 20/10/2026, a malha do IBGE de 2022 e os CSVs do Prodes Digital da edição de 2023.

Foram 772 resultados, com 626 dentro da tolerância, 127 discrepâncias e 19 pendências de cobertura. Conferimos a igualdade dos códigos com a lista do IBGE, a unicidade por município e ano, os limites de tolerância, a classificação e a ordenação das três saídas, e a coincidência dos quatro controles com o piloto. `python3 -B -m unittest discover -s tests -v` passou. [Resultados e interpretação](../profiling/prodes-integral.md#resultado-dos-772-municípios-em-2023).

Os CSVs locais em `data/processed/prodes_integral/` estão fora do Git:

| Arquivo | SHA-256 |
| --- | --- |
| `prodes_integral.csv` | `d94d733782a80a34d3d0fad3ac66f1908d2a522d708fc9de5057eb41dac91d6e` |
| `prodes_integral_discrepancias.csv` | `e955c74e3f319acca4f16272d1abea4d1be55cfe755193b57bb47a937fd15907` |
| `prodes_integral_pendencias.csv` | `b3b2cbe1f55691648e62e6ff9d0aed559ba8c30f082e4255daa27a9a87ac1ffd` |

Atualizamos a [metodologia](../metodologia.md), o [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md), a [triagem anterior](../profiling/prodes-amostra-2023.md), [STATE](../../.agents/STATE.md), [TASKS](../../.agents/TASKS.md), [HANDOFF](../../.agents/HANDOFF.md) e o [uso de IA](../../USO_DE_IA.md). A série histórica e a decisão sobre a fonte e as regras de cobertura seguem abertas.
