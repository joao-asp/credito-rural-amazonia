# 07/12/2026 — Primeira conferência municipal do Prodes

**Fonte.** [Painel de incrementos do Prodes, recorte Amazônia Legal](https://terrabrasilis.dpi.inpe.br/app/dashboard/deforestation/biomes/legal_amazon/increments), modo **Municípios**, todos os anos, painel com atualização indicada em 16/10/2026. Nos termos do [manual do INPE](https://terrabrasilis.dpi.inpe.br/download/manualterrabrasilis/manual_terrabrasilis_v2.pdf#page=31), o incremento anual refere-se às áreas mapeadas naquele ano, separadas do acumulado anterior.

**Evidência observada.** Uma contagem programática da tabela exibida encontrou 805 grupos, todos com linha para 2023, e 800 nomes distintos. Em 275 grupos, o painel exibe `0,00 km²`; esse valor formatado pode incluir áreas arredondadas. A tabela exibida traz nome, ano e área, sem código municipal visível. Há nomes repetidos, por exemplo Araguanã e Bom Jesus do Tocantins. O CSV municipal da [pipeline](../../README.md#reprodução) confirma que esses nomes correspondem a códigos diferentes em UFs diferentes. A tabela do painel e a lista de 772 códigos ainda precisam ser reconciliadas.

| Município conferido na lista do IBGE | Inclusão no recorte do IBGE | Valor exibido em 2023 |
| --- | --- | ---: |
| Altamira do Maranhão (MA), 2100402 | Integral | 0,00 km² |
| Buriti Bravo (MA), 2102309 | Parcial | 0,38 km² |
| São João do Soter (MA), 2111078 | Parcial | 0,01 km² |

Os valores para municípios parcialmente incluídos mostram que eles aparecem no painel. O perímetro usado para calcular suas áreas segue pendente de confirmação. O código na tabela acima vem da lista do IBGE, associado aos nomes de exemplo.

**Exportação.** Em **Ferramentas → Municípios por Estado**, a tentativa selecionando somente Maranhão retornou erro de JavaScript na geração do CSV. Nenhum arquivo de dados chegou dessa exportação. As contagens acima descrevem a tabela renderizada, sem validação da cobertura oficial nem acesso aos valores sem arredondamento.

**Próxima verificação.** Obter uma saída tabular com código IBGE, ou com nome e UF confiáveis, para reconciliar a cobertura com os 772 municípios, conferir a diferença entre zero e ausência e identificar o perímetro dos 21 casos parciais. Antes de automatizar, comparar o recorte com a [tabela município–bioma da Base dos Dados](https://basedosdados.org/dataset/e5c87240-ecce-4856-97c5-e6b84984bf42) e conferir se o campo representa incremento anual. Consulte o [backlog](../../.agents/TASKS.md#próximas-entregas) e a [metodologia](../metodologia.md).

**Verificações locais.** Conferência de nomes e chaves no CSV municipal com `rg`, de caminhos e âncoras Markdown e do diff com `git diff --check`. Nesta sessão de pesquisa, a pipeline continuou gerando apenas a tabela de referência do IBGE.
