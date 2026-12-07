# Fontes e plano de investigação

Consulta documental inicial em 07/12/2026. A p. 3 do enunciado enumera as alternativas e a cobertura anunciada. A seleção depende do desempenho de cada fonte no recorte efetivo de 2013 a 2023 e da evidência por tabela.

| Fonte | Evidência documental inicial | A verificar |
| --- | --- | --- |
| Sicor, original | O BCB disponibiliza modelo, dicionário e tabelas de domínio. Separa operações de recursos públicos e privados dos microdados complementares de crédito rural público, que têm universo menor. [Catálogo do Derop](https://dadosabertos.bcb.gov.br/organization/derop), [microdados](https://www.bcb.gov.br/estabilidadefinanceira/tabelas-credito-rural-proagro), [dicionário](https://www.bcb.gov.br/htms/sicor/modeloDicionarioDadosV4.pdf). | Identificadores, território da operação, classes de porte e tipo de instituição, cobertura por arquivo e risco de perda ao cruzar os complementos. |
| Sicor, tratado | `br_bcb_sicor`. O catálogo anuncia 2013 a nov/2026, enquanto o enunciado informa 2013 a out/2026. São datas de cobertura declarada no nível da fonte. [Catálogo da Base dos Dados](https://basedosdados.org/dataset/544c9d22-97b7-479a-8eca-94762840b465). | Cobertura efetiva de cada tabela, disponibilidade de microdados e dimensões, esquema, partições, transformações e comparabilidade com a edição do BCB. |
| MDCR, original | A API pública apresenta agregados municipais de valor e quantidade de contratos e agrega outras dimensões em recursos próprios. O enunciado indica série desde 2013 e nenhuma versão tratada. [Portal de Dados Abertos do BCB](https://dadosabertos.bcb.gov.br/dataset/matrizdadoscreditorural). | Possível fonte principal se atender às dimensões exigidas e possível referência de reconciliação se os universos forem equivalentes. Verificar cruzamentos, granularidade e filtros. |
| Prodes, original e tratado | O INPE documenta a diferença entre incremento mapeado e taxa estimada. O catálogo da BD anuncia 2000–2023 para o conjunto Prodes. O PDF indica a tabela `br_inpe_prodes.municipio_bioma`. [TerraBrasilis](https://terrabrasilis.dpi.inpe.br/), [FAQ do INPE](https://terrabrasilis.dpi.inpe.br/faq/), [catálogo da BD](https://basedosdados.org/dataset/e5c87240-ecce-4856-97c5-e6b84984bf42). | Produto original equivalente, ano de referência, área e unidade, biomas, tratamento de zeros e lacunas, revisões e agregações. |
| Amazônia Legal e municípios | O IBGE fornece lista, códigos e malhas por edição. A edição 2024 documenta municípios parcialmente incluídos no Maranhão. A BD documenta `br_bd_diretorios_brasil.municipio` como diretório municipal. [IBGE](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/15819-amazonia-legal.html), [catálogo da BD](https://basedosdados.org/dataset/33b49786-fb5f-496f-bb7c-9811c985af8e), [documentação BigQuery da BD](https://basedosdados.org/docs/access_data_bq). | Qual edição adotar, compatibilidade entre códigos e geometrias, tratamento de municípios parciais e existência de indicador territorial equivalente no diretório. |
| Estban, original e tratado | O BCB descreve saldos mensais de balancete por instituição e município. O PDF indica `br_bcb_estban` e cobertura declarada de 1988 a jun/2026. Saldos de agência e valores de operações contratadas medem grandezas distintas. [Documentação do BCB](https://www.bcb.gov.br/estatisticas/estatisticabancariamunicipios). | Utilidade como contexto institucional e compatibilidade de chaves, caso necessária. |
| CPI/PUC-Rio, referência externa | O estudo relata 36% de R$ 567,7 bilhões em crédito rural subsidiado com CAR identificado entre 2020 e 2024, para imóveis com desmatamento registrado desde 2009. O desenho é por imóvel e abrange os biomas do país. [Publicação da CPI](https://www.climatepolicyinitiative.org/publication/credit-where-its-due-financial-institutions-and-credit-for-deforested-properties/). | Para a interpretação, comparar janela, limiar, período, universo, unidade e agregação. |

**Acesso efetivo na inicialização.** Enunciado local, páginas públicas, documentação e catálogos das fontes acima. Consultas de dados, downloads integrais, amostragem e profiling por executar. Nenhuma cobertura anunciada foi testada linha a linha.

## Investigação por fonte

- [Triagem dos catálogos e escolhas provisórias](logs/2026-12-07-triagem-fontes.md), com os caminhos para conferir Sicor, Prodes, IBGE e MDCR.

- **Sicor.** [Esquemas e modelos](schemas/sicor.md) e [diagnóstico com amostras oficiais](profiling/sicor.md). A análise da cobertura de município e a comparação empírica com a BD estão pendentes.

## Protocolo de investigação

### A — Documentação e metadados

- Identifique os recursos exatos por edição e dê preferência a dicionários, metodologias e código de transformação publicado. Registre URL, edição, data de acesso e diferenças entre a fonte original e a tratada.
- Para cada tabela ou arquivo, verifique o grão declarado, esquema, cobertura, versão, volume e, quando houver, localização, particionamento e clusterização. Consulte metadados do BigQuery quando disponíveis mediante acesso permitido. Salve esquemas documentais e obtidos diretamente em `docs/schemas/`, com origem e data explícitas. Registre campos não verificados como pendentes.

### B — Amostragem

- Selecione recortes pequenos de anos diferentes e categorias relevantes, incluindo início e fim da série e transições reportadas. Registre arquivo ou tabela, colunas, filtro, mecanismo de seleção, tamanho, data, formato e checksum local.
- Guarde as amostras reais em `data/samples/`, preferencialmente CSV ou Parquet. Inspecione com ferramentas computacionais os formatos, tipos, categorias, chaves e relacionamentos. Uma amostra de conveniência pode apontar problemas e exige validação adicional para estimar cobertura ou incidência.
- Só inclua intencionalmente no Git uma amostra pública pequena após revisar conteúdo, tamanho e licença. Guarde o método de obtenção e os resultados agregados para reprodução.

### C — Profiling quantitativo

- Versione as consultas exploratórias em `sql/exploration/` e registre em `docs/profiling/` a versão das fontes, filtros, escopo, métricas e resultados reais.
- Meça unicidade das chaves, ausências, duplicidades, cardinalidades, cobertura territorial e temporal, distribuição de categorias e integridade referencial. Compare contagens de linhas e contratos e somas monetárias antes e depois das junções, por ano e recorte relevante. Relate perdas, multiplicações, órfãos e diferenças que não possam ser explicadas.
- Compare original e tratada em recortes equivalentes, com as mesmas unidades e definições. Identifique transformações, diferenças de cobertura, custo, tempo de execução e etapas reproduzíveis. Leve a recomendação fundamentada para revisão em ADR.

### Controles operacionais

- Antes de operações volumosas, estime bytes de transferência, tamanho descomprimido e armazenamento local. Analise os arquivos com ferramentas computacionais e compartilhe no contexto do agente apenas resultados, esquemas ou exemplos necessários.
- No BigQuery, use projeção de colunas, filtros por ano e pela partição verificada, dry run e limite de bytes faturáveis. Registre região, estimativa, orçamento e bytes reais. O limite de linhas por si só pode não reduzir a leitura. Peça aprovação antes de qualquer operação potencialmente paga. [Controles de custo do BigQuery](https://docs.cloud.google.com/bigquery/docs/best-practices-costs).
- Registre em cada sessão o que foi consultado de fato, distinguindo metadados, amostras e validações em todo o recorte. Preserve os scripts e o procedimento de obtenção.

A comparação histórica da lista municipal está documentada no [log do IBGE](logs/2026-12-07-ibge.md).

- [Conferência municipal do Prodes em 2023](logs/2026-12-07-prodes-painel.md), com exemplos e limitações da tabela do TerraBrasilis.

- [Prodes Digital e Base dos Dados](profiling/prodes-digital.md), com comparação do código público, cobertura por bioma e reprodução.
