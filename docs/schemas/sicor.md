# Sicor — inventário de esquemas

Consulta em 07/12/2026. O inventário abrange os campos que afetam a pergunta do case. Tipos físicos da Base dos Dados são os declarados no catálogo ou expressos pelo modelo público e aguardam conferência no BigQuery.

## Banco Central

| Recurso | Campos relevantes | Grão e cobertura |
| --- | --- | --- |
| `SICOR_OPERACAO_BASICA_ESTADO_AAAA.gz` | `REF_BACEN`, `NU_ORDEM`, `DT_EMISSAO`, `CD_ESTADO`, `CD_EMPREENDIMENTO`, `CD_CATEG_EMITENTE`, `CNPJ_IF`, `CD_CNPJ_CADASTRANTE`, `CD_FONTE_RECURSO`, `VL_PARC_CREDITO` | Chave documental `REF_BACEN` + `NU_ORDEM`. Arquivos anuais publicados de 2013 a 2023, confirmados por HTTP HEAD. 598.140.494 bytes comprimidos no conjunto em 07/12/2026 e 598.140.759 bytes em 09/12/2026 (sendo 64.966.767 bytes em 2023). Cabeçalhos idênticos (47 campos) nos três prefixos lidos. Sem código de município nesses cabeçalhos. |
| `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz` | `REF_BACEN`, `NU_ORDEM`, `CD_IBGE_MUNICIPIO`. Outros campos no recurso: referência efetiva, agência e cédula. | Complemento do recorte de crédito rural público. Chave documental igual à das operações, com cardinalidade esperada de zero ou um complemento por ordem. Um único arquivo: 456.339.275 bytes comprimidos em 07/12/2026 e 456.550.971 bytes em 09/12/2026. Cobertura efetiva por ano precisa ser medida. |
| `Empreendimento.csv` | `CODIGO`, `FINALIDADE`, `DATA_INICIO`, `DATA_FIM` | Domínio de códigos, com validade. CSV lido: 676.967 bytes. |
| `CategoriaEmitente.csv` | `CODIGO`, `DESCRICAO`, `DATA_INICIO`, `DATA_FIM` | Domínio de categorias, com validade. CSV lido: 565 bytes. |
| `SICOR_LISTA_IFS.csv` | `CNPJ_IF`, `NOME_IF`, `SEGMENTO_IF` | Cadastro por raiz de CNPJ, sem datas de validade no cabeçalho. CSV lido: 36.910 bytes. |

Chaves e códigos devem permanecer como texto para preservar zeros à esquerda. Nos prefixos analisados, a emissão segue dia/mês/ano e o valor contratado da ordem pode ser lido como decimal. O BCB publica o complemento em uma seção que abrange operações com fonte pública **ou** seguradas pelo Proagro. O conceito deve ser explicitado na comparação com universos de crédito subsidiado.

### Volumes individuais no BCB (HTTP HEAD em 09/12/2026)

Todos os arquivos responderam com `HTTP/2 200` e `Last-Modified: Wed, 09 Dec 2026 14:11:09–34 GMT`.

| Arquivo | Tamanho comprimido (bytes) | Aprox. (MB) |
| --- | ---: | ---: |
| `SICOR_OPERACAO_BASICA_ESTADO_2013.gz` | 56.814.245 | 56,8 |
| `SICOR_OPERACAO_BASICA_ESTADO_2014.gz` | 54.928.163 | 54,9 |
| `SICOR_OPERACAO_BASICA_ESTADO_2015.gz` | 52.682.905 | 52,7 |
| `SICOR_OPERACAO_BASICA_ESTADO_2016.gz` | 39.702.921 | 39,7 |
| `SICOR_OPERACAO_BASICA_ESTADO_2017.gz` | 53.391.785 | 53,4 |
| `SICOR_OPERACAO_BASICA_ESTADO_2018.gz` | 51.956.058 | 52,0 |
| `SICOR_OPERACAO_BASICA_ESTADO_2019.gz` | 50.851.793 | 50,9 |
| `SICOR_OPERACAO_BASICA_ESTADO_2020.gz` | 53.975.106 | 54,0 |
| `SICOR_OPERACAO_BASICA_ESTADO_2021.gz` | 58.172.068 | 58,2 |
| `SICOR_OPERACAO_BASICA_ESTADO_2022.gz` | 60.698.948 | 60,7 |
| `SICOR_OPERACAO_BASICA_ESTADO_2023.gz` | 64.966.767 | 65,0 |
| `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz` | 456.550.971 | 456,6 |
| **Total (11 anuais + complemento)** | **1.054.691.730** | **1.054,7** |

