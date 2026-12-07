# Crédito rural e desmatamento na Amazônia Legal

Case final para Estagiário de Pesquisa e Tecnologia da Impacta Finanças Sustentáveis, trilha Engenharia. Candidato: João Augusto de Souza Paranhos. Prazo informado pelo candidato: **10/12/2026, às 12h, horário de Brasília**.

Qual parcela do crédito rural contratado na Amazônia Legal entre 2013 e 2023 foi destinada a municípios com desmatamento recente? Como a exposição evoluiu no tempo e variou por finalidade do crédito, porte do produtor e tipo de instituição financeira? O estudo mede exposição municipal de forma descritiva.

## Entregas do enunciado

| Entrega | Critério |
| --- | --- |
| Base analítica (p. 2) | Município e ano, de 2013 a 2023, com valor contratado, número de contratos, ao menos a desagregação por finalidade e desmatamento anual. Código reproduzível da fonte ao arquivo final. |
| Análise (p. 2) | Justificar o universo de crédito e a janela e o limiar de desmatamento recente. Medir a exposição, a evolução e os recortes pedidos, fazer pelo menos uma análise de sensibilidade e confrontar com a referência de 36% da CPI. |
| Painel publicado (p. 3) | Link acessível com mapa e exploração por município, ano, finalidade, porte e instituição. Incluir aba ou nota analítica de até duas páginas e automatizar do download ou consulta até a atualização do painel. |
| Repositório público no GitHub (p. 4) | README com requisitos, ordem, tempo aproximado e localização dos resultados. Ambiente declarado, código sem credenciais, histórico real e incremental, dicionário, registro de IA, limitações escritas pelo candidato e link do painel. Enviar o link dentro do prazo. Commits posteriores ao prazo ficam fora da avaliação. |
| `apresentacao.pdf` na raiz (pp. 4–5) | Até 15 slides sem contar anexos, inteligíveis sem a fala. Incluir pergunta, universo, exposição, gráficos, comparação com a CPI, limitações, diagrama de fontes e atualização, capturas mostrando o percurso no painel e link publicado. A apresentação é uma entrega separada do painel. |
| Arguição (pp. 4–5) | Sessão de 60 minutos: apresentação de 20 minutos (até 5 para demonstração do painel), 10 minutos para explicar e eventualmente alterar código ao vivo, 30 minutos de perguntas. Levar o repositório aberto e o ambiente pronto. |

Fonte normativa: *Case final — Crédito rural e desmatamento na Amazônia Legal*, Impacta Finanças Sustentáveis, 2026. O calendário do PDF conta oito dias corridos da comunicação da trilha, até 12h de Brasília. A escolha é comunicada em até 48 horas após receber o case. A data absoluta acima veio do candidato.

## Estado e execução

O repositório contém a estrutura, documentação de partida e backlog. O ambiente principal previsto é macOS com Apple Silicon. A declaração de dependências, os comandos de reprodução, os tempos medidos e os caminhos dos artefatos finais entram após a investigação e a escolha do ambiente de execução.

A ordem prevista é inventariar as fontes, inspecionar amostras, fazer profiling, aprovar as decisões metodológicas, construir a base, calcular os resultados, publicar o painel e preparar a apresentação.

| Caminho | Conteúdo |
| --- | --- |
| `AGENTS.md`, `.agents/`, `USO_DE_IA.md` | Protocolo, continuidade, backlog e transparência. |
| `docs/` | Fontes, metodologia, dicionário, limitações, ADRs, esquemas, profiling e logs. |
| `references/`, `data/` | Enunciado local, dados locais e futuras amostras. |
| `sql/`, `src/`, `tests/`, `app/` | Consultas, código de dados, testes e painel. |

Consulte a [metodologia e as decisões do case](docs/metodologia.md) para navegar das escolhas às evidências e aos scripts. Próximo passo em [.agents/HANDOFF.md](.agents/HANDOFF.md).
