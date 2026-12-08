# 08/12/2026 — Script integral de discrepâncias do Prodes

Consultamos o ZIP oficial com `curl` por intervalos para conferir o cabeçalho de oito bits, a grade SIRGAS 2000 e a classe `d2023 = 23` no QML. Baixamos a malha IBGE de 2022 (cerca de 53 MB) e conferimos 772 códigos correspondentes à referência e 8.492 pares disponíveis nos CSVs para 2013–2023. Os insumos ficaram em `data/raw/`, ignorado pelo Git.

Executamos `python -m unittest discover -s tests -v` para verificar discrepâncias, zeros, lacunas e blocos. O [script](../../src/exploration/prodes_integral.py) rodou duas vezes sobre a malha real e um raster sintético. `cmp` confirmou três CSVs idênticos entre as rodadas, com 772 linhas de dados na saída principal. Os resultados sintéticos ficaram em diretório temporário. A execução com o GeoTIFF nacional completo fica em aberto.

Atualizamos a [reprodução](../profiling/prodes-integral.md), o [README](../../README.md#reprodução), a [metodologia](../metodologia.md), o [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md), a [triagem](../profiling/prodes-amostra-2023.md), [STATE](../../.agents/STATE.md), [TASKS](../../.agents/TASKS.md), [HANDOFF](../../.agents/HANDOFF.md) e [uso de IA](../../USO_DE_IA.md). Os parâmetros de triagem e a adoção de uma fonte para a série seguem abertos à revisão humana.
