# 09/12/2026 — Viés de cobertura 2023 e registro dos ADRs metodológicos

- **Responsáveis.** João Augusto de Souza Paranhos, candidato (aprovou as definições de crédito e exposição). Antigravity, assistente nesta sessão.
- **Ponto de partida.** Commit `b59e56e` em `main`.
- **Acesso efetivo.**
  - Download de `FonteRecursos.csv` (`https://www.bcb.gov.br/htms/sicor/FonteRecursos.csv`, `3.413` bytes, `Last-Modified: Mon, 07 Dec 2026 23:30:29 GMT`, `SHA-256`: `d39150b620deca1415d545610cba174ac31cdf9ea006e64b9fb89f1c0fb7c124`) para `data/raw/sicor/dominios/`.
  - Re-execução do diagnóstico de 2023 com `src/exploration/sicor_cobertura_2023.py` para medir o `% sem complemento` nas 9 UFs da Amazônia Legal por porte e segmento de IF.
  - Verificação da completude de `incremento2010`–`incremento2023` nos 6 CSVs do Prodes Digital (`data/raw/prodes/2023/`).
- **Arquivos criados ou modificados.**
  - Atualizados [docs/adr/0001-processamento-local-e-remoto.md](../adr/0001-processamento-local-e-remoto.md), [docs/profiling/sicor-2023.md](../profiling/sicor-2023.md), [docs/limitacoes.md](../limitacoes.md), [docs/metodologia.md](../metodologia.md), [src/exploration/sicor_cobertura_2023.py](../../src/exploration/sicor_cobertura_2023.py), [tests/test_sicor_cobertura_2023.py](../../tests/test_sicor_cobertura_2023.py) e [.agents/TASKS.md](../../.agents/TASKS.md).
  - Criados [docs/adr/0004-fonte-universo-e-chaves-sicor.md](../adr/0004-fonte-universo-e-chaves-sicor.md), [docs/adr/0005-definicao-exposicao-desmatamento.md](../adr/0005-definicao-exposicao-desmatamento.md) e este log.
- **Comandos e verificações.**
  - `python3 -m unittest discover -s tests -v`: 4 testes aprovados.
  - `python3 -B -m src.exploration.sicor_cobertura_2023`: executado em `1m40s` sobre os arquivos de 2023.
  - Verificação de links relativos e `git diff --check`.
- **Próximo passo.** Integrar `2013–2023` em `pipeline.py` (Fase B) após baixar os arquivos de 2013–2022.
