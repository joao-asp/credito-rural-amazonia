# Uso de inteligência artificial

## 07/12/2026 — Inicialização

- **Ferramenta usada.** Codex para extrair e conferir o enunciado, consultar documentação pública, preparar o Git e redigir a estrutura, protocolos e backlog. As demais ferramentas citadas no planejamento ainda não participaram.
- **Preservado na proposta.** Recorte 2013–2023, unidade município-ano, dimensões do painel, análise de sensibilidade e requisitos de apresentação foram mantidos conforme as páginas 2–5 do enunciado. A aceitação pelo candidato está pendente.
- **Correção feita durante o trabalho.** A primeira escolha do Codex para extração, Swift com PDFKit, baseou-se na disponibilidade do executável e falhou porque o ambiente não tinha a licença do Xcode aceita. O código de saída 69 identificou o problema. A extração foi refeita com `pypdf` do runtime disponível e confrontada com a renderização das cinco páginas.
- **Revisão humana.** Validar os requisitos extraídos e as prioridades, revisar a redação da seção final de limitações e registrar quais contribuições foram aceitas sem alteração ou corrigidas pelo candidato. Decisões metodológicas e resultados permanecem em aberto.

Para cada nova sessão, registre ferramenta, etapa, contribuição aceita sem alteração, correções, evidência de verificação de erros e revisão do candidato. O candidato responde pelo código e pelos textos na arguição.

## 07/12/2026 — Investigação do Sicor

- **Ferramenta usada.** Codex para verificar a documentação do BCB e os modelos dbt da BD, obter amostras limitadas, automatizar a inspeção e preparar a consulta exploratória.
- **Preservado na proposta.** Os nomes dos campos foram conferidos nos cabeçalhos recebidos e nos modelos obtidos. A aceitação pelo candidato está pendente.
- **Correção.** A primeira tentativa usou para `CategoriaEmitente.csv` o mesmo diretório dos microdados e retornou HTTP 404. A URL foi conferida e corrigida para a pasta de domínios do BCB. O CSV de 565 bytes foi lido com sucesso.
- **Revisão humana.** Validar o tratamento futuro de contratos em múltiplos recortes, os limites do universo municipal e a divisão do processamento. As decisões estão abertas.

## 07/12/2026 — Triagem conjunta das fontes

Codex navegou nos catálogos públicos e localizou as opções de extração, as tabelas e os campos que precisam ser testados. As escolhas de fonte são sugestões para revisão do candidato. A leitura do catálogo do Prodes identificou que a semântica de `desmatado` ainda não está confirmada. A sessão não alterou o código de análise.

## 07/12/2026 — Comparação territorial do IBGE

Codex obteve seis listas temáticas e as DTBs de 2013 e 2023 e verificou a composição por código IBGE em Python. Corrigiu uma falha de acesso com `urllib` usando o `curl` do sistema com validação de certificado. A recomendação de usar a edição de 2022 aguarda revisão humana.

## 07/12/2026 — Registro da escolha da lista municipal

A pedido do candidato, Codex registrou a escolha da edição de 2022, a evidência por código e uma síntese para a apresentação no ADR-0002.

## 07/12/2026 — Organização dos commits

Codex examinou o estado do índice e da árvore de trabalho e agrupou as alterações em commits temáticos. A pedido do candidato, reescreveu as mensagens dos quatro commits locais em português brasileiro, preservando o conteúdo dos commits. A revisão humana dos commits e dos registros permanece pendente.

## 07/12/2026 — Links entre os registros do case

Codex ligou decisões, metodologia, logs e scripts a pedido do candidato e verificou os caminhos e âncoras locais. [Registro da sessão](docs/logs/2026-12-07-hiperlinks.md).

## 07/12/2026 — Priorização e aquisição

Codex consultou os quadros do GitHub em modo de leitura e organizou a fila de curto prazo, os locais de armazenamento e o momento de empacotar a execução. [Registro da sessão](docs/logs/2026-12-07-backlog-e-aquisicao.md).

## 07/12/2026 — Mapa do painel

