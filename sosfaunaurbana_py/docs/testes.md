# Testes

## Como executar
```bash
cd sosfaunaurbana_py
python -m unittest discover -s tests -t .
```
Os testes do back-end usam apenas a biblioteca padrão e um banco SQLite **temporário** (o banco real nunca é tocado).
Os testes da interface web usam o Playwright e são **pulados automaticamente** se ele não estiver instalado:
```bash
pip install playwright
playwright install chromium
```

## O que cada arquivo cobre
| Arquivo | Cobertura |
|---|---|
| `tests/test_modelo.py` | Classes do domínio (herdados da v1): encapsulamento, validações, sobrecarga de operadores, decoradores, exceções. |
| `tests/test_repositorios.py` | **CRUD completo no banco** para todas as entidades · **persistência após reiniciar** (objetos novos, mesmo arquivo) · preço do item guardado na compra · unicidade (email/matrícula) · exclusão recusada (`RegistroEmUsoError`) · `ON DELETE SET NULL` · falhas de banco (`PersistenciaError`) · id imutável. |
| `tests/test_servicos.py` | Regras de negócio **RN01 a RN13** aplicadas pelos serviços (campos obrigatórios, preço, quantidade, termo, pedido sem itens, status, descrição, itens repetidos). |
| `tests/test_interface_web.py` | **Fluxos principais pela interface web**, num navegador real: todas as páginas abrem sem erro de console, validação e mensagens de erro, cadastro/edição/exclusão com confirmação, bloqueio de exclusão em uso, persistência ao recarregar, fluxo completo de pedido (carrinho, termo, status), layout sem rolagem horizontal no celular. |

## Roteiro manual (para a apresentação)
1. `python run.py --exemplos` → listar cidadãos (mostra os dados vindos do banco).
2. Cadastrar um cidadão **sem email** → mensagem de erro (RN01).
3. Cadastrar com email repetido → erro de duplicidade (RN12).
4. Fazer um pedido sem aceitar o termo → erro (RN07).
5. Sair do programa e abrir de novo → os dados continuam (arquivo `database/sosfauna.db`).
6. Abrir `templates/index.html` no navegador → repetir os erros nos formulários e mostrar mensagens e confirmações.
