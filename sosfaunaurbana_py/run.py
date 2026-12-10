"""Ponto de entrada do SOS Fauna Urbana (back-end em terminal).

    python run.py              abre o menu (cria o banco na primeira execucao)
    python run.py --exemplos   carrega os dados de exemplo (database/dados_exemplo.sql) e abre o menu

O menu so conversa com os SERVICOS; nao existe SQL aqui.
"""
import sys
from typing import Callable

from app.aplicacao import Aplicacao
from app.exceptions.erros import PersistenciaError, SosFaunaError


def ler(rotulo: str) -> str:
    return input(f"{rotulo}: ").strip()


def ler_int(rotulo: str) -> int:
    try:
        return int(ler(rotulo))
    except ValueError:
        raise SosFaunaError("Digite apenas numeros inteiros (ex.: 3).") from None


def ler_float(rotulo: str) -> float:
    try:
        return float(ler(rotulo).replace(",", "."))
    except ValueError:
        raise SosFaunaError("Digite um numero valido (ex.: 25.90).") from None


def listar(titulo: str, itens) -> None:
    print(f"\n--- {titulo} ---")
    itens = list(itens)
    if not itens:
        print("(nenhum registro)")
    for item in itens:
        id_item = next(getattr(item, nome) for nome in dir(item) if nome.startswith("id_"))
        print(f"[{id_item}] {item}")


def menu(titulo: str, opcoes: dict[str, tuple[str, Callable[[], None]]]) -> None:
    while True:
        print(f"\n===== {titulo} =====")
        for tecla, (texto, _) in opcoes.items():
            print(f"{tecla} - {texto}")
        print("0 - Voltar")
        escolha = input("Opcao: ").strip()
        if escolha == "0":
            return
        if escolha not in opcoes:
            print("Opcao invalida.")
            continue
        try:
            opcoes[escolha][1]()
        except PersistenciaError as erro:
            print(f"[ERRO TECNICO] {erro} Tente novamente ou avise o suporte.")
        except SosFaunaError as erro:  # validacao, duplicidade, nao encontrado, em uso...
            print(f"[ATENCAO] {erro}")


