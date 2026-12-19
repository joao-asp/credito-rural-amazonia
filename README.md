# Rural Credit and Deforestation in the Legal Amazon (2013–2023)

**A descriptive, non-causal study** of rural credit and recent deforestation (2013–2023), combining Banco Central do Brasil (BCB) Sicor microdata with INPE Prodes Digital across the **772 municipalities** of Brazil's Legal Amazon. It covers approximately **R$ 192.76 billion in nominal credit with a municipality code**.

**Data Gap & Coverage Audit:** In the nine Legal Amazon states, the share of credit value without a municipality code in Sicor rose from **37.68% in 2013 to 68.46% in 2023**. In 2023, **91.48% of private-bank credit value** lacked a municipality code. These structural gaps hide a substantial part of rural credit and create uneven coverage across lenders and producer groups.

**Engineering:** Streaming Python ETL with low memory use (~50 MB RAM), exact `Decimal` arithmetic, hash-based joins, and unit tests.

**Dashboard:** [Open the public interactive dashboard](https://joao-asp.github.io/credito-rural-amazonia/) · [View the source repository](https://github.com/joao-asp/credito-rural-amazonia)

**Reproduce locally** (full ETL requires the source files; `--offline` prevents downloads):

```sh
python3 pipeline.py --etapa prodes-tabular
python3 -B pipeline.py --etapa base-analitica --offline
python3 -m unittest discover -s tests -v
```

**License:** Project code and documentation are under the MIT License. Original official microdata from Sicor/BCB, Prodes Digital/INPE, and IBGE remain subject to their respective public terms.

<a id="versao-em-portugues"></a>

## Versão em português

### Crédito Rural e Desmatamento na Amazônia Legal (2013–2023)

[![CI](https://github.com/joao-asp/credito-rural-amazonia/actions/workflows/ci-pages.yml/badge.svg)](https://github.com/joao-asp/credito-rural-amazonia/actions/workflows/ci-pages.yml)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Docker reproduzível](https://img.shields.io/badge/Docker-Reprodut%C3%ADvel-2496ED?logo=docker&logoColor=white)
![Painel HTML, CSS e JavaScript](https://img.shields.io/badge/Painel-HTML%2FCSS%2FJS%20%28SVG%20puro%29-2D6A4F?logo=javascript&logoColor=white)
[![Demonstração ao vivo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-1B4332?logo=githubpages&logoColor=white)](https://joao-asp.github.io/credito-rural-amazonia/)


Pipeline de engenharia de dados, análise descritiva e painel interativo estático que cruzam os microdados públicos de crédito rural do **Banco Central (Sicor)** com os registros anuais de desmatamento do **INPE (Prodes)** nos **772 municípios** da Amazônia Legal (IBGE 2022), entre **2013 e 2023**.

> Projeto desenvolvido como case final para Estagiário de Pesquisa e Tecnologia na **Impacta Finanças Sustentáveis** (Trilha Engenharia) por **João Augusto de Souza Paranhos**.

**Licença:** o código e a documentação do projeto estão sob licença MIT. Os microdados oficiais originais do Sicor/BCB, Prodes Digital/INPE e IBGE seguem sob seus respectivos termos públicos.

**Acesso rápido:**
- **Painel interativo publicado:** <https://joao-asp.github.io/credito-rural-amazonia/>
- **Apresentação executiva (PDF):** [apresentacao.pdf](apresentacao.pdf)
- **Nota analítica completa:** [docs/nota_analitica.md](docs/nota_analitica.md)
- **Qualidade dos dados e limitações:** [docs/limitacoes.md](docs/limitacoes.md)
- **Relato crítico de uso de IA:** [USO_DE_IA.md](USO_DE_IA.md)

## O que este projeto investiga (em linguagem direta)

A pergunta central é simples: **entre o crédito rural em que o dado público informa o município, qual parcela foi registrada em municípios da Amazônia Legal com perda florestal recente entre 2013 e 2023 — e como isso varia por finalidade, porte do produtor e tipo de banco?**

Para ler os números sem confusão, dois conceitos importam logo de início:
- **Crédito localizável** é a parcela do crédito rural para a qual o dado público do Sicor/Banco Central informa um município.
- **Exposição municipal** indica que o município apresentou perda florestal acima de um limiar escolhido (por exemplo, ≥ 1 km² ou ≥ 10 km² nos três anos anteriores ao contrato). **Este estudo é estritamente descritivo:** exposição mede concentração geográfica no município e **não** prova que um contrato específico causou ou financiou desmatamento.

### Principais achados (2013–2023)

| Indicador | Resultado | Recorte / Regra |
| --- | --- | --- |
| Crédito rural localizável | **R$ 192,76 bilhões** (nominais) | 772 municípios da Amazônia Legal (2013–2023) |
| Exposição no critério principal | **97,08%** (R$ 187,14 bi) | Perda florestal ≥ 1 km² nos 3 anos anteriores |
| Exposição no critério intenso | **83,76%** (R$ 161,45 bi) | Perda florestal ≥ 10 km² nos 3 anos anteriores |
| Sensibilidade de fronteira (MA) | **−0,02 p.p.** (máx. −0,13 p.p.) | Excluindo os 21 municípios parciais do Maranhão |
| Lacuna de município no dado público | **68,46%** sem município em 2023 | 9 UFs analisadas (maior em bancos privados: 91,48%) |

Os **97,08%** no nível municipal **não contradizem** os **36%** estimados pela CPI/PUC-Rio (Souza et al., 2024): os dois estudos usam unidades espaciais diferentes (município vs. imóvel rural/CAR), recortes geográficos distintos (Amazônia Legal vs. Brasil) e períodos diferentes. A comparação detalhada está em [docs/nota_analitica.md](docs/nota_analitica.md).

## Painel interativo

O painel publicado no [GitHub Pages](https://joao-asp.github.io/credito-rural-amazonia/) funciona 100% no navegador (HTML, CSS e JavaScript com SVG puro, sem backend nem CDN externa) e permite alternar entre as quatro regras de exposição, filtrar por ano, estado, município, finalidade, porte do produtor, instituição financeira e testar o recorte de 751 municípios 100% internos à Amazônia Legal.

![Visão geral do painel interativo — critério principal (≥ 1 km² em 3 anos)](docs/figuras/painel_visao_geral.png)
*Visão geral do painel no critério principal (perda florestal ≥ 1 km² nos 3 anos anteriores): mapa coroplético dos 772 municípios, evolução anual e ranking dos 10 municípios por volume de crédito localizável.*

![Painel interativo — critério intenso (≥ 10 km² em 3 anos)](docs/figuras/painel_regra_intensa_10km2.png)
*Mesma base sob o critério mais rígido (≥ 10 km² nos 3 anos anteriores), destacando o contraste entre municípios com perda florestal mais intensa (83,76% do crédito localizável).*

## Arquitetura do pipeline

Todo o fluxo é automatizado em Python: baixa e valida as fontes públicas, cruza mais de 1 GB de microdados compactados do Sicor com leitura incremental (~50 MB de RAM) e aritmética exata em `Decimal`, gera as tabelas e gráficos de análise e exporta um pacote estático leve (< 3,2 MB) validado em CI antes de subir para o GitHub Pages.

```mermaid
flowchart LR
    subgraph F["1. Fontes Públicas"]
        IBGE["IBGE (2022)<br/>772 municípios + malha vetorial"]
        PRODES["INPE Prodes Digital<br/>Incremento anual (2010–2023)"]
        SICOR["BCB Sicor (2013–2023)<br/>11 arquivos anuais (~1,06 GB)"]
    end

    subgraph E["2. Ingestão e ETL (Python)"]
        ETL["Leitura incremental (~50 MB RAM)<br/>Download retomável + SHA-256<br/>Aritmética exata em Decimal<br/>Junção 1:1 (zero duplicação)"]
        BASE["Base consolidada<br/>772 mun. × 11 anos<br/>R$ 192.763.540.506,39"]
    end

    subgraph A["3. Análise e Exportação"]
        ANA["Camada Analítica<br/>4 regras + sensibilidades<br/>Nota analítica + 5 gráficos PNG"]
        WEB["Pacote Web Estático<br/>GeoJSON simplificado (980,8 KB)<br/>JSON em centavos (< 3,2 MB)"]
    end

    subgraph D["4. CI/CD e Entrega"]
        CI["GitHub Actions<br/>10 testes unitários<br/>Validador offline de app/"]
        PAGES["GitHub Pages<br/>Painel interativo publicado<br/>HTML/CSS/JS sem backend"]
    end

    IBGE --> ETL
    PRODES --> ETL
    SICOR --> ETL
    ETL --> BASE
    BASE --> ANA
    BASE --> WEB
    ANA --> CI
    WEB --> CI
    CI --> PAGES
```

## Stack tecnológica

| Camada | Tecnologias | Papel no projeto |
| --- | --- | --- |
| **Ingestão e ETL** | Python 3.11+, `Decimal`, `csv`/`gzip`, `curl` | Downloads retomáveis com hash SHA-256, leitura incremental com baixo uso de memória (~50 MB RAM) e conservação exata ao centavo |
| **Geoprocessamento e Gráficos** | GeoJSON, Prodes Digital/GeoTIFF, `matplotlib` | Checagem espacial pixel a pixel (piloto RR / 2023), simplificação topológica da malha (980,8 KB) e geração dos 5 gráficos PNG |
| **Painel Interativo** | HTML5, CSS3, JavaScript (Vanilla), SVG puro | Mapa coroplético, filtros cruzados em tempo real e aba integrada de nota analítica, sem dependências externas |
| **Reprodutibilidade** | Docker (`python:3.11-slim`), `requirements*.txt` | Execução padronizada em container ou ambiente local |
| **CI/CD e Hospedagem** | GitHub Actions, `unittest`, GitHub Pages | 10 testes unitários + validação estrutural e de conservação de valor do painel a cada push, com deploy automático |

## CI/CD e deploy automatizado

O workflow [.github/workflows/ci-pages.yml](.github/workflows/ci-pages.yml) automatiza a validação e a publicação do projeto sempre que há um `push` na branch `main` (ou disparo manual via `workflow_dispatch`):

1. **Job `test-and-validate`:** configura Python 3.11 com cache de dependências, executa os **10 testes unitários** (`python3 -m unittest discover -s tests -v`) e roda `python3 -m src.painel --validar app`, verificando integridade dos arquivos e conservação exata de valor no painel estático — tudo offline, sem precisar baixar os dados brutos.
2. **Job `deploy`:** só executa se a validação passar. Empacota o diretório `app/` com `actions/upload-pages-artifact` e publica automaticamente no GitHub Pages via `actions/deploy-pages`.

## Como executar localmente

### Requisitos

- **Python 3.11+** (testado em Python 3.11.3 no macOS Apple Silicon e `python:3.11-slim` no Docker) e `curl` disponível no sistema.
- Instale todas as dependências do pipeline, gráficos, painel e testes:

```sh
pip install -r requirements.txt
```

*(O [Dockerfile](Dockerfile) usa [requirements-prodes.txt](requirements-prodes.txt) para manter a imagem enxuta na etapa de extração/Prodes; para gerar os gráficos PNG também entra `matplotlib` via [requirements.txt](requirements.txt) ou [requirements-analise.txt](requirements-analise.txt).)*

### Ordem de execução

Execute os comandos a partir da raiz do repositório:

| Ordem | Comando | O que faz | Volume / Tempo aproximado |
| --- | --- | --- | --- |
| 1 | `python3 pipeline.py --etapa prodes-tabular` | **Teste rápido recomendado:** baixa a lista oficial IBGE 2022 e os CSVs do Prodes Digital e gera a tabela municipal e de incrementos. | ~1,34 MB · < 10 s |
| 2 | `python3 -B pipeline.py --etapa base-analitica --baixar-sicor` | **Base completa 2013–2023:** baixa os microdados do Sicor (11 arquivos anuais + complemento + domínios), junta em leitura incremental com `Decimal` e aplica as 4 regras de exposição. *(Com os arquivos já baixados, use `--offline`.)* | ~1,06 GB compactados · ~11 min no Apple Silicon |
| 3 | `python3 -m src.analise` | Calcula as tabelas-resumo (evolução anual, recortes por finalidade/porte/IF, sensibilidades e comparação com a CPI) e gera os 5 gráficos PNG em `docs/figuras/`. | Leitura local · ~3 s |
| 4 | `python3 pipeline.py --etapa painel --offline` | Exporta e compacta os dados do painel em `app/data/` (GeoJSON simplificado de 980,8 KB, JSON em centavos exatos e nota analítica). | Leitura local · ~5 s |
| 5 | `python3 -m unittest discover -s tests -v && python3 -m src.painel --validar app` | Roda os **10 testes unitários** e valida integridade e conservação de valor do painel (mesma checagem do GitHub Actions). | Offline · < 1 s |
| Opcional | `python3 pipeline.py --etapa prodes-integral --baixar-raster` | Baixa o GeoTIFF nacional do Prodes (2,03 GB) e reproduz a checagem espacial pixel a pixel de 2023 e o piloto de Roraima. | ~2,08 GB (~5 GB extraídos) · ~10 min no Apple Silicon |

Para abrir o painel localmente logo após clonar (sem precisar rodar o passo 2, pois `app/data/` já está versionado):

```sh
python3 -m http.server 8000 --directory app
```

## Próximos passos (evolução do MVP)

Este projeto foi desenhado como um **MVP sólido e reprodutível**, e as limitações mapeadas em [docs/limitacoes.md](docs/limitacoes.md) apontam diretamente para as próximas evoluções de metodologia e produto:

- **Métricas proporcionais e contínuas de exposição:** os cortes absolutos atuais (`≥ 1 km²` e `≥ 10 km²` em 3 anos) funcionam como limiares operacionais claros, mas tratam municípios de tamanhos muito distintos de forma igual (`1 km²` representa `0,2%` de um município de `500 km²`, contra `0,002%` em um de `50.000 km²`). O próximo passo é manter o critério atual como linha de base e adicionar uma camada de robustez com **taxa relativa à floresta inicial** (`perda_3anos / floresta_inicial`), taxa sobre a área municipal, **indicadores contínuos** (sem binarizar tudo em sim/não) e regras combinadas (`≥ 1 km²` e percentual mínimo sobre a floresta).
- **Escala do imóvel rural (CAR / glebas) e lacuna de cobertura:** integrar cruzamentos espaciais com polígonos do CAR e glebas georreferenciadas do Sicor quando disponíveis, reduzindo a distância entre a leitura municipal e a propriedade rural e mitigando a ausência de código municipal no dado público (`68,46%` nas 9 UFs em 2023, sobretudo em bancos privados).
- **Deflação monetária e vegetação não florestal:** aplicar deflação por índice oficial (IPCA) para comparar volumes em reais constantes e estender a série histórica para vegetação nativa não florestal (como savana/lavrado e Cerrado).
- **Evolução do painel e automação:** permitir alternar no dashboard entre exposição binária e contínua/proporcional, adicionar comparação direta entre municípios e agendar atualizações periódicas no GitHub Actions a cada nova safra anual publicada pelo Banco Central e pelo INPE.

## Estrutura do repositório e documentação

| Caminho | Conteúdo |
| --- | --- |
| `apresentacao.pdf` | Apresentação executiva final (PDF pronto para leitura e apresentação oral). |
| `src/` e `pipeline.py` | Código-fonte modular do pipeline de ingestão, ETL, análise e exportação do painel. |
| `app/` e `app/data/` | Painel web estático ([app/index.html](app/index.html)) e pacote de dados versionado (< 3,2 MB) publicado no GitHub Pages. |
| `docs/figuras/` | 5 gráficos analíticos PNG gerados por [src/analise.py](src/analise.py) e capturas do painel. |
| `tests/` | Suíte de 10 testes unitários cobrindo aquisição, checagem raster, cobertura do Sicor, junção 2013–2023, cálculos analíticos e painel. |
| `.github/workflows/ci-pages.yml` | Pipeline de CI/CD (testes, validação do painel e deploy no GitHub Pages). |
| `data/raw/` | Arquivos brutos baixados das fontes públicas (**ignorados pelo Git**). |
| `data/processed/` | Bases consolidadas geradas localmente (`base_municipio_ano.csv`, `base_credito_recortes_municipio_ano.csv`, `cobertura_sicor_anual_2013_2023.csv`, `validacao_sicor_2013_2023.json` e tabelas-resumo). |

### Documentação técnica e metodológica

- **Metodologia e decisões arquiteturais (ADRs 0001–0005):** [docs/metodologia.md](docs/metodologia.md) · [docs/adr/](docs/adr/)
- **Dicionário de dados e esquemas:** [docs/dicionario.md](docs/dicionario.md) · [docs/schemas/sicor.md](docs/schemas/sicor.md)
- **Guia de ETL e execução em Docker:** [docs/etl.md](docs/etl.md)
- **Nota analítica e comparação com a CPI/PUC-Rio:** [docs/nota_analitica.md](docs/nota_analitica.md)
- **Qualidade dos dados e limitações:** [docs/limitacoes.md](docs/limitacoes.md)
- **Uso de inteligência artificial:** [USO_DE_IA.md](USO_DE_IA.md)
