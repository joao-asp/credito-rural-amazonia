# 08/12/2026 — Primeira classificação de exposição em Roraima

Usamos `curl` no WFS para obter os incrementos florestais de Roraima. O serviço devolveu 2.470 feições em 2020, 1.984 em 2021 e 3.346 em 2022, somando 7.496.590 bytes. O shapefile não florestal já estava localmente e forneceu 907, 917 e 1.648 feições estaduais nos mesmos anos, respectivamente. [Fontes, filtros e execução](../profiling/prodes-exposicao-2023.md#reprodução).

Rodamos `python3 -B -m src.exploration.prodes_exposicao_rr` com a malha do IBGE 2022 e repetimos o cálculo em outra saída. O [script](../../src/exploration/prodes_exposicao_rr.py) gerou 15 linhas para 2023. Conferimos chaves únicas, janela, área de união, os rótulos no limiar de 1 km² e confirmação de Normandia como única mudança. `cmp` confirmou a saída idêntica entre execuções. O CSV gerado fica em `data/processed/prodes_exposicao_rr_2023.csv` e está fora do Git.

Atualizamos a [metodologia](../metodologia.md), a [investigação de Roraima](../profiling/prodes-roraima.md), [STATE](../../.agents/STATE.md), [TASKS](../../.agents/TASKS.md), [HANDOFF](../../.agents/HANDOFF.md) e o [uso de IA](../../USO_DE_IA.md). A classificação usa a área mapeada, com cobertura municipal efetiva e regra definitiva ainda em avaliação. A junção ao Sicor continua pendente.
