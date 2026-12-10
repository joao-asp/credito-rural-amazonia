# Sessão de 09/12/2026 — Painel HTML/JS interativo, exportação e CI do GitHub Pages (T07)

## Escopo e objetivos

Construir o painel estático interativo em HTML/CSS/JS (`app/`), automatizar a exportação dos artefatos leves a partir da base analítica e da malha IBGE 2022 (`pipeline.py --etapa painel` via [src/painel.py](../../src/painel.py)), configurar o fluxo de testes e publicação automática no GitHub Pages ([.github/workflows/ci-pages.yml](../../.github/workflows/ci-pages.yml)) e validar tanto os cálculos quanto a renderização local em navegador.

## Fontes e arquivos acessados

- `data/processed/base_municipio_ano.csv` (`8.492` linhas)
- `data/processed/base_credito_recortes_municipio_ano.csv` (`55.260` linhas)
- `data/processed/cobertura_sicor_anual_2013_2023.csv` (`22` linhas)
- `data/raw/ibge/malha-2022/Mun_Amazonia_Legal_2022.shp` (`772` polígonos municipais)
- [Nota analítica](../nota_analitica.md) e figuras `01_evolucao_valor_e_cobertura.png` e `02_exposicao_sensibilidades_anual.png` em [docs/figuras/](../figuras/)

## Alterações implementadas

- **Exportação e validação ([src/painel.py](../../src/painel.py) e [pipeline.py](../../pipeline.py)):**
  - Integrado `--etapa painel` (e `--saida-painel`) em `pipeline.py`, mantendo `--etapa ibge` e `--etapa prodes-tabular` leves e inalterados.
  - Gerados em `app/data/`:
    - [municipios_amazonia_legal.geojson](../../app/data/municipios_amazonia_legal.geojson) (`980,8 KB`, abaixo do teto de `2 MB`, simplificado com tolerância `0.01`, preservação topológica e `4` casas decimais, mantendo todos os `772` códigos IBGE e a propriedade `inclusao_parcial`);
    - [painel_dados.json](../../app/data/painel_dados.json) (`1.859,6 KB`, armazenando valores em centavos inteiros exatos e preservando todos os `6` segmentos de IF e os portes históricos `5555`, `7777` e `8888`, somando exatamente `19.276.354.050.639` centavos = `R$ 192.763.540.506,39`);
    - [nota_analitica.md](../../app/data/nota_analitica.md) e figuras em `app/data/figuras/`.
  - Implementado `python3 -m src.painel --validar app` para checar integridade dos assets, caminhos relativos (`./data/...`), contagem dos `772` municípios (`21` parciais) e conservação monetária no CI sem depender de `data/`.
- **Interface estática ([app/index.html](../../app/index.html), [app/styles.css](../../app/styles.css), [app/app.js](../../app/app.js)):**
  - JavaScript puro sem dependências externas de CDN, funcionando integralmente por caminhos relativos `./data/...`.
  - **Aba 1 (`Explorar Exposição & Mapa`):** filtros por ano (`2013–2023`), UF, município, finalidade, porte do produtor, segmento de IF, seletor das 4 regras do [ADR-0005](../adr/0005-definicao-exposicao-desmatamento.md), checkbox de sensibilidade dos 751 municípios ([ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md)), 5 cartões de KPI (com aviso de não-aditividade de contratos e cobertura nas 9 UFs), mapa coroplético SVG interativo com zoom/pan/tooltip, evolução anual clicável, barras comparativas por dimensão e Top 10 municípios.
  - **Aba 2 (`Nota Analítica & Limitações`):** destaques executivos e renderização Markdown segura da nota analítica completa, incluindo tabelas e figuras.
- **CI/CD ([.github/workflows/ci-pages.yml](../../.github/workflows/ci-pages.yml)):**
  - Dispara em `push` para `main` e `workflow_dispatch`; instala dependências de teste, roda `python3 -m unittest discover -s tests -v`, executa `python3 -m src.painel --validar app` e publica `app/` com `actions/deploy-pages@v4`.
- **Testes ([tests/test_painel.py](../../tests/test_painel.py)) e documentação ([docs/etl.md](../etl.md)):**
  - Adicionados testes unitários sintéticos, testes negativos de conservação de centavos, verificação integral de `app/` e validação de CLI `--etapa painel`.

## Comandos executados e resultados reais

- `python3 pipeline.py --etapa painel --offline` → código `0` (`772 municípios (21 parciais), GeoJSON=980.8 KB, JSON=1859.6 KB, valor=192763540506.39 BRL`).
- `python3 -m unittest discover -s tests -v` → código `0`, **`10` testes passaram** em `0,263s`.
- `python3 -m src.painel --validar app` → código `0`, painel válido (`772` municípios, `21` parciais, `GeoJSON=980.8 KB`, `valor=192763540506.39 BRL`).
- Inspeção local em navegador headless (Playwright + `ThreadingHTTPServer` em `127.0.0.1` com elevação apenas para binding de porta local):
  - `console=0`, `page=0`, `http=0` (nenhum erro de JS ou 404).
  - Inicial: `R$ 192,76 bi` / `R$ 187,14 bi` / `97,08%` / `55,97%` sem município (acumulado 9 UFs) / `772` polígonos SVG.
  - Checkbox 751 municípios: `R$ 190,97 bi` / `97,06%`.
  - Sensibilidades: `3a_10km2=83,76%`, `ano_t_10km2=59,92%`.
  - Ano `2023`: `R$ 27,31 bi` / `68,46%` sem município nas 9 UFs.
  - Aba 2: `2` tabelas renderizadas e imagens carregadas (`naturalWidth > 0`).
  - Correção aplicada após primeira leitura visual dos screenshots: ajustada a limpeza dos links locais para os ADRs em `src/painel.py` (evitando colchetes soltos) e arredondamento dos ticks do eixo Y em `app/app.js` (`0`, `8`, `16`, `24`, `32`), seguido de re-exportação, re-execução dos testes e nova inspeção visual aprovada.

## Pendências e decisões abertas

- Nenhuma alteração metodológica pendente; `app/` já reflete integralmente os ADRs `0001` a `0005`.
- No repositório do GitHub, após o `push` autorizado pelo candidato (`T09`), confirmar que *Settings → Pages → Source* esteja configurado como **GitHub Actions** para publicar a primeira execução do workflow.
- Próximos passos: elaborar `apresentacao.pdf` (`T08`) e concluir revisão final/publicação (`T09`).
