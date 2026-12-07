# 07/12/2026 — Conferência da tabela do Prodes na Base dos Dados

João Augusto de Souza Paranhos indicou a [tabela município–bioma](https://basedosdados.org/dataset/e5c87240-ecce-4856-97c5-e6b84984bf42?table=d7a76d45-c363-4494-826d-1580e997ebf0). Codex conferiu catálogo, esquema e código de tratamento. A coluna publicada se chama `desmatado`. O tratamento público usa uma soma posicional e sua reprodução no layout atual do original não fornece um incremento anual isolado.

Os CSVs do Prodes Digital em 2023 apresentaram os incrementos anuais e cobriram os 772 códigos da referência do IBGE. O [diagnóstico](../profiling/prodes-digital.md) registra fontes, hashes, reprodução, evidências sobre os limites e a proposta de usar o original. Compare com a [primeira sessão sobre o TerraBrasilis](2026-12-07-prodes-painel.md).

**Verificações.** Usados `curl` com limite de tamanho, `gh api`, leitura do código público no GitHub, Python para conferir colunas, cobertura, valores e chaves, `git check-ignore` e `git diff --check`. Os arquivos brutos foram mantidos fora do Git. A pipeline central continua na etapa do IBGE, e a escolha definitiva da medida e do perímetro aguarda revisão.
