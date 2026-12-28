-- Schema e Consultas Analiticas: Controle Estatistico de Processo (CEP)
-- Peca: Eixo de Precisao O 50.00 +/- 0.05 mm (LSL = 49.950 mm, USL = 50.050 mm)
-- Autor: Augusto Rodrigues Canedo

CREATE TABLE especificacoes_pecas (
    codigo_peca VARCHAR(20) PRIMARY KEY,
    descricao VARCHAR(120) NOT NULL,
    nominal_mm DECIMAL(8,4) NOT NULL,
    lsl_mm DECIMAL(8,4) NOT NULL,
    usl_mm DECIMAL(8,4) NOT NULL
);

CREATE TABLE lotes_producao (
    id_lote INT PRIMARY KEY,
    codigo_peca VARCHAR(20) NOT NULL,
    maquina_cnc VARCHAR(20) NOT NULL,
    turno VARCHAR(15) NOT NULL,
    data_producao DATE NOT NULL,
    FOREIGN KEY (codigo_peca) REFERENCES especificacoes_pecas(codigo_peca)
);

CREATE TABLE medicoes_dimensionais (
    id_medicao INT PRIMARY KEY,
    id_lote INT NOT NULL,
    subgrupo INT NOT NULL,
    amostra INT NOT NULL,
    diametro_mm DECIMAL(8,4) NOT NULL,
    FOREIGN KEY (id_lote) REFERENCES lotes_producao(id_lote)
);

-- 1. Taxa de nao conformidade (fora de especificacao) por maquina CNC e turno
SELECT
    l.maquina_cnc,
    l.turno,
    COUNT(*) AS total_amostras,
    SUM(CASE WHEN m.diametro_mm < e.lsl_mm OR m.diametro_mm > e.usl_mm THEN 1 ELSE 0 END) AS fora_especificacao,
    ROUND(
        SUM(CASE WHEN m.diametro_mm < e.lsl_mm OR m.diametro_mm > e.usl_mm THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        2
    ) AS taxa_refugo_pct
FROM medicoes_dimensionais m
JOIN lotes_producao l ON l.id_lote = m.id_lote
JOIN especificacoes_pecas e ON e.codigo_peca = l.codigo_peca
GROUP BY l.maquina_cnc, l.turno
ORDER BY taxa_refugo_pct DESC;

-- 2. Agregacao de media (X-barra) e amplitude (R) por subgrupo
SELECT
    m.subgrupo,
    l.maquina_cnc,
    l.turno,
    ROUND(AVG(m.diametro_mm), 4) AS x_barra,
    ROUND(MAX(m.diametro_mm) - MIN(m.diametro_mm), 4) AS amplitude_r
FROM medicoes_dimensionais m
JOIN lotes_producao l ON l.id_lote = m.id_lote
GROUP BY m.subgrupo, l.maquina_cnc, l.turno
ORDER BY m.subgrupo;
