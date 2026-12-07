# Prodes — Base dos Dados e Prodes Digital

## O que o link resolve

A [tabela município–bioma da Base dos Dados](https://basedosdados.org/dataset/e5c87240-ecce-4856-97c5-e6b84984bf42?table=d7a76d45-c363-4494-826d-1580e997ebf0) documenta a chave por ano, código municipal do IBGE e bioma para 2000–2023. Isso permite juntar por código e distinguir municípios com o mesmo nome. A coluna `desmatado` está descrita como área desmatada total, em km².

O [código de tratamento](https://github.com/basedosdados/pipelines/blob/main/models/br_inpe_prodes/code/clean_data.py) calcula `desmatamento` somando várias colunas por posição. O [modelo SQL](https://github.com/basedosdados/pipelines/blob/main/models/br_inpe_prodes/br_inpe_prodes__municipio_bioma.sql) renomeia essa coluna para `desmatado`. Ao reproduzir a seleção posicional sobre o arquivo da Amazônia obtido em 07/12/2026, a faixa incluía `AreaKm2`, `Desmatamento2000` e incrementos de vários anos. Isso indica incompatibilidade do código público com o layout atual e não estabelece como a tabela implantada foi gerada. Nenhuma linha publicada no BigQuery foi consultada nesta sessão.

## O que encontramos na fonte usada pela BD

O [script de aquisição da BD](https://github.com/basedosdados/pipelines/blob/main/models/br_inpe_prodes/code/download_data.py) aponta para o Prodes Digital. As seis tabelas tabulares da edição 2023 foram obtidas diretamente do INPE, via HTTPS, somando 1.297.714 bytes. Todas trazem código IBGE, bioma e as colunas `incremento2013` a `incremento2023`, em km². A comparação usou a [referência dos 772 municípios](../adr/0002-lista-municipal-amazonia-legal.md).

| Bioma | Códigos registrados | Códigos no recorte |
| --- | ---: | ---: |
| Amazônia | 559 | 556 |
| Cerrado | 1.433 | 332 |
| Pantanal | 22 | 13 |
| Caatinga | 1.209 | 0 |
| Mata Atlântica | 3.083 | 0 |
| Pampa | 230 | 0 |

A união cobre **772 de 772 códigos**, incluindo os 21 parcialmente inseridos. **128 municípios aparecem em mais de um bioma.** Dentro de cada arquivo houve um registro por código, e os campos anuais de 2013 a 2023 no recorte ficaram sem vazios ou negativos na inspeção. Esses controles medem presença e formato, não equivalência cartográfica entre fontes.

### Municípios parcialmente incluídos

O Prodes Digital organiza os dados por limites município–bioma. Por exemplo, em Buriti Bravo, o arquivo Cerrado informa `AreaKm2` de 1.570,12 km², próxima da área total do IBGE de 1.582,55 km². O IBGE registra apenas 95,69 km² do município na Amazônia Legal. Em 2023, o Prodes Digital informa 37,9 km² de incremento no recorte município–bioma, enquanto o [painel de incrementos da Amazônia Legal](../logs/2026-12-07-prodes-painel.md) exibe 0,38 km². O exemplo evidencia a diferença entre os produtos. O efeito da geometria e o de possíveis diferenças de edição ou metodologia ainda precisam ser discriminados.

**Proposta.** Usar **o Prodes Digital original** como rota candidata principal para obter incrementos anuais por município, preservando a dimensão de bioma até validar sua agregação. Validar o perímetro municipal do Prodes antes da junção com o Sicor, conforme o [tratamento aprovado dos 21 casos parciais](../adr/0003-municipios-parcialmente-incluidos.md). A comparação com o TerraBrasilis segue útil para investigar diferenças de perímetro.

## Reprodução

O endpoint de origem é `https://www.dpi.inpe.br/prodesdigital/tabelatxt.php`. Use os parâmetros `ano=2023`, `estado=`, `ordem=municipio`, `type=tabela`, `output=txt` e `bioma` com os nomes da tabela acima. Os arquivos desta sessão foram salvos em `data/raw/prodes/2023/`, fora do Git. [Exemplo da tabela oficial da Amazônia](https://www.dpi.inpe.br/prodesdigital/tabelatxt.php?ano=2023&estado=&bioma=Amaz%C3%B4nia&ordem=municipio&type=tabela&output=txt).

1. Gere a referência municipal pelo [comando de reprodução](../../README.md#reprodução).
2. Salve as seis respostas em CSV, com nomes de arquivo `amazonia.csv`, `caatinga.csv`, `cerrado.csv`, `mata_atlantica.csv`, `pampa.csv` e `pantanal.csv`.
3. Execute `python3 src/exploration/prodes_digital.py data/raw/prodes/2023 data/processed/municipios_amazonia_legal.csv`.

| Arquivo | SHA-256 |
| --- | --- |
| `amazonia.csv` | `77dbab263e5ab6998facedf881a1595bb4af812f51caeade8fd311f49d21489b` |
| `caatinga.csv` | `728a0ce6c035dc7ca27317fe7e57602db9a4a5ebaa261dedf97339cfe37809fc` |
| `cerrado.csv` | `6978bf334db3d15ea4acf8a2cd0df3fafb7834e8974081d9ee5faf0e9508e771` |
| `mata_atlantica.csv` | `625dad84749509412ad3eb5fe7455a9bc31abe68ec0de15a9716f952ddef398d` |
| `pampa.csv` | `5cb0e1076de12cdc306bc7236af96ddd10043a2302365287ef9f6cc4ccabab81` |
| `pantanal.csv` | `67816e4203b4cdbe8bde5e89f7f00e55997eada0b1e0d527526b07760cc2802e` |

**Validação territorial posterior.** Consulte a [comparação das áreas dos 772 municípios, com a lista de discrepâncias](prodes-perimetro.md).
