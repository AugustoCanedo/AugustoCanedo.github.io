-- Schema, Carga (dados simulados) e Consultas Analiticas: Controle Estatistico de Processo (CEP)
-- Peca: Eixo de Precisao O 50.00 +/- 0.05 mm (LSL = 49.950 mm, USL = 50.050 mm)
-- Autor: Augusto Rodrigues Canedo
-- Dialeto: MySQL 8.0+ / MariaDB 10.2+

DROP TABLE IF EXISTS medicoes_dimensionais;
DROP TABLE IF EXISTS lotes_producao;
DROP TABLE IF EXISTS especificacoes_pecas;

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

-- Carga consistente com medicoes_eixo_cnc.csv (25 subgrupos x 5 amostras = 125 medicoes simuladas)
INSERT INTO especificacoes_pecas VALUES
('EIXO-CNC-50', 'Eixo de Precisao Torneado CNC O 50.00 +/- 0.05 mm', 50.0000, 49.9500, 50.0500);

INSERT INTO lotes_producao VALUES
(1, 'EIXO-CNC-50', 'CNC-01', 'Turno A', '2026-11-01'),
(2, 'EIXO-CNC-50', 'CNC-01', 'Turno B', '2026-11-02'),
(3, 'EIXO-CNC-50', 'CNC-01', 'Turno A', '2026-11-03'),
(4, 'EIXO-CNC-50', 'CNC-01', 'Turno B', '2026-11-04'),
(5, 'EIXO-CNC-50', 'CNC-01', 'Turno A', '2026-11-05'),
(6, 'EIXO-CNC-50', 'CNC-01', 'Turno B', '2026-11-06'),
(7, 'EIXO-CNC-50', 'CNC-01', 'Turno A', '2026-11-07'),
(8, 'EIXO-CNC-50', 'CNC-01', 'Turno B', '2026-11-08'),
(9, 'EIXO-CNC-50', 'CNC-01', 'Turno A', '2026-11-09'),
(10, 'EIXO-CNC-50', 'CNC-01', 'Turno B', '2026-11-10'),
(11, 'EIXO-CNC-50', 'CNC-01', 'Turno A', '2026-11-11'),
(12, 'EIXO-CNC-50', 'CNC-01', 'Turno B', '2026-11-12'),
(13, 'EIXO-CNC-50', 'CNC-01', 'Turno A', '2026-11-13'),
(14, 'EIXO-CNC-50', 'CNC-02', 'Turno B', '2026-11-14'),
(15, 'EIXO-CNC-50', 'CNC-02', 'Turno A', '2026-11-15'),
(16, 'EIXO-CNC-50', 'CNC-02', 'Turno B', '2026-11-16'),
(17, 'EIXO-CNC-50', 'CNC-02', 'Turno A', '2026-11-17'),
(18, 'EIXO-CNC-50', 'CNC-02', 'Turno B', '2026-11-18'),
(19, 'EIXO-CNC-50', 'CNC-02', 'Turno A', '2026-11-19'),
(20, 'EIXO-CNC-50', 'CNC-02', 'Turno B', '2026-11-20'),
(21, 'EIXO-CNC-50', 'CNC-02', 'Turno A', '2026-11-21'),
(22, 'EIXO-CNC-50', 'CNC-02', 'Turno B', '2026-11-22'),
(23, 'EIXO-CNC-50', 'CNC-02', 'Turno A', '2026-11-23'),
(24, 'EIXO-CNC-50', 'CNC-02', 'Turno B', '2026-11-24'),
(25, 'EIXO-CNC-50', 'CNC-02', 'Turno A', '2026-11-25');

