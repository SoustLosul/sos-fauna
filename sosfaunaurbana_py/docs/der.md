# DER — Diagrama Entidade-Relacionamento

Este DER corresponde exatamente ao banco criado por `database/schema.sql` (SQLite) e `database/schema_mysql.sql` (MySQL).
A descrição de cada coluna está em [`tabelas.md`](tabelas.md).

```mermaid
erDiagram
    USUARIO ||--o| CIDADAO : "e um"
    USUARIO ||--o| AGENTE_RESGATE : "e um"
    EQUIPE_RESGATE |o--o{ AGENTE_RESGATE : "pertence a"
    CIDADAO ||--o{ SOLICITACAO_RESGATE : realiza
    EQUIPE_RESGATE |o--o{ SOLICITACAO_RESGATE : atende
    ESPECIE |o--o{ SOLICITACAO_RESGATE : envolve
    ESPECIE ||--o{ ESPECIE_MATERIAL : "tem"
    MATERIAL_EDUCATIVO ||--o{ ESPECIE_MATERIAL : "e usado em"
    CIDADAO ||--o{ PEDIDO : faz
    PEDIDO ||--|{ ITEM_PEDIDO : contem
    PRODUTO ||--o{ ITEM_PEDIDO : "refere-se a"

    USUARIO {
        int id_usuario PK
        string nome
        string email UK "opcional; unico quando preenchido"
        string senha
        string telefone
        date data_cadastro
    }
    CIDADAO {
        int id_usuario PK, FK
        string rua
        string numero
        string bairro
        string cidade
        string cep
    }
    AGENTE_RESGATE {
        int id_usuario PK, FK
        string matricula UK
        string cargo
        int id_equipe FK
    }
    EQUIPE_RESGATE {
        int id_equipe PK
        string nome_equipe
        string area_atuacao
    }
    SOLICITACAO_RESGATE {
        int id_solicitacao PK
        datetime data_hora
        string descricao
        string status
        string rua
        string bairro
        string cidade
        string cep
        string referencia
        int id_cidadao FK
        int id_equipe FK
        int id_especie FK
    }
    ESPECIE {
        int id_especie PK
        string nome_popular
        string nome_cientifico
        string nivel_risco
        string orientacoes_captura
    }
    MATERIAL_EDUCATIVO {
        int id_material PK
        string titulo
        string conteudo
        string tipo_midia
    }
    ESPECIE_MATERIAL {
        int id_especie PK, FK
        int id_material PK, FK
    }
    PRODUTO {
        int id_produto PK
        string nome
        string descricao
        decimal preco
        string categoria
    }
    PEDIDO {
        int id_pedido PK
        date data_pedido
        string status_pedido
        boolean aceite_termo_resp
        int id_cidadao FK
    }
    ITEM_PEDIDO {
        int id_pedido PK, FK
        int id_produto PK, FK
        int quantidade
        decimal preco_unitario
    }
```

## O que mudou em relação à versão 1
- **`ESPECIE_MATERIAL`** (nova): tabela de ligação que resolve a relação N:N entre espécie e material educativo.
- **Email opcional e único** em `USUARIO`: agentes podem não ter email; dois agentes sem email não entram em conflito (guardam `NULL`).
- **Herança** `Usuario → Cidadao / AgenteResgate`: as tabelas filhas usam o mesmo `id_usuario` como chave primária **e** estrangeira.
- **Exclusão em cascata** apenas onde há composição/herança: apagar um `PEDIDO` apaga seus `ITEM_PEDIDO`; apagar um `USUARIO` apaga a linha de `CIDADAO`/`AGENTE_RESGATE`.
- **`ON DELETE SET NULL`**: apagar uma equipe ou espécie não apaga agentes nem solicitações; só tira a referência.
- **Sem exclusão** de cidadão com solicitações/pedidos e de produto em pedido (a chave estrangeira recusa → `RegistroEmUsoError`).