Codex conferiu o requisito do painel e registrou a sequência definida pelo candidato: validar extração e análise, preparar os campos para visualização e implementar a interface na etapa de painel. [Registro da sessão](docs/logs/2026-12-07-mapa-do-painel.md).

## 07/12/2026 — Pipeline municipal e commits semânticos

Codex implementou a etapa municipal reutilizando a leitura do IBGE já conferida, verificou a saída em macOS e Linux e documentou a reprodução. A regra de commits semânticos foi solicitada pelo candidato. [Registro da sessão](docs/logs/2026-12-07-pipeline-municipal.md).

## 07/12/2026 — Conferência inicial do Prodes

Codex contou os grupos e inspecionou exemplos diretamente na tabela pública do TerraBrasilis. Os nomes de exemplo foram conferidos na referência do IBGE e a falha da exportação foi registrada. [Evidência e pendências](docs/logs/2026-12-07-prodes-painel.md).

## 07/12/2026 — Prodes Digital e Base dos Dados

Codex conferiu a transformação pública da BD, obteve as tabelas do INPE e calculou cobertura e presença de campos anuais. A seleção metodológica segue para revisão humana. [Registro da sessão](docs/logs/2026-12-07-prodes-base-dos-dados.md).

## 07/12/2026 — Regra territorial

Codex documentou e conferiu a decisão aprovada por João Augusto de Souza Paranhos sobre os 21 municípios parcialmente incluídos. [ADR-0003](docs/adr/0003-municipios-parcialmente-incluidos.md) · [Log da sessão](docs/logs/2026-12-07-tratamento-municipios-parciais.md).

## 07/12/2026 — Validação territorial do Prodes

Codex consultou a documentação oficial e conferiu as áreas dos 772 códigos em duas edições do IBGE. [Registro da sessão](docs/logs/2026-12-07-prodes-perimetro.md).

## 07/12/2026 — Prodes em Buriti Bravo

Codex consultou as fontes oficiais, executou e documentou um cruzamento espacial com dados de 2023 entre o INPE e o IBGE. O resultado local e a proposta de ampliar a validação estão disponíveis para revisão humana. [Log da sessão](docs/logs/2026-12-07-prodes-buriti-bravo.md).

## 08/12/2026 — Conferência da soma do Prodes por bioma

Codex selecionou três municípios, consultou recortes públicos e mediu a área dos polígonos dentro dos limites do IBGE. Comparou as duas edições da malha de Cachoeira Grande e registrou as divergências. A seleção da fonte para a série continua aberta à revisão humana. [Log](docs/logs/2026-12-08-prodes-biomas.md).

## 08/12/2026 — Amostra aleatória do Prodes consolidado

Codex implementou o sorteio reproduzível, comparou o mapa com a tabela em duas resoluções e registrou os casos sinalizados e as limitações. A validação definitiva e a escolha metodológica seguem abertas. [Log da sessão](docs/logs/2026-12-08-prodes-amostra.md).

## 08/12/2026 — Script integral de discrepâncias do Prodes

Codex implementou e testou o cruzamento por município e ano com o GeoTIFF e a tabela, conferiu a malha e a legenda oficiais e documentou os limites exploratórios. [Registro da sessão](docs/logs/2026-12-08-prodes-integral.md).

## 08/12/2026 — Download do GeoTIFF oficial

Codex retomou e completou a transferência, extraiu e verificou a leitura do GeoTIFF e atualizou o guia para o comando `python3` no macOS. [Estado da transferência](docs/logs/2026-12-08-prodes-download.md).

## 08/12/2026 — Execução real do Prodes em 2023

Codex executou os quatro controles e mediu os 772 municípios com o GeoTIFF oficial. Conferiu os CSVs e documentou as divergências e a cobertura. A escolha da fonte segue para revisão humana. [Registro](docs/logs/2026-12-08-prodes-execucao-2023.md).

## 08/12/2026 — Discrepâncias do Prodes em Roraima

Codex mediu a coincidência do raster com as camadas florestais, não florestais e de polígonos pequenos e testou a malha municipal de 2019. Consultou a documentação histórica do INPE e registrou a diferença de frequência da série. [Registro da investigação](docs/logs/2026-12-08-prodes-roraima.md).

