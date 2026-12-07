-- Exploratório. BigQuery GoogleSQL, parâmetro obrigatório ano (INT64).
-- Contexto e reprodução: ../../docs/profiling/sicor.md
-- Fazer dry run com o mesmo parâmetro e configurar maximum_bytes_billed antes de executar.
-- Cobertura medida no Brasil, por UF e fonte de recursos. Aplicar o recorte
-- municipal da Amazônia Legal em outra etapa. As somas usam reais nominais.
-- Reprodução: ../../docs/profiling/sicor.md#reprodução-e-dados-efetivamente-acessados
-- Proposta de processamento: ../../docs/adr/0001-processamento-local-e-remoto.md
WITH operacoes AS (
  SELECT
    sigla_uf,
    id_fonte_recurso,
    id_referencia_bacen,
    numero_ordem,
    valor_parcela_credito,
    SAFE_CAST(valor_parcela_credito AS NUMERIC) AS valor
  FROM `basedosdados.br_bcb_sicor.operacao`
  WHERE ano_emissao = @ano
),
complemento_por_ordem AS (
  SELECT
    id_referencia_bacen,
    numero_ordem,
    COUNT(*) AS linhas,
    COUNT(DISTINCT IF(
      REGEXP_CONTAINS(TRIM(id_municipio), r'^[0-9]{7}$'),
      TRIM(id_municipio),
      NULL
    )) AS municipios_com_sete_digitos
  FROM `basedosdados.br_bcb_sicor.recurso_publico_complemento_operacao`
  WHERE ano_emissao = @ano
  GROUP BY id_referencia_bacen, numero_ordem
)
SELECT
  o.sigla_uf,
  o.id_fonte_recurso,
  COUNT(*) AS linhas_operacao,
  COUNTIF(NULLIF(TRIM(o.id_referencia_bacen), '') IS NULL
    OR NULLIF(TRIM(o.numero_ordem), '') IS NULL) AS linhas_sem_chave,
  COUNT(DISTINCT o.id_referencia_bacen) AS referencias_distintas,
  COUNTIF(c.linhas IS NULL) AS linhas_sem_complemento,
  COUNTIF(c.linhas > 1) AS linhas_com_multiplos_complementos,
  COUNTIF(c.municipios_com_sete_digitos = 1) AS linhas_com_um_codigo_municipal,
  COUNTIF(c.municipios_com_sete_digitos > 1) AS linhas_com_municipio_ambiguo,
  COUNTIF(o.valor_parcela_credito IS NULL) AS linhas_sem_valor,
  COUNTIF(o.valor_parcela_credito IS NOT NULL AND o.valor IS NULL) AS valores_invalidos,
  SUM(o.valor) AS valor_universo_brl,
  SUM(IF(c.municipios_com_sete_digitos = 1, o.valor, 0)) AS valor_com_codigo_unico_brl,
  SUM(o.valor * GREATEST(1, COALESCE(c.linhas, 0))) AS valor_se_juncao_bruta_brl
FROM operacoes AS o
LEFT JOIN complemento_por_ordem AS c USING (id_referencia_bacen, numero_ordem)
GROUP BY o.sigla_uf, o.id_fonte_recurso
ORDER BY o.sigla_uf, o.id_fonte_recurso;
