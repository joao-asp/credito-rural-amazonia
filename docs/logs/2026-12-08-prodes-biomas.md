# 08/12/2026 — Conferência da soma por bioma do Prodes

Consultamos as malhas do IBGE e os serviços de informação do INPE para Cachoeira Grande, Lago do Junco e Juscimeira. Usamos `curl` com ano e caixa geográfica. Duas transferências expiraram e foram recuperadas pedindo somente geometria e ano. Os arquivos ficam em `data/samples/prodes/biomas-2023/`. [Filtros e reprodução](../profiling/prodes-biomas-2023.md#reprodução).

Executamos o [script](../../src/exploration/prodes_biomas.py) nas quatro combinações de município e edição registradas no [diagnóstico](../profiling/prodes-biomas-2023.md). A saída foi idêntica entre as duas execuções. Conferimos também um controle com sobreposição, os caminhos dos links novos, `git diff --check` e que os recortes estão ignorados pelo Git.

O resultado entra como evidência na [metodologia](../metodologia.md) e no [ADR-0003](../adr/0003-municipios-parcialmente-incluidos.md). O diagnóstico territorial, os registros [STATE](../../.agents/STATE.md), [TASKS](../../.agents/TASKS.md) e [HANDOFF](../../.agents/HANDOFF.md) e o [uso de IA](../../USO_DE_IA.md) foram atualizados. A seleção da fonte e da rota espacial para a série completa segue aberta à aprovação humana.
