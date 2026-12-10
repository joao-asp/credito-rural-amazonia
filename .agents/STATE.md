# Estado em 09/12/2026

- Enunciado de cinco páginas conferido. Requisitos da trilha Engenharia foram extraídos e vinculados às páginas no README.
- Estrutura inicial registrada no commit `2b9d156` e sequência do Prodes/ETL registrada até `a167208` (`19` commits à frente de `origin/main`).
- Sicor em investigação (Etapas 2 e 3 para 2023 concluídas pela Rota B — BCB local). O [diagnóstico integral de 2023](../docs/profiling/sicor-2023.md) mediu `2.129.478` ordens (`1.795.709` contratos, **R$ 406.621.344.339,05**) no Brasil e `155.640` ordens (`126.682` contratos, **R$ 27.306.824.593,49**) em `750` dos `772` municípios da Amazônia Legal. Nas 9 UFs da Amazônia Legal, **68,46%** do valor (`R$ 61,21 bilhões` de `R$ 89,41 bilhões`) ficou sem correspondência no complemento municipal. Não houve duplicação de chaves no complemento em 2023 (`excesso_juncao_bruta_brl = 0,00`), e finalidade/porte/segmento ficaram 100% preenchidos na Amazônia Legal em 2023. No piloto de Roraima em 2023, Normandia concentrou `1` contrato de **R$ 3.000,00** (diferença de `+0,0007 p.p.` entre “só floresta” e “floresta + não florestal”).
- Aguardam aprovação humana: definição do universo de crédito / denominador da exposição diante dos `68,46%` sem município, regra de contagem de contratos multi-recorte, regra definitiva de exposição (floresta vs. vegetação nativa) e autorização para baixar os arquivos de 2013–2022 (~533 MB) e integrar ao `pipeline.py`.
- A [pipeline central](../pipeline.py) gera a referência municipal de 2022. Integração com Prodes e Sicor, painel, resultados e apresentação pendentes. O script de amostragem foi executado e teve saídas conferidas contra os trechos recebidos.
- Aguardam aprovação humana: universo de crédito, tratamento de ausências, regras de exposição, mapeamento de porte e instituições, chaves e critérios de junção. A tecnologia e a divisão local/remota aguardam a investigação.

- [Triagem conjunta das fontes](../docs/logs/2026-12-07-triagem-fontes.md) concluída nos catálogos. O teste de 2023 prioriza Sicor tratado, incrementos do INPE, lista do IBGE e conferência com a MDCR. Sem escolha definitiva ou acesso novo a arquivos de dados nesta triagem.

- [Comparação territorial do IBGE](../docs/logs/2026-12-07-ibge.md) concluída. As cinco listas observadas até 2022 têm os mesmos 772 códigos, presentes nas DTBs de 2013 e 2023. A lista de 2022 foi adotada conforme o [ADR-0002](../docs/adr/0002-lista-municipal-amazonia-legal.md). O [tratamento dos 21 municípios parciais](../docs/adr/0003-municipios-parcialmente-incluidos.md) foi aprovado e depende da validação do perímetro do Prodes.

- A comparação territorial, a investigação do Sicor e a consolidação documental estão em commits temáticos com títulos e descrições em português brasileiro. As mensagens dos quatro commits locais foram ajustadas sem alterar seus conteúdos. Ver [registro da sessão](../docs/logs/2026-12-07-commits.md).

- Links e backlinks de metodologia, ADRs, registros e código revisados. Consulte o [registro da sessão](../docs/logs/2026-12-07-hiperlinks.md).

