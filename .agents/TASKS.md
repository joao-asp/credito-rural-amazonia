# Backlog da entrega

Prazo externo: **10/12/2026, às 12h, horário de Brasília**. As prioridades indicam dependências e importância para a entrega.

| ID | Pri. | Estado | Tarefa e critério de conclusão |
| --- | --- | --- | --- |
| T00 | P0 | Concluída | Extrair requisitos, inicializar Git, documentar continuidade e preparar o índice para revisão humana. |
| T01 | P0 | Em andamento | Completar a fase A. Versionar inventário de tabelas, esquemas, metodologia, transformações, cobertura anunciada, volume e particionamento em `docs/schemas/`. Verificar acesso e custo de metadados BigQuery. |
| T02 | P0 | Em andamento | Executar a fase B após T01. Obter amostras públicas pequenas com origem, filtro, anos, categorias, método e tamanho registrados. Comparar tipos, chaves e granularidade das versões candidatas. |
| T03 | P0 | Em andamento | Executar a fase C após T02. Versionar consultas em `sql/exploration/`, métricas em `docs/profiling/` e comparar originais e tratadas por cobertura, mapeamentos e reconciliação monetária. |
| T04 | P0 | Bloqueada por T01–T03 e aprovação | Propor ADRs sobre fontes, universo, chaves, porte, instituição e exposição principal/alternativa. Comparar etapas locais e remotas com volumes e estimativas verificados. Registrar a aprovação aplicável e declarar o ambiente escolhido. |
| T05 | P0 | Bloqueada por T04 | Automatizar aquisição e geração da base município-ano com valor, contratos, finalidade e desmatamento, preservando recortes de porte e instituição. Rodar testes de chaves, totais, categorias e cobertura. |
| T06 | P0 | Bloqueada por T05 | Calcular parcelas, série anual e recortes, executar sensibilidade de exposição e [sensibilidade territorial com 751 municípios](../docs/adr/0003-municipios-parcialmente-incluidos.md), confrontar com a CPI e documentar achados, universo, dicionário e limitações. |
| T07 | P0 | Bloqueada por T05–T06 | Publicar painel com mapa, filtros por município, ano, finalidade, porte e instituição e nota analítica de até duas páginas. Verificar o link público e a atualização automatizada. |
| T08 | P0 | Bloqueada por T06–T07 | Preparar `apresentacao.pdf` e ensaiar a arguição. Verificar limite de slides, diagrama, capturas, link, resultados, comparação com a CPI e ambiente para a demonstração de código. |
| T09 | P0 | Pendente | Revisar com o candidato as limitações escritas por ele e o uso de IA. Reproduzir do zero, registrar duração e saídas, revisar material público, publicar o repositório e enviar seu link dentro do prazo. |
| T10 | P2 | Opcional | Aprofundar fonte de recurso, Proagro, concentração ou glebas somente após assegurar os entregáveis centrais. |
| T11 | P1 | Concluída | Organizar as alterações da investigação em commits temáticos com títulos e descrições em português brasileiro; preservar o conteúdo e verificar o estado final do índice e da árvore de trabalho. |

A confirmação do cadastro do projeto BigQuery, da franquia disponível e do orçamento é necessária antes das consultas. Se uma operação puder gerar cobrança, aguarde autorização humana. A investigação documental pública pode seguir enquanto isso.

## Próximas entregas

| Cartão | Prioridade | Estado | Pronto quando |
| --- | --- | --- | --- |
| Confirmar incremento municipal do Prodes para 2023 | P0 | Em andamento | Uma exportação pequena do INPE mostra os campos de município, ano e km². Está documentado o perímetro da medida e como identificar zero, ausência e cobertura dos municípios parciais. Ver [triagem do Prodes](../docs/logs/2026-12-07-triagem-fontes.md). |
| Preparar a referência municipal de 2022 | P0 | Concluída | A tabela de referência tem código IBGE único, nome, UF e indicador de inclusão parcial para os 772 municípios do [ADR-0002](../docs/adr/0002-lista-municipal-amazonia-legal.md). Gerada pela [pipeline](../pipeline.py). |
| Medir localização municipal no Sicor em 2023 | P0 | Pendente de acesso | Estão documentados valor e referências com código municipal único, sem código e com códigos ambíguos. Ver [consulta de cobertura](../sql/exploration/sicor_cobertura_municipal.sql) e [controles de acesso e custo](../docs/fontes.md#controles-operacionais). |
| Gerar o primeiro arquivo município-ano | P0 | Depende das três tarefas anteriores | A prova de 2023 tem checagens de cobertura, unicidade e preservação do valor. Os dados preservam código IBGE, ano e os recortes exigidos. As medidas têm fonte, unidade e regra de agregação documentadas. A distinção entre zero e ausência está explícita. |
| Empacotar a extração em Docker | P1 | Concluída para o Prodes | Teste leve de pasta vazia, offline e piloto espacial validados em Linux ARM64, com os dados gravados em diretório montado. [Guia](../docs/etl.md#execução-em-uma-máquina-na-nuvem). |
| Vincular o quadro do GitHub Projects | P1 | Pendente de identificar o quadro | O quadro confirmado aponta para este repositório e os cartões espelham as prioridades e têm links para a evidência. O quadro serve para acompanhar o fluxo e o backlog versionado reúne os critérios. |

O mapa será implementado como parte de **T07**, após a validação dos dados. Os campos necessários à visualização entram nos critérios da primeira base. [Painel e mapa](../README.md#painel-e-mapa).

O quadro, quando vinculado, pode usar **A fazer → Em andamento → Em revisão → Concluído**, com prioridade P0/P1 e bloqueios registrados no cartão. [Plano de aquisição e ambiente](../README.md#aquisição-e-armazenamento).

## Sicor

| ID | Pri. | Estado | Critério |
| --- | --- | --- | --- |
| T01-SICOR | P0 | Parcial | Cabeçalhos, volumes individuais de 2013–2023 do BCB, esquema completo da MDCR e modelos públicos da BD registrados. Falta confirmar acesso/metadados implantados no BigQuery ou optar pela rota local BCB para 2013–2023. |
| T02-SICOR | P0 | Parcial | Domínios e prefixos do BCB persistidos em `data/raw/sicor/amostra/` e reproduzidos em `09/12/2026`; MDCR avaliada e descartada como fonte principal por não cruzar município com porte e segmento (além de retornar HTTP 500/504). Falta amostra/consulta de 2023 (via BigQuery ou BCB local). |
| T03-SICOR | P0 | Parcial | Verificações amostrais concluídas. Executar diagnóstico de cobertura municipal de 2023, cardinalidades, totais monetários e mapeamentos após decisão entre Rota A (BigQuery) e Rota B (arquivos BCB). |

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
