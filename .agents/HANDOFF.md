# Próximo passo em 17/12/2026

1. Revisar o diff da preparação para avaliação internacional, com atenção ao texto de licença, ao escopo das taxas de cobertura (valor nas 9 UFs da Amazônia Legal) e à redação do resumo bilíngue. O trabalho está registrado no [log](../docs/logs/2026-12-17-preparacao-avaliacao-internacional.md).
2. Se aprovado, enviar a branch `feat/folio-editorial` ao GitHub e abrir/mesclar uma PR para `main`; o workflow de GitHub Pages publica apenas após `push` em `main`. Não incluir os arquivos não rastreados preexistentes `editorial/` e `src/gerar_editorial.py`.
3. Antes do envio, confira `git status --short --branch` e `git diff --stat`. Os testes unitários, validador do painel e inspeção local de HTML/console já passaram nesta sessão.

# Próximo passo em 10/12/2026

Leia a [nota analítica](../docs/nota_analitica.md), o [README](../README.md), os gráficos em `docs/figuras/`, o painel em [app/index.html](../app/index.html) e o [log de preparação T09 e push](../docs/logs/2026-12-10-preparacao-t09-e-push.md).

0. **Conclusão de T09 e entrega final (antes de 10/12/2026 às 12h):**
   - Branch `backup-pre-limpeza` criada localmente em `3793203`; `docs/logs/historico_uso_de_ia.md` removido do histórico da `main` via `git rebase`, restaurado localmente em disco e ignorado em `.gitignore`. Ver [log da sessão](../docs/logs/2026-12-10-limpeza-historico-e-mvp.md);
   - Confirmar no GitHub (`Settings → Pages → Source: GitHub Actions`) que o workflow `Testes e GitHub Pages` está verde e que o painel publicado responde em `https://joao-asp.github.io/credito-rural-amazonia/`;
   - Revisar [docs/limitacoes.md](../docs/limitacoes.md) com o candidato caso necessário e enviar o link do repositório dentro do prazo.
3. Planeje amostras de origens equivalentes em anos diferentes e teste reconciliação. Verifique metadados dos domínios, segmento da instituição por período, códigos municipais, contratos multiordem e consistência das somas. O prefixo do complemento só coincidiu com uma ordem entre os prefixos operacionais e não serve para estimar cobertura.
4. Em paralelo, confira um CSV de incrementos municipais do INPE e a lista de municípios da Amazônia Legal do IBGE. Prepare a junção de prova para 2023 e considere o agregado da MDCR como conferência de universos equivalentes. Registre as evidências comparáveis e encaminhe a proposta para revisão humana.

**Recorte até o momento.** Use a edição de 2022 do IBGE conforme o [ADR-0002](../docs/adr/0002-lista-municipal-amazonia-legal.md). Valide que o Prodes cobre o município inteiro para aplicar o [tratamento aprovado](../docs/adr/0003-municipios-parcialmente-incluidos.md).

**Checkpoint Git.** A comparação territorial, a investigação do Sicor e a consolidação documental estão em commits temáticos com títulos e descrições em português brasileiro. O conteúdo foi preservado; consulte o [registro da sessão](../docs/logs/2026-12-07-commits.md).

Ao avançar as investigações, parta da [metodologia](../docs/metodologia.md) e siga o [padrão de links e backlinks](../AGENTS.md#links-e-backlinks).

Ao montar a primeira base, preserve as chaves, dimensões e regras de medida descritas em [README](../README.md). Valide a análise antes de implementar a interface.

Para o Prodes, veja a [conferência do painel municipal](../docs/logs/2026-12-07-prodes-painel.md). Priorize obter uma fonte tabular com chave territorial verificável antes de integrar à [pipeline](../README.md#ordem-de-execução-e-tempo-aproximado).

Para o Prodes, parta dos [CSVs do Prodes Digital](../docs/profiling/prodes-digital.md) e confira a agregação dos biomas e os casos parciais antes de usar a medida na análise município-ano.

Na [verificação de perímetro](../docs/profiling/prodes-perimetro.md), confira primeiro os quatro municípios com maior discrepância persistente e os 21 parciais. Identifique a malha e as sobreposições do produto antes de somar os incrementos por bioma.

O [piloto de Buriti Bravo](../docs/profiling/prodes-buriti-bravo.md#reprodução) mostrou como medir incrementos no território inteiro e na parte interna com uma consulta pública e pequena. Replique o método em Lago do Junco e em um caso com múltiplos biomas. Para o segundo caso, compare soma das partes com área da união para investigar dupla contagem.

A [checagem de 2023](../docs/profiling/prodes-biomas-2023.md) mostrou que usar os mesmos polígonos com duas malhas muda o resultado em Cachoeira Grande. Antes de integrar à pipeline, compare o recorte vetorial com uma extração do produto consolidado Prodes Brasil, verifique cobertura e anos da série e estime o volume. Se a rota consolidada não estiver acessível, faça o piloto vetorial de 2023 com a malha de 2022, uma regra de cobertura e união de geometrias, para avaliar com João.

A [amostra com o mapa consolidado](../docs/profiling/prodes-amostra-2023.md) já foi executada. Para ampliar a validação, use o GeoTIFF nacional e a malha de 2022. Verifique classes, cobertura e georreferenciamento e comece pelo controle de Buriti Bravo e pelos três casos sinalizados. Após validar os controles, exporte os 772 resultados e uma lista de diferenças.

Use o [script integral](../docs/profiling/prodes-integral.md#execução) quando o GeoTIFF estiver disponível. A malha oficial e a legenda já foram conferidas. Comece pelo comando dos quatro municípios, registre a edição e as diferenças em relação à amostra e rode os 772 após validar os controles.

O GeoTIFF oficial já está em `data/raw/prodes/brasil/prodes_brasil_2025_v20261020.tif`. O próximo passo é rodar o [piloto de quatro municípios](../docs/profiling/prodes-integral.md#execução) sobre esse arquivo.

O [diagnóstico real de 2023](../docs/profiling/prodes-integral.md#resultado-dos-772-municípios-em-2023) está pronto. Comece por Bonfim, Boa Vista e Alto Alegre ao comparar classes, datas e versões. Confira as 19 pendências de cobertura antes da escolha da fonte. Os CSVs locais estão em `data/processed/prodes_integral/`.

A [investigação dos três maiores desvios](../docs/profiling/prodes-roraima.md) já separou floresta e vegetação não florestal. Para propor a fonte e a definição de exposição, avalie a comparabilidade anual de 2013–2023, em especial o mapeamento não florestal até 2018. Os demais desvios e as pendências de cobertura seguem em aberto.

Para reproduzir a aquisição do IBGE e Prodes, use o [guia de ETL](../docs/etl.md). O modo tabular é leve, e o integral reaproveita o GeoTIFF local. A próxima etapa de integração analítica exige decidir a regra de exposição e a extração do Sicor.

O [piloto de exposição](../docs/profiling/prodes-exposicao-2023.md) está disponível para Roraima. Para a primeira junção, obtenha o crédito de 2023 por código municipal e reconciliado com a fonte. Meça a variação associada a Normandia no piloto antes de expandir a regra e tratar a cobertura histórica.

Ao validar a junção com o Sicor, atualize o [registro de qualidade](../docs/limitacoes.md#crédito-e-junções) com a parcela em reais e contratos sem localização e com os efeitos sobre a exposição. Use esse registro para selecionar as limitações da nota analítica e da apresentação.

- Ao adicionar pontos ao [registro de limitações](../docs/limitacoes.md), use frases simples, explique termos novos e mostre como o problema pode alterar o resultado.