INSERT INTO medicoes_dimensionais VALUES
(1, 1, 1, 1, 49.9923),
(2, 1, 1, 2, 50.0032),
(3, 1, 1, 3, 49.9807),
(4, 1, 1, 4, 50.0153),
(5, 1, 1, 5, 50.0074),
(6, 2, 2, 1, 49.9982),
(7, 2, 2, 2, 49.9980),
(8, 2, 2, 3, 50.0044),
(9, 2, 2, 4, 49.9984),
(10, 2, 2, 5, 49.9989),
(11, 3, 3, 1, 50.0092),
(12, 3, 3, 2, 50.0071),
(13, 3, 3, 3, 50.0010),
(14, 3, 3, 4, 50.0008),
(15, 3, 3, 5, 50.0034),
(16, 4, 4, 1, 49.9955),
(17, 4, 4, 2, 49.9977),
(18, 4, 4, 3, 50.0077),
(19, 4, 4, 4, 50.0006),
(20, 4, 4, 5, 49.9875),
(21, 5, 5, 1, 49.9970),
(22, 5, 5, 2, 50.0089),
(23, 5, 5, 3, 49.9996),
(24, 5, 5, 4, 50.0004),
(25, 5, 5, 5, 50.0087),
(26, 6, 6, 1, 50.0210),
(27, 6, 6, 2, 49.9943),
(28, 6, 6, 3, 50.0160),
(29, 6, 6, 4, 49.9889),
(30, 6, 6, 5, 50.0037),
(31, 7, 7, 1, 49.9892),
(32, 7, 7, 2, 50.0156),
(33, 7, 7, 3, 50.0102),
(34, 7, 7, 4, 50.0134),
(35, 7, 7, 5, 49.9921),
(36, 8, 8, 1, 50.0081),
(37, 8, 8, 2, 49.9955),
(38, 8, 8, 3, 49.9961),
(39, 8, 8, 4, 50.0062),
(40, 8, 8, 5, 50.0101),
(41, 9, 9, 1, 50.0024),
(42, 9, 9, 2, 49.9937),
(43, 9, 9, 3, 49.9916),
(44, 9, 9, 4, 50.0154),
(45, 9, 9, 5, 50.0065),
(46, 10, 10, 1, 50.0072),
(47, 10, 10, 2, 50.0225),
(48, 10, 10, 3, 49.9911),
(49, 10, 10, 4, 50.0265),
(50, 10, 10, 5, 50.0327),
(51, 11, 11, 1, 50.0160),
(52, 11, 11, 2, 50.0077),
(53, 11, 11, 3, 49.9920),
(54, 11, 11, 4, 50.0094),
(55, 11, 11, 5, 49.9943),
(56, 12, 12, 1, 49.9983),
(57, 12, 12, 2, 49.9954),
(58, 12, 12, 3, 50.0015),
(59, 12, 12, 4, 50.0120),
(60, 12, 12, 5, 49.9927),
(61, 13, 13, 1, 49.9878),
(62, 13, 13, 2, 49.9876),
(63, 13, 13, 3, 49.9880),
(64, 13, 13, 4, 49.9831),
(65, 13, 13, 5, 49.9886),
(66, 14, 14, 1, 50.0116),
(67, 14, 14, 2, 49.9918),
(68, 14, 14, 3, 50.0007),
(69, 14, 14, 4, 49.9852),
(70, 14, 14, 5, 49.9998),
(71, 15, 15, 1, 49.9798),
(72, 15, 15, 2, 49.9907),
(73, 15, 15, 3, 50.0218),
(74, 15, 15, 4, 49.9920),
(75, 15, 15, 5, 50.0098),
(76, 16, 16, 1, 50.0032),
(77, 16, 16, 2, 49.9968),
(78, 16, 16, 3, 49.9915),
(79, 16, 16, 4, 50.0119),
(80, 16, 16, 5, 49.9965),
(81, 17, 17, 1, 50.0149),
(82, 17, 17, 2, 49.9913),
(83, 17, 17, 3, 49.9994),
(84, 17, 17, 4, 50.0037),
(85, 17, 17, 5, 50.0028),
(86, 18, 18, 1, 50.0060),
(87, 18, 18, 2, 50.0120),
(88, 18, 18, 3, 50.0169),
(89, 18, 18, 4, 50.0100),
(90, 18, 18, 5, 50.0261),
(91, 19, 19, 1, 50.0063),
(92, 19, 19, 2, 49.9796),
(93, 19, 19, 3, 49.9811),
(94, 19, 19, 4, 49.9866),
(95, 19, 19, 5, 50.0013),
(96, 20, 20, 1, 50.0221),
(97, 20, 20, 2, 49.9967),
(98, 20, 20, 3, 50.0034),
(99, 20, 20, 4, 49.9896),
(100, 20, 20, 5, 49.9898),
(101, 21, 21, 1, 49.9808),
(102, 21, 21, 2, 50.0010),
(103, 21, 21, 3, 50.0113),
(104, 21, 21, 4, 49.9976),
(105, 21, 21, 5, 50.0160),
(106, 22, 22, 1, 50.0038),
(107, 22, 22, 2, 50.0014),
(108, 22, 22, 3, 50.0072),
(109, 22, 22, 4, 50.0069),
(110, 22, 22, 5, 50.0138),
(111, 23, 23, 1, 50.0056),
(112, 23, 23, 2, 49.9900),
(113, 23, 23, 3, 50.0152),
(114, 23, 23, 4, 50.0076),
(115, 23, 23, 5, 50.0137),
(116, 24, 24, 1, 50.0195),
(117, 24, 24, 2, 49.9904),
(118, 24, 24, 3, 50.0100),
(119, 24, 24, 4, 50.0119),
(120, 24, 24, 5, 50.0068),
(121, 25, 25, 1, 50.0135),
(122, 25, 25, 2, 49.9970),
(123, 25, 25, 3, 49.9946),
(124, 25, 25, 4, 50.0127),
(125, 25, 25, 5, 50.0093);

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
