# 07/12/2026 — Primeira etapa da pipeline de dados

A pedido de João Augusto de Souza Paranhos, Codex registrou [commits semânticos](../../AGENTS.md#commits-semânticos) e implementou o primeiro passo da [pipeline central](../../pipeline.py). O comando baixa a planilha de referência do IBGE, verifica seu SHA-256 e gera o CSV de 772 municípios, com 21 inclusões parciais no Maranhão. A geração segue o [ADR-0002](../adr/0002-lista-municipal-amazonia-legal.md). O arquivo bruto e o resultado ficam fora do Git.

**Verificações.** `python3 pipeline.py` e `python3 pipeline.py --dados <pasta>` executados no macOS, incluindo uma pasta com espaços e acento. O reprocessamento usa a fonte local, e um arquivo de origem divergente é rejeitado. A etapa offline executada no Linux em `python:3.11-slim` produziu o mesmo CSV, byte a byte. O Windows tem comando documentado, com execução por verificar. `git diff --check`, links locais e exclusão dos dados foram conferidos.

O [README](../../README.md#reprodução) descreve requisitos e saídas. Atualizados o [backlog](../../.agents/TASKS.md#próximas-entregas), os arquivos de continuidade e o [registro de IA](../../USO_DE_IA.md). O próximo conjunto a investigar é o Prodes de 2023.
