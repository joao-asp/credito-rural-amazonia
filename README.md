# Crédito Rural e Desmatamento na Amazônia Legal (2013–2023)

Case final para Estagiário de Pesquisa e Tecnologia da **Impacta Finanças Sustentáveis** (Trilha Engenharia).
**Candidato:** João Augusto de Souza Paranhos · **Prazo da entrega:** 10/12/2026, às 12h (horário de Brasília).

**Estudo estritamente descritivo (não causal).** Entre 2013 e 2023, os microdados públicos do Sicor permitem localizar **R$ 192,76 bilhões** (em reais nominais) nos **772 municípios** da Amazônia Legal. Pela regra principal deste estudo (perda florestal ≥ 1 km² somada nos três anos anteriores ao contrato), **97,08%** desse valor (**R$ 187,14 bilhões**) foi contratado em municípios expostos a desmatamento recente — caindo para **83,76%** quando se exige perda ≥ 10 km² no triênio, e variando no máximo **−0,02 p.p.** ao excluir os 21 municípios que cruzam a fronteira no Maranhão. Essa medida descreve exposição municipal e **não** prova causalidade nem vínculo direto em imóveis específicos.

- **Painel interativo publicado (GitHub Pages):** <https://joao-asp.github.io/credito-rural-amazonia/>
- **Nota analítica (síntese dos resultados e confronto com os 36% da CPI/PUC-Rio):** [docs/nota_analitica.md](docs/nota_analitica.md)
- **Registro de qualidade dos dados e limitações:** [docs/limitacoes.md](docs/limitacoes.md)

---

## Requisitos de ambiente

- **Python 3.11** ou superior (testado em Python 3.11.3 no macOS Apple Silicon e `python:3.11-slim` no Docker) e `curl` disponível no sistema para downloads retomáveis.
- Instale todas as dependências do pipeline, análises gráficas, exportação do painel e testes com:

```sh
pip install -r requirements.txt
```

*(O ambiente conteinerizado em [Dockerfile](Dockerfile) usa [requirements-prodes.txt](requirements-prodes.txt) para manter o build leve na etapa de extração/Prodes; para gráficos em PNG usa-se também `matplotlib` via [requirements.txt](requirements.txt) ou [requirements-analise.txt](requirements-analise.txt).)*

---

## Ordem de execução e tempo aproximado

Execute os comandos a partir da raiz do repositório:

| Ordem | Comando | O que faz | Volume / Tempo aproximado |
| --- | --- | --- | --- |
| 1 | `python3 pipeline.py --etapa prodes-tabular` | **Teste leve recomendado para avaliação:** baixa a lista oficial IBGE 2022 e os CSVs do Prodes Digital e gera a tabela municipal e de incrementos. | ~1,34 MB · < 10 s |
| 2 | `python3 -B pipeline.py --etapa base-analitica --baixar-sicor` | **Base completa 2013–2023:** baixa os microdados do Sicor (11 arquivos anuais + complemento + domínios), junta em streaming com `Decimal` e aplica as 4 regras de exposição. *(Com os arquivos já baixados, use `--offline`.)* | ~1,06 GB compactados · ~11 min no Apple Silicon |
| 3 | `python3 -m src.analise` | Calcula as tabelas-resumo (evolução anual, recortes por finalidade/porte/IF, sensibilidades, confronto com a CPI) e gera os 5 gráficos PNG. | Leitura local · ~3 s |
| 4 | `python3 pipeline.py --etapa painel --offline` | Exporta e compacta os dados do painel em `app/data/` (GeoJSON simplificado de 980,8 KB, JSON em centavos exatos e nota analítica). | Leitura local · ~5 s |
| 5 | `python3 -m unittest discover -s tests -v && python3 -m src.painel --validar app` | Executa todos os **10 testes unitários** e valida a integridade e conservação de valor do painel estático (mesma verificação do CI no GitHub Actions). | Offline (sem dados brutos) · < 1 s |
| Opcional | `python3 pipeline.py --etapa prodes-integral --baixar-raster` | Baixa o GeoTIFF nacional do Prodes (2,03 GB) e reproduz a checagem espacial pixel a pixel de 2023 e o piloto de Roraima. | ~2,08 GB (~5 GB extraídos) · ~10 min no Apple Silicon |

Para visualizar o painel estático localmente após clonar (sem precisar rodar o passo 2, pois `app/data/` já está versionado):

```sh
python3 -m http.server 8000 --directory app
```

---

## Onde ficam os resultados e a documentação

| Caminho | Conteúdo |
| --- | --- |
| `data/raw/` | Arquivos brutos baixados das fontes públicas (IBGE, Prodes Digital/Raster e Sicor/BCB — **ignorados pelo Git**). |
| `data/processed/` | Bases finais geradas pelo pipeline (`base_municipio_ano.csv`, `base_credito_recortes_municipio_ano.csv`, `cobertura_sicor_anual_2013_2023.csv`, `validacao_sicor_2013_2023.json`, `manifesto_sicor.json`) e tabelas-resumo em `data/processed/analise/`. |
| `docs/figuras/` | 5 gráficos PNG prontos gerados por [src/analise.py](src/analise.py). |
| `app/` e `app/data/` | Painel web estático ([app/index.html](app/index.html)) e artefatos leves versionados para o GitHub Pages. |
| [.github/workflows/ci-pages.yml](.github/workflows/ci-pages.yml) | Pipeline de CI/CD no GitHub Actions que executa os testes, valida `app/` e publica no GitHub Pages. |
| `tests/` | Suíte de testes unitários cobrindo aquisição, checagem raster, cobertura do Sicor, junção 2013–2023, cálculos analíticos e painel. |

## Documentação metodológica e transparência

- **Metodologia e decisões (ADRs 0001–0005):** [docs/metodologia.md](docs/metodologia.md) e [docs/adr/](docs/adr/)
- **Dicionário de dados e esquemas:** [docs/dicionario.md](docs/dicionario.md) · [docs/schemas/sicor.md](docs/schemas/sicor.md)
- **Guia de ETL e execução em Docker:** [docs/etl.md](docs/etl.md)
- **Nota analítica e resultados descritivos:** [docs/nota_analitica.md](docs/nota_analitica.md)
- **Limitações e qualidade dos dados:** [docs/limitacoes.md](docs/limitacoes.md)
- **Relato de uso de inteligência artificial:** [USO_DE_IA.md](USO_DE_IA.md) · [Histórico detalhado por sessão](docs/logs/historico_uso_de_ia.md)

*(A apresentação final `apresentacao.pdf` está em revisão final e será adicionada na raiz do repositório antes do encerramento do prazo.)*
