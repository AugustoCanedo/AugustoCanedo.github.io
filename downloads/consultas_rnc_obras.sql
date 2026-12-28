-- Schema e Consultas Analiticas: Inspecoes de Campo e RNCs de Obras (AVAC / PCI)
-- Autor: Augusto Rodrigues Canedo

CREATE TABLE rnc_obras (
    codigo_rnc VARCHAR(20) PRIMARY KEY,
    obra VARCHAR(80) NOT NULL,
    disciplina VARCHAR(30) NOT NULL, -- AVAC, PCI, Hidrossanitario, Eletrica
    severidade VARCHAR(15) NOT NULL, -- Critica, Alta, Media, Baixa
    empreiteira VARCHAR(60) NOT NULL,
    status VARCHAR(20) NOT NULL,     -- Encerrada, Aberta, Em Correcao
    data_abertura DATE NOT NULL,
    prazo_sla DATE NOT NULL,
    data_encerramento DATE,
    reincidente INT NOT NULL         -- 1 = Sim, 0 = Nao
);

-- 1. Reincidencia e volume de RNCs por disciplina
SELECT
    disciplina,
    COUNT(*) AS total_rncs,
    SUM(CASE WHEN severidade = 'Critica' THEN 1 ELSE 0 END) AS rncs_criticas,
    SUM(reincidente) AS total_reincidentes,
    ROUND(SUM(reincidente) * 100.0 / COUNT(*), 1) AS pct_reincidencia
FROM rnc_obras
GROUP BY disciplina
ORDER BY total_rncs DESC;

-- 2. Tempo medio de encerramento (dias) e aderencia ao SLA por empreiteira
SELECT
    empreiteira,
    COUNT(*) AS encerradas,
    ROUND(AVG(julianday(data_encerramento) - julianday(data_abertura)), 1) AS tempo_medio_dias,
    ROUND(
        SUM(CASE WHEN data_encerramento <= prazo_sla THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        1
    ) AS aderencia_sla_pct
FROM rnc_obras
WHERE status = 'Encerrada'
GROUP BY empreiteira
ORDER BY aderencia_sla_pct ASC;

-- 3. Aging de RNCs criticas e altas ainda em aberto (referencia 2026-12-28)
SELECT
    codigo_rnc,
    obra,
    disciplina,
    severidade,
    empreiteira,
    data_abertura,
    prazo_sla,
    CAST(julianday('2026-12-28') - julianday(data_abertura) AS INT) AS dias_aberto,
    CASE WHEN date('2026-12-28') > prazo_sla THEN 'VENCIDA' ELSE 'NO PRAZO' END AS situacao_sla
FROM rnc_obras
WHERE status <> 'Encerrada'
ORDER BY dias_aberto DESC;
