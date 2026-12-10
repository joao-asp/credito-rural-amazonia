# Uso de Inteligência Artificial

Este documento resume como ferramentas de IA foram utilizadas ao longo do projeto, sob supervisão, validação e responsabilidade integral do candidato (**João Augusto de Souza Paranhos**). O histórico detalhado por sessão encontra-se em [docs/logs/historico_uso_de_ia.md](docs/logs/historico_uso_de_ia.md).

## 1. Ferramentas utilizadas

- **Codex (OpenAI):** estruturação inicial do repositório, extração de requisitos do enunciado, investigação documental do IBGE e do Prodes (tabular e GeoTIFF 2023) e primeiros protótipos de ETL.
- **Antigravity (Google Deepmind / Gemini):** auditoria do Sicor, medição de cobertura municipal e viés (2013–2023), implementação do streaming com `Decimal` ([src/sicor.py](src/sicor.py)), geração das tabelas e gráficos ([src/analise.py](src/analise.py)), painel HTML/JS interativo ([app/](app/index.html)), CI/CD no GitHub Pages e consolidação da documentação.

## 2. Etapas em que foram utilizadas

- Leitura estruturada de especificações públicas (IBGE, INPE/Prodes, BCB/Sicor e API OData da MDCR);
- Escrita e refatoração de código Python modularizado, testes unitários (`unittest`) e interface web estática (HTML/CSS/JS com SVG puro);
- Inspeção visual automatizada de gráficos PNG e telas do painel em navegador headless (Playwright);
- Organização de registros de decisões técnicas (ADRs), dicionário de dados, nota analítica e revisão de acessibilidade da redação.

## 3. O que foi aceito sem alteração (ou com ajustes pontuais)

- Implementação da leitura em streaming linha a linha do Sicor com precisão exata em `Decimal` (centavos) e contagem de contratos distintos no grão município-ano;
- Estrutura da suíte de testes unitários (`tests/`, com 10 casos sintéticos e integrais) e workflow declarativo do GitHub Actions para testes e deploy no GitHub Pages;
- Exportação simplificada da malha dos 772 municípios (980,8 KB) preservando topologia e o indicador dos 21 municípios parcialmente incluídos.

## 4. O que foi corrigido ou descartado após revisão

- **Rota via API da MDCR:** a sugestão inicial de usar a API OData da MDCR como fonte principal foi descartada após auditoria revelar que a API não cruza município × porte × instituição financeira e apresentava erros HTTP 500/504; adotou-se o download direto dos microdados do Sicor/BCB;
- **Simplificação de jargões e layout do painel:** por orientação do candidato, a barra superior e os filtros foram reorganizados para uma sidebar recolhível com 4 KPIs enxutos, substituindo jargões como `t-3..t-1`, `REF_BACEN`, `CD_IBGE_MUNICIPIO` e códigos de ADR na tela por linguagem acessível;
- **Ajustes gráficos e visuais:** correção de sobreposições de rótulos nos gráficos PNG e ampliação da barra lateral do painel (`308px`) após inspeção de capturas mostrar truncamento na opção principal do seletor de regras.

## 5. Exemplo concreto de erro da IA e como foi corrigido

> **[REVISÃO MANUAL DO JOÃO ANTES DA ENTREGA FINAL]** — *Rascunho objetivo baseado em episódios reais registrados no repositório para o candidato revisar/personalizar antes da entrega:*
>
> 1. **URL do domínio `CategoriaEmitente.csv` e leitura inicial com PDFKit:** na fase inicial, a ferramenta assumiu que `CategoriaEmitente.csv` ficava no mesmo diretório dos microdados do Sicor (recebendo HTTP 404) e tentou extrair texto via `Swift/PDFKit` (falhando por falta de licença do Xcode). A revisão conferiu a árvore real de diretórios do BCB e trocou a rota para `pypdf` e para a pasta oficial de domínios.
> 2. **Limpeza de links e truncamento visual no painel:** ao gerar `app/data/nota_analitica.md` a partir de `docs/nota_analitica.md`, a primeira substituição automática de links deixou colchetes soltos na tela (ex.: `([ADR-0002)`) e o seletor de regra cortou a palavra `(Principal)`. Ambos os problemas foram detectados na inspeção visual das capturas de tela e corrigidos diretamente no conversor e no CSS antes da validação final.
