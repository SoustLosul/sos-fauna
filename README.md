# Sos-fauna 
<br>
Disciplina: POO
<br>
turma: 2v Infoweb
<br>
aluno: Aquiles

***

<br><br>
Eu fiz esse relatorio com base no DER da aula de Banco de dados<br>
<img width="5642" height="8192" alt="Resgate de Fauna Educativa Ecosystem-2026-11-04-024628" src="https://github.com/user-attachments/assets/84c84b2e-e5c1-4436-beb6-82ca741852bb" />

<br>
a ideia desse projeto é melhorar o resgate de animais em regiões urbanas, para a pessoa solicitar um resgate, mencionando qual animal, local etc para o resgate. Também pensei em criar produtos para a facilitar a remoção de animais caso cidadoes queiram comprar para eles mesmos removam o animal com cuidado e segurança de suas redicencias
***
<br>No programa, o usuario podera registrar: 
<br>1. Cidadoes com nome, emaill, (mais importante), senha, rua... e Cadastrar; 
<br>2. Agentes com nome, matricula (mais importante), email, senha, cargo e Cadastrar; 
<br>3. Equipes com o seus respectivos nomes e a area de atuação; 
<br>4. Registrar animais pelo nome popular, nome cientifico, o risco e orientaçoes de captura; 
<br>5. Produtos com nome, descrição, preço e categoria;
<br>6. Abrir Solicitações, atualizar cidadoes caso nao tenha nenhum ainda e colocar uma descriçao para a solicitaçao
<br>7. Pedidos onde é possivel gerenciar o produto em que o cidadao pediu, tendo que aceitar o termo, selecionar o produto, a quantidade. o usuario pode tambem atualizar a lista de produtos caso um seja adicionado e nao esteja na seleçao, adicionar um item e finalizar o pedido
*** 
<br>
Eu fiz algumas exceções como: o usuario nao poder cadastrar sem um nome e email; agentes nao podem se cadastrar sem nome e matricula; equipes tem que ter pelo menos um nome; animais para serem cadastrados precisam do nome popular; produtos sem nome e preço nao podem ser cadastrados; para abrir uma solicitação ser preciso selecionar um cidadao; em pedidos ser necessario selecionar o cidadao, ter pelo menos um item adicionado para ser colocado na lista da compra

***

# Etapa final: da aplicação em Python à aplicação web

Esta versão **evolui o mesmo projeto** (mesmo problema, classes, regras de negócio e funcionalidades). O que mudou:

| Versão 1 | Versão 2 (esta) |
|---|---|
| Dados em arquivos `.txt` | **Banco de dados relacional** (SQLite; script MySQL incluso) |
| Persistência misturada ao resto | Camada isolada `app/repositories/` (todo o SQL fica ali) |
| Tela Tkinter | **Interface web** em HTML, CSS e JavaScript (`sosfaunaurbana_py/templates` e `static`) |
| Regras dentro da tela | Regras no modelo/serviços; camada de **serviços** coordena os casos de uso |

> **Importante:** conforme combinado com a professora, **front-end e back-end funcionam separados** nesta entrega (a integração
> é opcional). A interface web usa dados de demonstração guardados no navegador; o back-end roda no terminal com o banco SQLite.

## Estrutura do projeto
```
sosfaunaurbana_py/
├── app/
│   ├── models/          classes do domínio (atributos privados, validações, operadores, decoradores)
│   ├── services/        casos de uso (não executam SQL)
│   ├── repositories/    leitura e gravação no banco (todo o SQL)
│   ├── exceptions/      exceções personalizadas
│   └── aplicacao.py     monta repositórios e serviços
├── database/            schema.sql (SQLite) · schema_mysql.sql (MySQL) · dados_exemplo.sql
├── templates/           páginas HTML da interface web
├── static/              css/style.css · js/app.js · js/pedidos.js
├── docs/                visão, casos de uso, UML, DER, tabelas, arquitetura, testes, protótipos
├── tests/               testes automatizados
├── config.py            caminho do banco e dos scripts
└── run.py               ponto de entrada (menu de terminal)
```

## Pré-requisitos
- **Python 3.10 ou superior.** Não há pacotes para instalar: o sistema usa só a biblioteca padrão (`sqlite3`, `unittest`).
- Um navegador comum para a interface web.
- *(Opcional)* Playwright para os testes da interface: `pip install playwright` e `playwright install chromium`.

## Como executar

**1. Back-end (terminal + banco de dados)**
```bash
cd sosfaunaurbana_py
python run.py --exemplos    # cria o banco na primeira vez, carrega dados de exemplo e abre o menu
python run.py               # nas próximas vezes (os dados continuam salvos)
```
O banco fica em `sosfaunaurbana_py/database/sosfauna.db` (criado automaticamente; pode ser trocado pela variável de ambiente `SOSFAUNA_DB`).

**2. Front-end (interface web)**
Abra o arquivo `sosfaunaurbana_py/templates/index.html` no navegador (duplo clique). Não precisa de servidor.

**3. Testes**
```bash
cd sosfaunaurbana_py
python -m unittest discover -s tests -t .
```

## Configuração do banco
- **SQLite (usado pelo sistema):** nada a configurar. As tabelas são criadas por `database/schema.sql`.
- **MySQL (opcional, para consultar/demonstrar o modelo):** execute `database/schema_mysql.sql` (cria o banco `sosfauna` e as tabelas; precisa do MySQL 8.0.16 ou superior por causa dos `CHECK`) e depois, se quiser dados de exemplo, `database/dados_exemplo.sql`.
- Não há senhas nem segredos no repositório.

## Documentação (`sosfaunaurbana_py/docs/`)
- [Documento de visão](sosfaunaurbana_py/docs/documento_de_visao.md) (inclui as regras de negócio RN01 a RN16)
- [Casos de uso](sosfaunaurbana_py/docs/casos_de_uso.md) · [Diagrama de classes](sosfaunaurbana_py/docs/diagrama_de_classes.md)
- [DER](sosfaunaurbana_py/docs/der.md) · [Descrição das tabelas](sosfaunaurbana_py/docs/tabelas.md)
- [Arquitetura](sosfaunaurbana_py/docs/arquitetura.md) · [Testes](sosfaunaurbana_py/docs/testes.md)
- [Protótipos no Figma](sosfaunaurbana_py/docs/figma.md)

## Limitações conhecidas
- A senha continua guardada como texto (como na versão 1); o ideal seria guardar um *hash*.
- A interface web ainda não está ligada ao back-end (integração opcional, prevista com Flask na pasta `routes/`).
