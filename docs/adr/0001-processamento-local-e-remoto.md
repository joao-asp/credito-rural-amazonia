# ADR-0001 — Divisão do processamento local e remoto

- Identificador: ADR-0001
- Data do registro: 2026-12-07
- Status: proposta para investigação
- Responsável pela proposta inicial: Codex. Revisão: João Augusto de Souza Paranhos.

## Contexto e problema

O case exige uma cadeia reproduzível da aquisição à atualização do painel. A investigação deve decidir por etapa onde executar e qual versão de fonte usar. O ambiente local de referência é macOS com Apple Silicon. A [metodologia](../metodologia.md#processamento-e-fontes) acompanha esta proposta.

## Alternativas consideradas

- Processar localmente arquivos públicos originais.
- Fazer extração, filtragem e agregação no serviço de dados e consumir os resultados localmente.
- Usar uma combinação por fonte e etapa, com arquivos de dimensão e resultados pequenos locais e processamento remoto onde a leitura e transferência justificarem.

## Critérios de avaliação

Cobertura completa dos recortes obrigatórios, granularidade, qualidade, perda de informação e rastreabilidade da origem. Medir bytes lidos e transferidos, custo, duração e ocupação de disco e memória. Avaliar reprodução em máquina limpa.

## Decisão proposta

Investigar primeiro a opção híbrida. Candidatos a processamento remoto são a projeção, o filtro anual e a agregação de tabelas grandes, condicionados a dry run, limite de bytes e aprovação quando houver possibilidade de cobrança. Candidatos ao processamento local são a inspeção de amostras, o tratamento de dimensões pequenas, a reconciliação e a produção dos artefatos que alimentam o painel. A divisão exata e a tecnologia dependem dos resultados das fases A–C.

## Justificativa técnica verificável

Se houver filtros efetivos e dimensão de agregação suficiente, processar perto da origem pode reduzir a transferência. Verificar a hipótese comparando bytes remotos lidos, bytes de saída, bytes de download, tempo e equilíbrio de chaves e somas no mesmo recorte. Se os arquivos originais forem pequenos o suficiente e mais transparentes, avaliar a execução local integral dessa fonte com os mesmos critérios.

## Evidências utilizadas

O PDF admite originais e tratadas. Os [catálogos consultados](../fontes.md) confirmam a existência de arquivos e de conjuntos tratáveis remotamente. A documentação oficial descreve dry run e teto de bytes. Na [sessão de inicialização](../logs/2026-12-07-inicializacao.md), a proposta ainda não se apoiava em medições, esquemas diretamente inspecionados ou amostras.

## Evidências posteriores

Em 07/12/2026, a [investigação do Sicor](../logs/2026-12-07-sicor.md) registrou tamanhos e amostras do BCB. A [triagem das fontes](../logs/2026-12-07-triagem-fontes.md) localizou as opções de extração. O [diagnóstico do Sicor](../profiling/sicor.md) liga essas evidências ao [script amostral](../../src/exploration/sicor_amostras.py) e à [consulta de cobertura municipal](../../sql/exploration/sicor_cobertura_municipal.sql), que aguarda execução.

A [pipeline de aquisição e diagnóstico](../etl.md) mantém os dados em um diretório de trabalho e oferece uma execução tabular leve e outra espacial. O container pode ler um disco local ou remoto sem exigir uma integração com um provedor. A divisão de processamento das fontes de crédito segue em avaliação.

## Consequências e riscos

A opção híbrida pode exigir compatibilidade entre ambientes e versões, além de controle de custo remoto. Uma agregação prematura pode perder dimensões, ocultar duplicidades ou causar divergência monetária. Preserve o SQL e as versões e valide o recorte antes de reduzir o grão.

## Condições para reconsideração

Reconsidere se o dado tratado perder dimensões ou cobertura, se o custo estimado superar o orçamento, se houver incompatibilidade de definições, ou se o desempenho e a reprodução local forem melhores para a fonte em questão.

## Aprovação humana

Pendente. A decisão será retomada após o diagnóstico empírico. Nenhuma operação potencialmente paga foi autorizada por este registro.
