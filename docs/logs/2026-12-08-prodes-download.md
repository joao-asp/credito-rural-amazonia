# 08/12/2026 — Transferência do Prodes Brasil

Iniciamos com `curl --continue-at -` o download do ZIP do INPE para `data/raw/prodes/brasil/`. A tentativa em múltiplas conexões recebeu respostas HTTP 503 e timeouts. Retomamos em conexão única com o trecho inicial preservado. Na última verificação, o arquivo permanecia parcial.

A rotina verifica o tamanho do ZIP, usa `unzip` para validar e extrair o GeoTIFF, compara a legenda com a cópia conferida e abre o raster com `rasterio` após a extração. Esses passos ficam pendentes até a transferência terminar. Os arquivos de dados estão fora do Git. [Guia de download e execução](../profiling/prodes-integral.md#execução).

Atualizamos o [estado](../../.agents/STATE.md), o [backlog](../../.agents/TASKS.md), a [continuidade](../../.agents/HANDOFF.md) e o [uso de IA](../../USO_DE_IA.md).
