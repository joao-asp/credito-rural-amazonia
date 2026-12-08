# Prodes Digital — conferência do perímetro municipal

## O que a documentação esclarece

- O [guia histórico do Prodes Digital](https://www.dpi.inpe.br/prodesdigital/municipios.html) descreve o cruzamento de dados do Prodes com a malha municipal do IBGE. No produto ali descrito, partes de municípios maranhenses além do limite da Amazônia Legal podiam aparecer como área não observada. O guia cita a malha de 2007 e dados até 2018. A regra da exportação município–bioma de 2023 segue por confirmar.
- A [nota técnica do INPE sobre limites e sobreposições, pp. 8–10](https://data.inpe.br/biomasbr/wp-content/uploads/sites/3/2026/04/Consideracoes-sobre-os-limites-utilizados-pelo-programa-PRODES-INPE-na-Amazonia-Cerrado-e-Pantanal-e-suas-areas-de-sobreposicao.pdf#page=8) distingue o produto florestal Amazônia Legal, delimitado pela região legal, e os produtos Cerrado e Pantanal, delimitados por bioma. Documenta sobreposição entre produtos. A nota orienta a conferir os recortes antes de agregar os incrementos.
- O [IBGE documenta mudanças municipais na edição 2020](https://agenciadenoticias.ibge.gov.br/agencia-noticias/2012-agencia-de-noticias/noticias/30958-ibge-atualiza-limites-de-municipios-no-mapa-da-amazonia-legal), inclusive em Várzea Grande. É uma evidência independente de que diferenças de malha podem aparecer mesmo quando a lista de códigos permanece a mesma.

## Comparação empírica

Somei o campo `AreaKm2` das linhas disponíveis por código municipal nos [seis CSVs do Prodes Digital de 2023](prodes-digital.md#reprodução). Comparei essa soma com a área total da lista da Amazônia Legal de 2022 e, separadamente, de 2019. Nos 21 municípios parciais, comparei também com a área interna à Amazônia Legal na edição de 2022.

A diferença relativa foi calculada como `100 × (área Prodes / área total IBGE − 1)`. Os limiares de 5% e 10% servem para ordenar a revisão. A comparação usa áreas tabulares e não revela se polígonos se sobrepõem, se há lacunas compensadas ou se a presença de geometria implica cobertura do monitoramento em todos os anos.

| Checagem | Resultado |
| --- | ---: |
| Códigos com área no Prodes Digital | 772 de 772 |
| Diferença absoluta mediana em relação ao IBGE 2022 | 0,37% |
| Diferença absoluta acima de 5% em relação ao IBGE 2022 | 39 |
| Diferença absoluta acima de 10% em relação ao IBGE 2022 | 17 |
| Dos 17 que caem para 10% ou menos com IBGE 2019 | 13 |
| Dos 17 que continuam acima de 10% nas duas referências | 4 |
| Parciais cuja área Prodes fica mais perto da área total do que da interna | 19 de 21 |

Os dois parciais mais próximos da área interna são **Governador Luiz Rocha** (`2104628`) e **Pirapemas** (`2108801`). Proximidade numérica, por si só, não identifica o perímetro. Em Pirapemas, por exemplo, a área interna e a total do IBGE já diferem por menos de 1 km².

### Casos prioritários

Quatro municípios têm diferença superior a 10% em módulo frente às duas edições:

| Código IBGE | Município | Diferença frente a 2022 | Diferença frente a 2019 |
| --- | --- | ---: | ---: |
| 2105807 | Lago do Junco (MA) | −19,11% | −19,11% |
| 2109452 | Raposa (MA) | −12,63% | −13,29% |
| 1712157 | Lavandeira (TO) | +10,68% | +10,39% |
| 1504422 | Marituba (PA) | +10,09% | +10,09% |

Várzea Grande (MT) tem **942,89 km²** no Prodes e **724,28 km²** no IBGE 2022, diferença de **+30,18%**. A área do IBGE em 2019 era **942,57 km²**, apenas **0,03%** abaixo do Prodes. O resultado é compatível com uma diferença de malha nesse caso. A edição da malha efetivamente usada pelo Prodes Digital 2023 permanece por confirmar.

## Encaminhamento

Usar o CSV para priorizar a checagem dos quatro casos persistentes e dos 21 parciais. Em seguida, identificar a malha e o recorte que geraram os incrementos da exportação de 2023 ou verificar um recorte geográfico pequeno com um produto nacional do INPE que use perímetro único. Até validar os incrementos, manter os valores por bioma e preservar o [critério territorial aprovado](../adr/0003-municipios-parcialmente-incluidos.md). Os limiares da triagem não são critérios de exclusão do estudo.

## Reprodução

Use a [lista IBGE de 2022](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/amazonia_legal/2022/Municipios_da_Amazonia_Legal_2022.ods), a [lista IBGE de 2019](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/amazonia_legal/2019/lista_de_municipios_da_amazonia_legal_2019.ods) e os [CSVs do Prodes Digital](prodes-digital.md#reprodução). A lista de 2019 tem SHA-256 `6f1d78750a88f9dd1f0db1657549d628404b7317d6cf66e42aa7c74b377aaee4`.

Execute da raiz do repositório com Python 3.11 ou superior:

```text
python3 -m src.exploration.prodes_perimetro data/raw/prodes/2023 data/raw/ibge/Municipios_da_Amazonia_Legal_2022.ods data/raw/ibge/lista_de_municipios_da_amazonia_legal_2019.ods data/processed/prodes_discrepancias_area_2023.csv
```

O [script](../../src/exploration/prodes_perimetro.py) gera um CSV com 772 linhas, da maior para a menor diferença absoluta frente ao IBGE 2022. Filtre por `revisar_acima_de_5pct_2022 = 1` para ver os 39 casos prioritários ou por `revisar_acima_de_10pct_ambas = 1` para ver os quatro acima de 10% frente a ambas as edições. A coluna `inclusao_parcial` isola os 21 casos territoriais. [Registro da sessão](../logs/2026-12-07-prodes-perimetro.md).

O [piloto espacial de Buriti Bravo](prodes-buriti-bravo.md) reproduziu o valor tabular do Cerrado para o município inteiro em 2023. O teste ainda precisa ser estendido a municípios com múltiplos biomas e aos casos de discrepância persistente.

A [checagem da soma por bioma](prodes-biomas-2023.md) verificou a sobreposição em três municípios e comparou a área desmatada com as malhas de Cachoeira Grande de 2019 e de 2022.
