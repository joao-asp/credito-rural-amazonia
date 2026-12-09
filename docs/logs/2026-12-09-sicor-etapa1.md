# 09/12/2026 — Etapa 1 da investigação do Sicor e MDCR

- **Responsáveis.** João Augusto de Souza Paranhos, candidato. Antigravity, assistente nesta sessão.
- **Ponto de partida.** Commit `a167208` em `main` com árvore limpa. Realizada auditoria do repositório, dos testes existentes (`3` passando) e do ambiente local (`bq`, `gcloud` e `google-cloud-bigquery` ausentes).
- **Acesso efetivo.**
  - `curl -sSIL` (HTTP `HEAD`) nos 11 arquivos anuais `SICOR_OPERACAO_BASICA_ESTADO_2013.gz` a `2023.gz` e em `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz`, todos com `HTTP/2 200` e `Last-Modified: Wed, 09 Dec 2026 14:11:09–34 GMT`.
  - Download completo dos 3 CSVs de domínio (`CategoriaEmitente.csv`, `Empreendimento.csv`, `SICOR_LISTA_IFS.csv`, ~714 KB) e de 4 prefixos HTTP `206` de `65.536` bytes (`2013`, `2018`, `2023` e complemento) salvos em `data/raw/sicor/amostra/` (fora do Git).
  - Consulta de metadados da API OData da MDCR (`$metadata` de 18 KB e `/documentacao` de 79 KB em `olinda.bcb.gov.br`) e metadados CKAN do recurso `c8c64db1-17e7-4bb7-a0d5-7be34fb47e34` em `dadosabertos.bcb.gov.br`.
  - Testes de consulta de dados na API OData da MDCR (`CusteioInvestimentoComercialIndustrialSemFiltros`, `RegiaoUF` e `Faixa`), todos com erro `500` (`"Erro desconhecido"`), erro `400` de tipo ou `504 Gateway Time-out` / tempo esgotado. Sem acesso ao BigQuery e sem download de microdados completos.
- **Arquivos modificados ou criados.**
  - Criado este registro em [docs/logs/2026-12-09-sicor-etapa1.md](2026-12-09-sicor-etapa1.md).
  - Atualizados [docs/schemas/sicor.md](../schemas/sicor.md), [docs/profiling/sicor.md](../profiling/sicor.md), [docs/limitacoes.md](../limitacoes.md), [USO_DE_IA.md](../../USO_DE_IA.md), [.agents/STATE.md](../../.agents/STATE.md), [.agents/TASKS.md](../../.agents/TASKS.md) e [.agents/HANDOFF.md](../../.agents/HANDOFF.md).
  - Atualizados localmente (fora do Git) `data/samples/sicor_operacoes_prefixos.csv` e `data/samples/sicor_complemento_municipios_prefixo.csv` via [src/exploration/sicor_amostras.py](../../src/exploration/sicor_amostras.py).
- **Comandos e verificações.**
  - `python3 -m unittest discover -s tests -v`: 3 testes executados e aprovados.
  - `python3 src/exploration/sicor_amostras.py data/raw/sicor/amostra data/samples`: reproduzido com sucesso; hashes dos 3 domínios idênticos aos de 07/12/2026 e métricas operacionais preservadas; complemento trouxe 3.380 linhas completas de 7 dígitos.
  - Checagem de links relativos e `git diff --check` executados antes do commit.
- **Decisões pendentes para aprovação humana.**
  - Escolher a rota da Etapa 2 para medir a cobertura municipal de 2023: **Rota A** (configurar/instalar BigQuery com projeto GCP autorizado e executar *dry run* de [sql/exploration/sicor_cobertura_municipal.sql](../../sql/exploration/sicor_cobertura_municipal.sql)) ou **Rota B** (baixar localmente o arquivo de 2023 do BCB de `65,0 MB` e o complemento de `456,6 MB`, sem depender de credenciais Google Cloud).

[Inventário do Sicor e MDCR](../schemas/sicor.md) · [Diagnóstico amostral](../profiling/sicor.md) · [Registro de limitações](../limitacoes.md) · [Proposta local/remoto](../adr/0001-processamento-local-e-remoto.md).
