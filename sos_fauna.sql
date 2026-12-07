-- ==========================================================
-- SOS Fauna Urbana - script SQL simples (baseado no DER)
-- Testado no SQLite. Em MySQL troque "INTEGER PRIMARY KEY"
-- por "INT AUTO_INCREMENT PRIMARY KEY" onde quiser ID automatico.
-- ==========================================================

-- ---------- TABELAS ----------

CREATE TABLE usuario (
    id_usuario     INTEGER PRIMARY KEY,
    nome           VARCHAR(100) NOT NULL,
    email          VARCHAR(100) NOT NULL UNIQUE,
    senha          VARCHAR(100) NOT NULL,
    telefone       VARCHAR(20),
    data_cadastro  DATE
);

-- Cidadao e Agente "herdam" de Usuario (mesmo id_usuario)
CREATE TABLE cidadao (
    id_usuario  INTEGER PRIMARY KEY,
    rua         VARCHAR(100),
    numero      VARCHAR(10),
    bairro      VARCHAR(60),
    cidade      VARCHAR(60),
    cep         VARCHAR(10),
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario)
);

CREATE TABLE equipe_resgate (
    id_equipe     INTEGER PRIMARY KEY,
    nome_equipe   VARCHAR(80) NOT NULL,
    area_atuacao  VARCHAR(100)
);

CREATE TABLE agente_resgate (
    id_usuario  INTEGER PRIMARY KEY,
    matricula   VARCHAR(20) NOT NULL UNIQUE,
    cargo       VARCHAR(60),
    id_equipe   INTEGER,
    FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario),
    FOREIGN KEY (id_equipe)  REFERENCES equipe_resgate (id_equipe)
);

CREATE TABLE especie (
    id_especie           INTEGER PRIMARY KEY,
    nome_popular         VARCHAR(80) NOT NULL,
    nome_cientifico      VARCHAR(100),
    nivel_risco          VARCHAR(20),
    orientacoes_captura  VARCHAR(500)
);

CREATE TABLE material_educativo (
    id_material  INTEGER PRIMARY KEY,
    titulo       VARCHAR(100) NOT NULL,
    conteudo     VARCHAR(1000),
    tipo_midia   VARCHAR(30)
);

-- Relacao N:N entre especie e material educativo
CREATE TABLE especie_material (
    id_especie   INTEGER,
    id_material  INTEGER,
    PRIMARY KEY (id_especie, id_material),
    FOREIGN KEY (id_especie)  REFERENCES especie (id_especie),
    FOREIGN KEY (id_material) REFERENCES material_educativo (id_material)
);

CREATE TABLE solicitacao_resgate (
    id_solicitacao  INTEGER PRIMARY KEY,
    data_hora       TIMESTAMP,
    descricao       VARCHAR(500),
    status          VARCHAR(20) NOT NULL DEFAULT 'Aberta'
                    CHECK (status IN ('Aberta', 'Em atendimento', 'Concluida', 'Cancelada')),
    rua             VARCHAR(100),
    bairro          VARCHAR(60),
    cidade          VARCHAR(60),
    cep             VARCHAR(10),
    referencia      VARCHAR(100),
    id_cidadao      INTEGER NOT NULL,
    id_equipe       INTEGER,
    id_especie      INTEGER,
    FOREIGN KEY (id_cidadao) REFERENCES cidadao (id_usuario),
    FOREIGN KEY (id_equipe)  REFERENCES equipe_resgate (id_equipe),
    FOREIGN KEY (id_especie) REFERENCES especie (id_especie)
);

CREATE TABLE produto (
    id_produto  INTEGER PRIMARY KEY,
    nome        VARCHAR(80) NOT NULL,
    descricao   VARCHAR(300),
    preco       DECIMAL(10,2) NOT NULL,
    categoria   VARCHAR(50)
);

CREATE TABLE pedido (
    id_pedido          INTEGER PRIMARY KEY,
    data_pedido        DATE,
    status_pedido      VARCHAR(20),
    aceite_termo_resp  BOOLEAN NOT NULL DEFAULT 0,
    id_cidadao         INTEGER NOT NULL,
    FOREIGN KEY (id_cidadao) REFERENCES cidadao (id_usuario)
);

CREATE TABLE item_pedido (
    id_pedido       INTEGER,
    id_produto      INTEGER,
    quantidade      INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario  DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (id_pedido, id_produto),
    FOREIGN KEY (id_pedido)  REFERENCES pedido (id_pedido),
    FOREIGN KEY (id_produto) REFERENCES produto (id_produto)
);

-- ---------- DADOS DE EXEMPLO ----------

INSERT INTO usuario VALUES (1, 'Maria Silva', 'maria@email.com', '1234', '84999990000', '2026-12-01');
INSERT INTO usuario VALUES (2, 'Joao Souza',  'joao@email.com',  '1234', '84988880000', '2026-12-01');
INSERT INTO cidadao VALUES (1, 'Rua das Flores', '120', 'Centro', 'Natal', '59000-000');

INSERT INTO equipe_resgate VALUES (1, 'Equipe Alfa', 'Zona Sul');
INSERT INTO agente_resgate VALUES (2, 'MAT001', 'Biologo', 1);

INSERT INTO especie VALUES (1, 'Sagui', 'Callithrix jacchus', 'Baixo', 'Nao tocar; chamar a equipe.');
INSERT INTO especie VALUES (2, 'Jiboia', 'Boa constrictor', 'Medio', 'Manter distancia e isolar a area.');

INSERT INTO solicitacao_resgate
    (id_solicitacao, data_hora, descricao, status, rua, bairro, cidade, id_cidadao, id_equipe, id_especie)
VALUES
    (1, '2026-12-07 10:30:00', 'Sagui preso no telhado', 'Aberta', 'Rua das Flores', 'Centro', 'Natal', 1, 1, 1);

INSERT INTO produto VALUES (1, 'Luva de protecao', 'Luva resistente para manejo', 45.90, 'Seguranca');
INSERT INTO pedido VALUES (1, '2026-12-07', 'Aberto', 1, 1);
INSERT INTO item_pedido VALUES (1, 1, 2, 45.90);

-- ---------- CONSULTAS DE EXEMPLO ----------

-- 1) Solicitacoes com nome do cidadao, especie e equipe
SELECT s.id_solicitacao, u.nome AS cidadao, e.nome_popular AS animal,
       eq.nome_equipe AS equipe, s.status
FROM solicitacao_resgate s
JOIN usuario u            ON u.id_usuario = s.id_cidadao
LEFT JOIN especie e       ON e.id_especie = s.id_especie
LEFT JOIN equipe_resgate eq ON eq.id_equipe = s.id_equipe;

-- 2) Valor total de cada pedido
SELECT p.id_pedido, SUM(i.quantidade * i.preco_unitario) AS valor_total
FROM pedido p
JOIN item_pedido i ON i.id_pedido = p.id_pedido
GROUP BY p.id_pedido;

-- 3) Quantidade de solicitacoes por status
SELECT status, COUNT(*) AS total
FROM solicitacao_resgate
GROUP BY status;
