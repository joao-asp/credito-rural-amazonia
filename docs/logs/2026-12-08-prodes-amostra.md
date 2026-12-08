# 08/12/2026 — Amostra aleatória do Prodes Brasil

Consultamos o catálogo do INPE e usamos `curl` para obter apenas os cabeçalhos e os 65.536 bytes finais do ZIP nacional. A tentativa com WCS devolveu erro de limite de leitura. Obtivemos imagens WMS em duas resoluções e as malhas do IBGE dos municípios selecionados. [Fontes, critérios e resultados](../profiling/prodes-amostra-2023.md).

Executamos o [script de amostragem](../../src/exploration/prodes_amostra.py) e repetimos a execução usando o mesmo cache. `cmp` confirmou que as duas planilhas ficaram idênticas entre as rodadas. Os 13 códigos são únicos e as três discrepâncias saíram em ordem de diferença absoluta. A diferença do controle de Buriti Bravo para a medida vetorial ficou abaixo de 0,1 km². A lista de área territorial acima de 5% foi extraída da comparação anterior dos 772 códigos. As entradas e as três planilhas estão fora do Git.

Atualizamos a [metodologia](../metodologia.md), o [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md), o [diagnóstico por bioma](../profiling/prodes-biomas-2023.md), [STATE](../../.agents/STATE.md), [TASKS](../../.agents/TASKS.md), [HANDOFF](../../.agents/HANDOFF.md) e o [uso de IA](../../USO_DE_IA.md). A adoção de uma fonte para a base e a tolerância definitiva seguem para revisão humana.
