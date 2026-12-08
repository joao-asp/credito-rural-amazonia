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

## Painel e mapa

A prioridade é extrair, juntar e validar os dados. Já na primeira base, preserve código IBGE e ano, os recortes de finalidade, porte e tipo de instituição e os campos necessários para distinguir zero de ausência. Documente a unidade, a fonte e a regra de agregação de cada medida, incluindo o denominador da exposição e a contagem de contratos. Isso permite usar a mesma base em séries temporais, gráficos, tabelas e no mapa. [Metodologia](docs/metodologia.md) · [Backlog da primeira base](.agents/TASKS.md#próximas-entregas).

O mapa do painel final mostrará os **772 municípios** da lista de referência de 2022, com busca por nome, filtro por UF e identificação por código IBGE. A validação compara os códigos da malha com os da lista e marca os 21 municípios parcialmente incluídos. A legenda deve esclarecer se o destaque representa o território municipal ou a parte dentro da Amazônia Legal. [Decisão sobre a lista municipal](docs/adr/0002-lista-municipal-amazonia-legal.md) · [Mapa oficial do IBGE, edição 2022](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/amazonia_legal/2022/Mapa_da_Amazonia_Legal_2022_sem_sedes.pdf).

Depois de validar a extração e a análise, escolha as visualizações conforme a pergunta. Séries mostram evolução, gráficos de barras comparam recortes e o mapa mostra a distribuição por município. Cada camada deve indicar a medida, o ano, a fonte e o sentido da legenda, distinguindo zero de dado ausente. A página **Fontes e metodologia** pode ligar o painel ao [inventário de fontes](docs/fontes.md), à [metodologia](docs/metodologia.md) e às decisões documentadas. [Tarefa do mapa no backlog](.agents/TASKS.md#próximas-entregas).

## Aquisição e armazenamento

O acesso depende da fonte. A primeira aquisição a testar é a exportação CSV de incrementos municipais do [TerraBrasilis](https://terrabrasilis.dpi.inpe.br/app/dashboard/deforestation/biomes/legal_amazon/increments). Para o IBGE, use a planilha oficial indicada na [decisão sobre a lista municipal](docs/adr/0002-lista-municipal-amazonia-legal.md). Para o Sicor tratado, a rota candidata é consultar no BigQuery com filtro por ano e exportar apenas o recorte necessário. Os arquivos oficiais do BCB são a alternativa local. Para reconciliar agregados, a MDCR oferece uma API OData. [Comparação das rotas de acesso](docs/logs/2026-12-07-triagem-fontes.md).

| Caminho | O que guardar |
| --- | --- |
| `data/raw/<fonte>/` | Arquivos de origem ou exportações sem transformação, separados por edição ou data de extração. |
| `data/samples/<fonte>/` | Recortes pequenos para inspeção e testes exploratórios. |
| `data/processed/` | Arquivos gerados pelo código, incluindo a base município-ano. |

Os dados nesses caminhos ficam fora do Git por padrão. Registre no repositório os scripts, consultas e metadados para refazer a aquisição, como URL ou tabela, versão, filtros e data. O [backlog](.agents/TASKS.md#próximas-entregas) agenda Docker para quando a primeira extração local tiver um comando e dependências conhecidos. A necessidade de computação remota será avaliada com volume e tempos medidos. [Proposta de processamento](docs/adr/0001-processamento-local-e-remoto.md).

## Reprodução

O [diagnóstico integral do Prodes](docs/profiling/prodes-integral.md) tem um comando próprio para medir discrepâncias entre o GeoTIFF e as tabelas para todos os municípios.

A [pipeline central](pipeline.py) tem um comando para macOS, Linux e Windows. A etapa atual gera a tabela de referência municipal do IBGE. Prodes, Sicor, integração município-ano e cálculo dos indicadores entram no mesmo comando à medida que cada etapa for validada.

Requisitos para esta etapa: Python 3.11 ou superior e `curl` no PATH para o primeiro download. No Windows, use o comando com o inicializador `py`. Execute da raiz do repositório.

```text
python3 pipeline.py
```

```text
py -3 pipeline.py
```

A execução baixa a [planilha oficial do IBGE de 2022](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/amazonia_legal/2022/Municipios_da_Amazonia_Legal_2022.ods) para `data/raw/ibge/` e verifica seu SHA-256. Nas próximas execuções, a mesma planilha local é reutilizada. O arquivo pode ser colocado nessa pasta manualmente para execução offline. Use `--dados` para escolher outra pasta de trabalho.

A saída `data/processed/municipios_amazonia_legal.csv` contém código IBGE, município, UF e indicador de inclusão parcial (1 para parcial, 0 para integral). Use o CSV para conferência em planilha. Ele serve de referência para o mapa na etapa do painel. [Decisão da lista municipal](docs/adr/0002-lista-municipal-amazonia-legal.md) · [Verificações da pipeline](docs/logs/2026-12-07-pipeline-municipal.md).

## Estado e execução

O repositório contém a estrutura, documentação, backlog e a etapa municipal da pipeline. A base analítica, os indicadores e o painel aguardam a integração com o Prodes e o Sicor.

A ordem prevista é inventariar as fontes, inspecionar amostras, fazer profiling, aprovar as decisões metodológicas, construir a base, calcular os resultados, publicar o painel e preparar a apresentação.

| Caminho | Conteúdo |
| --- | --- |
| `AGENTS.md`, `.agents/`, `USO_DE_IA.md` | Protocolo, continuidade, backlog e transparência. |
| `docs/` | Fontes, metodologia, dicionário, limitações, ADRs, esquemas, profiling e logs. |
| `references/`, `data/` | Enunciado local, dados locais e futuras amostras. |
| `sql/`, `src/`, `tests/`, `app/` | Consultas, código de dados, testes e painel. |

Consulte a [metodologia e as decisões do case](docs/metodologia.md) para navegar das escolhas às evidências e aos scripts. Próximo passo em [.agents/HANDOFF.md](.agents/HANDOFF.md).
