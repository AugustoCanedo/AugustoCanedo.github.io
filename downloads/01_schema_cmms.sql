-- Banco de Dados CMMS: Ativos, Ordens de Serviço e Peças Críticas
-- Autor: Augusto Rodrigues Canedo
-- Dialeto: MySQL 8.0+ / MariaDB 10.2+ (schema compatível com carga em SQLite)

CREATE TABLE fornecedores (
    id_fornecedor INT PRIMARY KEY,
    nome_fornecedor VARCHAR(120) NOT NULL,
    pais VARCHAR(40) NOT NULL,
    lead_time_medio_dias INT NOT NULL,
    avaliacao_entrega DECIMAL(4,2) NOT NULL
);

CREATE TABLE ativos (
    id_ativo VARCHAR(20) PRIMARY KEY,
    nome_ativo VARCHAR(120) NOT NULL,
    area_planta VARCHAR(60) NOT NULL,
    criticidade CHAR(1) NOT NULL, -- A: Crítico, B: Importante, C: Padrão
    horas_operacao_ano INT NOT NULL,
    data_instalacao DATE NOT NULL
);

CREATE TABLE pecas_criticas (
    codigo_peca VARCHAR(20) PRIMARY KEY,
    descricao VARCHAR(140) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    classe_xyz CHAR(1) NOT NULL, -- Atributo de cadastro (perfil histórico de demanda: X estável, Y moderada, Z esporádica)
    id_fornecedor INT NOT NULL,
    estoque_atual INT NOT NULL,
    estoque_minimo INT NOT NULL,
    ponto_pedido INT NOT NULL,
    consumo_mensal_medio DECIMAL(6,2) NOT NULL,
    custo_unitario_brl DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (id_fornecedor) REFERENCES fornecedores(id_fornecedor)
);

CREATE TABLE ordens_servico (
    id_os INT PRIMARY KEY,
    id_ativo VARCHAR(20) NOT NULL,
    tipo_os VARCHAR(20) NOT NULL, -- Corretiva, Preventiva, Preditiva
    prioridade VARCHAR(15) NOT NULL, -- Emergência, Alta, Média, Baixa
    status_os VARCHAR(20) NOT NULL, -- Concluída, Aberta, Aguardando Peça
    data_abertura DATE NOT NULL,
    data_fechamento DATE,
    horas_parada DECIMAL(6,2) NOT NULL,
    custo_mao_obra_brl DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (id_ativo) REFERENCES ativos(id_ativo)
);

CREATE TABLE consumo_pecas (
    id_consumo INT PRIMARY KEY,
    id_os INT NOT NULL,
    codigo_peca VARCHAR(20) NOT NULL,
    quantidade INT NOT NULL,
    custo_total_brl DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (id_os) REFERENCES ordens_servico(id_os),
    FOREIGN KEY (codigo_peca) REFERENCES pecas_criticas(codigo_peca)
);
