# 07/12/2026 — Links e backlinks do case

A pedido de João Augusto de Souza Paranhos, Codex adicionou links relativos entre a [metodologia](../metodologia.md), os ADRs de [processamento](../adr/0001-processamento-local-e-remoto.md) e [recorte municipal](../adr/0002-lista-municipal-amazonia-legal.md), e os registros de [inicialização](2026-12-07-inicializacao.md), [triagem](2026-12-07-triagem-fontes.md), [IBGE](2026-12-07-ibge.md), [Sicor](2026-12-07-sicor.md) e [organização do histórico](2026-12-07-commits.md).

O [script de comparação do IBGE](../../src/exploration/ibge_municipios.py), o [script de amostragem do Sicor](../../src/exploration/sicor_amostras.py) e a [consulta de cobertura municipal](../../sql/exploration/sicor_cobertura_municipal.sql) agora apontam para a documentação correspondente em seus cabeçalhos. O padrão ficou no [protocolo dos agentes](../../AGENTS.md#links-e-backlinks) e no [modelo de ADR](../adr/TEMPLATE.md). Também foram atualizados o README, o esquema e o diagnóstico do Sicor, o registro de IA e os arquivos de continuidade.

**Verificações.** Foram executados `git status --short`, `git diff --check`, a conferência de caminhos e âncoras locais com Python e a opção `--help` dos scripts Python. A sessão tratou da navegação documental. Nenhuma consulta remota ou decisão metodológica nova foi necessária.
