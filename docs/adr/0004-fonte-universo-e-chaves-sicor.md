# ADR-0004 — Fonte oficial, universo de crédito e regras de agregação do Sicor

- Identificador: ADR-0004
- Data do registro: 2026-12-09
- Status: aprovada
- Responsável pela aprovação: João Augusto de Souza Paranhos

## Contexto e problema

O case exige medir o crédito rural contratado por município e ano (2013–2023), com valor contratado, número de contratos e desagregações por finalidade, porte do produtor e tipo de instituição financeira. Na investigação do Sicor, confirmou-se no manual oficial (`manualDadosSicorCompleto.pdf`, pp. 2, 8 e 12) que o código IBGE do município (`CD_IBGE_MUNICIPIO`) existe apenas na tabela complementar `sicor_complemento_operacao_basica` (relação `0..1` com `sicor_operacao_basica_estado`), publicada pelo BCB para crédito rural público/equalizado ou com Proagro.

Em 2023, essa restrição deixou `66,65%` do valor nacional (`R$ 271,01 bilhões` de `R$ 406,62 bilhões`) e `68,46%` do valor nas 9 UFs da Amazônia Legal (`R$ 61,21 bilhões` de `R$ 89,41 bilhões`) sem correspondência no complemento municipal. Além disso, a API OData da MDCR não cruza município com porte e segmento de IF. [Diagnóstico de 2023](../profiling/sicor-2023.md) · [Inventário e esquema da MDCR](../schemas/sicor.md).

## Alternativas consideradas

1. Usar a API OData da MDCR como fonte principal (inviável: tabelas separadas não cruzam município × finalidade × porte × segmento).
2. Consultar a Base dos Dados no BigQuery (exige credenciais GCP e repete a mesma separação estrutural do BCB).
3. **Adotar os microdados públicos oficiais do BCB em processamento local em streaming (`Decimal`)**, definindo explicitamente o universo localizável pelo complemento como universo analítico municipal.

## Decisão

1. **Fonte e reprodutibilidade:** utilizar os arquivos públicos oficiais do Banco Central (`SICOR_OPERACAO_BASICA_ESTADO_AAAA.gz` de 2013 a 2023, `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz` e os 4 CSVs de domínio `Empreendimento.csv`, `CategoriaEmitente.csv`, `SICOR_LISTA_IFS.csv` e `FonteRecursos.csv`), processados localmente em streaming com aritmética exata `Decimal`. Como o BCB re-publica os `.gz` diariamente, o download ao vivo não trava em `SHA-256` fixo — o pipeline registra `Last-Modified`, tamanho e `SHA-256` obtidos em um manifesto de execução (`manifesto_sicor.json`).
2. **Universo de crédito:** o universo da análise municipal é formado pelas operações (`REF_BACEN`, `NU_ORDEM`) localizáveis com código IBGE válido nos 772 municípios da Amazônia Legal ([ADR-0002](0002-lista-municipal-amazonia-legal.md)) via `sicor_complemento_operacao_basica` (crédito rural público/equalizado ou enquadrado no Proagro). Os `~68%` sem município nas 9 UFs são documentados como limitação estrutural dos microdados públicos e quantificados por ano, UF, fonte de recurso, porte e segmento de IF ([Registro de limitações](../limitacoes.md)).
3. **Chaves e agregação:**
   - **Valor contratado (`R$`):** somar `VL_PARC_CREDITO` por ordem válida `(REF_BACEN, NU_ORDEM)`, garantindo via agrupamento prévio ou verificação de cardinalidade que o cruzamento com o complemento não duplique valores.
   - **Número de contratos:** contar valores distintos de `REF_BACEN` dentro do grão ou recorte exibido (registrando explicitamente a não-aditividade entre municípios/finalidades quando um mesmo contrato possui mais de uma ordem em grupos distintos).
   - **Dimensões:** preservar explicitamente todas as categorias históricas de porte (`5555`, `7777`, `8888`) e eventuais códigos ausentes/sem segmento em vez de descartar ou reclassificar silenciosamente.

## Evidências utilizadas

- [Manual oficial de dados do Sicor](https://www.bcb.gov.br/htms/sicor/manualDadosSicorCompleto.pdf) (pp. 2, 8 e 12 — relação `0..1`).
- [Diagnóstico integral do Sicor 2023](../profiling/sicor-2023.md) e [script exploratório](../../src/exploration/sicor_cobertura_2023.py).
- [Log da Etapa 1](../logs/2026-12-09-sicor-etapa1.md) e [Log da cobertura 2023](../logs/2026-12-09-sicor-2023-cobertura.md).

## Consequências e riscos

A base municipal representa com fidelidade o crédito rural localizável (predominantemente controlado/equalizado/Proagro), mas sub-representa bancos privados (`91,48%` sem complemento nas 9 UFs em 2023) e médios/grandes produtores frente aos pequenos (`28,94%` sem complemento). Essa assimetria deve constar na nota analítica, no confronto com os `36%` da CPI e na apresentação. [Metodologia](../metodologia.md).

## Aprovação humana

Aprovada por João Augusto de Souza Paranhos em 09/12/2026 para orientar a integração no `pipeline.py` e a geração da base 2013–2023.
