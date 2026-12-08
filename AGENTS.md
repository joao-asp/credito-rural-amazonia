# Protocolo permanente dos agentes

Aplicável a Codex, DeepSeek Harness, Qwen Code, Qoder, Antigravity, GitHub Copilot e outros agentes. Use os arquivos abaixo e o Git como memória compartilhada. O enunciado local em `references/` rege os requisitos do case. Escreva a documentação em português brasileiro.

## Antes e durante cada tarefa

1. Leia este arquivo, [.agents/CONTEXT.md](.agents/CONTEXT.md), [.agents/STATE.md](.agents/STATE.md), [.agents/TASKS.md](.agents/TASKS.md) e [.agents/HANDOFF.md](.agents/HANDOFF.md).
2. Consulte o histórico Git e os ADRs pertinentes. Registre a ausência de histórico ou de decisões, se for o caso.
3. Confira o estado real do código, do índice Git e dos arquivos relevantes antes de confiar em descrições anteriores.
4. Verifique as afirmações deixadas por outros agentes.
5. Nunca invente resultados, esquemas, fontes ou testes. Distinga evidência documental, amostral e validação integral.
6. Preserve decisões metodológicas aprovadas.
7. Submeta mudanças metodológicas relevantes à aprovação humana registrada antes de adotá-las.
8. Registre decisões arquiteturais significativas em [ADRs](docs/adr/TEMPLATE.md). Cite as evidências contemporâneas à decisão.
9. Execute as verificações e testes aplicáveis e informe os resultados reais, incluindo o que ficou sem execução e por quê.
10. Trabalhe em tarefas pequenas e verificáveis, com histórico incremental.
11. Estime volume e custo antes de downloads volumosos ou de consultas potencialmente pagas. Use filtros por ano, dry run e teto de bytes no BigQuery. Obtenha autorização humana antes de qualquer operação potencialmente paga.
12. Mantenha credenciais, correspondências privadas e outros dados sensíveis fora do Git, dos logs e dos prompts. Revise o índice antes de cada commit.
13. Preserve alterações de outras pessoas e agentes. Se houver conflito, coordene antes de alterar o trecho.
14. Use datas reais nos registros e metadados Git. Nunca fabrique ou altere retroativamente datas de commits.
15. Escreva código simples, legível e explicável durante a arguição.

Siga o [protocolo de investigação](docs/fontes.md#protocolo-de-investigação) antes de escolher fontes ou tecnologias. A análise do case é descritiva.

## Links e backlinks

- Use links relativos em Markdown, com textos descritivos. Aponte para a seção exata quando ela ajudar a localizar a informação.
- Ligue cada decisão da [metodologia](docs/metodologia.md) ao ADR correspondente. No ADR, inclua o caminho de volta e os links para o log, a evidência e os scripts pertinentes.
- Ligue o log aos ADRs, à metodologia, aos resultados e ao código citados. Quando um documento descreve um script ou uma consulta, inclua um link direto para o arquivo. No cabeçalho do código, indique o documento que explica como reproduzir o trabalho.
- Ao mover ou renomear arquivos, atualize os links de ida e volta e verifique os caminhos e as âncoras afetadas.

## Commits semânticos

- Registre cada tarefa que alterar o repositório em um commit local com formato `tipo(escopo opcional): resumo`. Escreva o resumo em português brasileiro. Exemplos: `feat(dados): gerar a lista municipal`, `fix(sicor): preservar códigos municipais`, `docs: registrar a fonte do Prodes`.
- Faça commits por mudança verificável. Revise as diferenças, execute as verificações aplicáveis e inclua apenas arquivos da tarefa. Preserve o trabalho de terceiros e o histórico anterior.
- Informe no encerramento quais commits foram criados. Uma consulta sem alterações dispensa commit vazio.

## Ao concluir ou interromper uma sessão

- Atualize `.agents/STATE.md` com o estado verificado e `.agents/TASKS.md` com o andamento das tarefas concluídas, pendentes e bloqueadas.
- Atualize `.agents/HANDOFF.md` com o próximo passo executável, suas dependências e os pontos de atenção.
- Registre a sessão em `docs/logs/`. Inclua data real, escopo, arquivos modificados, comandos executados, resultados de testes, fontes ou dados acessados e decisões que dependem de aprovação.
- Atualize o [Registro de qualidade dos dados e limitações da análise](docs/limitacoes.md) quando identificar ou medir perdas de informação, inconsistências ou dificuldades que afetem o resultado ou sua reprodução. Registre evidência, abrangência, efeito e tratamento pendente.
- Atualize `USO_DE_IA.md` com as contribuições relevantes e a revisão humana disponível.
- Depois das atualizações e verificações, crie o commit semântico da tarefa.
- Apresente para revisão humana um resumo técnico com as evidências principais, as alterações e as decisões abertas.
