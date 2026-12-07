# Backlog da entrega

Prazo externo: **10/12/2026, às 12h, horário de Brasília**. As prioridades indicam dependências e importância para a entrega.

| ID | Pri. | Estado | Tarefa e critério de conclusão |
| --- | --- | --- | --- |
| T00 | P0 | Concluída | Extrair requisitos, inicializar Git, documentar continuidade e preparar o índice para revisão humana. |
| T01 | P0 | Pendente | Completar a fase A. Versionar inventário de tabelas, esquemas, metodologia, transformações, cobertura anunciada, volume e particionamento em `docs/schemas/`. Verificar acesso e custo de metadados BigQuery. |
| T02 | P0 | Pendente | Executar a fase B após T01. Obter amostras públicas pequenas com origem, filtro, anos, categorias, método e tamanho registrados. Comparar tipos, chaves e granularidade das versões candidatas. |
| T03 | P0 | Pendente | Executar a fase C após T02. Versionar consultas em `sql/exploration/`, métricas em `docs/profiling/` e comparar originais e tratadas por cobertura, mapeamentos e reconciliação monetária. |
| T04 | P0 | Bloqueada por T01–T03 e aprovação | Propor ADRs sobre fontes, universo, chaves, porte, instituição e exposição principal/alternativa. Comparar etapas locais e remotas com volumes e estimativas verificados. Registrar a aprovação aplicável e declarar o ambiente escolhido. |
| T05 | P0 | Bloqueada por T04 | Automatizar aquisição e geração da base município-ano com valor, contratos, finalidade e desmatamento, preservando recortes de porte e instituição. Rodar testes de chaves, totais, categorias e cobertura. |
| T06 | P0 | Bloqueada por T05 | Calcular parcelas, série anual e recortes, executar sensibilidade, confrontar com a CPI e documentar achados, universo, dicionário e limitações. |
| T07 | P0 | Bloqueada por T05–T06 | Publicar painel com mapa, filtros por município, ano, finalidade, porte e instituição e nota analítica de até duas páginas. Verificar o link público e a atualização automatizada. |
| T08 | P0 | Bloqueada por T06–T07 | Preparar `apresentacao.pdf` e ensaiar a arguição. Verificar limite de slides, diagrama, capturas, link, resultados, comparação com a CPI e ambiente para a demonstração de código. |
| T09 | P0 | Pendente | Revisar com o candidato as limitações escritas por ele e o uso de IA. Reproduzir do zero, registrar duração e saídas, revisar material público, publicar o repositório e enviar seu link dentro do prazo. |
| T10 | P2 | Opcional | Aprofundar fonte de recurso, Proagro, concentração ou glebas somente após assegurar os entregáveis centrais. |

A confirmação do cadastro do projeto BigQuery, da franquia disponível e do orçamento é necessária antes das consultas. Se uma operação puder gerar cobrança, aguarde autorização humana. A investigação documental pública pode seguir enquanto isso.
