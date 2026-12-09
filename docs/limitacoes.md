# Registro de qualidade dos dados e limitações da análise

Atualizado em **09/12/2026**.

Este documento guarda os problemas que encontramos nos dados, o que eles podem mudar no resultado e o que ainda precisamos conferir. Vamos usá-lo ao escrever a análise e preparar a apresentação. João Augusto de Souza Paranhos revisará a redação final. A [metodologia](metodologia.md) explica as escolhas e a [lista de tarefas](../.agents/TASKS.md) acompanha o trabalho pendente.

## Crédito e junções

### Ainda precisamos descobrir quanto crédito conseguimos localizar

Nos arquivos do Sicor que examinamos, a tabela principal informa o estado. Para descobrir o município, precisamos buscar a informação em uma tabela complementar. Ainda falta medir quanto do dinheiro e quantos contratos conseguimos associar a um município válido. Os pequenos trechos que lemos vêm principalmente de janeiro. [Investigação do Sicor](profiling/sicor.md#achados-para-o-case).

**Por que isso importa.** Se parte do crédito ficar sem município, ela ficará com localização desconhecida. A parcela de crédito exposto que conseguirmos calcular pode representar apenas parte do crédito contratado.

**O que falta fazer.** Contar os contratos e somar os reais com município identificado, ausente, inválido ou com mais de uma localização possível. Conferir essas parcelas por ano, estado e origem dos recursos. [Consulta preparada](../sql/exploration/sicor_cobertura_municipal.sql).

### Um contrato pode ocupar várias linhas

No trecho do Sicor de 2023, encontramos 1.501 linhas de ordens e 1.425 referências de contrato diferentes. Um contrato pode ter mais de uma ordem e aparecer em mais de uma finalidade ou município. [Resultado da amostra](profiling/sicor.md#evidência-empírica-do-bcb).

**Por que isso importa.** Contar linhas como contratos pode aumentar a contagem. Ao juntar tabelas, uma correspondência repetida também pode fazer o valor em reais aparecer duas vezes.

**O que falta fazer.** Conferir a soma em reais antes e depois de juntar as tabelas. Definir como contar cada contrato nos grupos que serão mostrados no painel.

### Alguns produtores e instituições têm classificação incompleta

Na amostra de 2013, há ordens com a categoria `5555`, chamada “Todas Categorias de Produtores Rurais”. Essa categoria junta portes diferentes. O cadastro de instituições tem 16 registros sem segmento informado. Também precisamos conferir se as classificações de hoje valem para os anos anteriores. [Classificações examinadas](profiling/sicor.md#achados-para-o-case).

**Por que isso importa.** Uma categoria ampla ou ausente pode esconder diferenças entre pequenos, médios e grandes produtores. Mudanças no cadastro podem afetar comparações entre tipos de instituição ao longo do tempo.

**O que falta fazer.** Medir quantos contratos e quantos reais estão nessas situações. Mostrar as categorias desconhecidas e verificar o período de validade das classificações.

### A tabela pronta do Banco Central (MDCR) não junta todas as dimensões e falhou nos testes

A API da Matriz de Dados do Crédito Rural (MDCR) entrega os dados já somados por assunto, mas em tabelas separadas: os conjuntos com código do município não mostram o porte do produtor nem o tipo de instituição financeira, enquanto os conjuntos com porte e instituição só chegam até o estado (UF). Além disso, em 09/12/2026, as consultas de dados nessa API falharam com erro interno (`500`) ou tempo esgotado (`504`). [Esquema verificado da MDCR](schemas/sicor.md#mdcr-api-odata-do-banco-central) · [Testes da Etapa 1](logs/2026-12-09-sicor-etapa1.md).

**Por que isso importa.** Não podemos usar a MDCR como base principal porque o projeto exige cruzar município, ano, finalidade, porte e tipo de instituição juntos. E, enquanto a API continuar instável, não conseguimos usá-la nem para conferir rapidamente os totais municipais.

**O que falta fazer.** Medir a cobertura municipal e os totais diretamente pelos microdados do Sicor (na Base dos Dados ou nos arquivos anuais do BCB) e decidir se tentaremos a MDCR novamente apenas como conferência posterior.

## Prodes e território

### Parte de 21 municípios fica fora da Amazônia Legal

A lista escolhida tem 772 municípios. Em 21 deles, o limite da Amazônia Legal atravessa o território municipal. A escolha aprovada é analisar o município inteiro e repetir o cálculo usando apenas os 751 municípios totalmente incluídos. O código do município informado no crédito permite identificar o território municipal. Para localizar o financiamento dentro dele, precisaríamos de informação mais detalhada. [Decisão territorial](adr/0003-municipios-parcialmente-incluidos.md#decisão).

**Por que isso importa.** Nesses 21 casos, entram na análise principal o crédito e a perda de vegetação dos trechos externos à Amazônia Legal.

**O que falta fazer.** Comparar as duas parcelas de crédito exposto, registrar o total de crédito considerado em cada cálculo e mostrar quanto o resultado mudou.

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

O mapeamento da vegetação não florestal foi feito principalmente a cada dois anos até 2018. O período usado pelo Prodes também pode começar e terminar em meses diferentes do ano usado para agrupar os contratos. [Histórico do mapeamento](profiling/prodes-roraima.md#implicação-para-20132023).

**Por que isso importa.** Uma perda registrada em determinado ano pode representar um intervalo maior. Se a regra usar os três anos anteriores à contratação, também precisaremos de dados anteriores a 2013 para classificar o crédito do início da série.

**O que falta fazer.** Conferir o período representado por cada dado e escolher uma regra que permita comparar os anos. Quando a informação for insuficiente, registrar a classificação como desconhecida.

## Interpretação e execução

### A exposição é medida no município

Duas operações contratadas no mesmo município e ano recebem a mesma classificação de exposição, mesmo que estejam em propriedades distantes. A análise relaciona o crédito ao histórico de perda de vegetação daquele município. [Metodologia](metodologia.md).

**Por que isso importa.** O resultado descreve quanto crédito foi contratado em municípios com perda recente de vegetação. Uma conclusão sobre o uso do dinheiro numa propriedade exigiria localizar a operação e investigar o que aconteceu ali.

**Como apresentar.** Explicar a escala municipal dos resultados e o que essa informação permite concluir.

### Uma mudança na área medida pode deixar a classificação igual

No piloto de Roraima, usamos a perda mapeada de 2020 a 2022 e um limite provisório de 1 km² para classificar o crédito de 2023. Incluir vegetação não florestal mudou a classificação de Normandia. Em Boa Vista, a área aumentou bastante, mas o município ficou acima do limite nas duas versões. Ainda falta conferir a cobertura do mapeamento em cada município. [Piloto de exposição](profiling/prodes-exposicao-2023.md#resultado).

**Por que isso importa.** O efeito sobre a parcela de crédito exposto depende de quais municípios mudam de classificação e de quanto crédito foi contratado neles.

**O que falta fazer.** Juntar o crédito aos dados de vegetação e calcular o resultado com cada regra. Mostrar também quanto dinheiro ficou com classificação desconhecida.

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
