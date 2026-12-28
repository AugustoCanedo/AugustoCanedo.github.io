-- =============================================================================
-- Confiabilidade e Manutenção Industrial — MTBF, MTTR, Disponibilidade e Pareto
-- Projeto demonstrativo para portfólio de Augusto Rodrigues Canedo
-- Dialeto: MySQL 8 / MariaDB 10.11+
-- Observação: dados sintéticos de engenharia industrial; nenhum dado confidencial.
-- =============================================================================

DROP DATABASE IF EXISTS manutencao_confiabilidade;
CREATE DATABASE manutencao_confiabilidade
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE manutencao_confiabilidade;

-- ---------------------------------------------------------------------------
-- Schema
-- ---------------------------------------------------------------------------

CREATE TABLE plantas (
    id            INT PRIMARY KEY,
    nome          VARCHAR(80)  NOT NULL,
    cidade        VARCHAR(80)  NOT NULL,
    segmento      VARCHAR(40)  NOT NULL
) ENGINE=InnoDB;

CREATE TABLE equipamentos (
    id                  INT PRIMARY KEY,
    planta_id           INT          NOT NULL,
    tag                 VARCHAR(16)  NOT NULL UNIQUE,
    nome                VARCHAR(80)  NOT NULL,
    tipo                ENUM('Bomba','Compressor','Chiller','Turbina','Trocador') NOT NULL,
    criticidade         ENUM('A','B','C') NOT NULL,
    data_instalacao     DATE         NOT NULL,
    horas_operacao_ano  INT          NOT NULL,
    CONSTRAINT fk_eq_planta FOREIGN KEY (planta_id) REFERENCES plantas(id),
    INDEX idx_eq_planta (planta_id),
    INDEX idx_eq_tipo (tipo),
    INDEX idx_eq_crit (criticidade)
) ENGINE=InnoDB;

CREATE TABLE tecnicos (
    id              INT PRIMARY KEY,
    nome            VARCHAR(80) NOT NULL,
    especialidade   VARCHAR(60) NOT NULL,
    planta_base_id  INT         NOT NULL,
    CONSTRAINT fk_tec_planta FOREIGN KEY (planta_base_id) REFERENCES plantas(id),
    INDEX idx_tec_planta (planta_base_id)
) ENGINE=InnoDB;

CREATE TABLE falhas (
    id       INT PRIMARY KEY,
    codigo   VARCHAR(12)  NOT NULL UNIQUE,
    modo     VARCHAR(80)  NOT NULL,
    sistema  VARCHAR(40)  NOT NULL
) ENGINE=InnoDB;

CREATE TABLE ordens_servico (
    id               INT PRIMARY KEY,
    equipamento_id   INT          NOT NULL,
    tecnico_id       INT          NOT NULL,
    falha_id         INT          NULL,
    tipo             ENUM('Preventiva','Corretiva','Preditiva') NOT NULL,
    data_abertura    DATETIME     NOT NULL,
    data_inicio      DATETIME     NOT NULL,
    data_conclusao   DATETIME     NOT NULL,
    horas_parada     DECIMAL(8,2) NOT NULL,
    status           VARCHAR(20)  NOT NULL,
    CONSTRAINT fk_os_eq  FOREIGN KEY (equipamento_id) REFERENCES equipamentos(id),
    CONSTRAINT fk_os_tec FOREIGN KEY (tecnico_id)     REFERENCES tecnicos(id),
    CONSTRAINT fk_os_fal FOREIGN KEY (falha_id)       REFERENCES falhas(id),
    INDEX idx_os_eq (equipamento_id),
    INDEX idx_os_tipo (tipo),
    INDEX idx_os_status (status),
    INDEX idx_os_abertura (data_abertura),
    INDEX idx_os_conclusao (data_conclusao)
) ENGINE=InnoDB;

