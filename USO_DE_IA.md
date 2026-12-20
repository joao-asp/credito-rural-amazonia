# Uso de Inteligência Artificial

Usei ferramentas de IA como apoio de engenharia e pesquisa ao longo deste projeto, mas todas as decisões de método, recortes, visual e validação dos números passaram pela minha revisão. Durante o desenvolvimento, mantive registros locais por sessão para acompanhar cada etapa, decisão e correção feita com apoio de IA, e reuni neste documento o resumo consolidado desse processo.

## 1. Ferramentas que usei

- **Codex (OpenAI):** usei no começo para organizar o repositório, destrinchar os requisitos do case, investigar a documentação do IBGE e do Prodes (tabular e GeoTIFF 2023) e montar os primeiros scripts de ETL.
- **Antigravity / Gemini (Google):** usei na etapa de auditoria do Sicor, medição da lacuna de cobertura municipal (2013–2023), implementação da leitura incremental com `Decimal` ([src/sicor.py](src/sicor.py)), geração das tabelas e gráficos ([src/analise.py](src/analise.py)), construção do painel web estático ([app/index.html](app/index.html)), configuração do CI/CD no GitHub Pages e revisão da documentação e dos slides.

## 2. Onde a IA ajudou de verdade

- Ler e mapear documentação pública extensa e espalhada (IBGE, INPE/Prodes, Banco Central/Sicor e API OData da MDCR) sem perder tempo procurando campo por campo manualmente;
- Acelerar a escrita de código Python modular, testes unitários (`unittest`) e a interface estática do painel em HTML, CSS e JavaScript puro;
- Rodar inspeções automáticas dos gráficos PNG e das telas do painel em navegador headless (Playwright) para checar layout e cortes de texto;
- Organizar as decisões técnicas em ADRs, montar o dicionário de dados e revisar a redação para deixar o texto mais claro para quem não é especialista.

## 3. O que funcionou bem e mantive (com validação)

- A leitura incremental linha a linha dos arquivos do Sicor usando `Decimal` para não perder centavos na soma (`R$ 192.763.540.506,39`) e manter o consumo de memória baixo (~50 MB de RAM);
- A estrutura dos **10 testes unitários** em `tests/` e o workflow do GitHub Actions que valida o painel offline e publica automaticamente no GitHub Pages;
- A simplificação da malha vetorial dos 772 municípios para 980,8 KB sem quebrar a topologia nem perder a marcação dos 21 municípios parciais do Maranhão.

## 4. O que precisei corrigir, barrar ou refazer

- **Descartei a API OData da MDCR:** a primeira sugestão era puxar os dados pela API da MDCR. Quando fomos testar de verdade, vimos que ela não cruza município × porte do produtor × instituição financeira e ainda devolvia erros HTTP 500/504. Cortei essa rota e fui direto para os microdados públicos do Sicor no Banco Central.
- **Limpei jargão técnico e mexi no layout do painel:** a primeira versão do painel tinha muitos termos internos na cara do usuário (`t-3..t-1`, `REF_BACEN`, `CD_IBGE_MUNICIPIO`, códigos de ADR). Pedi para reorganizar tudo em uma barra lateral recolhível, enxugar para 4 KPIs principais e trocar a linguagem técnica por explicações diretas.
- **Revisei a apresentação de forma crítica:** nos primeiros rascunhos dos slides, havia gráficos sobrepostos, textos muito densos e percentuais sem deixar claro o denominador ("crédito com município identificado"). Reordenei a narrativa para explicar o recorte e o critério de exposição antes dos resultados e reescrevi os textos para evitar qualquer leitura causal.
- **Corrigi a exibição dos badges do README:** a sintaxe Markdown anterior mostrava as URLs como texto em vez de renderizar as imagens. Ajustei os badges para o padrão de imagens Markdown, mantendo links para o workflow de CI e para o painel publicado.

## 5. Dois exemplos concretos de erros da IA que peguei na revisão

1. **Caminho inventado no servidor do Banco Central e falha no PDFKit:** logo no início da investigação do Sicor, a IA assumiu que o arquivo `CategoriaEmitente.csv` ficava na mesma pasta dos microdados anuais e tomou um erro HTTP 404. Na mesma etapa, tentou ler PDFs usando `Swift/PDFKit` no macOS, o que quebrou por exigir licença do Xcode. Parei o fluxo, conferi a estrutura real de diretórios do BCB para apontar para a pasta oficial de domínios e troquei a leitura de PDFs para `pypdf` em Python.
2. **Bugs visuais e de formatação no painel:** quando o script converteu `docs/nota_analitica.md` para a aba interna do painel, a substituição automática de links deixou colchetes quebrados aparecendo no texto (como `([ADR-0002)`). Além disso, olhando os prints reais do painel, percebi que o seletor de regra de exposição estava cortando a palavra `(Principal)` na barra lateral. Corrigi o conversor de texto e alarguei a barra lateral no CSS (`308px`) antes de fechar a validação final.

## 6. Preparação para avaliação internacional (17/12/2026)

Usei IA para redigir uma síntese em inglês do projeto para o topo do README, incluir a licença MIT e inserir um resumo curto em inglês no cabeçalho do dashboard. Os percentuais apresentados foram confrontados com os diagnósticos locais do Sicor; a revisão humana final desta redação e do diff continua pendente antes do envio ao GitHub. A validação desta sessão executou os 10 testes unitários, o validador dos dados do painel e uma inspeção do dashboard local no navegador, sem alterar ETL, cálculos ou arquivos em `data/`.