- O [backlog de curto prazo](TASKS.md#próximas-entregas) prioriza o Prodes e a primeira junção de 2023. As rotas de aquisição e os caminhos locais estão no [README](../README.md#aquisição-e-armazenamento). O repositório não tem quadro GitHub Projects vinculado nesta verificação.

- A [extração e a análise](TASKS.md#próximas-entregas) têm prioridade. A primeira base registra os campos úteis à visualização, e o [mapa](../README.md#painel-e-mapa) fica para a implementação do painel.

- A [conferência inicial do Prodes](../docs/logs/2026-12-07-prodes-painel.md) encontrou 805 grupos com dado exibido em 2023, incluindo nomes repetidos. A tentativa de exportar um CSV do Maranhão no painel retornou erro.

- O [Prodes Digital de 2023](../docs/profiling/prodes-digital.md) contém campos explícitos de incremento anual e cobre os 772 códigos nas tabelas verificadas. A cobertura do município inteiro pelo produto do Prodes segue por validar.

- [Conferência das áreas do Prodes](../docs/profiling/prodes-perimetro.md) concluída para os 772 municípios. Documentação indica sobreposição entre produtos e 17 áreas diferem mais de 10% da referência IBGE 2022, com quatro casos persistentes frente a 2019. O recorte dos incrementos segue por confirmar.

- O [piloto em Buriti Bravo](../docs/profiling/prodes-buriti-bravo.md) encontrou 37,8934 km² no município inteiro e 0,4134 km² dentro da Amazônia Legal em 2023. A tabela do Cerrado coincide com o valor inteiro à precisão publicada. A validação geral continua aberta.

- A [checagem de 2023 por bioma](../docs/profiling/prodes-biomas-2023.md) encontrou área de interseção zero nas três amostras. Em Cachoeira Grande, a soma tabular de 2,5 km² ficou acima dos 2,0153 km² medidos com a malha IBGE 2022. A checagem com a malha de 2019 explicou 0,3080 km² dessa diferença.

- A [amostra aleatória](../docs/profiling/prodes-amostra-2023.md) comparou 12 municípios sorteados e Buriti Bravo com o mapa consolidado. Três casos sinalizados. O teste integral de incremento aguarda uso local do GeoTIFF. A comparação de área territorial dos 772 segue disponível.

- O [script de comparação integral](../docs/profiling/prodes-integral.md) foi implementado. Foram conferidos 772 códigos na malha oficial, 8.492 pares município–ano das tabelas e a execução de ponta a ponta com raster sintético. A medição integral com o TIFF nacional segue pendente.

- O [download retomável do GeoTIFF nacional](../docs/logs/2026-12-08-prodes-download.md) foi iniciado com `curl`. O ZIP foi retomado e concluído. O GeoTIFF foi extraído e aberto com sucesso.

- A [execução integral do Prodes em 2023](../docs/profiling/prodes-integral.md#resultado-dos-772-municípios-em-2023) mediu os 772 municípios com o GeoTIFF oficial. Foram 626 dentro da tolerância, 127 com discrepância e 19 com pendência de cobertura. A seleção da fonte e a revisão de 2013–2023 seguem abertas.

- A [investigação de Roraima](../docs/profiling/prodes-roraima.md) mostrou que os pixels sobre a camada não florestal explicam pelo menos 99,46% da diferença nos três maiores desvios de 2023. A malha de 2019 alterou cada medida em menos de 0,005 km². A frequência histórica e os demais casos ainda exigem avaliação.

- A [pipeline de ETL](../docs/etl.md) automatiza a aquisição do IBGE e do Prodes, produz a tabela tabular com 9.911 linhas e integra o diagnóstico espacial. O teste leve foi reproduzido de uma pasta vazia e offline, e o piloto espacial reproduziu Buriti Bravo no macOS. O container Linux ARM64 reproduziu os dois CSVs tabulares e a linha de Buriti Bravo.

- O [piloto de exposição de 2023](../docs/profiling/prodes-exposicao-2023.md) classificou as perdas mapeadas de 2020–2022 nos 15 municípios de Roraima. Normandia passou de baixo do limiar de 1 km² para exposto com a inclusão de vegetação não florestal. A vinculação ao crédito e a investigação da cobertura municipal seguem abertas.

- O [Registro de qualidade dos dados e limitações da análise](../docs/limitacoes.md) foi consolidado a partir das investigações. Reúne evidências, possíveis efeitos e verificações pendentes, incluindo perdas ainda sem quantificação.

- O [registro de limitações](../docs/limitacoes.md) foi reescrito em linguagem acessível, com exemplos e explicação do efeito de cada problema.
