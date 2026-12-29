-- Schema, Carga (dados simulados) e Consultas Analiticas: Inspecoes de Campo e RNCs de Obras (AVAC / PCI)
-- Autor: Augusto Rodrigues Canedo
-- Dialeto: MySQL 8.0+ / MariaDB 10.2+

DROP TABLE IF EXISTS rnc_obras;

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

-- Carga consistente com rnc_obras_dataset.csv (64 RNCs simuladas)
INSERT INTO rnc_obras (codigo_rnc, obra, disciplina, severidade, empreiteira, status, data_abertura, prazo_sla, data_encerramento, reincidente) VALUES
('RNC-2026-001', 'Torre Corporativa RJ', 'Hidrossanitario', 'Media', 'HidroSul Montagens', 'Encerrada', '2026-11-11', '2026-11-21', '2026-11-23', 0),
('RNC-2026-002', 'Laboratorio Universitario', 'Hidrossanitario', 'Critica', 'HidroSul Montagens', 'Encerrada', '2026-05-25', '2026-05-27', '2026-05-28', 0),
('RNC-2026-003', 'Laboratorio Universitario', 'AVAC', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-07-27', '2026-08-01', '2026-08-03', 1),
('RNC-2026-004', 'Torre Corporativa RJ', 'Hidrossanitario', 'Critica', 'HidroSul Montagens', 'Encerrada', '2026-06-07', '2026-06-09', '2026-06-09', 1),
('RNC-2026-005', 'Torre Corporativa RJ', 'AVAC', 'Media', 'ClimaTech Instalacoes', 'Encerrada', '2026-12-07', '2026-12-17', '2026-12-13', 0),
('RNC-2026-006', 'Hospital Sul', 'AVAC', 'Critica', 'AlfaMEP Obras', 'Encerrada', '2026-06-27', '2026-06-29', '2026-06-30', 1),
('RNC-2026-007', 'Laboratorio Universitario', 'Hidrossanitario', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-10-05', '2026-10-10', '2026-10-10', 0),
('RNC-2026-008', 'Laboratorio Universitario', 'AVAC', 'Alta', 'ClimaTech Instalacoes', 'Encerrada', '2026-09-19', '2026-09-24', '2026-09-22', 0),
('RNC-2026-009', 'Laboratorio Universitario', 'AVAC', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-12-14', '2026-12-19', '2026-12-20', 0),
('RNC-2026-010', 'Laboratorio Universitario', 'PCI', 'Alta', 'FireSafe Engenharia', 'Encerrada', '2026-08-09', '2026-08-14', '2026-08-13', 0),
('RNC-2026-011', 'Hospital Sul', 'Hidrossanitario', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-09-10', '2026-09-15', '2026-09-14', 0),
('RNC-2026-012', 'Laboratorio Universitario', 'PCI', 'Baixa', 'AlfaMEP Obras', 'Encerrada', '2026-04-13', '2026-04-28', '2026-05-04', 0),
('RNC-2026-013', 'Laboratorio Universitario', 'Hidrossanitario', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-06-11', '2026-06-16', '2026-06-18', 1),
('RNC-2026-014', 'Centro Logistico DUQ', 'AVAC', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-09-08', '2026-09-13', '2026-09-15', 0),
('RNC-2026-015', 'Laboratorio Universitario', 'PCI', 'Alta', 'FireSafe Engenharia', 'Encerrada', '2026-06-01', '2026-06-06', '2026-06-07', 0),
('RNC-2026-016', 'Torre Corporativa RJ', 'Hidrossanitario', 'Critica', 'HidroSul Montagens', 'Encerrada', '2026-09-15', '2026-09-17', '2026-09-17', 0),
('RNC-2026-017', 'Torre Corporativa RJ', 'Hidrossanitario', 'Alta', 'HidroSul Montagens', 'Encerrada', '2026-10-20', '2026-10-25', '2026-10-25', 0),
('RNC-2026-018', 'Hospital Sul', 'PCI', 'Baixa', 'FireSafe Engenharia', 'Encerrada', '2026-06-08', '2026-06-23', '2026-06-21', 0),
('RNC-2026-019', 'Hospital Sul', 'AVAC', 'Critica', 'AlfaMEP Obras', 'Encerrada', '2026-09-14', '2026-09-16', '2026-09-17', 0),
('RNC-2026-020', 'Hospital Sul', 'Hidrossanitario', 'Media', 'HidroSul Montagens', 'Encerrada', '2026-05-17', '2026-05-27', '2026-05-26', 0),
('RNC-2026-021', 'Hospital Sul', 'AVAC', 'Critica', 'ClimaTech Instalacoes', 'Encerrada', '2026-05-05', '2026-05-07', '2026-05-07', 0),
('RNC-2026-022', 'Hospital Sul', 'PCI', 'Media', 'AlfaMEP Obras', 'Encerrada', '2026-05-02', '2026-05-12', '2026-05-16', 0),
('RNC-2026-023', 'Hospital Sul', 'PCI', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-12-03', '2026-12-08', '2026-12-11', 1),
('RNC-2026-024', 'Centro Logistico DUQ', 'Hidrossanitario', 'Media', 'AlfaMEP Obras', 'Encerrada', '2026-04-24', '2026-05-04', '2026-05-02', 1),
('RNC-2026-025', 'Laboratorio Universitario', 'PCI', 'Media', 'FireSafe Engenharia', 'Encerrada', '2026-06-30', '2026-07-10', '2026-07-12', 0),
('RNC-2026-026', 'Laboratorio Universitario', 'AVAC', 'Baixa', 'ClimaTech Instalacoes', 'Encerrada', '2026-06-15', '2026-06-30', '2026-06-30', 0),
('RNC-2026-027', 'Centro Logistico DUQ', 'PCI', 'Alta', 'FireSafe Engenharia', 'Encerrada', '2026-11-04', '2026-11-09', '2026-11-10', 1),
('RNC-2026-028', 'Laboratorio Universitario', 'Hidrossanitario', 'Baixa', 'AlfaMEP Obras', 'Encerrada', '2026-04-24', '2026-05-09', '2026-05-11', 0),
('RNC-2026-029', 'Laboratorio Universitario', 'PCI', 'Alta', 'FireSafe Engenharia', 'Encerrada', '2026-05-27', '2026-06-01', '2026-05-31', 0),
('RNC-2026-030', 'Centro Logistico DUQ', 'Eletrica', 'Alta', 'HidroSul Montagens', 'Encerrada', '2026-08-24', '2026-08-29', '2026-08-31', 0),
('RNC-2026-031', 'Hospital Sul', 'Hidrossanitario', 'Media', 'AlfaMEP Obras', 'Encerrada', '2026-05-19', '2026-05-29', '2026-06-03', 0),
('RNC-2026-032', 'Torre Corporativa RJ', 'Eletrica', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-08-31', '2026-09-05', '2026-09-06', 0),
('RNC-2026-033', 'Torre Corporativa RJ', 'Hidrossanitario', 'Media', 'HidroSul Montagens', 'Encerrada', '2026-05-18', '2026-05-28', '2026-06-02', 0),
('RNC-2026-034', 'Torre Corporativa RJ', 'AVAC', 'Alta', 'ClimaTech Instalacoes', 'Encerrada', '2026-12-07', '2026-12-12', '2026-12-11', 0),
('RNC-2026-035', 'Centro Logistico DUQ', 'AVAC', 'Baixa', 'ClimaTech Instalacoes', 'Encerrada', '2026-11-09', '2026-11-24', '2026-11-21', 1),
('RNC-2026-036', 'Laboratorio Universitario', 'PCI', 'Media', 'FireSafe Engenharia', 'Encerrada', '2026-06-04', '2026-06-14', '2026-06-10', 0),
('RNC-2026-037', 'Centro Logistico DUQ', 'Hidrossanitario', 'Baixa', 'AlfaMEP Obras', 'Encerrada', '2026-10-14', '2026-10-29', '2026-10-29', 0),
('RNC-2026-038', 'Centro Logistico DUQ', 'Hidrossanitario', 'Critica', 'HidroSul Montagens', 'Encerrada', '2026-09-25', '2026-09-27', '2026-09-28', 0),
('RNC-2026-039', 'Hospital Sul', 'PCI', 'Baixa', 'AlfaMEP Obras', 'Encerrada', '2026-07-19', '2026-08-03', '2026-08-10', 1),
('RNC-2026-040', 'Hospital Sul', 'AVAC', 'Media', 'ClimaTech Instalacoes', 'Encerrada', '2026-11-22', '2026-12-02', '2026-12-01', 0),
('RNC-2026-041', 'Torre Corporativa RJ', 'AVAC', 'Alta', 'ClimaTech Instalacoes', 'Encerrada', '2026-06-01', '2026-06-06', '2026-06-05', 1),
('RNC-2026-042', 'Hospital Sul', 'PCI', 'Media', 'AlfaMEP Obras', 'Encerrada', '2026-07-03', '2026-07-13', '2026-07-13', 0),
('RNC-2026-043', 'Centro Logistico DUQ', 'PCI', 'Alta', 'FireSafe Engenharia', 'Encerrada', '2026-11-07', '2026-11-12', '2026-11-13', 0),
('RNC-2026-044', 'Hospital Sul', 'PCI', 'Media', 'FireSafe Engenharia', 'Encerrada', '2026-05-29', '2026-06-08', '2026-06-04', 0),
('RNC-2026-045', 'Laboratorio Universitario', 'AVAC', 'Critica', 'ClimaTech Instalacoes', 'Encerrada', '2026-06-15', '2026-06-17', '2026-06-16', 0),
('RNC-2026-046', 'Centro Logistico DUQ', 'AVAC', 'Critica', 'ClimaTech Instalacoes', 'Encerrada', '2026-09-28', '2026-09-30', '2026-09-30', 1),
('RNC-2026-047', 'Hospital Sul', 'AVAC', 'Alta', 'ClimaTech Instalacoes', 'Encerrada', '2026-12-09', '2026-12-14', '2026-12-14', 0),
('RNC-2026-048', 'Hospital Sul', 'AVAC', 'Alta', 'AlfaMEP Obras', 'Encerrada', '2026-10-20', '2026-10-25', '2026-10-28', 0),
('RNC-2026-049', 'Torre Corporativa RJ', 'AVAC', 'Alta', 'ClimaTech Instalacoes', 'Encerrada', '2026-04-20', '2026-04-25', '2026-04-24', 0),
('RNC-2026-050', 'Torre Corporativa RJ', 'AVAC', 'Critica', 'AlfaMEP Obras', 'Encerrada', '2026-09-23', '2026-09-25', '2026-09-25', 0),
('RNC-2026-051', 'Hospital Sul', 'Eletrica', 'Media', 'HidroSul Montagens', 'Encerrada', '2026-11-03', '2026-11-13', '2026-11-12', 0),
('RNC-2026-052', 'Centro Logistico DUQ', 'PCI', 'Media', 'FireSafe Engenharia', 'Encerrada', '2026-05-05', '2026-05-15', '2026-05-17', 0),
('RNC-2026-053', 'Hospital Sul', 'Eletrica', 'Alta', 'HidroSul Montagens', 'Aberta', '2026-12-11', '2026-12-16', NULL, 0),
('RNC-2026-054', 'Laboratorio Universitario', 'PCI', 'Baixa', 'AlfaMEP Obras', 'Aberta', '2026-12-19', '2027-01-03', NULL, 1),
('RNC-2026-055', 'Hospital Sul', 'PCI', 'Alta', 'AlfaMEP Obras', 'Aberta', '2026-12-19', '2026-12-24', NULL, 0),
('RNC-2026-056', 'Hospital Sul', 'Hidrossanitario', 'Critica', 'AlfaMEP Obras', 'Em Correcao', '2026-12-26', '2026-12-28', NULL, 0),
('RNC-2026-057', 'Laboratorio Universitario', 'PCI', 'Critica', 'FireSafe Engenharia', 'Aberta', '2026-12-08', '2026-12-10', NULL, 1),
('RNC-2026-058', 'Centro Logistico DUQ', 'Hidrossanitario', 'Alta', 'HidroSul Montagens', 'Aberta', '2026-12-24', '2026-12-29', NULL, 0),
('RNC-2026-059', 'Centro Logistico DUQ', 'AVAC', 'Media', 'AlfaMEP Obras', 'Aberta', '2026-12-15', '2026-12-25', NULL, 0),
('RNC-2026-060', 'Centro Logistico DUQ', 'AVAC', 'Media', 'ClimaTech Instalacoes', 'Aberta', '2026-12-12', '2026-12-22', NULL, 1),
('RNC-2026-061', 'Hospital Sul', 'PCI', 'Alta', 'FireSafe Engenharia', 'Aberta', '2026-12-09', '2026-12-14', NULL, 0),
('RNC-2026-062', 'Torre Corporativa RJ', 'AVAC', 'Baixa', 'ClimaTech Instalacoes', 'Em Correcao', '2026-12-23', '2027-01-07', NULL, 0),
('RNC-2026-063', 'Laboratorio Universitario', 'AVAC', 'Media', 'ClimaTech Instalacoes', 'Em Correcao', '2026-12-25', '2027-01-04', NULL, 0),
('RNC-2026-064', 'Torre Corporativa RJ', 'AVAC', 'Alta', 'AlfaMEP Obras', 'Aberta', '2026-12-19', '2026-12-24', NULL, 0);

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
    ROUND(AVG(DATEDIFF(data_encerramento, data_abertura)), 1) AS tempo_medio_dias,
    ROUND(
        SUM(CASE WHEN data_encerramento <= prazo_sla THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        1
    ) AS aderencia_sla_pct
FROM rnc_obras
WHERE status = 'Encerrada'
GROUP BY empreiteira
ORDER BY aderencia_sla_pct ASC;

-- 3. Aging de RNCs ainda em aberto (referencia 2026-12-28)
SELECT
    codigo_rnc,
    obra,
    disciplina,
    severidade,
    empreiteira,
    data_abertura,
    prazo_sla,
    DATEDIFF('2026-12-28', data_abertura) AS dias_aberto,
    CASE WHEN '2026-12-28' > prazo_sla THEN 'VENCIDA' ELSE 'NO PRAZO' END AS situacao_sla
FROM rnc_obras
WHERE status <> 'Encerrada'
ORDER BY dias_aberto DESC;
