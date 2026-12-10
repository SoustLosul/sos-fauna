# Protótipos no Figma

**Link de visualização:** _(cole aqui o link do protótipo antes de entregar)_

## Telas que precisam estar no protótipo
Cada tela deve ter os estados **sucesso**, **erro** e **validação** (campo obrigatório vazio). As telas abaixo já existem prontas em `templates/`:

| Tela (arquivo) | Estados a prototipar |
|---|---|
| Início (`index.html`) | navegação entre as páginas |
| Cadastro de cidadão (`cidadaos.html`) | sucesso · erro "nome e email obrigatórios" · erro "email já cadastrado" · exclusão bloqueada |
| Cadastro de agente (`agentes.html`) | sucesso · erro "nome e matrícula obrigatórios" · erro "matrícula já cadastrada" |
| Cadastro de equipe (`equipes.html`) | sucesso · erro "nome obrigatório" |
| Cadastro de espécie (`especies.html`) | sucesso · erro "nome popular obrigatório" |
| Cadastro de produto (`produtos.html`) | sucesso · erro "nome e preço obrigatórios" · erro "preço negativo" |
| Solicitação de resgate (`solicitacoes.html`) | sucesso · erro "selecione um cidadão" · erro "descrição obrigatória" |
| Pedido de produtos (`pedidos.html`) | termo de responsabilidade · item adicionado · erro "quantidade inválida" · pedido finalizado |
| Edição de registro | formulário preenchido com "Salvar alterações" · diálogo de confirmação de exclusão |

## Fluxo principal
`Cadastrar cidadão → Cadastrar produto → Fazer pedido (escolher produto e quantidade → aceitar termo → finalizar)`
`Cadastrar cidadão → Abrir solicitação de resgate`
