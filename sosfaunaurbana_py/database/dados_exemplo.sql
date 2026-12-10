-- Dados de exemplo (opcionais) para demonstracao. Funciona no SQLite e no MySQL.
INSERT INTO usuario (id_usuario, nome, email, senha, telefone, data_cadastro) VALUES
    (1, 'Maria Silva', 'maria@email.com', '1234', '84999990000', '2026-12-01'),
    (2, 'Joao Souza',  'joao@email.com',  '1234', '84988880000', '2026-12-01'),
    (3, 'Carla Mendes', NULL, 'abcd', NULL, '2026-12-01');

INSERT INTO cidadao (id_usuario, rua, numero, bairro, cidade, cep) VALUES
    (1, 'Rua das Flores', '120', 'Centro', 'Natal', '59000-000'),
    (2, 'Av. Principal', '45', 'Tirol', 'Natal', '59020-000');

INSERT INTO equipe_resgate (id_equipe, nome_equipe, area_atuacao) VALUES
    (1, 'Equipe Alfa', 'Zona Sul');

INSERT INTO agente_resgate (id_usuario, matricula, cargo, id_equipe) VALUES
    (3, 'MAT001', 'Biologa', 1);

INSERT INTO especie (id_especie, nome_popular, nome_cientifico, nivel_risco, orientacoes_captura) VALUES
    (1, 'Sagui', 'Callithrix jacchus', 'Baixo', 'Nao tocar no animal; chamar a equipe de resgate.'),
    (2, 'Jiboia', 'Boa constrictor', 'Medio', 'Manter distancia e isolar a area.');

INSERT INTO material_educativo (id_material, titulo, conteudo, tipo_midia) VALUES
    (1, 'Como agir ao encontrar um sagui', 'Mantenha a calma, nao ofereca comida e ligue para o resgate.', 'texto');
INSERT INTO especie_material (id_especie, id_material) VALUES (1, 1);

INSERT INTO solicitacao_resgate
    (id_solicitacao, data_hora, descricao, status, rua, bairro, cidade, id_cidadao, id_equipe, id_especie) VALUES
    (1, '2026-12-07 10:30:00', 'Sagui preso no telhado', 'Aberta', 'Rua das Flores', 'Centro', 'Natal', 1, 1, 1);

INSERT INTO produto (id_produto, nome, descricao, preco, categoria) VALUES
    (1, 'Luva de protecao', 'Luva resistente para manejo', 45.90, 'Seguranca'),
    (2, 'Rede de captura', 'Rede leve para pequenos animais', 89.90, 'Captura');

INSERT INTO pedido (id_pedido, data_pedido, status_pedido, aceite_termo_resp, id_cidadao) VALUES
    (1, '2026-12-07', 'Pendente', 1, 1);
INSERT INTO item_pedido (id_pedido, id_produto, quantidade, preco_unitario) VALUES
    (1, 1, 2, 45.90);
