# Documento de Visão — SOS Fauna Urbana (versão 2: banco de dados + interface web)

## 1. Nome do sistema
**SOS Fauna Urbana**

## 2. Descrição do problema
Em áreas urbanas, é comum que moradores encontrem animais silvestres ou feridos (gambás, cobras, aves, saguis etc.)
dentro de casa, em quintais ou nas ruas. Hoje não há um canal simples para pedir ajuda informando qual é o animal e onde
ele está, e as pessoas acabam tentando remover o bicho por conta própria, sem orientação e sem equipamento, o que coloca
em risco tanto o animal quanto a pessoa.

## 3. Justificativa
Centralizar os pedidos de resgate melhora a organização do atendimento (quem pediu, onde, qual animal, qual equipe atende)
e reduz acidentes. Para os casos em que o próprio cidadão pode agir com segurança, o sistema também oferece **produtos de
apoio** (luvas, redes, caixas de transporte) e **orientações de captura** por espécie.

## 4. Objetivo geral
Melhorar o resgate de animais em regiões urbanas, permitindo que cidadãos solicitem resgates, que equipes e agentes sejam
organizados para o atendimento e que produtos de remoção segura possam ser pedidos.

## 5. Público-alvo
- **Cidadãos** que encontram um animal e precisam de ajuda ou de equipamento.
- **Agentes de resgate** e **equipes** (órgãos ambientais, ONGs, bombeiros) que atendem as ocorrências.

## 6. Funcionalidades (todas preservadas da versão 1)
1. Cadastrar, listar, editar e excluir **cidadãos** (nome, email, senha e endereço).
2. Cadastrar, listar, editar e excluir **agentes de resgate** (nome, matrícula, email, senha, cargo) e vincular a uma equipe.
3. Cadastrar **equipes** com nome e área de atuação.
4. Cadastrar **espécies** (nome popular, nome científico, nível de risco, orientações de captura) e ligar **materiais educativos** a elas.
5. Cadastrar **produtos** (nome, descrição, preço, categoria).
6. Abrir **solicitações de resgate** vinculadas a um cidadão, com descrição, localização, espécie, equipe e status.
7. Fazer **pedidos** de produtos: aceitar o termo, escolher produto e quantidade, adicionar itens e finalizar; acompanhar o status.
8. **Salvar e recuperar** todos os dados entre execuções — agora em **banco de dados relacional** (era arquivo `.txt` na v1).

## 7. Escopo
**Dentro do escopo (versão 2):**
- Back-end em Python orientado a objetos (modelos, serviços, repositórios, exceções personalizadas) com banco SQLite.
- Scripts SQL: `database/schema.sql` (SQLite, usado pelo sistema) e `database/schema_mysql.sql` (MySQL).
- Menu de terminal (`run.py`) para usar o back-end.
- Interface web com HTML, CSS e JavaScript para **todas** as funcionalidades, com validação e mensagens de erro.
- Testes automatizados, documentação e instruções de execução.

**Fora do escopo (por enquanto):**
- **Integração entre a interface web e o back-end** (liberada como opcional nesta etapa): a interface funciona sozinha, com dados de demonstração guardados no navegador.
- Pagamento real, geolocalização/mapa, autenticação com login, envio de notificações, atribuição automática de equipe.

## 8. Regras de negócio
| Código | Regra | Onde é aplicada |
|---|---|---|
| RN01 | Cidadão não pode ser cadastrado sem **nome** e **email**. | `Usuario` / `Cidadao` (setters); formulário web |
| RN02 | Agente não pode ser cadastrado sem **nome** e **matrícula**. | `Usuario` / `AgenteResgate`; formulário web |
| RN03 | Equipe precisa de **nome**. | `EquipeResgate`; formulário web |
| RN04 | Espécie precisa de **nome popular**. | `Especie`; formulário web |
| RN05 | Produto precisa de **nome** e o **preço não pode ser negativo**. | `Produto`; formulário web; `CHECK` no banco |
| RN06 | A **quantidade** de um item deve ser maior que zero. | `ItemPedido`; tela de pedidos; `CHECK` no banco |
| RN07 | O pedido só é criado se o cidadão **aceitar o termo de responsabilidade**. | `Pedido`; tela de pedidos; `CHECK` no banco |
| RN08 | O pedido precisa de um **cidadão** e de **pelo menos um item**. | `PedidoService.criar`; tela de pedidos |
| RN09 | Só é possível **adicionar itens a pedidos "Pendente"**. | decorador `@requer_status_pedido` (modelo `Pedido`) |
| RN10 | O **status** só pode ser um dos valores válidos (pedido: Pendente, Confirmado, Entregue, Cancelado; solicitação: Aberta, Em atendimento, Concluida, Cancelada). | `Pedido`, `SolicitacaoResgate`; `CHECK` no banco; listas da tela |
| RN11 | Para abrir uma solicitação é preciso **selecionar um cidadão** e informar a **descrição**. | `SolicitacaoResgate` (setter) e `SolicitacaoService.abrir`; formulário web |
| RN12 | **Email** (quando informado) e **matrícula de agente** devem ser **únicos**. | `CidadaoRepository` / `AgenteRepository`; `UNIQUE` no banco; formulário web |
| RN13 | **IDs** são gerados pelo banco e **não podem ser alterados**. | `atribuir_id()` (só funciona uma vez) e propriedades somente leitura |
| RN14 | Registros do banco que o modelo recusa são **ignorados com aviso no log**, sem derrubar o programa. | `RepositorioBase.construir_todos` |
| RN15 *(nova)* | Não é possível **excluir** um cidadão que tem solicitações/pedidos, nem um produto que está em um pedido. | chave estrangeira → `RegistroEmUsoError`; tela de cadastros |
| RN16 *(nova)* | Adicionar o **mesmo produto** duas vezes no pedido **soma a quantidade** (uma linha por produto). | `Pedido.adicionar_item`; tela de pedidos |

## 9. Persistência de dados — escolha
Na versão 1 os dados ficavam em arquivos `.txt`. Nesta etapa foi escolhido um **banco relacional SQLite** (arquivo
`database/sosfauna.db`, criado automaticamente na primeira execução). Motivos: não exige instalar servidor, suporta chaves
estrangeiras e `CHECK`, e permite demonstrar que os dados continuam depois de reiniciar o programa.
Todo o SQL fica **somente** na camada `app/repositories/`; serviços e telas nunca abrem conexão nem escrevem SQL.
O mesmo modelo de tabelas também está disponível para **MySQL** em `database/schema_mysql.sql`.

## 10. Tecnologias
Python 3.10+ (biblioteca padrão: `sqlite3`, `unittest`), SQLite, HTML5, CSS3 e JavaScript (sem frameworks).
Para os testes da interface web (opcional): Playwright.

## 11. Limitações conhecidas
- A **senha** continua sendo guardada como texto (como na v1). Em um sistema real seria armazenado apenas um *hash*.
- A interface web ainda **não** conversa com o back-end: seus dados de demonstração ficam no `localStorage` do navegador.
- O e-mail é único entre **todos** os usuários (cidadãos e agentes), pois ambos usam a tabela `usuario`.
