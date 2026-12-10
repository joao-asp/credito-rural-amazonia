# 09/12/2026 — Cobertura municipal do Sicor 2023 e piloto de Roraima

- **Responsáveis.** João Augusto de Souza Paranhos, candidato (aprovou a Rota B — BCB local). Antigravity, assistente nesta sessão.
- **Ponto de partida.** Commit `9e500db` em `main` com árvore limpa.
- **Acesso efetivo.**
  - Download retomável com `curl --continue-at -` para `data/raw/sicor/` (fora do Git) apenas de `SICOR_OPERACAO_BASICA_ESTADO_2023.gz` (`64.966.767` bytes, `Last-Modified: Wed, 09 Dec 2026 14:11:34 GMT`) e `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz` (`456.550.971` bytes, `Last-Modified: Wed, 09 Dec 2026 14:11:09 GMT`), com `SHA-256` registrados em [docs/profiling/sicor-2023.md](../profiling/sicor-2023.md#reprodução-e-identificadores-dos-arquivos).
  - Nenhum arquivo de 2013–2022 foi baixado e `pipeline.py` não foi alterado.
- **Arquivos criados ou modificados.**
  - Criados [src/exploration/sicor_cobertura_2023.py](../../src/exploration/sicor_cobertura_2023.py), [tests/test_sicor_cobertura_2023.py](../../tests/test_sicor_cobertura_2023.py), [docs/profiling/sicor-2023.md](../profiling/sicor-2023.md) e este log.
  - Atualizados [docs/profiling/sicor.md](../profiling/sicor.md), [docs/metodologia.md](../metodologia.md), [docs/limitacoes.md](../limitacoes.md), [USO_DE_IA.md](../../USO_DE_IA.md), [.agents/STATE.md](../../.agents/STATE.md), [.agents/TASKS.md](../../.agents/TASKS.md) e [.agents/HANDOFF.md](../../.agents/HANDOFF.md).
  - Saídas gravadas fora do Git em `data/processed/sicor_2023/`.
- **Comandos e verificações.**
  - `python3 -m unittest discover -s tests -v`: todos os `4` testes aprovados (incluindo o novo teste sintético do Sicor 2023).
  - `/usr/bin/time -p python3 -B -m src.exploration.sicor_cobertura_2023`: executado integralmente sobre os arquivos reais em `107,95 s`.
  - Verificação de links relativos e `git diff --check` antes do commit.
- **Decisões pendentes para aprovação humana.**
  - Definir o **universo de crédito / denominador da exposição** diante dos `68,46%` do valor nas 9 UFs da Amazônia Legal sem correspondência no complemento municipal em 2023.
  - Aprovar a regra de contagem de contratos multi-recorte (`365` em >1 município e `3` em >1 finalidade na Amazônia Legal em 2023) e o tratamento de porte agregado (`5555`/`7777`/`8888`) para 2013–2022.
  - Autorizar o download dos arquivos anuais de 2013–2022 (~533 MB) e a implementação no `pipeline.py` após aprovar as definições.

[Diagnóstico de 2023](../profiling/sicor-2023.md) · [Limitações](../limitacoes.md) · [Metodologia](../metodologia.md).
