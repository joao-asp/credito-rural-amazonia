# Sicor — diagnóstico de 07/12/2026

## Achados para o case

1. **O município restringe o universo observável.** Três cabeçalhos de operações do BCB trouxeram UF e nenhum trouxe código municipal. O complemento traz o código IBGE no recorte que o BCB chama de crédito rural público. A BD mantém essa separação em dois modelos. Uma estimativa municipal precisa explicitar a seleção pelo complemento e medir o valor e os contratos que ficam sem localização, inclusive por fonte de recursos. Essa fração de cobertura ainda é desconhecida.
2. **Ordem e contrato são unidades diferentes.** Foram encontradas menos referências distintas que ordens nos três anos lidos. A hipótese para o valor é somar a parcela de cada ordem válida. A hipótese para contagem é deduplicar a referência dentro do recorte de interesse. Um contrato pode aparecer em mais de uma finalidade ou município, então o total de contratos deve ser apurado no grão que a visualização solicitar.
3. **Finalidade, porte e segmento são viáveis nos arquivos lidos.** O cruzamento local por código de empreendimento, categoria e raiz de CNPJ encontrou rótulos para todas as ordens desses três prefixos. Em 2013, 2.169 ordens de 2 a 4 de janeiro traziam a categoria `5555` (“Todas Categorias de Produtores Rurais”). Ela deve ser avaliada como categoria agregada, em separado dos portes identificados. O cadastro de IF contém 16 registros sem segmento e os rótulos lidos descrevem o cadastro publicado na data da consulta, cuja validade histórica ainda precisa ser avaliada.
4. **A divisão híbrida continua candidata.** A fonte original oferece domínios pequenos para conferência local e preserva o valor decimal. Os 11 arquivos anuais mais o complemento somam **1.054.479.769 bytes comprimidos**. A BD já organiza a operação e o complemento por ano no código público. Vale medir a projeção e a agregação de um ano no BigQuery antes de escolher a execução no conjunto todo. O tamanho anunciado no catálogo e o tamanho transferível do BCB descrevem formatos diferentes.

Consulte o [inventário de esquemas e fontes](../schemas/sicor.md) e o [ADR de processamento](../adr/0001-processamento-local-e-remoto.md).

## Evidência empírica do BCB

| Ano do arquivo | Datas das ordens lidas | Ordens completas | Referências distintas | Duplicatas da chave composta | Finalidades observadas | Segmentos de IF observados |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2013 | 02–04/01 | 3.625 | 2.067 | 0 | 3 | 4 |
| 2018 | 02–05/01 | 1.967 | 1.729 | 0 | 4 | 5 |
| 2023 | 02–17/01 | 1.501 | 1.425 | 0 | 3 | 4 |

No prefixo do complemento foram lidas 3.381 linhas completas, todas com código de sete caracteres e sem repetição da chave composta. Apenas uma ordem dos três prefixos operacionais coincidiu com o prefixo do complemento. **As faixas foram escolhidas independentemente e os prefixos operacionais se concentram em janeiro.** A coincidência observada serve para conferir o mecanismo da junção em pequena escala. Ela não estima cobertura municipal, integridade completa ou conservação monetária no universo.

## Reprodução e dados efetivamente acessados

- Por HTTP HEAD, foram consultados tamanhos dos anuais de 2013 a 2023 e do complemento. Foram obtidos exclusivamente os primeiros 65.536 bytes de cada um dos três anuais selecionados e do complemento, com HTTP 206 e `Content-Range` confirmado. Os três CSVs oficiais de domínio foram lidos por inteiro. A transferência dos sete arquivos ou trechos somou 976.586 bytes de conteúdo.
- O [script local](../../src/exploration/sicor_amostras.py) descarta a linha final potencialmente truncada e calcula métricas sobre os prefixos completos descomprimidos. Ele salva em `data/samples/` uma projeção de até 30 grupos de UF, categoria, finalidade e segmento por ano (90 linhas nesta sessão) e uma lista de 30 códigos municipais distintos. As projeções locais omitem identificadores de contratos e de instituições, referências efetivas, cédulas e agências.
- A [consulta de cobertura](../../sql/exploration/sicor_cobertura_municipal.sql) está preparada para execução por ano. Ela agrupa por UF e código da fonte de recursos e mede valores antes e após a multiplicação que uma junção direta poderia produzir. Para municípios de sete dígitos ainda é necessário validar o cadastro IBGE. A consulta aguarda confirmação do projeto e do acesso, dry run e limite de bytes. Nenhuma amostra da BD foi lida nesta sessão.

Para reproduzir o recorte do BCB, salve os seguintes arquivos com seus nomes de origem em uma pasta de entrada. Para os quatro GZIPs, use `curl --fail --location --range 0-65535 --max-filesize 65536 -D <cabecalhos> -o <arquivo> <URL>` e confirme `206` e `Content-Range: bytes 0-65535/...`. Em seguida, rode `python3 src/exploration/sicor_amostras.py <pasta-de-entrada> data/samples`. A publicação do BCB é atualizada. Compare os hashes antes de esperar a mesma saída.

| Recurso | SHA-256 do conteúdo lido |
| --- | --- |
| [Operação 2013, prefixo](https://www.bcb.gov.br/htms/sicor/DadosBrutos/SICOR_OPERACAO_BASICA_ESTADO_2013.gz) | `89c3488f4d58753227684ac55d39a7da35a5a857a2e91549eb9c67399a536a05` |
| [Operação 2018, prefixo](https://www.bcb.gov.br/htms/sicor/DadosBrutos/SICOR_OPERACAO_BASICA_ESTADO_2018.gz) | `b04dce918d455e16f45225decafa9520ea4ef56914f0fd0580ef90312f9c45f9` |
| [Operação 2023, prefixo](https://www.bcb.gov.br/htms/sicor/DadosBrutos/SICOR_OPERACAO_BASICA_ESTADO_2023.gz) | `d835104c556be28540ba6071881c97de21050991e713a487dbde2f0107007b98` |
| [Complemento, prefixo](https://www.bcb.gov.br/htms/sicor/DadosBrutos/SICOR_COMPLEMENTO_OPERACAO_BASICA.gz) | `6f49ff26c3e651e263c8ef912e1ccab6d31887f4ba72c1f0cafa9a983e0f7aeb` |
| [Categoria do Emitente](https://www.bcb.gov.br/htms/sicor/CategoriaEmitente.csv) | `f7558e430a8593698bb1a9b1caf6834c081f98881270f549b2f7601d924951b2` |
| [Empreendimento](https://www.bcb.gov.br/htms/sicor/Empreendimento.csv) | `665652184b335e279c34524101094a6920adc489437d0ad12c1c1f73def4a683` |
| [Lista de IF do Sicor](https://www.bcb.gov.br/htms/sicor/DadosBrutos/SICOR_LISTA_IFS.csv) | `65c1f1523b2d36d9cdc81735ef786210c22a33c8c5a47a61c09b8a02fc7a068e` |

[Log da sessão](../logs/2026-12-07-sicor.md) · [Metodologia de processamento](../metodologia.md#processamento-e-fontes).
