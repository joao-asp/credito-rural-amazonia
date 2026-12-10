# Registro de qualidade dos dados e limitações da análise

Atualizado em **09/12/2026**.

Este documento guarda os problemas que encontramos nos dados, o que eles podem mudar no resultado e o que ainda precisamos conferir. Vamos usá-lo ao escrever a análise e preparar a apresentação. João Augusto de Souza Paranhos revisará a redação final. A [metodologia](metodologia.md) explica as escolhas e a [lista de tarefas](../.agents/TASKS.md) acompanha o trabalho pendente.

## Crédito e junções

### Grande parte do crédito rural de 2023 não traz código de município nos arquivos públicos

Nos arquivos do Sicor, a tabela principal informa apenas o estado (UF). Para descobrir o município, precisamos cruzar com a tabela complementar publicada pelo Banco Central apenas para crédito rural público ou com Proagro (relação oficial `0..1` documentada nas páginas 2, 8 e 12 do manual do Sicor). Medindo o arquivo completo de **2023**, vimos que no Brasil **66,65%** do valor contratado (**R$ 271,01 bilhões** de **R$ 406,62 bilhões**, em 470.548 ordens) ficou sem correspondência no complemento. Nas 9 UFs que formam a Amazônia Legal, **68,46%** do valor (**R$ 61,21 bilhões** de **R$ 89,41 bilhões**) ficou sem município, e 22 dos 772 municípios da lista (20 no Amazonas, 1 no Pará e 1 no Amapá) não tiveram nenhuma operação localizada.