## 08/12/2026 — Extração reproduzível e container

Codex integrou downloads verificados do IBGE e do Prodes à pipeline, preparou o ambiente portátil e testou as entradas de uma pasta vazia e offline. A seleção de fontes e a definição analítica continuam em revisão. [Registro da sessão](docs/logs/2026-12-08-etl.md).

## 08/12/2026 — Piloto de exposição de 2023

Codex extraiu as camadas públicas de 2020 a 2022, cruzou os contornos municipais e testou a classificação com e sem o componente não florestal. A escolha da regra definitiva segue para revisão humana. [Registro](docs/logs/2026-12-08-prodes-exposicao.md).

## 08/12/2026 — Registro de qualidade dos dados

Codex consolidou evidências, efeitos possíveis e pendências no [registro de qualidade e limitações](docs/limitacoes.md). O documento serve de base para a revisão e a redação final do candidato. [Log](docs/logs/2026-12-08-registro-limitacoes.md).

## 08/12/2026 — Linguagem do registro de limitações

Codex simplificou a redação do [documento](docs/limitacoes.md) a pedido de João, preservando números e referências. [Registro da revisão](docs/logs/2026-12-08-linguagem-limitacoes.md).

## 09/12/2026 — Auditoria do repositório e Etapa 1 do Sicor/MDCR

- **Ferramenta usada.** Antigravity para auditar o estado do repositório, executar a suíte de testes existente, consultar os tamanhos individuais dos arquivos do Sicor no BCB via HTTP `HEAD`, persistir os 3 CSVs de domínio e os prefixos de 64 KB localmente, reproduzir `src/exploration/sicor_amostras.py` e inspecionar o esquema e a disponibilidade da API OData da MDCR.
- **Preservado e verificado.** Mantidas todas as decisões metodológicas aprovadas e os limites de transferência (< 2 MB). Confirmado pelos metadados OData (`$metadata` e `/documentacao`) que a MDCR não cruza município com porte e segmento de IF, e verificado empiricamente que a API de dados retornou HTTP `500` e `504` nos testes de `09/12/2026`.
- **Revisão humana.** Escolher entre BigQuery (Rota A) ou arquivos públicos do BCB (Rota B) para executar a medição de cobertura municipal de 2023 na Etapa 2. [Log da sessão](docs/logs/2026-12-09-sicor-etapa1.md).

## 09/12/2026 — Cobertura municipal do Sicor 2023 e piloto de Roraima

- **Ferramenta usada.** Antigravity para baixar os dois arquivos oficiais aprovados (`2023` + `complemento`), implementar o diagnóstico em streaming com `Decimal` em [src/exploration/sicor_cobertura_2023.py](src/exploration/sicor_cobertura_2023.py), criar os testes sintéticos em [tests/test_sicor_cobertura_2023.py](tests/test_sicor_cobertura_2023.py) e gerar as medições reais de 2023 e o cruzamento com o piloto de Roraima.
- **Verificado.** Todos os 4 testes unitários passaram e a soma das cinco classes de cobertura fechou exatamente ao centavo com o total do Brasil (`R$ 406.621.344.339,05`).
- **Revisão humana.** Aprovar universo/denominador diante dos `68,46%` sem município nas 9 UFs da Amazônia Legal, regra de contratos multi-recorte, regra de exposição e download dos anos 2013–2022 antes de alterar `pipeline.py`. [Log da sessão](docs/logs/2026-12-09-sicor-2023-cobertura.md).

## 09/12/2026 — Viés de cobertura, ADRs aprovados e base analítica 2013–2023

