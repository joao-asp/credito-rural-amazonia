# Backlog da entrega

Prazo externo: **10/12/2026, às 12h, horário de Brasília**. As prioridades indicam dependências e importância para a entrega.

| ID | Pri. | Estado | Tarefa e critério de conclusão |
| --- | --- | --- | --- |
| T00 | P0 | Concluída | Extrair requisitos, inicializar Git, documentar continuidade e preparar o índice para revisão humana. |
| T01 | P0 | Em andamento | Completar a fase A. Versionar inventário de tabelas, esquemas, metodologia, transformações, cobertura anunciada, volume e particionamento em `docs/schemas/`. Verificar acesso e custo de metadados BigQuery. |
| T02 | P0 | Em andamento | Executar a fase B após T01. Obter amostras públicas pequenas com origem, filtro, anos, categorias, método e tamanho registrados. Comparar tipos, chaves e granularidade das versões candidatas. |
| T03 | P0 | Em andamento | Executar a fase C após T02. Versionar consultas em `sql/exploration/`, métricas em `docs/profiling/` e comparar originais e tratadas por cobertura, mapeamentos e reconciliação monetária. |
| T04 | P0 | Concluída | Aprovados e registrados [ADR-0001](../docs/adr/0001-processamento-local-e-remoto.md), [ADR-0004](../docs/adr/0004-fonte-universo-e-chaves-sicor.md) e [ADR-0005](../docs/adr/0005-definicao-exposicao-desmatamento.md) (fonte BCB local, universo, chaves, porte, IF e exposição/sensibilidades). |
| T05 | P0 | Concluída | Automatizada a aquisição e geração da base 2013–2023 em `pipeline.py --etapa base-analitica` (`src/sicor.py`), preservando finalidade, porte (`5555`/`7777`/`8888`) e segmento de IF. Testes unitários e validação integral aprovados em [base-analitica-2013-2023.md](../docs/profiling/base-analitica-2013-2023.md). |
| T06 | P0 | Concluída | Calculadas séries anuais, recortes (finalidade, porte preservando `5555`/`7777`/`8888`, segmento IF e Top 10), sensibilidades e confronto com os 36% da CPI via [src/analise.py](../src/analise.py), 5 gráficos PNG em `docs/figuras/` e [nota analítica](../docs/nota_analitica.md). |
| T07 | P0 | Concluída | Painel HTML/JS interativo construído em `app/` (mapa dos 772 municípios, todos os filtros obrigatórios, 4 regras ADR-0005, checkbox 751 municípios ADR-0003, nota analítica e gráficos), exportado por `pipeline.py --etapa painel` ([src/painel.py](../src/painel.py)) e validado com testes unitários, Playwright local e workflow CI/CD [.github/workflows/ci-pages.yml](../.github/workflows/ci-pages.yml). |
| T08 | P0 | Concluída | `apresentacao.pdf` (`13` slides 16:9, `1,58 MB`) revisado para linguagem acessível ao público não especialista, regenerado e validado visualmente em todas as páginas; `docs/apresentacao/` mantido ignorado em `.gitignore`. |
| T09 | P0 | Em andamento | Consolidados `requirements.txt`, `README.md` (com badges e próximos passos do MVP), `docs/nota_analitica.md` / `app/data/nota_analitica.md`, `USO_DE_IA.md` revisado e `apresentacao.pdf`; `docs/logs/historico_uso_de_ia.md` removido do histórico da `main` e ignorado em `.gitignore` (preservado localmente). Conferência final de `docs/limitacoes.md` antes do envio final. Ver [log de limpeza](../docs/logs/2026-12-10-limpeza-historico-e-mvp.md). |
| T10 | P2 | Opcional | Aprofundar fonte de recurso, Proagro, concentração ou glebas somente após assegurar os entregáveis centrais. |
| T11 | P1 | Concluída | Organizar as alterações da investigação em commits temáticos com títulos e descrições em português brasileiro; preservar o conteúdo e verificar o estado final do índice e da árvore de trabalho. |
| T12 | P0 | Concluída | Preparar o repositório para avaliação internacional: incluir licença MIT, síntese em inglês no topo do README, aviso curto em inglês no dashboard e notas de continuidade; validar testes, painel e HTML sem alterar ETL ou dados. Ver [log da sessão](../docs/logs/2026-12-17-preparacao-avaliacao-internacional.md). |