CREATE TABLE custos_pecas (
    id              INT PRIMARY KEY,
    ordem_id        INT            NOT NULL,
    peca            VARCHAR(80)    NOT NULL,
    quantidade      INT            NOT NULL,
    custo_unitario  DECIMAL(12,2)  NOT NULL,
    CONSTRAINT fk_cp_os FOREIGN KEY (ordem_id) REFERENCES ordens_servico(id),
    INDEX idx_cp_ordem (ordem_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------------
-- Seed data
-- ---------------------------------------------------------------------------

INSERT INTO plantas (id, nome, cidade, segmento) VALUES
    (1, 'Planta Guanabara', 'Rio de Janeiro', 'Refino'),
    (2, 'Planta Anhanguera', 'Campinas', 'Química'),
    (3, 'Planta das Gerais', 'Betim', 'Automotiva'),
    (4, 'Planta Atlântico', 'Ipojuca', 'Petroquímica');

INSERT INTO equipamentos (id, planta_id, tag, nome, tipo, criticidade, data_instalacao, horas_operacao_ano) VALUES
    (1, 1, 'B-101A', 'Bomba de carga de cru', 'Bomba', 'A', '2016-03-12', 8200),
    (2, 1, 'B-101B', 'Bomba de carga reserva', 'Bomba', 'A', '2016-03-12', 4100),
    (3, 1, 'C-201', 'Compressor de gás residual', 'Compressor', 'A', '2014-08-01', 8400),
    (4, 1, 'K-301', 'Turbina a vapor de acionamento', 'Turbina', 'A', '2012-11-20', 8000),
    (5, 2, 'CH-110', 'Chiller de processo 1', 'Chiller', 'A', '2018-05-04', 7600),
    (6, 2, 'CH-120', 'Chiller de processo 2', 'Chiller', 'B', '2018-05-04', 7200),
    (7, 2, 'B-210', 'Bomba de recirculação de torre', 'Bomba', 'B', '2019-01-18', 8000),
    (8, 2, 'P-410', 'Trocador casco-tubo de produto', 'Trocador', 'B', '2017-09-09', 7800),
    (9, 3, 'C-510', 'Compressor de ar de instrumentos', 'Compressor', 'A', '2015-06-22', 8500),
    (10, 3, 'B-520', 'Bomba de refrigeração de usinagem', 'Bomba', 'B', '2020-02-14', 6900),
    (11, 3, 'CH-530', 'Chiller de cabine de pintura', 'Chiller', 'B', '2021-07-30', 6400),
    (12, 3, 'P-540', 'Trocador de óleo térmico', 'Trocador', 'C', '2019-10-11', 6100),
    (13, 4, 'K-610', 'Turbina de recuperação', 'Turbina', 'A', '2013-04-03', 8300),
    (14, 4, 'C-620', 'Compressor de eteno', 'Compressor', 'A', '2013-04-03', 8450),
    (15, 4, 'B-630', 'Bomba de fundo de torre', 'Bomba', 'A', '2015-12-01', 8100),
    (16, 4, 'CH-640', 'Chiller de sala elétrica', 'Chiller', 'C', '2022-08-19', 7000);

INSERT INTO tecnicos (id, nome, especialidade, planta_base_id) VALUES
    (1, 'Helena Duarte', 'Mecânica rotativa', 1),
    (2, 'Rafael Nogueira', 'Instrumentação', 1),
    (3, 'Camila Freitas', 'Utilidades', 2),
    (4, 'Bruno Azevedo', 'Mecânica rotativa', 2),
    (5, 'Larissa Pinto', 'Lubrificação', 3),
    (6, 'Diego Martins', 'Elétrica de manutenção', 3),
    (7, 'Sofia Barros', 'Mecânica rotativa', 4),
    (8, 'Igor Teixeira', 'Confiabilidade', 4);

INSERT INTO falhas (id, codigo, modo, sistema) VALUES
    (1, 'FM-01', 'Vazamento de selo mecânico', 'Vedação'),
    (2, 'FM-02', 'Desbalanceamento de rotor', 'Rotativo'),
    (3, 'FM-03', 'Superaquecimento de mancal', 'Mancais'),
    (4, 'FM-04', 'Falha de sensor de vibração', 'Instrumentação'),
    (5, 'FM-05', 'Cavitação', 'Hidráulico'),
    (6, 'FM-06', 'Contaminação de óleo', 'Lubrificação'),
    (7, 'FM-07', 'Falha elétrica de motor', 'Elétrico'),
    (8, 'FM-08', 'Entupimento de filtro', 'Processo'),
    (9, 'FM-09', 'Vibração excessiva', 'Rotativo'),
    (10, 'FM-10', 'Corrosão de carcaça', 'Integridade');

INSERT INTO ordens_servico (id, equipamento_id, tecnico_id, falha_id, tipo, data_abertura, data_inicio, data_conclusao, horas_parada, status) VALUES
    (1, 1, 1, 6, 'Corretiva', '2025-01-15 11:00:00', '2025-01-15 15:00:00', '2025-01-16 05:04:42', 11.21, 'Concluída'),
    (2, 1, 2, 6, 'Corretiva', '2025-11-07 07:00:00', '2025-11-07 11:00:00', '2025-11-08 15:16:05', 26.30, 'Concluída'),
    (3, 1, 2, 6, 'Corretiva', '2025-06-26 11:00:00', '2025-06-26 14:00:00', '2025-06-27 01:49:39', 10.97, 'Concluída'),
    (4, 1, 2, 2, 'Corretiva', '2025-08-26 15:00:00', '2025-08-26 17:00:00', '2025-08-28 05:36:43', 34.18, 'Concluída'),
    (5, 1, 2, 3, 'Corretiva', '2025-05-31 08:00:00', '2025-05-31 12:00:00', '2025-06-01 20:59:48', 30.91, 'Concluída'),
    (6, 1, 2, 2, 'Corretiva', '2025-11-30 08:00:00', '2025-11-30 11:00:00', '2025-12-01 09:50:52', 20.73, 'Concluída'),
    (7, 1, 2, 8, 'Corretiva', '2025-06-13 13:00:00', '2025-06-13 18:00:00', '2025-06-14 02:53:06', 6.40, 'Concluída'),
    (8, 1, 2, NULL, 'Preventiva', '2025-05-09 15:00:00', '2025-05-09 20:00:00', '2025-05-10 02:44:22', 4.74, 'Concluída'),
    (9, 1, 1, NULL, 'Preventiva', '2025-03-14 15:00:00', '2025-03-14 23:00:00', '2025-03-15 01:06:53', 1.45, 'Concluída'),
    (10, 1, 2, NULL, 'Preventiva', '2025-12-17 13:00:00', '2025-12-17 15:00:00', '2025-12-17 20:30:20', 2.92, 'Concluída'),
    (11, 1, 2, NULL, 'Preventiva', '2025-01-08 17:00:00', '2025-01-08 19:00:00', '2025-01-09 01:47:21', 4.41, 'Concluída'),
    (12, 1, 2, NULL, 'Preventiva', '2025-03-24 14:00:00', '2025-03-24 15:00:00', '2025-03-25 00:20:07', 5.77, 'Concluída'),
    (13, 1, 1, NULL, 'Preditiva', '2025-02-26 17:00:00', '2025-02-26 22:00:00', '2025-02-27 02:52:36', 2.60, 'Concluída'),
    (14, 2, 2, 1, 'Corretiva', '2025-01-03 16:00:00', '2025-01-03 22:00:00', '2025-01-04 19:06:37', 19.34, 'Concluída'),
    (15, 2, 2, 3, 'Corretiva', '2025-09-08 08:00:00', '2025-09-08 11:00:00', '2025-09-08 21:44:03', 8.31, 'Concluída'),
    (16, 2, 2, 5, 'Corretiva', '2025-04-15 11:00:00', '2025-04-15 18:00:00', '2025-04-17 06:53:00', 34.85, 'Concluída'),
    (17, 2, 1, NULL, 'Preventiva', '2025-04-30 16:00:00', '2025-04-30 20:00:00', '2025-05-01 00:01:02', 1.04, 'Concluída'),
    (18, 2, 1, NULL, 'Preventiva', '2025-06-21 08:00:00', '2025-06-21 12:00:00', '2025-06-21 16:35:20', 2.39, 'Concluída'),
    (19, 2, 2, NULL, 'Preventiva', '2025-09-02 13:00:00', '2025-09-02 17:00:00', '2025-09-02 21:16:35', 1.47, 'Concluída'),
    (20, 2, 1, NULL, 'Preventiva', '2025-01-30 17:00:00', '2025-01-30 19:00:00', '2025-01-30 23:20:55', 1.30, 'Concluída'),
    (21, 2, 1, NULL, 'Preventiva', '2025-08-20 09:00:00', '2025-08-20 16:00:00', '2025-08-20 20:02:21', 1.92, 'Concluída'),
    (22, 2, 1, NULL, 'Preditiva', '2025-12-02 15:00:00', '2025-12-02 16:00:00', '2025-12-02 22:39:44', 2.92, 'Concluída'),
    (23, 2, 2, NULL, 'Preditiva', '2025-04-22 13:00:00', '2025-04-22 14:00:00', '2025-04-22 15:25:03', 0.91, 'Concluída'),
    (24, 2, 1, NULL, 'Preditiva', '2025-10-14 17:00:00', '2025-10-15 01:00:00', '2025-10-15 03:25:42', 0.89, 'Concluída'),
    (25, 3, 1, 7, 'Corretiva', '2025-02-01 07:00:00', '2025-02-01 15:00:00', '2025-02-02 11:49:15', 19.77, 'Concluída'),
    (26, 3, 2, 3, 'Corretiva', '2025-10-21 10:00:00', '2025-10-21 11:00:00', '2025-10-22 12:52:58', 23.34, 'Concluída'),
    (27, 3, 1, 9, 'Corretiva', '2025-03-11 17:00:00', '2025-03-11 22:00:00', '2025-03-12 20:09:18', 18.38, 'Concluída'),
    (28, 3, 2, 8, 'Corretiva', '2025-09-19 11:00:00', '2025-09-19 14:00:00', '2025-09-21 02:32:14', 32.96, 'Concluída'),
    (29, 3, 1, 4, 'Corretiva', '2025-12-03 15:00:00', '2025-12-03 16:00:00', '2025-12-04 20:35:28', 24.83, 'Concluída'),
    (30, 3, 2, 1, 'Corretiva', '2025-05-22 11:00:00', '2025-05-22 15:00:00', '2025-05-23 20:04:11', 26.35, 'Concluída'),
    (31, 3, 1, 1, 'Corretiva', '2025-05-24 07:00:00', '2025-05-24 08:00:00', '2025-05-25 02:31:09', 14.59, 'Concluída'),
    (32, 3, 1, 4, 'Corretiva', '2025-03-20 15:00:00', '2025-03-20 16:00:00', '2025-03-21 22:56:53', 29.93, 'Concluída'),
    (33, 3, 2, NULL, 'Preventiva', '2025-05-10 17:00:00', '2025-05-10 19:00:00', '2025-05-11 00:13:46', 2.77, 'Concluída'),
    (34, 3, 2, NULL, 'Preventiva', '2025-05-04 09:00:00', '2025-05-04 12:00:00', '2025-05-04 17:59:48', 5.41, 'Concluída'),
    (35, 3, 1, NULL, 'Preventiva', '2025-05-10 11:00:00', '2025-05-10 14:00:00', '2025-05-10 19:49:06', 4.94, 'Concluída'),
    (36, 3, 1, NULL, 'Preventiva', '2025-08-26 12:00:00', '2025-08-26 17:00:00', '2025-08-27 01:38:58', 5.10, 'Concluída'),
    (37, 3, 2, NULL, 'Preventiva', '2025-06-20 11:00:00', '2025-06-20 13:00:00', '2025-06-20 20:18:24', 5.83, 'Concluída'),
    (38, 3, 1, NULL, 'Preditiva', '2025-03-03 11:00:00', '2025-03-03 14:00:00', '2025-03-03 19:53:32', 1.95, 'Concluída'),
    (39, 3, 2, NULL, 'Preditiva', '2025-06-12 13:00:00', '2025-06-12 15:00:00', '2025-06-12 18:58:41', 1.46, 'Concluída'),
    (40, 4, 2, 9, 'Corretiva', '2025-12-12 10:00:00', '2025-12-12 16:00:00', '2025-12-13 13:18:09', 17.58, 'Concluída'),
    (41, 4, 2, 1, 'Corretiva', '2025-06-19 13:00:00', '2025-06-19 18:00:00', '2025-06-20 18:10:38', 21.35, 'Concluída'),
    (42, 4, 2, 4, 'Corretiva', '2025-06-07 11:00:00', '2025-06-07 15:00:00', '2025-06-08 11:19:53', 17.54, 'Concluída'),
    (43, 4, 1, 5, 'Corretiva', '2025-03-30 17:00:00', '2025-03-30 19:00:00', '2025-03-31 10:44:14', 13.07, 'Concluída'),
    (44, 4, 2, 8, 'Corretiva', '2025-05-08 14:00:00', '2025-05-08 16:00:00', '2025-05-09 12:50:05', 18.32, 'Concluída'),
    (45, 4, 2, 2, 'Corretiva', '2025-04-25 09:00:00', '2025-04-25 17:00:00', '2025-04-26 02:22:45', 5.91, 'Concluída'),
    (46, 4, 1, NULL, 'Preventiva', '2025-08-17 16:00:00', '2025-08-17 23:00:00', '2025-08-18 06:34:03', 5.15, 'Concluída'),
    (47, 4, 1, NULL, 'Preventiva', '2025-05-09 17:00:00', '2025-05-09 22:00:00', '2025-05-10 05:09:16', 4.83, 'Concluída'),
    (48, 4, 1, NULL, 'Preventiva', '2025-05-29 10:00:00', '2025-05-29 15:00:00', '2025-05-29 21:18:20', 2.68, 'Concluída'),
    (49, 4, 2, NULL, 'Preventiva', '2025-03-22 10:00:00', '2025-03-22 12:00:00', '2025-03-22 16:43:41', 3.07, 'Concluída'),
    (50, 4, 2, NULL, 'Preventiva', '2025-08-06 13:00:00', '2025-08-06 14:00:00', '2025-08-06 22:27:34', 5.28, 'Concluída'),
    (51, 4, 1, NULL, 'Preditiva', '2025-06-04 13:00:00', '2025-06-04 20:00:00', '2025-06-05 00:55:16', 1.85, 'Concluída'),
    (52, 4, 2, NULL, 'Preditiva', '2025-09-08 07:00:00', '2025-09-08 14:00:00', '2025-09-08 18:13:01', 1.34, 'Concluída'),
    (53, 4, 1, NULL, 'Preditiva', '2025-11-17 15:00:00', '2025-11-17 16:00:00', '2025-11-17 21:20:29', 2.77, 'Concluída'),
    (54, 5, 4, 3, 'Corretiva', '2025-01-28 11:00:00', '2025-01-28 18:00:00', '2025-01-29 10:04:52', 14.40, 'Concluída'),
    (55, 5, 3, 1, 'Corretiva', '2025-10-06 07:00:00', '2025-10-06 13:00:00', '2025-10-07 04:05:25', 11.24, 'Concluída'),
    (56, 5, 4, 1, 'Corretiva', '2025-03-08 14:00:00', '2025-03-08 16:00:00', '2025-03-09 16:35:53', 21.65, 'Concluída'),
    (57, 5, 4, 4, 'Corretiva', '2025-02-27 16:00:00', '2025-02-27 17:00:00', '2025-03-01 05:29:53', 32.82, 'Concluída'),
    (58, 5, 3, 5, 'Corretiva', '2025-05-07 08:00:00', '2025-05-07 13:00:00', '2025-05-08 20:20:37', 30.42, 'Concluída'),
    (59, 5, 4, NULL, 'Preventiva', '2025-06-26 07:00:00', '2025-06-26 14:00:00', '2025-06-26 19:58:45', 5.11, 'Concluída'),
    (60, 5, 4, NULL, 'Preventiva', '2025-04-03 15:00:00', '2025-04-03 20:00:00', '2025-04-04 03:47:55', 4.08, 'Concluída'),
    (61, 5, 3, NULL, 'Preventiva', '2025-11-02 11:00:00', '2025-11-02 17:00:00', '2025-11-03 01:40:03', 5.26, 'Concluída'),
    (62, 5, 4, NULL, 'Preventiva', '2025-08-28 16:00:00', '2025-08-28 23:00:00', '2025-08-29 03:54:36', 2.68, 'Concluída'),
    (63, 5, 4, NULL, 'Preditiva', '2025-05-15 12:00:00', '2025-05-15 17:00:00', '2025-05-15 22:39:14', 2.70, 'Concluída'),
    (64, 6, 4, 2, 'Corretiva', '2025-05-06 13:00:00', '2025-05-06 21:00:00', '2025-05-07 16:15:58', 17.10, 'Concluída'),
    (65, 6, 4, 4, 'Corretiva', '2025-06-08 17:00:00', '2025-06-08 23:00:00', '2025-06-09 16:04:45', 15.09, 'Concluída'),
    (66, 6, 3, 9, 'Corretiva', '2025-04-11 12:00:00', '2025-04-11 14:00:00', '2025-04-12 14:36:56', 21.70, 'Concluída'),
    (67, 6, 3, NULL, 'Preventiva', '2025-02-23 10:00:00', '2025-02-23 15:00:00', '2025-02-23 18:16:04', 2.14, 'Concluída'),
    (68, 6, 4, NULL, 'Preventiva', '2025-01-30 15:00:00', '2025-01-30 20:00:00', '2025-01-31 01:25:55', 4.49, 'Concluída'),
    (69, 6, 4, NULL, 'Preventiva', '2025-08-31 14:00:00', '2025-08-31 22:00:00', '2025-09-01 04:34:45', 2.70, 'Concluída'),
    (70, 6, 3, NULL, 'Preditiva', '2025-07-27 14:00:00', '2025-07-27 16:00:00', '2025-07-27 20:50:33', 1.94, 'Concluída'),
    (71, 7, 4, 7, 'Corretiva', '2025-03-04 15:00:00', '2025-03-04 22:00:00', '2025-03-05 17:38:23', 18.35, 'Concluída'),
    (72, 7, 3, 1, 'Corretiva', '2025-11-16 07:00:00', '2025-11-16 09:00:00', '2025-11-17 12:57:30', 26.72, 'Concluída'),
    (73, 7, 4, 2, 'Corretiva', '2025-08-21 16:00:00', '2025-08-22 00:00:00', '2025-08-22 13:36:51', 10.64, 'Concluída'),
    (74, 7, 3, 5, 'Corretiva', '2025-04-14 13:00:00', '2025-04-14 15:00:00', '2025-04-15 11:31:09', 16.84, 'Concluída'),
    (75, 7, 4, NULL, 'Preventiva', '2025-10-21 11:00:00', '2025-10-21 19:00:00', '2025-10-21 23:31:49', 1.62, 'Concluída'),
    (76, 7, 4, NULL, 'Preventiva', '2025-08-15 08:00:00', '2025-08-15 09:00:00', '2025-08-15 17:31:15', 5.45, 'Concluída'),
    (77, 7, 4, NULL, 'Preventiva', '2025-12-14 16:00:00', '2025-12-14 17:00:00', '2025-12-15 01:51:10', 6.00, 'Concluída'),
    (78, 7, 4, NULL, 'Preditiva', '2025-04-02 14:00:00', '2025-04-02 22:00:00', '2025-04-03 01:55:30', 2.79, 'Concluída'),
    (79, 8, 4, 2, 'Corretiva', '2025-06-16 17:00:00', '2025-06-16 19:00:00', '2025-06-17 22:26:16', 24.51, 'Concluída'),
    (80, 8, 3, 4, 'Corretiva', '2025-03-03 13:00:00', '2025-03-03 14:00:00', '2025-03-04 11:33:22', 19.61, 'Concluída'),
    (81, 8, 4, NULL, 'Preventiva', '2025-01-29 10:00:00', '2025-01-29 15:00:00', '2025-01-29 22:29:48', 3.75, 'Concluída'),
    (82, 8, 3, NULL, 'Preventiva', '2025-11-21 16:00:00', '2025-11-21 20:00:00', '2025-11-22 02:08:15', 4.55, 'Concluída'),
    (83, 8, 4, NULL, 'Preventiva', '2025-03-02 14:00:00', '2025-03-02 16:00:00', '2025-03-02 21:16:44', 4.24, 'Concluída'),
    (84, 8, 3, NULL, 'Preventiva', '2025-09-07 14:00:00', '2025-09-07 18:00:00', '2025-09-07 22:17:10', 3.28, 'Concluída'),
    (85, 8, 4, NULL, 'Preditiva', '2025-03-13 08:00:00', '2025-03-13 13:00:00', '2025-03-13 18:55:13', 2.43, 'Concluída'),
    (86, 8, 4, NULL, 'Preditiva', '2025-05-27 11:00:00', '2025-05-27 19:00:00', '2025-05-27 23:43:22', 2.66, 'Concluída'),
    (87, 9, 6, 2, 'Corretiva', '2025-08-24 12:00:00', '2025-08-24 16:00:00', '2025-08-26 04:15:01', 34.41, 'Concluída'),
    (88, 9, 6, 1, 'Corretiva', '2025-12-02 09:00:00', '2025-12-02 17:00:00', '2025-12-04 06:47:55', 33.92, 'Concluída'),
    (89, 9, 6, 6, 'Corretiva', '2025-07-31 17:00:00', '2025-07-31 20:00:00', '2025-08-01 04:05:51', 6.67, 'Concluída'),
    (90, 9, 6, 2, 'Corretiva', '2025-11-19 14:00:00', '2025-11-19 15:00:00', '2025-11-20 17:10:31', 23.28, 'Concluída'),
    (91, 9, 5, 8, 'Corretiva', '2025-02-23 14:00:00', '2025-02-23 17:00:00', '2025-02-24 19:17:27', 25.63, 'Concluída'),
    (92, 9, 5, 1, 'Corretiva', '2025-10-19 17:00:00', '2025-10-19 20:00:00', '2025-10-20 09:07:40', 9.58, 'Concluída'),
    (93, 9, 6, NULL, 'Preventiva', '2025-05-13 17:00:00', '2025-05-13 18:00:00', '2025-05-14 01:37:06', 5.49, 'Concluída'),
    (94, 9, 6, NULL, 'Preventiva', '2025-06-28 16:00:00', '2025-06-28 21:00:00', '2025-06-29 03:10:30', 4.19, 'Concluída'),
    (95, 9, 6, NULL, 'Preventiva', '2025-07-18 14:00:00', '2025-07-18 16:00:00', '2025-07-18 20:41:30', 2.19, 'Concluída'),
    (96, 9, 5, NULL, 'Preventiva', '2025-12-06 13:00:00', '2025-12-06 18:00:00', '2025-12-06 22:34:03', 1.04, 'Concluída'),
    (97, 9, 6, NULL, 'Preventiva', '2025-05-29 10:00:00', '2025-05-29 16:00:00', '2025-05-29 19:15:55', 2.10, 'Concluída'),
    (98, 9, 6, NULL, 'Preditiva', '2025-11-20 17:00:00', '2025-11-20 18:00:00', '2025-11-20 21:18:46', 1.27, 'Concluída'),
    (99, 9, 6, NULL, 'Preditiva', '2025-06-19 13:00:00', '2025-06-19 16:00:00', '2025-06-19 20:15:10', 1.00, 'Concluída'),
    (100, 10, 5, 3, 'Corretiva', '2025-09-06 11:00:00', '2025-09-06 17:00:00', '2025-09-07 16:57:48', 23.20, 'Concluída'),
    (101, 10, 6, 5, 'Corretiva', '2025-03-07 14:00:00', '2025-03-07 20:00:00', '2025-03-08 18:31:33', 19.98, 'Concluída'),
    (102, 10, 6, 5, 'Corretiva', '2025-10-17 12:00:00', '2025-10-17 16:00:00', '2025-10-18 13:29:41', 19.37, 'Concluída'),
    (103, 10, 6, NULL, 'Preventiva', '2025-03-03 08:00:00', '2025-03-03 12:00:00', '2025-03-03 18:24:53', 5.44, 'Concluída'),
    (104, 10, 6, NULL, 'Preventiva', '2025-10-06 13:00:00', '2025-10-06 16:00:00', '2025-10-07 00:13:20', 5.43, 'Concluída'),
    (105, 10, 5, NULL, 'Preventiva', '2025-05-26 07:00:00', '2025-05-26 13:00:00', '2025-05-26 17:08:47', 2.09, 'Concluída'),
    (106, 10, 5, NULL, 'Preditiva', '2025-07-10 15:00:00', '2025-07-10 21:00:00', '2025-07-10 23:06:56', 0.65, 'Concluída'),
    (107, 10, 5, NULL, 'Preditiva', '2025-11-27 17:00:00', '2025-11-27 18:00:00', '2025-11-27 20:17:50', 0.63, 'Concluída'),
    (108, 11, 5, 1, 'Corretiva', '2025-10-30 10:00:00', '2025-10-30 14:00:00', '2025-10-31 05:12:06', 11.55, 'Concluída'),
    (109, 11, 6, 2, 'Corretiva', '2025-02-28 17:00:00', '2025-02-28 18:00:00', '2025-03-01 03:59:22', 6.73, 'Concluída'),
    (110, 11, 6, 2, 'Corretiva', '2025-03-02 08:00:00', '2025-03-02 16:00:00', '2025-03-03 09:03:28', 14.48, 'Concluída'),
    (111, 11, 5, NULL, 'Preventiva', '2025-12-06 15:00:00', '2025-12-06 20:00:00', '2025-12-07 03:09:50', 3.29, 'Concluída'),
    (112, 11, 5, NULL, 'Preventiva', '2025-02-27 14:00:00', '2025-02-27 22:00:00', '2025-02-28 00:09:09', 1.37, 'Concluída'),
    (113, 11, 6, NULL, 'Preventiva', '2025-11-23 16:00:00', '2025-11-23 22:00:00', '2025-11-24 03:29:27', 2.90, 'Concluída'),
    (114, 11, 6, NULL, 'Preventiva', '2025-02-22 08:00:00', '2025-02-22 12:00:00', '2025-02-22 18:45:29', 3.15, 'Concluída'),
    (115, 11, 5, NULL, 'Preventiva', '2025-02-20 12:00:00', '2025-02-20 19:00:00', '2025-02-20 22:57:07', 2.56, 'Concluída'),
    (116, 11, 5, NULL, 'Preditiva', '2025-02-15 08:00:00', '2025-02-15 15:00:00', '2025-02-15 18:49:32', 0.74, 'Concluída'),
    (117, 12, 6, 8, 'Corretiva', '2025-06-20 17:00:00', '2025-06-20 19:00:00', '2025-06-21 12:21:14', 13.56, 'Concluída'),
    (118, 12, 6, 1, 'Corretiva', '2025-04-21 09:00:00', '2025-04-21 17:00:00', '2025-04-22 05:26:55', 8.99, 'Concluída'),
    (119, 12, 6, NULL, 'Preventiva', '2025-11-17 16:00:00', '2025-11-17 17:00:00', '2025-11-17 23:50:32', 4.04, 'Concluída'),
    (120, 12, 6, NULL, 'Preventiva', '2025-06-10 12:00:00', '2025-06-10 18:00:00', '2025-06-10 22:34:28', 1.03, 'Concluída'),
    (121, 12, 5, NULL, 'Preventiva', '2025-01-18 08:00:00', '2025-01-18 12:00:00', '2025-01-18 16:58:03', 2.88, 'Concluída'),
    (122, 12, 5, NULL, 'Preventiva', '2025-10-20 16:00:00', '2025-10-20 18:00:00', '2025-10-21 00:27:52', 5.42, 'Concluída'),
    (123, 12, 5, NULL, 'Preventiva', '2025-08-08 14:00:00', '2025-08-08 22:00:00', '2025-08-09 02:19:28', 3.07, 'Concluída'),
    (124, 12, 5, NULL, 'Preditiva', '2025-12-16 17:00:00', '2025-12-17 01:00:00', '2025-12-17 04:23:58', 1.82, 'Concluída'),
    (125, 12, 6, NULL, 'Preditiva', '2025-04-17 11:00:00', '2025-04-17 15:00:00', '2025-04-17 20:35:40', 2.42, 'Concluída'),
    (126, 12, 6, NULL, 'Preditiva', '2025-08-11 09:00:00', '2025-08-11 12:00:00', '2025-08-11 16:24:46', 1.45, 'Concluída'),
    (127, 13, 8, 4, 'Corretiva', '2025-01-12 14:00:00', '2025-01-12 16:00:00', '2025-01-14 01:17:12', 30.78, 'Concluída'),
    (128, 13, 8, 7, 'Corretiva', '2025-11-15 14:00:00', '2025-11-15 20:00:00', '2025-11-16 04:25:17', 7.07, 'Concluída'),
    (129, 13, 8, 1, 'Corretiva', '2025-06-22 09:00:00', '2025-06-22 11:00:00', '2025-06-23 09:17:41', 20.01, 'Concluída'),
    (130, 13, 7, 6, 'Corretiva', '2025-05-14 10:00:00', '2025-05-14 13:00:00', '2025-05-15 14:36:51', 22.82, 'Concluída'),
    (131, 13, 7, 5, 'Corretiva', '2025-10-19 17:00:00', '2025-10-19 23:00:00', '2025-10-21 06:52:06', 30.84, 'Concluída'),
    (132, 13, 8, NULL, 'Preventiva', '2025-09-19 08:00:00', '2025-09-19 13:00:00', '2025-09-19 16:56:29', 3.31, 'Concluída'),
    (133, 13, 7, NULL, 'Preventiva', '2025-02-18 16:00:00', '2025-02-18 23:00:00', '2025-02-19 04:45:00', 3.31, 'Concluída'),
    (134, 13, 8, NULL, 'Preventiva', '2025-06-16 16:00:00', '2025-06-17 00:00:00', '2025-06-17 07:21:43', 3.51, 'Concluída'),
    (135, 13, 8, NULL, 'Preditiva', '2025-02-15 15:00:00', '2025-02-15 18:00:00', '2025-02-15 21:34:36', 0.60, 'Concluída'),
    (136, 13, 7, NULL, 'Preditiva', '2025-07-08 12:00:00', '2025-07-08 17:00:00', '2025-07-08 21:40:50', 1.47, 'Concluída'),
    (137, 14, 7, 5, 'Corretiva', '2025-07-19 11:00:00', '2025-07-19 16:00:00', '2025-07-20 22:12:43', 26.54, 'Concluída'),
    (138, 14, 8, 6, 'Corretiva', '2025-12-04 17:00:00', '2025-12-05 00:00:00', '2025-12-05 09:06:59', 8.32, 'Concluída'),
    (139, 14, 8, 2, 'Corretiva', '2025-08-07 15:00:00', '2025-08-07 21:00:00', '2025-08-08 05:45:32', 4.93, 'Concluída'),
    (140, 14, 8, 8, 'Corretiva', '2025-02-23 15:00:00', '2025-02-23 16:00:00', '2025-02-24 19:18:47', 24.65, 'Concluída'),
    (141, 14, 8, 2, 'Corretiva', '2025-01-25 13:00:00', '2025-01-25 19:00:00', '2025-01-26 22:08:40', 25.09, 'Concluída'),
    (142, 14, 8, 2, 'Corretiva', '2025-04-12 12:00:00', '2025-04-12 20:00:00', '2025-04-13 16:20:47', 18.51, 'Concluída'),
    (143, 14, 7, 3, 'Corretiva', '2025-09-06 12:00:00', '2025-09-06 14:00:00', '2025-09-07 17:05:46', 26.16, 'Concluída'),
    (144, 14, 8, NULL, 'Preventiva', '2025-02-18 10:00:00', '2025-02-18 18:00:00', '2025-02-19 03:10:35', 5.42, 'Concluída'),
    (145, 14, 7, NULL, 'Preventiva', '2025-05-03 13:00:00', '2025-05-03 15:00:00', '2025-05-03 18:28:07', 2.87, 'Concluída'),
    (146, 14, 7, NULL, 'Preventiva', '2025-05-29 14:00:00', '2025-05-29 17:00:00', '2025-05-29 23:55:54', 4.79, 'Concluída'),
    (147, 14, 8, NULL, 'Preventiva', '2025-03-20 15:00:00', '2025-03-20 22:00:00', '2025-03-21 01:04:06', 1.56, 'Concluída'),
    (148, 14, 8, NULL, 'Preventiva', '2025-11-26 16:00:00', '2025-11-27 00:00:00', '2025-11-27 04:44:18', 1.31, 'Concluída'),
    (149, 14, 7, NULL, 'Preditiva', '2025-09-23 16:00:00', '2025-09-23 20:00:00', '2025-09-23 23:49:10', 2.30, 'Concluída'),
    (150, 14, 7, NULL, 'Preditiva', '2025-08-04 09:00:00', '2025-08-04 11:00:00', '2025-08-04 14:34:19', 1.81, 'Concluída'),
    (151, 14, 7, NULL, 'Preditiva', '2025-07-20 12:00:00', '2025-07-20 17:00:00', '2025-07-20 21:07:11', 2.37, 'Concluída'),
    (152, 15, 7, 4, 'Corretiva', '2025-10-27 12:00:00', '2025-10-27 15:00:00', '2025-10-28 00:04:38', 5.73, 'Concluída'),
    (153, 15, 8, 7, 'Corretiva', '2025-08-25 07:00:00', '2025-08-25 12:00:00', '2025-08-26 02:09:00', 10.55, 'Concluída'),
    (154, 15, 8, 6, 'Corretiva', '2025-11-30 10:00:00', '2025-11-30 15:00:00', '2025-12-01 09:50:25', 15.31, 'Concluída'),
    (155, 15, 8, 3, 'Corretiva', '2025-07-19 12:00:00', '2025-07-19 15:00:00', '2025-07-20 14:18:18', 19.57, 'Concluída'),
    (156, 15, 8, 1, 'Corretiva', '2025-04-05 15:00:00', '2025-04-05 20:00:00', '2025-04-06 13:01:23', 14.21, 'Concluída'),
    (157, 15, 7, 3, 'Corretiva', '2025-08-19 07:00:00', '2025-08-19 13:00:00', '2025-08-20 14:56:17', 23.20, 'Concluída'),
    (158, 15, 8, NULL, 'Preventiva', '2025-12-16 09:00:00', '2025-12-16 10:00:00', '2025-12-16 14:20:11', 1.71, 'Concluída'),
    (159, 15, 7, NULL, 'Preventiva', '2025-11-29 12:00:00', '2025-11-29 18:00:00', '2025-11-29 23:23:43', 2.91, 'Concluída'),
    (160, 15, 8, NULL, 'Preventiva', '2025-02-11 16:00:00', '2025-02-11 19:00:00', '2025-02-12 00:32:35', 3.65, 'Concluída'),
    (161, 15, 8, NULL, 'Preventiva', '2025-04-08 14:00:00', '2025-04-08 21:00:00', '2025-04-09 03:28:55', 5.57, 'Concluída'),
    (162, 15, 8, NULL, 'Preventiva', '2025-05-29 14:00:00', '2025-05-29 18:00:00', '2025-05-29 23:05:41', 1.61, 'Concluída'),
    (163, 15, 8, NULL, 'Preditiva', '2025-02-16 17:00:00', '2025-02-16 23:00:00', '2025-02-17 04:09:12', 2.17, 'Concluída'),
    (164, 16, 8, 1, 'Corretiva', '2025-04-02 12:00:00', '2025-04-02 16:00:00', '2025-04-02 23:27:21', 6.47, 'Concluída'),
    (165, 16, 8, 3, 'Corretiva', '2025-10-12 09:00:00', '2025-10-12 11:00:00', '2025-10-12 19:07:09', 5.11, 'Concluída'),
    (166, 16, 8, NULL, 'Preventiva', '2025-06-14 17:00:00', '2025-06-14 19:00:00', '2025-06-15 01:07:49', 3.25, 'Concluída'),
    (167, 16, 7, NULL, 'Preventiva', '2025-04-06 09:00:00', '2025-04-06 16:00:00', '2025-04-06 23:02:55', 3.51, 'Concluída'),
    (168, 16, 8, NULL, 'Preventiva', '2025-03-26 12:00:00', '2025-03-26 16:00:00', '2025-03-26 22:31:23', 2.73, 'Concluída'),
    (169, 16, 7, NULL, 'Preventiva', '2025-10-12 11:00:00', '2025-10-12 14:00:00', '2025-10-12 20:46:49', 4.13, 'Concluída'),
    (170, 16, 8, NULL, 'Preventiva', '2025-10-27 09:00:00', '2025-10-27 12:00:00', '2025-10-27 19:18:43', 4.29, 'Concluída'),
    (171, 16, 8, NULL, 'Preditiva', '2025-01-17 08:00:00', '2025-01-17 09:00:00', '2025-01-17 15:04:06', 2.87, 'Concluída'),
    (172, 16, 8, NULL, 'Preditiva', '2025-11-26 07:00:00', '2025-11-26 15:00:00', '2025-11-26 20:07:46', 2.72, 'Concluída'),
    (173, 16, 7, NULL, 'Preditiva', '2025-12-19 13:00:00', '2025-12-19 18:00:00', '2025-12-19 22:32:24', 1.63, 'Concluída');

INSERT INTO custos_pecas (id, ordem_id, peca, quantidade, custo_unitario) VALUES
    (1, 1, 'Kit de reparo de compressor', 2, 8897.87),
    (2, 1, 'Rolamento NU 222', 1, 1772.61),
    (3, 2, 'Kit de reparo de compressor', 2, 10803.10),
    (4, 2, 'Selo mecânico', 1, 4513.05),
    (5, 3, 'Rolamento NU 222', 2, 2056.97),
    (6, 3, 'Kit de reparo de compressor', 2, 10797.46),
    (7, 4, 'Kit de reparo de compressor', 1, 10546.20),
    (8, 4, 'Selo mecânico', 3, 4019.29),
    (9, 5, 'Sensor de vibração', 2, 949.26),
    (10, 5, 'Óleo ISO VG 68 (20 L)', 3, 430.98),
    (11, 6, 'Válvula de retenção', 1, 1553.17),
    (12, 6, 'Selo mecânico', 1, 4642.89),
    (13, 7, 'Filtro coalescente', 3, 245.95),
    (14, 7, 'Junta espiralada', 1, 183.58),
    (15, 8, 'Acoplamento flexível', 1, 2413.60),
    (16, 9, 'Sensor de vibração', 3, 902.40),
    (17, 10, 'Válvula de retenção', 2, 1657.02),
    (18, 11, 'Acoplamento flexível', 1, 2044.09),
    (19, 12, 'Válvula de retenção', 1, 1489.03),
    (20, 13, 'Sensor de vibração', 2, 1047.00),
    (21, 14, 'Filtro coalescente', 1, 230.45),
    (22, 14, 'Kit de reparo de compressor', 1, 9029.85),
    (23, 15, 'Válvula de retenção', 3, 1458.39),
    (24, 15, 'Filtro coalescente', 3, 261.32),
    (25, 16, 'Rolamento NU 222', 1, 1768.92),
    (26, 16, 'Acoplamento flexível', 1, 2198.86),
    (27, 17, 'Filtro coalescente', 1, 270.33),
    (28, 18, 'Kit de reparo de compressor', 3, 9978.04),
    (29, 19, 'Impulsor', 2, 6812.27),
    (30, 20, 'Filtro coalescente', 1, 227.41),
    (31, 21, 'Junta espiralada', 3, 175.65),
    (32, 22, 'Sensor de vibração', 2, 980.55),
    (33, 23, 'Óleo ISO VG 68 (20 L)', 2, 369.10),
    (34, 24, 'Kit de reparo de compressor', 3, 10148.38),
    (35, 25, 'Sensor de vibração', 1, 1006.81),
    (36, 25, 'Filtro coalescente', 2, 223.19),
    (37, 26, 'Óleo ISO VG 68 (20 L)', 1, 405.62),
    (38, 26, 'Acoplamento flexível', 1, 2029.45),
    (39, 27, 'Junta espiralada', 3, 218.43),
    (40, 27, 'Rolamento NU 222', 1, 1913.66),
    (41, 28, 'Óleo ISO VG 68 (20 L)', 1, 383.63),
    (42, 28, 'Válvula de retenção', 3, 1414.66),
    (43, 29, 'Sensor de vibração', 2, 891.70),
    (44, 29, 'Rolamento NU 222', 3, 1920.87),
    (45, 30, 'Válvula de retenção', 2, 1396.03),
    (46, 30, 'Selo mecânico', 1, 4446.00),
    (47, 31, 'Junta espiralada', 3, 204.52),
    (48, 31, 'Válvula de retenção', 1, 1345.55),
    (49, 32, 'Selo mecânico', 2, 4162.88),
    (50, 32, 'Selo mecânico', 2, 4000.58),
    (51, 33, 'Kit de reparo de compressor', 3, 9198.66),
    (52, 34, 'Impulsor', 3, 7477.31),
    (53, 35, 'Junta espiralada', 1, 180.48),
    (54, 36, 'Selo mecânico', 3, 3982.79),
    (55, 37, 'Válvula de retenção', 2, 1645.47),
    (56, 38, 'Rolamento NU 222', 3, 1865.99),
    (57, 39, 'Selo mecânico', 3, 4237.86),
    (58, 40, 'Rolamento NU 222', 3, 2081.27),
    (59, 40, 'Válvula de retenção', 2, 1546.75),
    (60, 41, 'Sensor de vibração', 3, 1000.59),
    (61, 41, 'Impulsor', 3, 7426.49),
    (62, 42, 'Junta espiralada', 2, 203.09),
    (63, 42, 'Válvula de retenção', 2, 1592.73),
    (64, 43, 'Filtro coalescente', 3, 234.63),
    (65, 43, 'Filtro coalescente', 1, 217.47),
    (66, 44, 'Junta espiralada', 2, 182.59),
    (67, 44, 'Selo mecânico', 1, 4597.34),
    (68, 45, 'Sensor de vibração', 2, 1024.22),
    (69, 45, 'Válvula de retenção', 3, 1420.02),
    (70, 46, 'Junta espiralada', 2, 183.31),
    (71, 47, 'Óleo ISO VG 68 (20 L)', 2, 349.36),
    (72, 48, 'Sensor de vibração', 1, 919.50),
    (73, 49, 'Impulsor', 1, 6376.45),
    (74, 50, 'Junta espiralada', 1, 215.78),
    (75, 51, 'Junta espiralada', 1, 183.96),
    (76, 52, 'Sensor de vibração', 2, 1084.69),
    (77, 53, 'Rolamento NU 222', 3, 1863.23),
    (78, 54, 'Óleo ISO VG 68 (20 L)', 2, 365.97),
    (79, 54, 'Rolamento NU 222', 2, 1673.96),
    (80, 55, 'Selo mecânico', 1, 3989.33),
    (81, 55, 'Selo mecânico', 3, 3940.00),
    (82, 56, 'Sensor de vibração', 3, 1009.74),
    (83, 56, 'Rolamento NU 222', 1, 2111.18),
    (84, 57, 'Impulsor', 3, 6362.20),
    (85, 57, 'Kit de reparo de compressor', 3, 10854.90),
    (86, 58, 'Acoplamento flexível', 3, 2114.90),
    (87, 58, 'Acoplamento flexível', 1, 2155.63),
    (88, 59, 'Junta espiralada', 3, 178.27),
    (89, 60, 'Junta espiralada', 2, 210.22),
    (90, 61, 'Óleo ISO VG 68 (20 L)', 2, 365.17),
    (91, 62, 'Sensor de vibração', 2, 914.91),
    (92, 63, 'Válvula de retenção', 1, 1492.28),
    (93, 64, 'Junta espiralada', 1, 175.42),
    (94, 64, 'Filtro coalescente', 2, 257.51),
    (95, 65, 'Acoplamento flexível', 3, 2128.22),
    (96, 65, 'Óleo ISO VG 68 (20 L)', 2, 363.90),
    (97, 66, 'Filtro coalescente', 3, 245.05),
    (98, 66, 'Kit de reparo de compressor', 3, 10282.14),
    (99, 67, 'Válvula de retenção', 1, 1404.44),
    (100, 68, 'Rolamento NU 222', 1, 1930.50),
    (101, 69, 'Junta espiralada', 1, 210.05),
    (102, 70, 'Sensor de vibração', 3, 1091.79),
    (103, 71, 'Junta espiralada', 2, 185.12),
    (104, 71, 'Kit de reparo de compressor', 2, 9568.18),
    (105, 72, 'Sensor de vibração', 1, 905.72),
    (106, 72, 'Rolamento NU 222', 1, 1666.24),
    (107, 73, 'Rolamento NU 222', 3, 1772.96),
    (108, 73, 'Óleo ISO VG 68 (20 L)', 3, 398.03),
    (109, 74, 'Rolamento NU 222', 1, 1741.74),
    (110, 74, 'Óleo ISO VG 68 (20 L)', 3, 413.15),
    (111, 75, 'Óleo ISO VG 68 (20 L)', 3, 393.30),
    (112, 76, 'Selo mecânico', 1, 4020.37),
    (113, 77, 'Kit de reparo de compressor', 1, 10689.62),
    (114, 78, 'Junta espiralada', 1, 193.33),
    (115, 79, 'Impulsor', 3, 6091.47),
    (116, 79, 'Rolamento NU 222', 2, 1781.73),
    (117, 80, 'Válvula de retenção', 2, 1530.70),
    (118, 80, 'Junta espiralada', 3, 192.00),
    (119, 81, 'Junta espiralada', 1, 172.37),
    (120, 82, 'Válvula de retenção', 2, 1338.79),
    (121, 83, 'Válvula de retenção', 3, 1404.12),
    (122, 84, 'Kit de reparo de compressor', 3, 10648.42),
    (123, 85, 'Válvula de retenção', 2, 1602.45),
    (124, 86, 'Acoplamento flexível', 2, 2179.76),
    (125, 87, 'Selo mecânico', 2, 4561.94),
    (126, 87, 'Impulsor', 2, 7685.59),
    (127, 88, 'Rolamento NU 222', 2, 1711.12),
    (128, 88, 'Junta espiralada', 1, 205.32),
    (129, 89, 'Rolamento NU 222', 2, 2059.21),
    (130, 89, 'Válvula de retenção', 2, 1650.88),
    (131, 90, 'Filtro coalescente', 3, 221.42),
    (132, 90, 'Rolamento NU 222', 3, 1990.55),
    (133, 91, 'Óleo ISO VG 68 (20 L)', 2, 377.61),
    (134, 91, 'Sensor de vibração', 1, 991.48),
    (135, 92, 'Junta espiralada', 3, 177.80),
    (136, 92, 'Junta espiralada', 3, 183.06),
    (137, 93, 'Válvula de retenção', 1, 1331.77),
    (138, 94, 'Junta espiralada', 2, 180.46),
    (139, 95, 'Óleo ISO VG 68 (20 L)', 1, 434.90),
    (140, 96, 'Kit de reparo de compressor', 3, 10036.98),
    (141, 97, 'Sensor de vibração', 3, 887.32),
    (142, 98, 'Sensor de vibração', 1, 1082.31),
    (143, 99, 'Válvula de retenção', 3, 1636.14),
    (144, 100, 'Impulsor', 3, 6642.67),
    (145, 100, 'Impulsor', 1, 6472.97),
    (146, 101, 'Rolamento NU 222', 3, 1773.14),
    (147, 101, 'Selo mecânico', 3, 4708.45),
    (148, 102, 'Impulsor', 1, 6264.13),
    (149, 102, 'Selo mecânico', 2, 4825.72),
    (150, 103, 'Acoplamento flexível', 3, 2388.42),
    (151, 104, 'Kit de reparo de compressor', 2, 11120.68),
    (152, 105, 'Acoplamento flexível', 1, 2404.99),
    (153, 106, 'Junta espiralada', 1, 202.48),
    (154, 107, 'Kit de reparo de compressor', 1, 8988.09),
    (155, 108, 'Óleo ISO VG 68 (20 L)', 1, 435.82),
    (156, 108, 'Válvula de retenção', 2, 1594.46),
    (157, 109, 'Selo mecânico', 1, 4058.64),
    (158, 109, 'Sensor de vibração', 3, 965.03),
    (159, 110, 'Válvula de retenção', 1, 1647.71),
    (160, 110, 'Selo mecânico', 3, 4602.39),
    (161, 111, 'Junta espiralada', 2, 191.25),
    (162, 112, 'Rolamento NU 222', 1, 1792.19),
    (163, 113, 'Junta espiralada', 3, 199.76),
    (164, 114, 'Acoplamento flexível', 2, 2099.33),
    (165, 115, 'Junta espiralada', 1, 175.33),
    (166, 116, 'Válvula de retenção', 1, 1517.59),
    (167, 117, 'Selo mecânico', 2, 4410.43),
    (168, 117, 'Acoplamento flexível', 1, 2193.41),
    (169, 118, 'Rolamento NU 222', 2, 1930.52),
    (170, 118, 'Impulsor', 3, 7662.37),
    (171, 119, 'Selo mecânico', 1, 4066.93),
    (172, 120, 'Rolamento NU 222', 1, 2007.70),
    (173, 121, 'Acoplamento flexível', 2, 2268.84),
    (174, 122, 'Rolamento NU 222', 2, 1869.94),
    (175, 123, 'Acoplamento flexível', 2, 1948.22),
    (176, 124, 'Impulsor', 3, 6121.76),
    (177, 125, 'Acoplamento flexível', 1, 1894.06),
    (178, 126, 'Rolamento NU 222', 2, 2063.57),
    (179, 127, 'Óleo ISO VG 68 (20 L)', 1, 380.48),
    (180, 127, 'Acoplamento flexível', 1, 2310.69),
    (181, 128, 'Válvula de retenção', 1, 1448.47),
    (182, 128, 'Óleo ISO VG 68 (20 L)', 3, 374.25),
    (183, 129, 'Acoplamento flexível', 3, 2393.07),
    (184, 129, 'Sensor de vibração', 1, 888.67),
    (185, 130, 'Junta espiralada', 2, 206.84),
    (186, 130, 'Kit de reparo de compressor', 2, 10488.78),
    (187, 131, 'Junta espiralada', 2, 200.99),
    (188, 131, 'Óleo ISO VG 68 (20 L)', 3, 347.34),
    (189, 132, 'Óleo ISO VG 68 (20 L)', 1, 403.24),
    (190, 133, 'Junta espiralada', 3, 201.96),
    (191, 134, 'Rolamento NU 222', 2, 2119.35),
    (192, 135, 'Válvula de retenção', 3, 1526.05),
    (193, 136, 'Acoplamento flexível', 1, 2063.09),
    (194, 137, 'Acoplamento flexível', 1, 2195.94),
    (195, 137, 'Sensor de vibração', 2, 938.46),
    (196, 138, 'Acoplamento flexível', 1, 2241.81),
    (197, 138, 'Válvula de retenção', 1, 1539.18),
    (198, 139, 'Junta espiralada', 1, 181.76),
    (199, 139, 'Sensor de vibração', 1, 882.52),
    (200, 140, 'Sensor de vibração', 1, 907.40),
    (201, 140, 'Kit de reparo de compressor', 1, 10586.90),
    (202, 141, 'Junta espiralada', 1, 196.37),
    (203, 141, 'Óleo ISO VG 68 (20 L)', 2, 427.88),
    (204, 142, 'Sensor de vibração', 1, 1056.30),
    (205, 142, 'Sensor de vibração', 2, 876.52),
    (206, 143, 'Sensor de vibração', 2, 971.84),
    (207, 143, 'Válvula de retenção', 1, 1606.25),
    (208, 144, 'Selo mecânico', 2, 4307.11),
    (209, 145, 'Acoplamento flexível', 1, 1962.24),
    (210, 146, 'Rolamento NU 222', 1, 1783.36),
    (211, 147, 'Rolamento NU 222', 1, 1775.28),
    (212, 148, 'Kit de reparo de compressor', 3, 8860.27),
    (213, 149, 'Kit de reparo de compressor', 2, 9409.38),
    (214, 150, 'Impulsor', 2, 6102.92),
    (215, 151, 'Acoplamento flexível', 1, 2274.79),
    (216, 152, 'Junta espiralada', 3, 193.73),
    (217, 152, 'Sensor de vibração', 1, 879.14),
    (218, 153, 'Óleo ISO VG 68 (20 L)', 3, 379.83),
    (219, 153, 'Válvula de retenção', 2, 1396.83),
    (220, 154, 'Óleo ISO VG 68 (20 L)', 1, 417.94),
    (221, 154, 'Impulsor', 2, 7275.04),
    (222, 155, 'Rolamento NU 222', 3, 1861.33),
    (223, 155, 'Impulsor', 3, 7696.79),
    (224, 156, 'Junta espiralada', 3, 205.09),
    (225, 156, 'Sensor de vibração', 3, 970.54),
    (226, 157, 'Rolamento NU 222', 3, 1959.85),
    (227, 157, 'Acoplamento flexível', 3, 2310.58),
    (228, 158, 'Selo mecânico', 1, 3850.60),
    (229, 159, 'Junta espiralada', 2, 188.67),
    (230, 160, 'Filtro coalescente', 1, 217.55),
    (231, 161, 'Junta espiralada', 1, 218.33),
    (232, 162, 'Sensor de vibração', 3, 970.83),
    (233, 163, 'Óleo ISO VG 68 (20 L)', 1, 409.62),
    (234, 164, 'Selo mecânico', 2, 4361.72),
    (235, 164, 'Acoplamento flexível', 2, 2311.92),
    (236, 165, 'Válvula de retenção', 2, 1583.82),
    (237, 165, 'Kit de reparo de compressor', 1, 9127.05),
    (238, 166, 'Sensor de vibração', 3, 1017.55),
    (239, 167, 'Válvula de retenção', 1, 1415.25),
    (240, 168, 'Rolamento NU 222', 2, 1755.79),
    (241, 169, 'Válvula de retenção', 3, 1366.13),
    (242, 170, 'Kit de reparo de compressor', 1, 10841.83),
    (243, 171, 'Filtro coalescente', 3, 241.00),
    (244, 172, 'Junta espiralada', 1, 209.22),
    (245, 173, 'Junta espiralada', 2, 194.00);

-- ---------------------------------------------------------------------------
-- Views analíticas
-- ---------------------------------------------------------------------------

CREATE OR REPLACE VIEW vw_kpi_equipamento AS
SELECT
    e.id,
    e.tag,
    e.nome,
    e.tipo,
    e.criticidade,
    p.nome AS planta,
    COUNT(os.id) AS n_falhas,
    COALESCE(SUM(os.horas_parada), 0) AS horas_parada,
    ROUND((8760 - COALESCE(SUM(os.horas_parada), 0)) / NULLIF(COUNT(os.id), 0), 2) AS mtbf_h,
    ROUND(COALESCE(AVG(os.horas_parada), 0), 2) AS mttr_h,
    ROUND(
        100 * ((8760 - COALESCE(SUM(os.horas_parada), 0)) / NULLIF(COUNT(os.id), 0))
        / NULLIF(
            ((8760 - COALESCE(SUM(os.horas_parada), 0)) / NULLIF(COUNT(os.id), 0))
            + COALESCE(AVG(os.horas_parada), 0),
            0)
        , 2) AS disponibilidade_pct
FROM equipamentos e
JOIN plantas p ON p.id = e.planta_id
LEFT JOIN ordens_servico os
    ON os.equipamento_id = e.id
   AND os.tipo = 'Corretiva'
   AND os.status = 'Concluída'
GROUP BY e.id, e.tag, e.nome, e.tipo, e.criticidade, p.nome;

CREATE OR REPLACE VIEW vw_pareto_falhas AS
SELECT
    f.codigo,
    f.modo,
    f.sistema,
    COUNT(*) AS ocorrencias
FROM ordens_servico os
JOIN falhas f ON f.id = os.falha_id
WHERE os.tipo = 'Corretiva' AND os.status = 'Concluída'
GROUP BY f.codigo, f.modo, f.sistema;

-- ---------------------------------------------------------------------------
-- Consultas analíticas (também usadas no SQL Query Explorer do portfólio)
-- ---------------------------------------------------------------------------

-- MTBF por equipamento / MTBF by equipment
-- MTBF por equipamento (ano-calendário 2025 = 8.760 h)
WITH falhas_eq AS (
    SELECT
        e.id,
        e.tag,
        e.nome,
        e.tipo,
        p.nome AS planta,
        e.criticidade,
        COUNT(os.id) AS n_falhas,
        COALESCE(SUM(os.horas_parada), 0) AS horas_parada
    FROM equipamentos e
    JOIN plantas p ON p.id = e.planta_id
    LEFT JOIN ordens_servico os
        ON os.equipamento_id = e.id
       AND os.tipo = 'Corretiva'
       AND os.status = 'Concluída'
    GROUP BY e.id, e.tag, e.nome, e.tipo, p.nome, e.criticidade
)
SELECT
    tag,
    nome,
    tipo,
    planta,
    criticidade,
    n_falhas,
    ROUND(horas_parada, 1) AS horas_parada,
    ROUND((8760 - horas_parada) / NULLIF(n_falhas, 0), 1) AS mtbf_h
FROM falhas_eq
ORDER BY mtbf_h ASC, tag;

-- MTTR por equipamento / MTTR by equipment
-- MTTR por equipamento
SELECT
    e.tag,
    e.nome,
    e.tipo,
    p.nome AS planta,
    COUNT(os.id) AS n_reparos,
    ROUND(AVG(os.horas_parada), 2) AS mttr_h,
    ROUND(MIN(os.horas_parada), 2) AS mttr_min_h,
    ROUND(MAX(os.horas_parada), 2) AS mttr_max_h
FROM equipamentos e
JOIN plantas p ON p.id = e.planta_id
JOIN ordens_servico os
    ON os.equipamento_id = e.id
   AND os.tipo = 'Corretiva'
   AND os.status = 'Concluída'
GROUP BY e.id, e.tag, e.nome, e.tipo, p.nome
ORDER BY mttr_h DESC, e.tag;

-- Disponibilidade e ranking crítico / Availability and critical ranking
-- Disponibilidade % e ranking de equipamentos críticos
WITH base AS (
    SELECT
        e.id,
        e.tag,
        e.nome,
        e.tipo,
        e.criticidade,
        p.nome AS planta,
        COUNT(os.id) AS n_falhas,
        COALESCE(SUM(os.horas_parada), 0) AS horas_parada,
        COALESCE(AVG(os.horas_parada), 0) AS mttr_h
    FROM equipamentos e
    JOIN plantas p ON p.id = e.planta_id
    LEFT JOIN ordens_servico os
        ON os.equipamento_id = e.id
       AND os.tipo = 'Corretiva'
       AND os.status = 'Concluída'
    GROUP BY e.id, e.tag, e.nome, e.tipo, e.criticidade, p.nome
),
kpi AS (
    SELECT
        tag, nome, tipo, criticidade, planta, n_falhas,
        ROUND((8760 - horas_parada) / NULLIF(n_falhas, 0), 2) AS mtbf_h,
        ROUND(mttr_h, 2) AS mttr_h
    FROM base
)
SELECT
    RANK() OVER (ORDER BY (mtbf_h / NULLIF(mtbf_h + mttr_h, 0)) ASC, tag) AS ranking_critico,
    tag,
    nome,
    tipo,
    criticidade,
    planta,
    n_falhas,
    mtbf_h,
    mttr_h,
    ROUND(100 * mtbf_h / NULLIF(mtbf_h + mttr_h, 0), 2) AS disponibilidade_pct
FROM kpi
ORDER BY ranking_critico;

-- Pareto de modos de falha / Failure-mode Pareto
-- Pareto de modos de falha
WITH modos AS (
    SELECT
        f.codigo,
        f.modo,
        f.sistema,
        COUNT(*) AS ocorrencias
    FROM ordens_servico os
    JOIN falhas f ON f.id = os.falha_id
    WHERE os.tipo = 'Corretiva'
      AND os.status = 'Concluída'
    GROUP BY f.codigo, f.modo, f.sistema
)
SELECT
    codigo,
    modo,
    sistema,
    ocorrencias,
    ROUND(100 * ocorrencias / SUM(ocorrencias) OVER (), 1) AS pct,
    ROUND(
        100 * SUM(ocorrencias) OVER (ORDER BY ocorrencias DESC, codigo)
            / SUM(ocorrencias) OVER (),
        1
    ) AS pct_acumulado
FROM modos
ORDER BY ocorrencias DESC, codigo;

-- Custo de manutenção acumulado / Running maintenance cost
-- Custo de manutenção acumulado (running cost)
WITH custo_mes AS (
    SELECT
        DATE_FORMAT(os.data_conclusao, '%Y-%m') AS mes,
        ROUND(SUM(cp.quantidade * cp.custo_unitario), 2) AS custo_mes
    FROM custos_pecas cp
    JOIN ordens_servico os ON os.id = cp.ordem_id
    WHERE os.status = 'Concluída'
    GROUP BY DATE_FORMAT(os.data_conclusao, '%Y-%m')
)
SELECT
    mes,
    custo_mes,
    ROUND(SUM(custo_mes) OVER (ORDER BY mes), 2) AS custo_acumulado,
    ROUND(
        custo_mes - LAG(custo_mes) OVER (ORDER BY mes),
        2
    ) AS variacao_vs_mes_anterior
FROM custo_mes
ORDER BY mes;

-- Ranking de equipamentos críticos / Critical equipment ranking
-- Ranking de equipamentos críticos
WITH kpi AS (
    SELECT
        e.tag,
        e.nome,
        e.tipo,
        e.criticidade,
        p.nome AS planta,
        COUNT(os.id) AS n_falhas,
        ROUND(COALESCE(AVG(os.horas_parada), 0), 2) AS mttr_h,
        ROUND(COALESCE(SUM(cp_tot.custo), 0), 2) AS custo_pecas
    FROM equipamentos e
    JOIN plantas p ON p.id = e.planta_id
    LEFT JOIN ordens_servico os
        ON os.equipamento_id = e.id
       AND os.tipo = 'Corretiva'
       AND os.status = 'Concluída'
    LEFT JOIN (
        SELECT ordem_id, SUM(quantidade * custo_unitario) AS custo
        FROM custos_pecas
        GROUP BY ordem_id
    ) cp_tot ON cp_tot.ordem_id = os.id
    GROUP BY e.id, e.tag, e.nome, e.tipo, e.criticidade, p.nome
)
SELECT
    RANK() OVER (
        ORDER BY
            (CASE criticidade WHEN 'A' THEN 3 WHEN 'B' THEN 2 ELSE 1 END)
            * n_falhas * GREATEST(mttr_h, 0.1) DESC,
            custo_pecas DESC
    ) AS ranking,
    tag,
    nome,
    tipo,
    criticidade,
    planta,
    n_falhas,
    mttr_h,
    custo_pecas,
    ROUND(
        (CASE criticidade WHEN 'A' THEN 3 WHEN 'B' THEN 2 ELSE 1 END)
        * n_falhas * GREATEST(mttr_h, 0.1),
        1
    ) AS score_criticidade
FROM kpi
ORDER BY ranking, tag;

-- Tendência mensal de paradas (LAG) / Monthly downtime trend (LAG)
-- Tendência mensal de horas de parada
WITH paradas AS (
    SELECT
        DATE_FORMAT(data_abertura, '%Y-%m') AS mes,
        COUNT(*) AS n_os,
        ROUND(SUM(horas_parada), 1) AS horas_parada
    FROM ordens_servico
    WHERE status = 'Concluída'
    GROUP BY DATE_FORMAT(data_abertura, '%Y-%m')
)
SELECT
    mes,
    n_os,
    horas_parada,
    LAG(horas_parada) OVER (ORDER BY mes) AS horas_mes_anterior,
    ROUND(horas_parada - LAG(horas_parada) OVER (ORDER BY mes), 1) AS delta_horas
FROM paradas
ORDER BY mes;

-- Conferência rápida
SELECT 'plantas' AS tabela, COUNT(*) AS n FROM plantas
UNION ALL SELECT 'equipamentos', COUNT(*) FROM equipamentos
UNION ALL SELECT 'tecnicos', COUNT(*) FROM tecnicos
UNION ALL SELECT 'falhas', COUNT(*) FROM falhas
UNION ALL SELECT 'ordens_servico', COUNT(*) FROM ordens_servico
UNION ALL SELECT 'custos_pecas', COUNT(*) FROM custos_pecas;
