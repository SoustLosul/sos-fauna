# Arquitetura implementada

A solução tem **dois lados independentes**, como combinado com a professora (a integração entre eles é opcional nesta etapa):

```mermaid
flowchart LR
    subgraph FRONT["Front-end (templates/ + static/)"]
        HTML["HTML: páginas e formulários"]
        CSS["CSS: layout responsivo"]
        JS["JavaScript: validação, tabelas, confirmações"]
        LS[("localStorage<br/>dados de demonstração")]
        HTML --- CSS
        HTML --- JS
        JS --> LS
    end
    subgraph BACK["Back-end Python (app/)"]
        RUN["run.py<br/>menu de terminal"] --> SRV["services/<br/>casos de uso"]
        SRV --> MOD["models/<br/>regras de negócio"]
        SRV --> REP["repositories/<br/>todo o SQL"]
        REP --> DB[("SQLite<br/>database/sosfauna.db")]
        EXC["exceptions/"] -.usado por.-> MOD
        EXC -.usado por.-> SRV
        EXC -.usado por.-> REP
    end
    FRONT -. "integração futura (Flask, opcional)" .-> BACK
```

## Responsabilidade de cada camada
| Pasta | Responsabilidade | O que **não** faz |
|---|---|---|
| `app/models/` | Classes do domínio: atributos privados, propriedades, validações, comportamentos, sobrecarga de operadores, decoradores. | Não conhece banco nem tela. |
| `app/services/` | Coordena os casos de uso (cadastrar, listar, atualizar, excluir, abrir solicitação, criar pedido). Aplica regras que envolvem mais de um objeto (RN08, RN16). | Não executa SQL, não abre conexão. |
| `app/repositories/` | Único lugar com SQL. Converte linha ↔ objeto, grava em transação, traduz erros do banco em exceções do domínio. | Não decide regra de negócio. |
| `app/exceptions/` | Hierarquia de exceções do domínio (`SosFaunaError` e filhas). | — |
| `app/aplicacao.py` | Monta repositórios e serviços (ponto único de composição). | — |
| `run.py` | Menu de terminal que usa **apenas** os serviços. | Não tem SQL. |
| `database/` | `schema.sql` (SQLite), `schema_mysql.sql` (MySQL), `dados_exemplo.sql`. | — |
| `templates/` + `static/` | Interface web: HTML estrutura, CSS apresenta, JS interage. | Não acessa o banco. |

## Fluxo de uma operação (cadastrar cidadão)
```mermaid
sequenceDiagram
    participant U as Usuário (terminal)
    participant S as CidadaoService
    participant M as Cidadao (modelo)
    participant R as CidadaoRepository
    participant B as SQLite
    U->>S: cadastrar(nome, email, ...)
    S->>M: Cidadao(None, nome, email, ...)
    M-->>S: valida (RN01) ou levanta ValidacaoError
    S->>R: inserir(cidadao)
    R->>R: garantir_email_unico (RN12)
    R->>B: INSERT usuario + INSERT cidadao (1 transação)
    B-->>R: id gerado
    R->>M: atribuir_id(id)
    R-->>S: cidadao
    S-->>U: cidadao cadastrado
```
O resultado volta pelo mesmo caminho. Se algo falhar, a exceção sobe até o menu, que mostra uma mensagem compreensível
(`[ATENCAO]` para erros de regra, `[ERRO TECNICO]` para falhas do banco, sem expor detalhes internos).

## Tratamento de erros
| Exceção | Quando acontece |
|---|---|
| `ValidacaoError` (também é `ValueError`) | Dado inválido: campo obrigatório vazio, preço negativo, quantidade ≤ 0, termo não aceito, pedido sem itens. |
| `StatusInvalidoError` | Status inexistente, ou adicionar item a pedido que não está "Pendente". |
| `RegistroDuplicadoError` | Email ou matrícula repetidos. |
| `RegistroNaoEncontradoError` | Não existe registro com o ID informado. |
| `RegistroEmUsoError` | Exclusão recusada porque outros dados dependem do registro. |
| `PersistenciaError` | Falha técnica no banco (arquivo inacessível, script ausente). O detalhe vai para o log (`logging`), não para o usuário. |

Nenhum `except` genérico esconde erro: `Banco.conexao()` desfaz a transação (`rollback`) em qualquer falha e converte só erros do SQLite.

## Decisões de projeto
- **SQLite** para o sistema (sem instalar servidor) e script **MySQL** equivalente, validado em servidor MySQL/MariaDB.
- **ID gerado pelo banco** em cada tabela (na v1 existia um contador global). O modelo recebe o id depois do `INSERT`, por `atribuir_id()`.
- **Preço do item** é gravado no momento da compra, então mudar o preço do produto depois não altera pedidos antigos.
- **Interface web separada**: os dados de demonstração ficam no `localStorage`, numa camada isolada (`Armazenamento`/`colecao` em `app.js`). Para integrar no futuro, essa camada é trocada por chamadas `fetch()` às rotas de um servidor Flask que use os mesmos serviços.