def principal(app: Aplicacao) -> None:
    def cad_cidadao() -> None:
        c = app.cidadaos.cadastrar(ler("Nome"), ler("Email"), ler("Senha"), ler("Rua"), ler("Numero"),
                                   ler("Bairro"), ler("Cidade"), ler("CEP"))
        print(f"Cidadao cadastrado! ID {c.id_usuario}")

    def cad_agente() -> None:
        a = app.agentes.cadastrar(ler("Nome"), ler("Matricula"), ler("Cargo"), ler("Senha"), ler("Email (opcional)"))
        print(f"Agente cadastrado! ID {a.id_usuario}")

    def cad_equipe() -> None:
        e = app.equipes.cadastrar(ler("Nome da equipe"), ler("Area de atuacao"))
        print(f"Equipe cadastrada! ID {e.id_equipe}")

    def cad_especie() -> None:
        e = app.especies.cadastrar(ler("Nome popular"), ler("Nome cientifico"), ler("Nivel de risco"),
                                   ler("Orientacoes de captura"))
        print(f"Especie cadastrada! ID {e.id_especie}")

    def cad_produto() -> None:
        p = app.produtos.cadastrar(ler("Nome"), ler("Descricao"), ler_float("Preco"), ler("Categoria"))
        print(f"Produto cadastrado! ID {p.id_produto}")

    def abrir_solicitacao() -> None:
        listar("Cidadaos", app.cidadaos.listar())
        s = app.solicitacoes.abrir(ler_int("ID do cidadao"), ler("Descricao da ocorrencia"))
        print(f"Solicitacao aberta! ID {s.id_solicitacao}")

    def criar_pedido() -> None:
        listar("Cidadaos", app.cidadaos.listar())
        id_cidadao = ler_int("ID do cidadao")
        aceite = ler("Aceita o termo de responsabilidade? (s/n)").lower() == "s"
        listar("Produtos", app.produtos.listar())
        itens: list[tuple[int, int]] = []
        while True:
            itens.append((ler_int("ID do produto"), ler_int("Quantidade")))
            if ler("Adicionar mais um item? (s/n)").lower() != "s":
                break
        p = app.pedidos.criar(id_cidadao, aceite, itens)
        print(f"Pedido criado! ID {p.id_pedido} - {len(p)} item(ns) - Total R$ {p.valor_total:.2f}")

    def vincular_agente() -> None:
        app.equipes.adicionar_agente(ler_int("ID da equipe"), ler_int("ID do agente"))
        print("Agente vinculado a equipe.")

    menu("SOS FAUNA URBANA", {
        "1": ("Cidadaos", lambda: menu("Cidadaos", {
            "1": ("Cadastrar", cad_cidadao),
            "2": ("Listar", lambda: listar("Cidadaos", app.cidadaos.listar())),
            "3": ("Alterar nome", lambda: app.cidadaos.atualizar(ler_int("ID"), nome=ler("Novo nome"))),
            "4": ("Excluir", lambda: app.cidadaos.excluir(ler_int("ID"))),
        })),
        "2": ("Agentes de resgate", lambda: menu("Agentes", {
            "1": ("Cadastrar", cad_agente),
            "2": ("Listar", lambda: listar("Agentes", app.agentes.listar())),
            "3": ("Excluir", lambda: app.agentes.excluir(ler_int("ID"))),
        })),
        "3": ("Equipes", lambda: menu("Equipes", {
            "1": ("Cadastrar", cad_equipe),
            "2": ("Listar", lambda: listar("Equipes", app.equipes.listar())),
            "3": ("Vincular agente a equipe", vincular_agente),
            "4": ("Excluir", lambda: app.equipes.excluir(ler_int("ID"))),
        })),
        "4": ("Especies", lambda: menu("Especies", {
            "1": ("Cadastrar", cad_especie),
            "2": ("Listar", lambda: listar("Especies", app.especies.listar())),
            "3": ("Excluir", lambda: app.especies.excluir(ler_int("ID"))),
        })),
        "5": ("Produtos", lambda: menu("Produtos", {
            "1": ("Cadastrar", cad_produto),
            "2": ("Listar", lambda: listar("Produtos", app.produtos.listar())),
            "3": ("Alterar preco", lambda: app.produtos.atualizar(ler_int("ID"), preco=ler_float("Novo preco"))),
            "4": ("Excluir", lambda: app.produtos.excluir(ler_int("ID"))),
        })),
        "6": ("Solicitacoes de resgate", lambda: menu("Solicitacoes", {
            "1": ("Abrir", abrir_solicitacao),
            "2": ("Listar", lambda: listar("Solicitacoes", app.solicitacoes.listar())),
            "3": ("Alterar status", lambda: app.solicitacoes.atualizar(ler_int("ID"), status=ler("Novo status"))),
            "4": ("Atribuir equipe", lambda: app.solicitacoes.atribuir_equipe(ler_int("ID"), ler_int("ID da equipe"))),
        })),
        "7": ("Pedidos de produtos", lambda: menu("Pedidos", {
            "1": ("Fazer pedido", criar_pedido),
            "2": ("Listar", lambda: listar("Pedidos", app.pedidos.listar())),
            "3": ("Alterar status", lambda: app.pedidos.alterar_status(ler_int("ID"), ler("Novo status"))),
        })),
    })


def main() -> None:
    try:
        app = Aplicacao()
        if "--exemplos" in sys.argv:
            if app.cidadaos.listar():
                print("O banco ja tem dados; os exemplos nao foram carregados.")
            else:
                app.banco.inicializar(com_exemplos=True)
                print("Dados de exemplo carregados.")
    except PersistenciaError as erro:
        print(f"Nao foi possivel iniciar o sistema: {erro}")
        sys.exit(1)
    principal(app)


if __name__ == "__main__":
    main()