A confirmação do cadastro do projeto BigQuery, da franquia disponível e do orçamento é necessária antes das consultas. Se uma operação puder gerar cobrança, aguarde autorização humana. A investigação documental pública pode seguir enquanto isso.

## Próximas entregas

| Cartão | Prioridade | Estado | Pronto quando |
| --- | --- | --- | --- |
| Confirmar incremento municipal do Prodes para 2023 | P0 | Em andamento | Uma exportação pequena do INPE mostra os campos de município, ano e km². Está documentado o perímetro da medida e como identificar zero, ausência e cobertura dos municípios parciais. Ver [triagem do Prodes](../docs/logs/2026-12-07-triagem-fontes.md). |
| Preparar a referência municipal de 2022 | P0 | Concluída | A tabela de referência tem código IBGE único, nome, UF e indicador de inclusão parcial para os 772 municípios do [ADR-0002](../docs/adr/0002-lista-municipal-amazonia-legal.md). Gerada pela [pipeline](../pipeline.py). |
| Medir localização municipal no Sicor em 2023 | P0 | Concluída | Medidos domínios, cobertura Brasil/Amazônia Legal em 2023 (5 classes + duplicação + completude) e piloto Roraima em [sicor-2023.md](../docs/profiling/sicor-2023.md) via [sicor_cobertura_2023.py](../src/exploration/sicor_cobertura_2023.py). |
| Gerar o primeiro arquivo município-ano | P0 | Concluída | Gerada a série completa `2013–2023` em `data/processed/base_municipio_ano.csv` (`8.492` linhas) e `base_credito_recortes_municipio_ano.csv` (`55.260` linhas), com conservação exata ao centavo e zeros explícitos. |
| Empacotar a extração em Docker | P1 | Concluída para o Prodes | Teste leve de pasta vazia, offline e piloto espacial validados em Linux ARM64, com os dados gravados em diretório montado. [Guia](../docs/etl.md#execução-em-uma-máquina-na-nuvem). |
| Vincular o quadro do GitHub Projects | P1 | Pendente de identificar o quadro | O quadro confirmado aponta para este repositório e os cartões espelham as prioridades e têm links para a evidência. O quadro serve para acompanhar o fluxo e o backlog versionado reúne os critérios. |

O mapa será implementado como parte de **T07**, após a validação dos dados. Os campos necessários à visualização entram nos critérios da primeira base. [Painel e mapa](../README.md#painel-e-mapa).

O quadro, quando vinculado, pode usar **A fazer → Em andamento → Em revisão → Concluído**, com prioridade P0/P1 e bloqueios registrados no cartão. [Plano de aquisição e ambiente](../README.md#aquisição-e-armazenamento).

## Sicor

| ID | Pri. | Estado | Critério |
| --- | --- | --- | --- |
| T01-SICOR | P0 | Concluída (rota BCB local) | Cabeçalhos, volumes individuais de 2013–2023 do BCB, esquema da MDCR, domínios completos e hashes de 2023 + complemento registrados. |
| T02-SICOR | P0 | Concluída | Domínios e arquivos completos de 2023 + complemento verificados pela Rota B (BCB local); MDCR descartada como fonte principal. |
| T03-SICOR | P0 | Concluída | Cobertura municipal, completude de dimensões, contratos multi-recorte, duplicação e sensibilidades medidos para toda a série 2013–2023 em [base-analitica-2013-2023.md](../docs/profiling/base-analitica-2013-2023.md). |

Em T01, a [triagem conjunta](../docs/logs/2026-12-07-triagem-fontes.md) confirmou os pontos de acesso. T02 e T03 passam a testar em paralelo o incremento anual do Prodes, a lista do IBGE e a cobertura municipal do Sicor em 2023.

- **T01-IBGE, comparação concluída.** Inventariadas seis edições temáticas e cruzados os códigos com as DTBs de 2013 e 2023. A lista de 2022 foi definida no [ADR-0002](../docs/adr/0002-lista-municipal-amazonia-legal.md). O [tratamento dos municípios parciais](../docs/adr/0003-municipios-parcialmente-incluidos.md) foi aprovado. A validação da cobertura territorial do Prodes segue em T03. [Comparação](../docs/logs/2026-12-07-ibge.md).

- **Navegação documental, concluída.** Ligados metodologia, decisões, registros e scripts. O padrão está no [AGENTS.md](../AGENTS.md#links-e-backlinks).

A [primeira conferência do Prodes](../docs/logs/2026-12-07-prodes-painel.md) confirmou a presença de dados municipais de 2023 no painel. A extração oficial por estado falhou. Ainda é necessário confirmar código, perímetro e cobertura com dados tabulares.

- **Prodes, chave e cobertura conferidas.** Os CSVs oficiais cobrem a referência municipal. Falta validar o perímetro e a agregação por bioma antes de integrar a tabela à pipeline. [Diagnóstico](../docs/profiling/prodes-digital.md).

- **Prodes, triagem territorial concluída.** A [lista de discrepâncias](../docs/profiling/prodes-perimetro.md#casos-prioritários) orienta a validação do produto e da agregação antes da junção. A validação dos incrementos segue aberta.

- **Prodes, piloto em um município parcial concluído.** O [cruzamento em Buriti Bravo](../docs/profiling/prodes-buriti-bravo.md) resolveu o caso local. Para concluir o cartão de 2023, testar um município com múltiplos biomas e os casos de discrepância persistente.

- **Prodes, checagem de biomas em 2023 concluída nas três amostras.** O [diagnóstico](../docs/profiling/prodes-biomas-2023.md) identificou diferença entre a soma tabular e a malha de referência. O cartão de 2023 passa a priorizar uma rota espacial com cobertura verificada e teste de viabilidade para 2013–2023.

- **Prodes, ampliação da amostra concluída.** A [triagem de incrementos](../docs/profiling/prodes-amostra-2023.md) sinalizou Apiacás, Presidente Dutra e Presidente Juscelino. Pendente medir os incrementos para os 772 com os valores originais do GeoTIFF e registrar os casos que excedem uma tolerância aprovada.

- **Prodes, script integral implementado e testado.** O [comando](../docs/profiling/prodes-integral.md#execução) exporta todos os resultados, discrepâncias e pendências. Falta executar com o mosaico nacional e revisar Buriti Bravo e os três casos da amostra.

- **Prodes, transferência do arquivo nacional concluída.** A [execução](../docs/logs/2026-12-08-prodes-download.md) confirmou o tamanho do ZIP, extraiu o GeoTIFF e leu um pixel. O piloto de quatro municípios pode usar o arquivo oficial.

- **Prodes, diagnóstico integral de 2023 concluído.** As [três planilhas](../docs/profiling/prodes-integral.md#como-ler-o-resultado) incluem 772 resultados, 127 divergências e 19 pendências. Para concluir a validação metodológica, verificar os grandes desvios em Roraima, as pendências de cobertura e a série histórica.

- **Prodes, explicação dos três maiores desvios documentada.** As [medidas por camada](../docs/profiling/prodes-roraima.md) sustentam um diagnóstico para Bonfim, Boa Vista e Alto Alegre. A decisão sobre a inclusão de vegetação não florestal na série exige tratar os anos com mapeamento bienal e revisar outros casos.

- **Aquisição e teste leve do Prodes implementados.** O [guia de ETL](../docs/etl.md) cobre os comandos e as dependências. Sicor, escolha de fonte e regra de exposição seguem como tarefas próprias.

- **Prodes, piloto de classificação de exposição concluído em Roraima.** [Resultados e regra provisória](../docs/profiling/prodes-exposicao-2023.md). Pendente verificar a cobertura por município, comparar com o crédito de 2023 e aprovar a regra definitiva.

- **Registro de qualidade, consolidado como documento de trabalho.** Atualizar as [limitações e os efeitos](../docs/limitacoes.md) a cada investigação. Na revisão final de T09, quantificar o impacto sobre cobertura e exposição e validar a redação com João.

- **Linguagem do registro de limitações revisada.** O [documento](../docs/limitacoes.md) está organizado por problemas, efeitos e verificações pendentes.
