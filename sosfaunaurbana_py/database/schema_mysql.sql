-- ==========================================================
-- SOS Fauna Urbana - esquema do banco (MySQL 8.0.16+)
-- Corresponde ao DER em docs/der.md.
-- Mesmas tabelas do schema.sql (SQLite), com a sintaxe do MySQL.
-- ==========================================================

CREATE DATABASE IF NOT EXISTS sosfauna CHARACTER SET utf8mb4;
USE sosfauna;

CREATE TABLE IF NOT EXISTS usuario (
    id_usuario     INT AUTO_INCREMENT PRIMARY KEY,
    nome           VARCHAR(100) NOT NULL,
    email          VARCHAR(100) UNIQUE,            -- opcional para agentes (NULL); unico quando preenchido
    senha          VARCHAR(100) NOT NULL,
    telefone       VARCHAR(20),
    data_cadastro  DATE NOT NULL
);

-- Cidadao e Agente "herdam" de Usuario: usam o mesmo id_usuario
CREATE TABLE IF NOT EXISTS cidadao (
    id_usuario  INT PRIMARY KEY,
    rua         VARCHAR(100),
    numero      VARCHAR(10),
    bairro      VARCHAR(60),
    cidade      VARCHAR(60),
    cep         VARCHAR(10),
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS equipe_resgate (
    id_equipe     INT AUTO_INCREMENT PRIMARY KEY,
    nome_equipe   VARCHAR(80) NOT NULL,
    area_atuacao  VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS agente_resgate (
    id_usuario  INT PRIMARY KEY,
    matricula   VARCHAR(20) NOT NULL UNIQUE,
    cargo       VARCHAR(60),
    id_equipe   INT,
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) ON DELETE CASCADE,
    FOREIGN KEY (id_equipe)  REFERENCES equipe_resgate (id_equipe) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS especie (
    id_especie           INT AUTO_INCREMENT PRIMARY KEY,
    nome_popular         VARCHAR(80) NOT NULL,
    nome_cientifico      VARCHAR(100),
    nivel_risco          VARCHAR(20),
    orientacoes_captura  VARCHAR(500)
);

CREATE TABLE IF NOT EXISTS material_educativo (
    id_material  INT AUTO_INCREMENT PRIMARY KEY,
    titulo       VARCHAR(100) NOT NULL,
    conteudo     VARCHAR(1000),
    tipo_midia   VARCHAR(30)
);

-- Relacao N:N entre especie e material educativo
CREATE TABLE IF NOT EXISTS especie_material (
    id_especie   INT,
    id_material  INT,
    PRIMARY KEY (id_especie, id_material),
    FOREIGN KEY (id_especie)  REFERENCES especie (id_especie) ON DELETE CASCADE,
    FOREIGN KEY (id_material) REFERENCES material_educativo (id_material) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS solicitacao_resgate (
    id_solicitacao  INT AUTO_INCREMENT PRIMARY KEY,
    data_hora       DATETIME NOT NULL,
    descricao       VARCHAR(500) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'Aberta'
                    CHECK (status IN ('Aberta', 'Em atendimento', 'Concluida', 'Cancelada')),
    rua             VARCHAR(100),
    bairro          VARCHAR(60),
    cidade          VARCHAR(60),
    cep             VARCHAR(10),
    referencia      VARCHAR(100),
    id_cidadao      INT NOT NULL,
    id_equipe       INT,
    id_especie      INT,
    FOREIGN KEY (id_cidadao) REFERENCES cidadao (id_usuario),
    FOREIGN KEY (id_equipe)  REFERENCES equipe_resgate (id_equipe) ON DELETE SET NULL,
    FOREIGN KEY (id_especie) REFERENCES especie (id_especie) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS produto (
    id_produto  INT AUTO_INCREMENT PRIMARY KEY,
    nome        VARCHAR(80) NOT NULL,
    descricao   VARCHAR(300),
    preco       DECIMAL(10,2) NOT NULL CHECK (preco >= 0),
    categoria   VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS pedido (
    id_pedido          INT AUTO_INCREMENT PRIMARY KEY,
    data_pedido        DATE NOT NULL,
    status_pedido      VARCHAR(20) NOT NULL DEFAULT 'Pendente'
                       CHECK (status_pedido IN ('Pendente', 'Confirmado', 'Entregue', 'Cancelado')),
    aceite_termo_resp  TINYINT(1) NOT NULL CHECK (aceite_termo_resp = 1),
    id_cidadao         INT NOT NULL,
    FOREIGN KEY (id_cidadao) REFERENCES cidadao (id_usuario)
);

-- Os itens so existem dentro de um pedido (composicao): apagou o pedido, apagou os itens
CREATE TABLE IF NOT EXISTS item_pedido (
    id_pedido       INT,
    id_produto      INT,
    quantidade      INT NOT NULL CHECK (quantidade > 0),
    preco_unitario  DECIMAL(10,2) NOT NULL CHECK (preco_unitario >= 0),
    PRIMARY KEY (id_pedido, id_produto),
    FOREIGN KEY (id_pedido)  REFERENCES pedido (id_pedido) ON DELETE CASCADE,
    FOREIGN KEY (id_produto) REFERENCES produto (id_produto)
);
