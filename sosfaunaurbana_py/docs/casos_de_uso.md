# Diagrama de Casos de Uso

O sistema não tem login (fora do escopo), então cidadãos e agentes usam as mesmas telas; os casos de uso mostram quem normalmente executa cada um.

```mermaid
flowchart LR
    C(["👤 Cidadão"])
    A(["🦺 Agente de resgate"])
    subgraph SIS["SOS Fauna Urbana"]
        UC1("Cadastrar-se / editar dados")
        UC2("Solicitar resgate de animal")
        UC3("Consultar orientações por espécie")
        UC4("Fazer pedido de produtos")
        UC5("Acompanhar pedidos")
        UC6("Atender solicitação<br/>(equipe e status)")
        UC7("Gerenciar equipes e agentes")
        UC8("Gerenciar espécies e materiais")
        UC9("Gerenciar produtos e status de pedidos")
    end
    C --- UC1
    C --- UC2
    C --- UC3
    C --- UC4
    C --- UC5
    A --- UC6
    A --- UC7
    A --- UC8
    A --- UC9
    UC2 -. "exige" .-> UC1
    UC4 -. "exige" .-> UC1
```

| Código | Caso de uso | Ator | Regras envolvidas |
|---|---|---|---|
| UC01 | Cadastrar-se / editar dados | Cidadão | RN01, RN12, RN13 |
| UC02 | Solicitar resgate de animal | Cidadão | RN10, RN11 |
| UC03 | Consultar orientações por espécie | Cidadão | — |
| UC04 | Fazer pedido de produtos | Cidadão | RN06, RN07, RN08, RN16 |
| UC05 | Acompanhar pedidos | Cidadão | RN10 |
| UC06 | Atender solicitação (atribuir equipe, mudar status) | Agente | RN10 |
| UC07 | Gerenciar equipes e agentes | Agente | RN02, RN03, RN12, RN15 |
| UC08 | Gerenciar espécies e materiais educativos | Agente | RN04 |
| UC09 | Gerenciar produtos e status de pedidos | Agente | RN05, RN09, RN10, RN15 |
