# 08/12/2026 — Transferência do Prodes Brasil

Iniciamos com `curl --continue-at -` o download do ZIP do INPE para `data/raw/prodes/brasil/`. A tentativa em múltiplas conexões recebeu respostas HTTP 503 e timeouts. Retomamos em conexão única com o trecho inicial preservado. Após mais uma interrupção da conexão, a retomada completou o ZIP de 2.029.472.619 bytes.

O `unzip` verificou e extraiu o GeoTIFF de 2.777.727.489 bytes. `cmp` confirmou a legenda e `rasterio` abriu o arquivo e leu um pixel. O raster tem 501.504 × 433.563 pixels, CRS EPSG:4674 e NoData 255. O cálculo municipal não foi iniciado neste teste de aquisição. Os arquivos de dados estão fora do Git. [Guia de download e execução](../profiling/prodes-integral.md#execução).

Atualizamos o [estado](../../.agents/STATE.md), o [backlog](../../.agents/TASKS.md), a [continuidade](../../.agents/HANDOFF.md) e o [uso de IA](../../USO_DE_IA.md).

SHA-256 do ZIP: `678fd61946d4bf304862caff1bd356847ba439e88080826b931913daa1f82bc4`. SHA-256 do TIFF: `9f2f1744819cd6464f603bd4b0fd9b8ddac60b81415756646a5906d3fa52d832`.