- **Ferramenta usada.** Antigravity para baixar `FonteRecursos.csv` e os arquivos anuais `2013–2022` do Sicor, medir o viés de cobertura por porte e segmento nas 9 UFs em 2023, registrar os ADRs `0001`, `0004` e `0005`, implementar [src/sicor.py](src/sicor.py), integrar `--etapa base-analitica` em [pipeline.py](pipeline.py) e gerar/validar a base final `2013–2023`.
- **Verificado.** Todos os `6` testes unitários passaram, `--etapa prodes-tabular --offline` permaneceu funcional, a execução integral `2013–2023` rodou em `10m50s` com conservação exata ao centavo (`R$ 192.763.540.506,39`) entre `base_municipio_ano.csv` (`8.492` linhas) e `base_credito_recortes_municipio_ano.csv` (`55.260` linhas).
- **Revisão humana.** As decisões de metodologia e definição de exposição foram aprovadas pelo candidato em `09/12/2026`. Seguem para a etapa seguinte a análise descritiva dos recortes (`T06`), o painel (`T07`) e a revisão final com o candidato (`T08–T09`). [Log dos ADRs](docs/logs/2026-12-09-adrs-e-vies-sicor.md) · [Log da base 2013–2023](docs/logs/2026-12-09-base-analitica-2013-2023.md).

## 09/12/2026 — Análise descritiva, gráficos PNG e nota analítica (T06)

- **Ferramenta usada.** Antigravity para implementar [src/analise.py](src/analise.py) e [tests/test_analise.py](tests/test_analise.py), instalar `matplotlib==3.11.2`, gerar as tabelas em `data/processed/analise/` e os 5 gráficos em `docs/figuras/`, e redigir [docs/nota_analitica.md](docs/nota_analitica.md).
- **Verificado.** Todos os 7 testes unitários passaram após as edições, a conservação de `R$ 192.763.540.506,39` foi confirmada entre os CSVs da base e os recortes, e todos os 5 gráficos PNG foram inspecionados visualmente para corrigir sobreposições de rótulos e legendas.
- **Revisão humana.** Revisar a redação da nota analítica antes da entrega final e prosseguir para o painel HTML/JS (`T07`). [Log da sessão](docs/logs/2026-12-09-analise-descritiva.md).

## 09/12/2026 — Painel HTML/JS interativo, exportação automatizada e CI/GitHub Pages (T07)

- **Ferramenta usada.** Antigravity para implementar [src/painel.py](src/painel.py), integrar `--etapa painel` em [pipeline.py](pipeline.py), construir a interface estática em [app/index.html](app/index.html), [app/styles.css](app/styles.css) e [app/app.js](app/app.js), configurar [.github/workflows/ci-pages.yml](.github/workflows/ci-pages.yml) e criar [tests/test_painel.py](tests/test_painel.py).
- **Correções durante a validação.** A primeira inspeção visual no navegador mostrou colchetes sobrando nos links removidos de `nota_analitica.md` dentro de `app/data/` e ticks fracionários no eixo Y do gráfico anual; ambos foram corrigidos e re-validados visualmente.
- **Verificado.** Os 10 testes unitários e `python3 -m src.painel --validar app` passaram após a última edição, confirmando GeoJSON dos 772 municípios com `980,8 KB` (`< 2 MB`), conservação exata de `R$ 192.763.540.506,39` e renderização local em Playwright sem erros de console/HTTP/JS.
- **Revisão humana.** Após o `push` autorizado pelo candidato (`T09`), confirmar nas configurações do repositório no GitHub que a origem do GitHub Pages está definida como *GitHub Actions*. [Log da sessão](docs/logs/2026-12-09-painel-e-ci.md).

## 09/12/2026 — Refinamento de UX e layout do painel (T07)

- **Ferramenta usada.** Antigravity para refatorar apenas [app/index.html](app/index.html), [app/styles.css](app/styles.css) e [app/app.js](app/app.js) conforme solicitação de revisão visual do candidato (sem alterar dados nem `pipeline.py`).
- **Mudanças aplicadas.** Cabeçalho reduzido, filtros movidos para sidebar esquerda (`280px`) recolhível, regras de exposição traduzidas para linguagem clara com caixa explicativa dinâmica, checkbox dos 751 municípios com tooltip, popover `Como ler este painel (?)`, legenda de faixas em R$ no mapa, KPIs enxugados para 4 cards e barras inferiores em Title Case com ocultação de categorias zeradas e nota única por card.
- **Verificado.** `10` testes unitários e `python3 -m src.painel --validar app` aprovados; validação visual no Playwright (`0` erros de console/HTTP/JS) e geração de novos prints limpos para os slides (`T08`). [Log da sessão](docs/logs/2026-12-09-painel-ux.md).
