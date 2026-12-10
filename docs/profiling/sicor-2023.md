# Sicor 2023 — domínios, cobertura municipal e piloto de Roraima

Diagnóstico empírico integral do ano de **2023** sobre os microdados públicos do Banco Central (Rota B — BCB local), executado em **09/12/2026** com processamento em streaming e aritmética decimal exata (`Decimal`). [Metodologia](../metodologia.md#processamento-e-fontes) · [Log da sessão](../logs/2026-12-09-sicor-2023-cobertura.md) · [Script](../../src/exploration/sicor_cobertura_2023.py) · [Testes](../../tests/test_sicor_cobertura_2023.py).

## 1. Domínios oficiais do BCB

Os três arquivos de domínio baixados em `data/raw/sicor/amostra/` foram auditados integralmente quanto a códigos repetidos, conflitos de rótulo e preenchimento vazio:

| Arquivo | Linhas | Códigos distintos | Códigos com >1 rótulo | Códigos com rótulo vazio | Observações de vigência e qualidade |
| --- | ---: | ---: | ---: | ---: | --- |
| `Empreendimento.csv` | 3.319 | 3.319 | 0 | 1 | Único código sem `FINALIDADE`: `00000000000000`. |
| `CategoriaEmitente.csv` | 6 | 6 | 0 | 0 | `5555` (“Todas Categorias”) vigente de `01/06/2012` a `06/01/2013`; `7777` e `8888` (repasses a cooperativas) de `01/01/2013` a `31/08/2018`; `2222`, `3333`, `4444` sem `DATA_FIM`. |
| `SICOR_LISTA_IFS.csv` | 652 | 652 | 0 | 16 | 16 raízes de CNPJ possuem `SEGMENTO_IF` vazio no cadastro; o cadastro não traz datas de validade histórica. |
| `FonteRecursos.csv` | 37 | 37 | 0 | 0 | Baixado em `data/raw/sicor/dominios/` (`3.413` bytes, `Last-Modified: Mon, 07 Dec 2026 23:30:29 GMT`, `SHA-256`: `d39150b620deca1415d545610cba174ac31cdf9ea006e64b9fb89f1c0fb7c124`). |

## 2. Cobertura municipal de 2023 (Brasil e Amazônia Legal)

Os arquivos completos de `SICOR_OPERACAO_BASICA_ESTADO_2023.gz` (`2.129.478` ordens, `1.795.709` contratos distintos `REF_BACEN`, **R$ 406.621.344.339,05**) e `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz` (`24.611.947` linhas no total, sendo `1.658.930` casadas com chaves de 2023) apresentaram **zero** chaves inválidas na operação, **zero** valores ausentes/inválidos, **zero** chaves com múltiplas linhas no complemento (`excesso_juncao_bruta_brl = R$ 0,00`) e **zero** divergências entre `CD_ESTADO` da operação e os dois primeiros dígitos do código IBGE municipal.

### Distribuição do universo Brasil de 2023 por classe de localização

| Classe de localização | Ordens (`NU_ORDEM`) | % ordens | Valor (R$) | % valor |
| --- | ---: | ---: | ---: | ---: |
| (a) 1 código IBGE válido na Amazônia Legal (772 mun.) | 155.640 | 7,31% | 27.306.824.593,49 | 6,72% |
| (b) 1 código IBGE válido fora da Amazônia Legal | 1.503.288 | 70,59% | 108.302.710.527,56 | 26,64% |
| (c) Código IBGE inválido/vazio no complemento (`""`) | 2 | 0,00% | 793.500,00 | 0,00% |
| (d) Sem correspondência no complemento (ausente ≠ zero) | 470.548 | 22,10% | 271.011.015.718,00 | 66,65% |
| (e) Múltiplos municípios distintos na mesma chave | 0 | 0,00% | 0,00 | 0,00% |
| **Total Brasil 2023 (antes e após a junção)** | **2.129.478** | **100,00%** | **406.621.344.339,05** | **100,00%** |

### Recorte das 9 UFs que compõem a Amazônia Legal em 2023

Somando as operações com `CD_ESTADO` em `{AC, AM, AP, MA, MT, PA, RO, RR, TO}`, foram contratados **R$ 89.405.937.121,99** em 2023, dos quais **R$ 61.211.660.424,77 (68,46%)** ficaram sem correspondência no complemento municipal. Apenas o Maranhão tem municípios válidos fora da Amazônia Legal (`R$ 887.452.103,73`, ou `0,99%`).

| UF | Ordens | Valor total (R$) | Localizado na Amazônia Legal (R$) | Localizado fora da Amazônia Legal (R$) | Sem complemento (R$) | % sem complemento |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AC | 6.263 | 1.136.867.667,21 | 607.419.404,39 | 0,00 | 529.448.262,82 | 46,57% |
| AM | 2.705 | 380.737.429,71 | 158.194.726,46 | 0,00 | 222.542.703,25 | 58,45% |
| AP | 524 | 46.287.924,41 | 22.890.708,60 | 0,00 | 23.397.215,81 | 50,55% |
| MA | 101.377 | 10.875.460.330,54 | 3.392.984.149,13 | 887.452.103,73 | 6.595.024.077,68 | 60,64% |
| MT | 49.096 | 46.593.749.168,93 | 9.775.316.070,07 | 0,00 | 36.818.433.098,86 | 79,02% |
| PA | 26.753 | 9.569.923.990,87 | 4.317.974.128,93 | 0,00 | 5.251.949.861,94 | 54,88% |
| RO | 40.204 | 8.294.991.427,40 | 4.468.982.913,42 | 0,00 | 3.826.008.513,98 | 46,12% |
| RR | 2.474 | 890.164.932,02 | 461.461.712,63 | 0,00 | 428.703.219,39 | 48,16% |
| TO | 15.786 | 11.617.754.250,90 | 4.101.600.779,86 | 0,00 | 7.516.153.471,04 | 64,70% |
| **Total 9 UFs** | **245.182** | **89.405.937.121,99** | **27.306.824.593,49** | **887.452.103,73** | **61.211.660.424,77** | **68,46%** |

### Principais fontes de recurso no Brasil em 2023

A ausência de município no complemento concentra-se fortemente por `CD_FONTE_RECURSO`, refletindo a separação do BCB entre crédito rural público/equalizado ou com Proagro e recursos livres/não controlados:

| `CD_FONTE_RECURSO` | Descrição oficial (`FonteRecursos.csv`) | Ordens | Valor total (R$) | Com município válido (R$) | Sem complemento (R$) | % sem complemento |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `0430` | LETRA DE CRÉDITO DO AGRONEGÓCIO (LCA) - DIRECIONADA/NÃO CONTROLADA | 169.517 | 151.753.638.150,24 | 820.355.946,02 | 150.933.282.204,22 | 99,46% |
| `0201` | OBRIGATÓRIOS - MCR 6.2 - DIRECIONADA/CONTROLADA | 430.273 | 82.003.036.349,08 | 12.736.351.141,50 | 69.266.685.207,58 | 84,47% |
| `0300` | POUPANÇA RURAL - EQUALIZADA - DIRECIONADA/CONTROLADA | 279.873 | 38.455.889.351,73 | 38.455.889.351,73 | 0,00 | 0,00% |
| `0402` | RECURSOS LIVRES - LIVRE/NÃO CONTROLADA | 24.855 | 21.810.415.554,56 | 127.018.880,50 | 21.683.396.674,06 | 99,42% |
| `0505` | BNDES/FINAME - EQUALIZADA - DIRECIONADA/CONTROLADA | 113.274 | 21.027.954.138,89 | 21.027.954.138,89 | 0,00 | 0,00% |
| `0502` | FUNDO CONSTITUCIONAL DE FINANCIAMENTO DO NORDESTE (FNE) - DIRECIONADA/CONTROLADA | 895.427 | 17.476.003.996,54 | 17.476.003.996,54 | 0,00 | 0,00% |
| `0303` | POUPANÇA RURAL - DIRECIONADA/NÃO CONTROLADA | 33.538 | 17.344.762.503,10 | 814.999.305,04 | 16.529.763.198,06 | 95,30% |
| `0403` | RECURSOS LIVRES - EQUALIZADA - LIVRE/CONTROLADA | 73.233 | 15.215.192.449,31 | 15.215.192.449,31 | 0,00 | 0,00% |
| `0501` | FUNDO CONSTITUCIONAL DE FINANCIAMENTO DO NORTE (FNO) - DIRECIONADA/CONTROLADA | 28.321 | 8.127.015.724,79 | 8.127.015.724,79 | 0,00 | 0,00% |
| `0431` | LETRA DE CRÉDITO DO AGRONEGÓCIO (LCA) - EQUALIZADA - DIRECIONADA/CONTROLADA | 43.329 | 8.083.942.113,91 | 8.083.942.113,91 | 0,00 | 0,00% |
| `0503` | FUNDO CONSTITUCIONAL DE FINANCIAMENTO DO CENTRO-OESTE (FCO) - DIRECIONADA/CONTROLADA | 18.258 | 6.583.851.365,52 | 6.583.057.865,52 | 0,00 | 0,00% |
| `0800` | FUNCAFE - FUNDO DE DEFESA DA ECONOMIA CAFEEIRA - DIRECIONADA/CONTROLADA | 3.436 | 5.791.590.565,40 | 5.791.590.565,40 | 0,00 | 0,00% |

### Viés de cobertura nas 9 UFs da Amazônia Legal em 2023 (por porte e segmento de IF)

Como o complemento municipal cobre integralmente fundos constitucionais/equalizados e deixa de fora a maior parte de LCA não controlada (`0430`), obrigatórios (`0201`), poupança não controlada (`0303`) e recursos livres (`0402`), a perda de localização nas 9 UFs (`68,46%` do valor total) é desigual entre portes de produtor e tipos de instituição:

| Dimensão (9 UFs em 2023) | Ordens totais | Ordens sem complemento | % ordens sem comp. | Valor total (R$) | Valor sem complemento (R$) | % valor sem comp. |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Porte — Pequeno (`2222`)** | 168.345 | 20.637 | 12,26% | 9.221.798.895,72 | 2.669.106.259,61 | **28,94%** |
| **Porte — Médio (`3333`)** | 43.042 | 29.074 | 67,55% | 25.062.492.689,91 | 20.864.669.913,45 | **83,25%** |
| **Porte — Grande (`4444`)** | 33.795 | 19.708 | 58,32% | 55.121.645.536,36 | 37.677.884.251,71 | **68,35%** |
| **IF — Banco Cooperativo** | 6.086 | 528 | 8,68% | 2.355.020.551,98 | 731.911.236,87 | **31,08%** |
| **IF — Soc. Créd., Financ. e Invest.** | 69 | 21 | 30,43% | 70.627.584,10 | 33.184.691,60 | **46,99%** |
| **IF — Banco Público** | 206.565 | 44.616 | 21,60% | 59.236.010.308,74 | 36.599.357.552,87 | **61,79%** |
| **IF — Cooperativa de Crédito** | 19.690 | 13.109 | 66,58% | 8.787.727.241,97 | 6.504.893.889,72 | **74,02%** |
| **IF — Banco Privado** | 12.772 | 11.145 | 87,26% | 18.956.551.435,20 | 17.342.313.053,71 | **91,48%** |

### Cobertura dos 772 municípios e dos 21 parciais

* **Municípios com operação localizada em 2023:** `750` de `772` municípios (`155.640` ordens, `126.682` contratos distintos, **R$ 27.306.824.593,49**).
* **Municípios sem crédito localizado em 2023:** `22` municípios (20 no Amazonas: Amaturá, Anamã, Atalaia do Norte, Barcelos, Benjamin Constant, Borba, Caapiranga, Fonte Boa, Japurá, Juruá, Jutaí, Maraã, Santa Isabel do Rio Negro, Santo Antônio do Içá, São Gabriel da Cachoeira, São Paulo de Olivença, Tabatinga, Tapauá, Tonantins e Uarini; 1 no Pará: Marituba; 1 no Amapá: Oiapoque).
* **21 municípios parcialmente incluídos no Maranhão:** `9.419` ordens, `6.370` contratos distintos, **R$ 361.887.000,86** (`1,33%` do valor localizado na Amazônia Legal).

## 3. Completude das dimensões na Amazônia Legal em 2023

Todas as **155.640** ordens localizadas na Amazônia Legal em 2023 tiveram `finalidade`, `porte` e `segmento_if` integralmente preenchidos sem valores desconhecidos:

* **Finalidade:** Investimento (`98.325` ordens / `70.123` contratos / R$ `15.001.968.414,04`), Custeio (`57.186` ordens / `56.433` contratos / R$ `11.970.601.154,13`), Comercialização (`125` ordens / `125` contratos / R$ `322.680.830,69`) e Industrialização (`4` ordens / `4` contratos / R$ `11.574.194,63`).
* **Porte do produtor (`CD_CATEG_EMITENTE`):** Grande Produtor (`4444`: `13.775` ordens / `10.670` contratos / R$ `16.812.683.039,44`), Pequeno Produtor (`2222`: `128.310` ordens / `106.377` contratos / R$ `6.399.927.070,35`) e Médio Produtor (`3333`: `13.555` ordens / `9.635` contratos / R$ `4.094.214.483,70`). Os códigos `5555`, `7777` e `8888` tiveram **zero** ocorrências em 2023 (coerente com suas datas finais em 2013 e 2018).
* **Segmento da IF:** Banco Público (`141.858` ordens / `113.654` contratos / R$ `21.779.938.737,74`), Cooperativa de Crédito (`6.572` ordens / `6.135` contratos / R$ `2.276.742.671,44`), Banco Cooperativo (`5.556` ordens / `5.459` contratos / R$ `1.620.022.200,11`), Banco Privado (`1.606` ordens / `1.386` contratos / R$ `1.592.678.091,70`) e Sociedade de Crédito, Financiamento e Investimento (`48` ordens / `48` contratos / R$ `37.442.892,50`). Zero CNPJs sem segmento ou fora do cadastro em 2023 na Amazônia Legal.
* **Contratos (`REF_BACEN`) em múltiplos recortes (de `126.682` contratos):**
  * Mais de uma ordem: **20.280** contratos
  * Mais de um município: **365** contratos
  * Mais de uma finalidade: **3** contratos
  * Mais de um porte ou segmento de IF: **0** contratos

## 4. Piloto de exposição em Roraima (2023)

Cruzamento do crédito localizado em 2023 nos **15 municípios de Roraima** com [prodes_exposicao_rr_2023.csv](../../data/processed/prodes_exposicao_rr_2023.csv) (ver [piloto espacial de Roraima](prodes-exposicao-2023.md)). No total da UF `RR` (`2.474` ordens, `2.092` contratos, **R$ 890.164.932,02**), **R$ 428.703.219,39** (`1.053` ordens, `48,16%`) ficaram sem complemento municipal. Entre os **R$ 461.461.712,63** (`1.421` ordens, `1.085` contratos distintos) localizados nos 15 municípios:

| Regra de exposição (2020–2022, limiar 1 km²) | Municípios expostos | Contratos expostos | Valor exposto (R$) | Parcela exposta |
| --- | ---: | ---: | ---: | ---: |
| Apenas perda florestal | 14 de 15 | 1.084 | 461.458.712,63 | 99,9993% |
| Floresta + vegetação nativa não florestal | 15 de 15 | 1.085 | 461.461.712,63 | 100,0000% |
| **Diferença atribuída a Normandia (`1400407`)** | **+1** | **+1** | **+3.000,00** | **+0,0007 p.p.** |

### Detalhe por município em Roraima (2023)

| Município | Ordens | Contratos distintos | Valor (R$) | Só floresta | Floresta + não florestal | Muda? |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Amajari | 77 | 52 | 52.444.537,87 | exposto | exposto | 0 |
| Alto Alegre | 105 | 83 | 77.121.077,13 | exposto | exposto | 0 |
| Boa Vista | 150 | 129 | 91.916.016,94 | exposto | exposto | 0 |
| Bonfim | 61 | 55 | 67.331.552,53 | exposto | exposto | 0 |
| Cantá | 73 | 57 | 26.811.549,01 | exposto | exposto | 0 |
| Caracaraí | 105 | 88 | 41.887.812,33 | exposto | exposto | 0 |
| Caroebe | 232 | 168 | 25.954.383,75 | exposto | exposto | 0 |
| Iracema | 43 | 31 | 9.189.001,43 | exposto | exposto | 0 |
| Mucajaí | 116 | 80 | 29.278.058,88 | exposto | exposto | 0 |
| **Normandia** | **1** | **1** | **3.000,00** | **abaixo_do_limiar_mapeado** | **exposto** | **1** |
| Pacaraima | 10 | 10 | 39.000,00 | exposto | exposto | 0 |
| Rorainópolis | 217 | 149 | 16.645.836,98 | exposto | exposto | 0 |
| São João da Baliza | 84 | 63 | 8.371.070,13 | exposto | exposto | 0 |
| São Luiz | 118 | 95 | 14.353.815,65 | exposto | exposto | 0 |
| Uiramutã | 29 | 29 | 115.000,00 | exposto | exposto | 0 |

## Reprodução e identificadores dos arquivos

Arquivos baixados em `data/raw/sicor/` em **09/12/2026**:

* `SICOR_OPERACAO_BASICA_ESTADO_2023.gz` (`64.966.767` bytes, `Last-Modified: Wed, 09 Dec 2026 14:11:34 GMT`, `SHA-256`: `63b6700973a04a354e5fc6222afcb7b55af2b2d4b69a1a8ae90fc73fb1ac3a5a`)
* `SICOR_COMPLEMENTO_OPERACAO_BASICA.gz` (`456.550.971` bytes, `Last-Modified: Wed, 09 Dec 2026 14:11:09 GMT`, `SHA-256`: `c80d70ef367ee10f1a3292235cd5f89bfa67b9074bf5e10795cd9e7378295827`)

Comando de reprodução (tempo medido: `107,95 s` no macOS Apple Silicon):

```sh
python3 -B -m src.exploration.sicor_cobertura_2023
```

Saídas geradas em `data/processed/sicor_2023/` (fora do Git): `sicor_2023_resumo.json`, `sicor_2023_cobertura_uf_fonte.csv`, `sicor_2023_amazonia_legal_municipios.csv` e `sicor_2023_piloto_roraima_exposicao.csv`.
