# Descrição das tabelas, atributos, chaves e relacionamentos

Legenda: **PK** chave primária · **FK** chave estrangeira · **UK** valor único · **NN** obrigatório (NOT NULL).

## usuario
Dados comuns a cidadãos e agentes (generalização).
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_usuario | INTEGER | PK, automático | Identificador gerado pelo banco |
| nome | VARCHAR(100) | NN | Nome completo |
| email | VARCHAR(100) | UK (aceita NULL) | Email; obrigatório para cidadão (regra do modelo) |
| senha | VARCHAR(100) | NN | Senha (texto, limitação conhecida) |
| telefone | VARCHAR(20) | — | Telefone opcional |
| data_cadastro | DATE | NN | Data em que o usuário foi cadastrado |

## cidadao
Especialização de `usuario`. **Relacionamentos:** `id_usuario` → `usuario` (herança, exclusão em cascata); 1 cidadão realiza 0..N solicitações e faz 0..N pedidos.
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_usuario | INTEGER | PK, FK → usuario | Mesmo id do usuário |
| rua, numero, bairro, cidade, cep | VARCHAR | — | Endereço do cidadão |

## agente_resgate
Especialização de `usuario`. **Relacionamentos:** pertence a 0..1 equipe (ao apagar a equipe, `id_equipe` vira NULL).
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_usuario | INTEGER | PK, FK → usuario | Mesmo id do usuário |
| matricula | VARCHAR(20) | NN, UK | Matrícula do agente |
| cargo | VARCHAR(60) | — | Cargo |
| id_equipe | INTEGER | FK → equipe_resgate | Equipe do agente (opcional) |

## equipe_resgate
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_equipe | INTEGER | PK, automático | Identificador |
| nome_equipe | VARCHAR(80) | NN | Nome da equipe |
| area_atuacao | VARCHAR(100) | — | Região/área atendida |

## especie
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_especie | INTEGER | PK, automático | Identificador |
| nome_popular | VARCHAR(80) | NN | Nome popular (ex.: sagui) |
| nome_cientifico | VARCHAR(100) | — | Nome científico |
| nivel_risco | VARCHAR(20) | — | Baixo, Medio ou Alto |
| orientacoes_captura | VARCHAR(500) | — | Como agir diante do animal |

## material_educativo
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_material | INTEGER | PK, automático | Identificador |
| titulo | VARCHAR(100) | NN | Título |
| conteudo | VARCHAR(1000) | — | Texto do material |
| tipo_midia | VARCHAR(30) | — | texto, vídeo etc. |

## especie_material
Tabela de ligação (relação N:N entre `especie` e `material_educativo`).
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_especie | INTEGER | PK, FK → especie | Espécie (cascata) |
| id_material | INTEGER | PK, FK → material_educativo | Material (cascata) |

## solicitacao_resgate
**Relacionamentos:** realizada por 1 cidadão (obrigatório); atendida por 0..1 equipe; envolve 0..1 espécie.
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_solicitacao | INTEGER | PK, automático | Identificador |
| data_hora | DATETIME | NN | Quando foi aberta |
| descricao | VARCHAR(500) | NN | Descrição da ocorrência |
| status | VARCHAR(20) | NN, CHECK | Aberta, Em atendimento, Concluida ou Cancelada |
| rua, bairro, cidade, cep, referencia | VARCHAR | — | Localização do animal |
| id_cidadao | INTEGER | NN, FK → cidadao | Quem pediu o resgate |
| id_equipe | INTEGER | FK → equipe_resgate | Equipe que atende (SET NULL) |
| id_especie | INTEGER | FK → especie | Animal envolvido (SET NULL) |

## produto
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_produto | INTEGER | PK, automático | Identificador |
| nome | VARCHAR(80) | NN | Nome |
| descricao | VARCHAR(300) | — | Descrição |
| preco | DECIMAL(10,2) | NN, CHECK ≥ 0 | Preço atual |
| categoria | VARCHAR(50) | — | Categoria |

## pedido
**Relacionamentos:** feito por 1 cidadão; contém 1..N itens.
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_pedido | INTEGER | PK, automático | Identificador |
| data_pedido | DATE | NN | Data do pedido |
| status_pedido | VARCHAR(20) | NN, CHECK | Pendente, Confirmado, Entregue ou Cancelado |
| aceite_termo_resp | BOOLEAN | NN, CHECK = 1 | Só existe pedido com termo aceito |
| id_cidadao | INTEGER | NN, FK → cidadao | Quem fez o pedido |

## item_pedido
Composição: os itens só existem dentro de um pedido. Referencia 1 produto.
| Coluna | Tipo | Chave/Regra | Descrição |
|---|---|---|---|
| id_pedido | INTEGER | PK, FK → pedido | Pedido (cascata) |
| id_produto | INTEGER | PK, FK → produto | Produto comprado |
| quantidade | INTEGER | NN, CHECK > 0 | Quantidade |
| preco_unitario | DECIMAL(10,2) | NN, CHECK ≥ 0 | Preço **no momento da compra** (não muda se o produto mudar de preço) |
