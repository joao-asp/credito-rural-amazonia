# Dicionário da base analítica

Definições operacionais das tabelas finais geradas por `python3 pipeline.py --etapa base-analitica` em `data/processed/`. [Metodologia](metodologia.md) · [Validação integral 2013–2023](profiling/base-analitica-2013-2023.md).

## 1. `data/processed/base_municipio_ano.csv`

- **Grão e cobertura:** `id_municipio + ano` (`8.492` linhas = `772 municípios × 11 anos`, de `2013` a `2023`). Pares sem crédito localizado no complemento possuem `0` ordens/contratos e `0.00` em reais (zero explícito, nunca célula vazia).
- **Fontes:** lista municipal IBGE 2022 ([ADR-0002](adr/0002-lista-municipal-amazonia-legal.md)), Prodes Digital edição 2023 ([ADR-0005](adr/0005-definicao-exposicao-desmatamento.md)) e microdados Sicor do BCB ([ADR-0004](adr/0004-fonte-universo-e-chaves-sicor.md)).

| Coluna | Tipo | Unidade / Domínio | Descrição e regra |
| --- | --- | --- | --- |
| `id_municipio` | texto | 7 dígitos IBGE | Código oficial do município na lista IBGE 2022 (chave primária composta com `ano`). |
| `municipio` | texto | Nome IBGE | Nome oficial do município em 2022. |
| `uf` | texto | Sigla UF | Unidade da federação (`AC`, `AM`, `AP`, `MA`, `MT`, `PA`, `RO`, `RR`, `TO`). |
| `inclusao_parcial` | inteiro | `0` ou `1` | `1` para os 21 municípios maranhenses parcialmente incluídos na Amazônia Legal; `0` para os 751 integrais ([ADR-0003](adr/0003-municipios-parcialmente-incluidos.md)). |
| `ano` | inteiro | `2013`–`2023` | Ano civil da data de emissão (`DT_EMISSAO`) da operação no Sicor. |
| `ordens_total` | inteiro | contagem | Total de ordens (`NU_ORDEM`) localizadas no município e ano. |
| `contratos_distintos` | inteiro | contagem | Contagem distinta de `REF_BACEN` localizados no município e ano (não aditiva entre municípios se um contrato tiver ordens em mais de um município). |
| `valor_contratado_brl` | decimal (2 c.d.) | R$ nominais | Soma exata (`Decimal`) de `VL_PARC_CREDITO` das ordens localizadas no município e ano. |
| `valor_<fin>_brl` | decimal (2 c.d.) | R$ nominais | Soma de `VL_PARC_CREDITO` por finalidade (`custeio`, `investimento`, `comercializacao`, `industrializacao`, `outra_finalidade`). A soma das 5 colunas iguala `valor_contratado_brl`. |
| `contratos_<fin>` | inteiro | contagem | `REF_BACEN` distintos por finalidade no município e ano (pode haver leve sobreposição quando um contrato possui múltiplas finalidades). |
| `desmatamento_ano_km2` | decimal (4 c.d.) | km² | Soma dos incrementos de perda florestal do Prodes Digital no município no ano `t` entre todos os biomas. |
| `desmatamento_3a_anteriores_km2` | decimal (4 c.d.) | km² | Soma dos incrementos florestais nos 3 anos anteriores (`t-3`, `t-2`, `t-1`). |
| `exposto_3a_1km2` | inteiro | `0` ou `1` | **Regra principal:** `1` se `desmatamento_3a_anteriores_km2 >= 1.0`. |
| `exposto_3a_10km2` | inteiro | `0` ou `1` | **Sensibilidade 1:** `1` se `desmatamento_3a_anteriores_km2 >= 10.0`. |
| `exposto_ano_t_1km2` | inteiro | `0` ou `1` | **Sensibilidade 2:** `1` se `desmatamento_ano_km2 >= 1.0`. |
| `exposto_ano_t_10km2` | inteiro | `0` ou `1` | **Sensibilidade 3:** `1` se `desmatamento_ano_km2 >= 10.0`. |

## 2. `data/processed/base_credito_recortes_municipio_ano.csv`

- **Grão e cobertura:** `(id_municipio, ano, finalidade, cd_categ_emitente, porte_produtor, segmento_if)` (`55.260` linhas com movimento entre 2013 e 2023). A soma de `valor_contratado_brl` conserva ao centavo os **R$ 192.763.540.506,39** de `base_municipio_ano.csv`.
- **Colunas adicionais em relação à base município-ano:**
  - `finalidade` (texto, `Empreendimento.csv`): `Custeio`, `Investimento`, `Comercialização`, `Industrialização` (ou código/ausência explícita).
  - `cd_categ_emitente` e `porte_produtor` (texto, `CategoriaEmitente.csv`): preservam explicitamente `2222` (Pequeno), `3333` (Médio), `4444` (Grande) e as categorias históricas `5555` (Todas Categorias, apenas 2013), `7777` e `8888` (repasses a cooperativas, 2013–2017).
  - `segmento_if` (texto, `SICOR_LISTA_IFS.csv`): segmento da instituição financeira concedente (ou explícito `SEGMENTO_VAZIO_NO_CADASTRO` / `CNPJ_NAO_ENCONTRADO`).
  - `ordens`, `contratos_distintos` (`REF_BACEN` distinto naquele recorte) e `valor_contratado_brl`.

## 3. Arquivos auxiliares de validação e transparência

- `data/processed/cobertura_sicor_anual_2013_2023.csv`: cobertura anual nos escopos `BRASIL` e `9_UFS_AMZ_LEGAL` separando as 5 classes de localização municipal e o excesso de uma junção bruta (`0,00` em toda a série).
- `data/processed/validacao_sicor_2013_2023.json`: checagens anuais de conservação monetária, categorias especiais e tabela da sensibilidade territorial (`772` vs. `751` municípios).
- `data/processed/manifesto_sicor.json`: URL, tamanho, `Last-Modified` e `SHA-256` efetivos dos 16 arquivos do BCB utilizados.