**Viés por fonte de recurso, porte e instituição.** A falta de município não se distribui por igual: concentra-se em fontes não controladas ou de obrigatoriedade bancária (`0430` LCA não controlada com 99,46% sem complemento, `0402` recursos livres com 99,42%, `0303` poupança rural não controlada com 95,30% e `0201` obrigatórios MCR 6.2 com 84,47%), enquanto fontes equalizadas e fundos constitucionais (`0300`, `0505`, `0502`, `0403`, `0501`, `0431`, `0503`) têm praticamente 100% de localização. Como consequência, nas 9 UFs em 2023 ficam sem município **91,48%** do crédito de **bancos privados**, **74,02%** das **cooperativas de crédito** e **61,79%** dos **bancos públicos** (contra **31,08%** dos **bancos cooperativos**); e por porte, **83,25%** do crédito de **médios produtores** e **68,35%** de **grandes produtores** (contra apenas **28,94%** de **pequenos produtores**). [Diagnóstico de 2023](profiling/sicor-2023.md#2-cobertura-municipal-de-2023-brasil-e-amazônia-legal) · [ADR-0004](adr/0004-fonte-universo-e-chaves-sicor.md).

**Por que isso importa.** A análise municipal enxerga o universo localizável no complemento (sobretudo crédito público, equalizado ou com Proagro), super-representando pequenos produtores e bancos públicos/cooperativos em relação aos bancos privados e recursos livres.

**O que falta fazer.** Medir essa mesma cobertura ano a ano em `2013–2022` para acompanhar se o viés muda ao longo da série.

*(Atualização 09/12/2026 — série completa 2013–2023)*: a medição dos 11 anos confirmou que a parcela sem município nas 9 UFs subiu de **37,68%** em `2013` e **36,18%** em `2015` para **68,46%** em `2023`, acompanhando a expansão das fontes livres/LCA não controlada após 2018. [Validação 2013–2023](profiling/base-analitica-2013-2023.md#2-cobertura-anual-do-sicor-20132023).

### Um contrato pode ocupar várias linhas e cruzar mais de um município ou finalidade

No conjunto completo de **2013 a 2023**, o complemento manteve relação exata `0..1` com as operações (`excesso_juncao_bruta = R$ 0,00` e zero chaves duplicadas em todos os 11 anos). Porém, contratos com múltiplas ordens que aparecem em mais de um município (de `42` em `2013` até `569` em `2021` e `365` em `2023`) ou mais de uma finalidade (`123` em `2013` e `3` em `2023`) ocorrem ao longo de toda a série. [Diagnóstico de 2023](profiling/sicor-2023.md#3-completude-das-dimensões-na-amazônia-legal-em-2023) · [Validação 2013–2023](profiling/base-analitica-2013-2023.md#1-conservação-monetária-e-integridade-das-chaves).

**Por que isso importa.** Contar linhas (`NU_ORDEM`) no lugar de contratos (`REF_BACEN`) inflaria o total de contratos (ex.: 22,9% em 2023). Além disso, ao somar contagens distintas de contratos entre municípios ou finalidades diferentes, o total pode ser ligeiramente menor que a soma das partes (**não-aditividade** prevista no [ADR-0004](adr/0004-fonte-universo-e-chaves-sicor.md)).

### Alguns produtores e instituições têm classificação incompleta na série histórica

Na Amazônia Legal entre **2013 e 2023**, finalidade e segmento da instituição tiveram **100%** de preenchimento em todos os anos (`0` códigos ausentes ou CNPJs fora do cadastro). Já no porte do produtor, confirmou-se a presença histórica das categorias agregadas ou de repasse: `5555` (“Todas Categorias”) somou **R$ 982.150,16** em `2013` (`113` ordens); `7777` (repasse a cooperativa singular) e `8888` (repasse a cooperativa central) somaram **R$ 301.874.896,23** entre `2013` e `2017`. Todas foram preservadas explicitamente na base analítica. O cadastro `SICOR_LISTA_IFS.csv` continua sem datas de validade histórica. [Domínios do BCB](profiling/sicor-2023.md#1-domínios-oficiais-do-bcb) · [Série histórica](profiling/base-analitica-2013-2023.md#3-completude-histórica-e-categorias-especiais-amazônia-legal).

**Por que isso importa.** Categorias agregadas (`5555`) e repasses (`7777`, `8888`) nos anos de 2013 a 2017 não devem ser misturados silenciosamente com pequeno, médio ou grande produtor, e mudanças históricas no perfil das instituições podem não aparecer no cadastro vigente.

### A tabela pronta do Banco Central (MDCR) não junta todas as dimensões e falhou nos testes

A API da Matriz de Dados do Crédito Rural (MDCR) entrega os dados já somados por assunto, mas em tabelas separadas: os conjuntos com código do município não mostram o porte do produtor nem o tipo de instituição financeira, enquanto os conjuntos com porte e instituição só chegam até o estado (UF). Além disso, em 09/12/2026, as consultas de dados nessa API falharam com erro interno (`500`) ou tempo esgotado (`504`). [Esquema verificado da MDCR](schemas/sicor.md#mdcr-api-odata-do-banco-central) · [Testes da Etapa 1](logs/2026-12-09-sicor-etapa1.md).

**Por que isso importa.** Não podemos usar a MDCR como base principal porque o projeto exige cruzar município, ano, finalidade, porte e tipo de instituição juntos. E, enquanto a API continuar instável, não conseguimos usá-la nem para conferir rapidamente os totais municipais.

**O que falta fazer.** Medir a cobertura municipal e os totais diretamente pelos microdados do Sicor (na Base dos Dados ou nos arquivos anuais do BCB) e decidir se tentaremos a MDCR novamente apenas como conferência posterior.

## Prodes e território

### Parte de 21 municípios fica fora da Amazônia Legal

A lista escolhida tem 772 municípios. Em 21 deles, o limite da Amazônia Legal atravessa o território municipal. A escolha aprovada é analisar o município inteiro e repetir o cálculo usando apenas os 751 municípios totalmente incluídos. O código do município informado no crédito permite identificar o território municipal. Para localizar o financiamento dentro dele, precisaríamos de informação mais detalhada. [Decisão territorial](adr/0003-municipios-parcialmente-incluidos.md#decisão).

**Por que isso importa.** Nesses 21 casos, entram na análise principal o crédito e a perda de vegetação dos trechos externos à Amazônia Legal.

**O que falta fazer.** Comparar as duas parcelas de crédito exposto, registrar o total de crédito considerado em cada cálculo e mostrar quanto o resultado mudou.

*(Medição 2013–2023 concluída)*: na série completa, os 21 municípios parciais somaram **R$ 1,79 bilhão** (`0,93%` dos R$ 192,76 bilhões localizados). Excluí-los reduziu a parcela exposta principal em apenas **0,02 ponto percentual** (`97,08%` nos 772 municípios vs. `97,06%` nos 751), e entre `-0,07` e `-0,13` ponto percentual nas sensibilidades de limiar e janela. [Validação 2013–2023](profiling/base-analitica-2013-2023.md#4-municípios-expostos-e-sensibilidade-772-vs-751-municípios).

### A versão do contorno municipal muda a área medida

Em Cachoeira Grande, os mesmos polígonos de desmatamento somaram 2,0153 km² dentro do contorno de 2022 e 2,3233 km² dentro do contorno de 2019. A tabela pronta informou 2,5 km². Também precisamos conferir se mapas de produtos diferentes incluem o mesmo pedaço de terra. [Conferência dos mapas](profiling/prodes-biomas-2023.md).

**Por que isso importa.** Um trecho pode passar a ser atribuído a outro município quando usamos um contorno diferente. Somar mapas sobrepostos pode contar a mesma área duas vezes.

**O que falta fazer.** Usar uma edição definida do contorno municipal e conferir as áreas comuns entre mapas antes de somá-los.

### As fontes podem contar tipos diferentes de vegetação

Na comparação de 2023, 127 dos 772 municípios tiveram diferenças acima do limite usado no teste. Outros 19 ficaram com dúvidas sobre a área coberta pelo mapa. Nos três maiores desvios, em Roraima, a perda de vegetação nativa não florestal explica mais de 99% da diferença. Esse tipo de vegetação inclui o lavrado. [Comparação completa](profiling/prodes-integral.md#resultado-dos-772-municípios-em-2023) · [Explicação dos casos de Roraima](profiling/prodes-roraima.md).

**Por que isso importa.** Incluir o lavrado pode mudar quais municípios são classificados como expostos. Um zero numa tabela pode significar que aquela fonte acompanha apenas uma parte dos tipos de vegetação existentes.

**O que falta fazer.** Conferir os casos que mudam de classificação ou têm muito crédito. Distinguir zero de perda registrada de falta de informação suficiente para medir a perda.

### Precisamos conferir o significado da coluna tratada pela Base dos Dados

O código público de tratamento da Base dos Dados soma colunas escolhidas pela posição no arquivo. Quando aplicamos esse código à exportação atual do INPE, a soma incluiu a área do território e perdas de vários anos. Ainda precisamos conferir os valores efetivamente publicados na Base dos Dados. [Conferência da transformação](profiling/prodes-digital.md#o-que-o-link-resolve).

**Por que isso importa.** Um número com área total ou perda acumulada pode ser interpretado como perda de um único ano e distorcer a comparação.

**O que falta fazer.** Confirmar como a coluna publicada foi produzida e compará-la com os campos anuais da fonte original.

### Nem todos os mapas históricos representam um único ano

Os CSVs do Prodes Digital trazem valores de `incremento2010` a `incremento2023` sem lacunas para os 772 municípios (permitindo calcular a janela `t-3..t-1` já a partir de 2013). Porém, fora do bioma Amazônia (como no Cerrado), o mapeamento histórico até 2012 foi bienal com área dividida entre pares de anos, e o mapeamento da vegetação não florestal foi feito principalmente a cada dois anos até 2018. O período usado pelo Prodes também vai de agosto de um ano a julho do seguinte, diferente do ano civil usado nos contratos. [Histórico do mapeamento](profiling/prodes-roraima.md#implicação-para-20132023) · [ADR-0005](adr/0005-definicao-exposicao-desmatamento.md).

**Por que isso importa.** Nos anos iniciais (especialmente a janela `2010–2012` para o crédito de `2013`), a parcela do Cerrado carrega a divisão bienal, e o calendário Prodes (ago–jul) não coincide exatamente com o ano de emissão (jan–dez).

**Como tratar.** Usar os 3 anos anteriores fechados (`t-3..t-1`) na regra principal (garantindo temporalidade anterior à contratação) e testar também o ano corrente (`t`) e limiares mais altos (`10 km²`) na sensibilidade.

## Interpretação e execução

### A exposição é medida no município

Duas operações contratadas no mesmo município e ano recebem a mesma classificação de exposição, mesmo que estejam em propriedades distantes. A análise relaciona o crédito ao histórico de perda de vegetação daquele município. [Metodologia](metodologia.md).

**Por que isso importa.** O resultado descreve quanto crédito foi contratado em municípios com perda recente de vegetação. Uma conclusão sobre o uso do dinheiro numa propriedade exigiria localizar a operação e investigar o que aconteceu ali.

**Como apresentar.** Explicar a escala municipal dos resultados e o que essa informação permite concluir.

### Uma mudança na área medida pode ter efeito grande ou pequeno no crédito exposto

No piloto de Roraima, usamos a perda mapeada de 2020 a 2022 e um limite provisório de 1 km² para classificar o crédito de 2023. Incluir vegetação não florestal mudou a classificação de Normandia (que subiu para `24,17 km²`), enquanto Boa Vista ficou exposta nas duas regras. Ao cruzar com os dados reais do Sicor de 2023, vimos que Normandia recebeu apenas 1 contrato de **R$ 3.000,00** entre os **R$ 461.461.712,63** localizados nos 15 municípios do estado — uma diferença de apenas **0,0007 ponto percentual** (de `99,9993%` para `100,0000%`). No mesmo estado, porém, **48,16%** do valor contratado (**R$ 428,70 milhões**) ficou sem código municipal. [Piloto espacial](profiling/prodes-exposicao-2023.md#resultado) · [Cruzamento com Sicor 2023](profiling/sicor-2023.md#4-piloto-de-exposição-em-roraima-2023).

**Por que isso importa.** Uma regra de desmatamento só muda muito o percentual final se atingir municípios que concentram grande volume de crédito. Em Roraima, em 2023, o peso de quem ficou sem localização municipal foi muito maior do que a diferença entre as duas regras de vegetação.

**O que falta fazer.** Avaliar o efeito das duas regras nos 772 municípios da Amazônia Legal e em toda a série de 2013 a 2023 antes de fechar a definição definitiva.

### Nosso percentual e o da CPI têm bases diferentes

O estudo da CPI usado como referência encontrou 36% em um conjunto de crédito subsidiado associado a imóveis com Cadastro Ambiental Rural identificado. Nosso projeto trabalha com municípios e precisa definir seu próprio conjunto de contratos e período de desmatamento recente. [Referência e diferenças de comparação](fontes.md#investigação-por-fonte).

**Por que isso importa.** Dois percentuais podem ser diferentes porque usam contratos, períodos e unidades territoriais diferentes.

**Como apresentar.** Informar, em cada estudo, quais contratos entram, qual período é considerado, como o crédito é localizado e qual regra define a exposição.

### Os arquivos grandes e os serviços do INPE dificultaram a reprodução

O serviço que deveria fornecer um trecho do mapa original recusou até um pedido pequeno. Baixamos o ZIP nacional de 2,03 GB, com retomadas após interrupções. O teste leve da extração já funcionou no macOS e no Linux ARM64. [Dificuldades de acesso](profiling/prodes-amostra-2023.md#acesso-ao-produto-consolidado-e-escala) · [Comandos para reproduzir](etl.md).

**Por que isso importa.** Quem repetir a análise precisa de tempo, espaço em disco e acesso às fontes. Uma atualização do arquivo de origem pode trazer dados diferentes.

**Como tratar.** Guardar a edição e a identificação dos arquivos usados. Oferecer um teste pequeno e um comando para o cálculo completo, aproveitando os arquivos que já estiverem no computador.

## Como manter o registro

Ao encontrar um problema, anote o que aconteceu, quais dados foram afetados, como isso pode mudar o resultado e o que falta conferir. Inclua a data e um link para a investigação. Quando souber o tamanho do efeito, registre o número e explique sobre qual total ele foi calculado.

Use uma situação simples para acompanhar cada caso, como **a investigar**, **efeito medido**, **solução aprovada** ou **resolvido**. Ao resolver um problema, registre a solução e qualquer dúvida que ainda permaneça.

Na revisão final, volte a este documento para selecionar o que precisa aparecer na análise e na apresentação. Dê prioridade ao que muda os contratos considerados, a classificação dos municípios ou a parcela de crédito exposto. [Registro da consolidação](logs/2026-12-08-registro-limitacoes.md) · [Revisão da linguagem](logs/2026-12-08-linguagem-limitacoes.md).
