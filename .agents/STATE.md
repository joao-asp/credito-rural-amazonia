# Estado em 17/12/2026 — preparação para avaliação internacional

- Criados [LICENSE](../LICENSE) com MIT (2026, João Augusto de Souza Paranhos), resumo executivo em inglês no topo do [README](../README.md) e aviso discreto em inglês no cabeçalho do [dashboard](../app/index.html).
- A redação dos percentuais foi conferida em [validação integral do Sicor 2013–2023](../docs/profiling/base-analitica-2013-2023.md) e [cobertura do Sicor em 2023](../docs/profiling/sicor-2023.md): 37,68% sem código municipal nas 9 UFs em 2013, 68,46% em 2023 e 91,48% no crédito de bancos privados em 2023.
- Verificações locais: 10 testes unitários aprovados, validador do painel íntegro para 772 municípios, parser HTML sem erro e dashboard local carregado com 772 geometrias e sem erros de console/page error.
- Alterações restritas a licença, documentação e apresentação do cabeçalho do dashboard. ETL, SQL, cálculos, `data/` e `apresentacao.pdf` não foram alterados. Arquivos não rastreados preexistentes `editorial/` e `src/gerar_editorial.py` foram preservados.
- Publicação concluída por meio da [PR #1](https://github.com/joao-asp/credito-rural-amazonia/pull/1), merge commit `2ff254a4fd15b7d5dc307e396200e5412f4a36ad`; workflow `50684918805` passou nos jobs de testes/validação e deploy. O dashboard público serve o resumo em inglês (ver [log da sessão](../docs/logs/2026-12-17-preparacao-avaliacao-internacional.md)).

# Estado em 09/12/2026

- **10/12/2026 — evolução do MVP, limpeza de histórico e envio à `main`:** criada branch local de backup `backup-pre-limpeza` em `3793203`, commitadas as seções de próximos passos (MVP) em [README.md](../README.md) e [nota analítica](../docs/nota_analitica.md) + revisão de [USO_DE_IA.md](../USO_DE_IA.md) (`cf53f99`), removido `docs/logs/historico_uso_de_ia.md` do histórico da `main` via `git rebase` e adicionado ao [.gitignore](../.gitignore). Detalhes em [log de limpeza de histórico](../docs/logs/2026-12-10-limpeza-historico-e-mvp.md).
- Enunciado de cinco páginas conferido. Requisitos da trilha Engenharia foram extraídos e vinculados às páginas no README.
- Estrutura inicial registrada no commit `2b9d156` e sequência do Prodes/ETL registrada até `a167208` (`19` commits à frente de `origin/main`).
- Base analítica **2013–2023 concluída e integrada ao `pipeline.py`** (`--etapa base-analitica`, sem afetar o modo leve `--etapa prodes-tabular`). Ver [validação integral](../docs/profiling/base-analitica-2013-2023.md) e [dicionário](../docs/dicionario.md).
- Saídas geradas em `data/processed/`: `base_municipio_ano.csv` (`8.492` linhas = `772 × 11` anos), `base_credito_recortes_municipio_ano.csv` (`55.260` linhas), `cobertura_sicor_anual_2013_2023.csv`, `validacao_sicor_2013_2023.json` e `manifesto_sicor.json`. Soma conservada ao centavo: **R$ 192.763.540.506,39** nos `772` municípios (`97,08%` exposto em `t-3..t-1 ≥ 1 km²`, `83,76%` em `≥ 10 km²`, `92,08%` no ano `t ≥ 1 km²` e `59,92%` no ano `t ≥ 10 km²`) vs. **R$ 190.968.978.488,54** nos `751` integrais (`97,06%` na regra principal).
- ADRs aprovados e versionados: [ADR-0001](../docs/adr/0001-processamento-local-e-remoto.md), [ADR-0002](../docs/adr/0002-lista-municipal-amazonia-legal.md), [ADR-0003](../docs/adr/0003-municipios-parcialmente-incluidos.md), [ADR-0004](../docs/adr/0004-fonte-universo-e-chaves-sicor.md) e [ADR-0005](../docs/adr/0005-definicao-exposicao-desmatamento.md).
- **T06 concluída:** análise descritiva completa (`2013–2023`), tabelas-resumo (`data/processed/analise/`), 5 gráficos PNG (`docs/figuras/`) e [nota analítica](../docs/nota_analitica.md) gerados e validados por [src/analise.py](../src/analise.py).
- **T07 concluída (com refinamento de UX/layout):** painel interativo estático em `app/` ([index.html](../app/index.html), [styles.css](../app/styles.css), [app.js](../app/app.js)) e [nota analítica](../docs/nota_analitica.md) em linguagem acessível sem jargões técnicos na interface (`Recente`, `Intenso`, `No ano`, `No ano intenso`, explicação da regra recolhida por padrão e remoção de referências internas); exportação automatizada via `pipeline.py --etapa painel` ([src/painel.py](../src/painel.py)), dados versionados leves em `app/data/` (`980,8 KB` GeoJSON, conservação exata de `R$ 192.763.540.506,39`) e workflow de CI/CD em [.github/workflows/ci-pages.yml](../.github/workflows/ci-pages.yml). Ver [registro inicial](../docs/logs/2026-12-09-painel-e-ci.md) e [refinamento de UX](../docs/logs/2026-12-09-painel-ux.md).
- **T08 concluída e revisada:** `apresentacao.pdf` (`13` slides 16:9, `1,58 MB`) revisado para linguagem acessível e oralidade, regenerado e inspecionado visualmente página a página; os fontes auxiliares em `docs/apresentacao/` permanecem ignorados em [.gitignore](../.gitignore).
- **T09 em finalização:** consolidados [requirements.txt](../requirements.txt), [README.md](../README.md) (com badges renderizados, link do painel, requisitos, ordem de comandos, tempos de execução e próximos passos do MVP) e [USO_DE_IA.md](../USO_DE_IA.md) enxuto (`docs/logs/historico_uso_de_ia.md` mantido localmente e ignorado no Git). Ver [log da revisão da apresentação](../docs/logs/2026-12-10-revisao-apresentacao.md), [correção dos badges](../docs/logs/2026-12-10-badges-readme.md) e [limpeza de histórico](../docs/logs/2026-12-10-limpeza-historico-e-mvp.md).
- **Suíte de testes e validação:** `10` testes unitários e `python3 -m src.painel --validar app` passando integralmente (`valor=192763540506.39 BRL`).
- Pendente para entrega final antes de **10/12/2026 às 12h**: revisão manual final do candidato em [docs/limitacoes.md](../docs/limitacoes.md) e [USO_DE_IA.md](../USO_DE_IA.md) (seção 5); o push desta correção está registrado no [log da sessão](../docs/logs/2026-12-10-badges-readme.md).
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