Fontes primárias: [página de microdados e domínios do BCB](https://www.bcb.gov.br/estabilidadefinanceira/tabelas-credito-rural-proagro) e [modelo e dicionário do Sicor](https://www.bcb.gov.br/htms/sicor/manualDadosSicorCompleto.pdf).

## MDCR (API OData do Banco Central)

Metadados inspecionados em 09/12/2026 via [OData `$metadata`](https://olinda.bcb.gov.br/olinda/servico/SICOR/versao/v2/odata/$metadata), [documentação da API Olinda](https://olinda.bcb.gov.br/olinda/servico/SICOR/versao/v2/documentacao) e [metadados CKAN do recurso `Contratos por Município`](https://dadosabertos.bcb.gov.br/api/3/action/resource_show?id=c8c64db1-17e7-4bb7-a0d5-7be34fb47e34). A API expõe 17 conjuntos (`EntitySets`), todos com `AnoEmissao` e `MesEmissao` tipados como `Edm.String`, e nenhum reúne todas as dimensões do case simultaneamente:

| Grupo de recursos na MDCR | Campos de interesse disponíveis | Ausência crítica para o case |
| --- | --- | --- |
| `CusteioInvestimentoComercialIndustrialSemFiltros` | `cdEstado`, `nomeUF`, `cdMunicipio`, `Municipio`, `codMunicIbge`, `MesEmissao`, `AnoEmissao`, `cdFonteRecurso`, `QtdCusteio`/`VlCusteio`, `QtdInvestimento`/`VlInvestimento`, `QtdComercializacao`/`VlComercializacao`, `QtdIndustrializacao`/`VlIndustrializacao` | Não traz `Segmento` (tipo de instituição) nem `Categoria` (porte do produtor). |
| `CusteioMunicipioProduto`, `InvestMunicipioProduto` | Município (`codIbge`/`cdMunicipio`) e produto | Restritos a uma finalidade cada, sem quantidade e sem `Segmento` ou `Categoria`. |
| `SegmentoIF`, `SegmentoIFRegiaoUF`, `SegmentoTipoPessoa` | `Segmento`/`nomeSegmento`, `Categoria`, `Cnpj`, `nomeIF` | Agregam no máximo por `nomeUF`/`cdEstado`, sem município. |

Conclusão esquemática: a MDCR não serve como fonte principal da base analítica município-ano com cruzamento de finalidade, porte e tipo de instituição. Seu papel possível limita-se à conferência de totais por município e finalidade caso a API esteja operacional.

## Base dos Dados

| Tabela esperada | Campos relevantes | Particionamento e transformação no código público |
| --- | --- | --- |
| `basedosdados.br_bcb_sicor.operacao` | `ano_emissao` INT64, `data_emissao` DATE, `id_referencia_bacen`, `numero_ordem`, `sigla_uf`, `id_categoria_emitente`, `id_empreendimento`, `id_fonte_recurso`, `cnpj_basico_instituicao_financeira` STRING, `valor_parcela_credito` FLOAT64 | O dbt configura partição inteira anual em `ano_emissao` e clusterização por UF e ano-safra. Deriva datas e ano-safra, remove zeros iniciais dos códigos de categoria e de fonte e converte o valor para FLOAT64. O CNPJ aparece no modelo consultado. Sua exposição e seu preenchimento na tabela pública precisam ser confirmados. |
| `basedosdados.br_bcb_sicor.recurso_publico_complemento_operacao` | `ano_emissao` INT64, `id_referencia_bacen`, `numero_ordem`, `id_municipio` STRING | O dbt configura partição anual. Faz junção à esquerda com a operação para recuperar ano, mês e raiz do CNPJ e aplica `DISTINCT` à projeção completa. Isso permite diferenças persistirem na mesma chave quando outros campos diferem. Complementos sem operação correspondente podem ficar com ano nulo. |
| `basedosdados.br_bcb_sicor.empreendimento` | `id_empreendimento`, `finalidade` STRING, `data_inicio`, `data_fim` DATE | O dbt aplica tipagem e interpretação de datas. Sem partição configurada no modelo consultado. |

O [catálogo de Operação](https://basedosdados.org/dataset/544c9d22-97b7-479a-8eca-94762840b465?table=d8514322-a6d4-4c7e-a4f7-3ec7860510f6) registra 6,37 GB, alcance gratuito declarado de jan/2013 a mai/2026 na versão observada e alcance total até out/2026. O catálogo geral foi visto com datas diferentes entre consultas. Os 6,37 GB são tamanho indicado pelo catálogo e não estimativa de bytes faturáveis. O rótulo de partições do catálogo lista três campos, enquanto os modelos distinguem partição anual e clusterização.

Modelos obtidos via GitHub em 07/12/2026. Os identificadores abaixo são SHAs de blob para identificar o conteúdo lido.

- [Operação](https://github.com/basedosdados/pipelines/blob/main/models/br_bcb_sicor/br_bcb_sicor__operacao.sql) — `cb03f0dc59e4973a4634db8400c0c23477b98ab3`.
- [Complemento da operação](https://github.com/basedosdados/pipelines/blob/main/models/br_bcb_sicor/br_bcb_sicor__recurso_publico_complemento_operacao.sql) — `2302c651a559d89c34b8541f9c71d84012ace9dc`.
- [Empreendimento](https://github.com/basedosdados/pipelines/blob/main/models/br_bcb_sicor/br_bcb_sicor__empreendimento.sql) — `3fdd683cafeb14242c2decbd73bbb64005d4aa7b`.

Pendente: confirmar acesso e metadados implantados de cada tabela, região, esquema físico, políticas de acesso, partições, linhas, bytes e anos efetivamente disponíveis. Os SHAs acima identificam o código obtido e não provam qual revisão está implantada.

[Diagnóstico e reprodução](../profiling/sicor.md#reprodução-e-dados-efetivamente-acessados) · [Log da investigação](../logs/2026-12-07-sicor.md) · [Consulta de cobertura](../../sql/exploration/sicor_cobertura_municipal.sql).
