-- Consultas Analíticas CMMS - Manutenção e Peças Críticas
-- Autor: Augusto Rodrigues Canedo

-- Dialeto: MySQL 8.0+ / MariaDB 10.2+
-- 1. Classificação ABC calculada de gasto anual em peças sobressalentes
--    (classe_xyz e atributo de cadastro da tabela pecas_criticas)
WITH gasto_peca AS (
    SELECT
        p.codigo_peca,
        p.descricao,
        p.categoria,
        p.classe_xyz,
        COALESCE(SUM(c.custo_total_brl), 0) AS gasto_anual_brl,
        COALESCE(SUM(c.quantidade), 0) AS qtd_consumida
    FROM pecas_criticas p
    LEFT JOIN consumo_pecas c ON c.codigo_peca = p.codigo_peca
    GROUP BY p.codigo_peca, p.descricao, p.categoria, p.classe_xyz
),
pareto AS (
    SELECT
        *,
        SUM(gasto_anual_brl) OVER (ORDER BY gasto_anual_brl DESC) * 1.0
            / NULLIF(SUM(gasto_anual_brl) OVER (), 0) AS pct_acumulado
    FROM gasto_peca
)
SELECT
    codigo_peca,
    descricao,
    classe_xyz,
    qtd_consumida,
    ROUND(gasto_anual_brl, 2) AS gasto_anual_brl,
    ROUND(pct_acumulado * 100, 1) AS pct_acumulado,
    CASE
        WHEN pct_acumulado <= 0.80 THEN 'A'
        WHEN pct_acumulado <= 0.95 THEN 'B'
        ELSE 'C'
    END AS classe_abc
FROM pareto
ORDER BY gasto_anual_brl DESC;

-- 2. Risco de ruptura: cobertura em dias vs lead time do fornecedor
SELECT
    p.codigo_peca,
    p.descricao,
    p.estoque_atual,
    p.ponto_pedido,
    f.lead_time_medio_dias,
    ROUND((p.estoque_atual * 30.0) / NULLIF(p.consumo_mensal_medio, 0), 1) AS cobertura_dias,
    CASE
        WHEN p.estoque_atual = 0 THEN 'RUPTURA'
        WHEN ((p.estoque_atual * 30.0) / NULLIF(p.consumo_mensal_medio, 0)) < f.lead_time_medio_dias THEN 'CRÍTICO'
        WHEN p.estoque_atual <= p.ponto_pedido THEN 'REPOR'
        ELSE 'OK'
    END AS status_estoque
FROM pecas_criticas p
JOIN fornecedores f ON f.id_fornecedor = p.id_fornecedor
ORDER BY cobertura_dias ASC;

-- 3. Aging de backlog aberto (referência 2026-12-28)
SELECT
    os.id_os,
    os.id_ativo,
    a.criticidade,
    os.tipo_os,
    os.prioridade,
    os.status_os,
    os.data_abertura,
    DATEDIFF('2026-12-28', os.data_abertura) AS dias_aberto
FROM ordens_servico os
JOIN ativos a ON a.id_ativo = os.id_ativo
WHERE os.status_os <> 'Concluída'
ORDER BY dias_aberto DESC;

-- 4. Custo total de manutenção, MTBF e MTTR por ativo (corretivas concluídas)
SELECT
    a.id_ativo,
    a.nome_ativo,
    a.criticidade,
    COUNT(CASE WHEN os.tipo_os = 'Corretiva' AND os.status_os = 'Concluída' THEN 1 END) AS falhas_corretivas,
    ROUND(SUM(CASE WHEN os.tipo_os = 'Corretiva' AND os.status_os = 'Concluída' THEN os.horas_parada ELSE 0 END), 1) AS horas_parada_corr,
    ROUND(
        CASE WHEN COUNT(CASE WHEN os.tipo_os = 'Corretiva' AND os.status_os = 'Concluída' THEN 1 END) > 0
             THEN a.horas_operacao_ano * 1.0 / COUNT(CASE WHEN os.tipo_os = 'Corretiva' AND os.status_os = 'Concluída' THEN 1 END)
             ELSE a.horas_operacao_ano END, 1
    ) AS mtbf_horas,
    ROUND(
        AVG(CASE WHEN os.tipo_os = 'Corretiva' AND os.status_os = 'Concluída' THEN os.horas_parada END), 2
    ) AS mttr_horas,
    ROUND(SUM(os.custo_mao_obra_brl) + COALESCE(SUM(cp.custo_pecas), 0), 2) AS custo_total_brl
FROM ativos a
LEFT JOIN ordens_servico os ON os.id_ativo = a.id_ativo
LEFT JOIN (
    SELECT id_os, SUM(custo_total_brl) AS custo_pecas FROM consumo_pecas GROUP BY id_os
) cp ON cp.id_os = os.id_os
GROUP BY a.id_ativo, a.nome_ativo, a.criticidade, a.horas_operacao_ano
ORDER BY custo_total_brl DESC;
