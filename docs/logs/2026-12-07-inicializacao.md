# 07/12/2026 — Inicialização do repositório

- **Responsáveis.** João Augusto de Souza Paranhos, candidato. Codex, assistente nesta sessão.
- **Escopo.** Leitura e renderização das cinco páginas do enunciado, extração dos requisitos da trilha Engenharia e consulta documental inicial. Estrutura e índice Git preparados para revisão.
- **Arquivos.** Criados `AGENTS.md`, `README.md`, `USO_DE_IA.md`, `.gitignore`, os quatro registros em `.agents/`, `docs/{fontes,metodologia,dicionario,limitacoes}.md`, o [modelo de ADR](../adr/TEMPLATE.md) e a [proposta inicial de processamento](../adr/0001-processamento-local-e-remoto.md), este log e marcadores das pastas. O original foi destinado a `references/`, fora do índice.
- **Comandos.** Inspeção com `ls`, `rg` e `git status`. A tentativa de extração em Swift retornou código 69 por exigência de licença do Xcode. Extração com `pypdf` e renderização com `pdftoppm`. Inicialização com `git init -b main`, inclusão explícita de arquivos com `git add` e inspeção com `git status`, `git diff --cached --check`, `git check-ignore`, `git ls-files` e `shasum -a 256`.
- **Serviços consultados.** Páginas públicas do BCB, INPE, IBGE, Base dos Dados, CPI e documentação do BigQuery. Nenhuma consulta a tabelas, download integral ou operação potencialmente paga.
- **Verificações.** O PDF foi identificado antes da movimentação pelo SHA-256 `034ab2e71aa5a83a4734878cab8df1b1f80dc836da60d8dfce3b607f5a9f913f`. A verificação do índice abrange exclusão do enunciado e de caminhos exemplares privados, além da possibilidade de versionar `apresentacao.pdf`. Sem testes de aplicação ou de dados nesta etapa de documentação.
- **Revisão pendente.** Conferir os arquivos preparados antes do primeiro commit. Universo, exposição, regra de junção e divisão de processamento aguardam a investigação. O próximo passo e os critérios estão em `.agents/HANDOFF.md` e `.agents/TASKS.md`.

[Metodologia do case](../metodologia.md) · [Triagem posterior das fontes](2026-12-07-triagem-fontes.md).
