"""Testes das regras de negocio aplicadas pelos servicos e pelo modelo (RN01 a RN13)."""
from app.exceptions.erros import StatusInvalidoError, ValidacaoError
from tests.base import TesteComBanco


class TestRegrasDeNegocio(TesteComBanco):
    def test_rn01_cidadao_exige_nome_e_email(self) -> None:
        with self.assertRaises(ValidacaoError):
            self.app.cidadaos.cadastrar("", "a@x.com", "1", "R", "1", "B", "C", "5")
        with self.assertRaises(ValidacaoError):
            self.app.cidadaos.cadastrar("Ana", "", "1", "R", "1", "B", "C", "5")
        self.assertEqual(self.app.cidadaos.listar(), [])            # nada foi gravado

    def test_rn02_agente_exige_matricula(self) -> None:
        with self.assertRaises(ValidacaoError):
            self.app.agentes.cadastrar("Beto", "  ", "Biologo", "x")

    def test_rn03_a_rn05_campos_obrigatorios_e_preco(self) -> None:
        with self.assertRaises(ValidacaoError):
            self.app.equipes.cadastrar("", "Sul")
        with self.assertRaises(ValidacaoError):
            self.app.especies.cadastrar("", "x", "Baixo", "y")
        with self.assertRaises(ValidacaoError):
            self.app.produtos.cadastrar("Luva", "g", -1, "EPI")

    def test_rn06_quantidade_maior_que_zero(self) -> None:
        c = self.novo_cidadao()
        p = self.app.produtos.cadastrar("Luva", "g", 10, "EPI")
        with self.assertRaises(ValidacaoError):
            self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 0)])
        with self.assertRaises(ValidacaoError):
            self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, "abc")])
        self.assertEqual(self.app.pedidos.listar(), [])

    def test_rn07_pedido_exige_aceite_do_termo(self) -> None:
        c = self.novo_cidadao()
        p = self.app.produtos.cadastrar("Luva", "g", 10, "EPI")
        with self.assertRaises(ValidacaoError):
            self.app.pedidos.criar(c.id_usuario, False, [(p.id_produto, 1)])

    def test_rn08_pedido_exige_ao_menos_um_item(self) -> None:
        c = self.novo_cidadao()
        with self.assertRaises(ValidacaoError):
            self.app.pedidos.criar(c.id_usuario, True, [])

    def test_rn09_so_adiciona_item_em_pedido_pendente(self) -> None:
        c = self.novo_cidadao()
        p = self.app.produtos.cadastrar("Luva", "g", 10, "EPI")
        ped = self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 1)])
        self.app.pedidos.adicionar_item(ped.id_pedido, p.id_produto, 2)      # pendente: pode
        self.assertEqual(self.app.pedidos.buscar(ped.id_pedido).itens[0].quantidade, 3)
        self.app.pedidos.alterar_status(ped.id_pedido, "Confirmado")
        with self.assertRaises(StatusInvalidoError):
            self.app.pedidos.adicionar_item(ped.id_pedido, p.id_produto, 1)  # confirmado: nao pode

    def test_rn10_status_invalido(self) -> None:
        c = self.novo_cidadao()
        s = self.app.solicitacoes.abrir(c.id_usuario, "Gamba")
        with self.assertRaises(StatusInvalidoError):
            self.app.solicitacoes.atualizar(s.id_solicitacao, status="Inexistente")
        p = self.app.produtos.cadastrar("Luva", "g", 10, "EPI")
        ped = self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 1)])
        with self.assertRaises(StatusInvalidoError):
            self.app.pedidos.alterar_status(ped.id_pedido, "Voando")

    def test_rn11_solicitacao_exige_descricao(self) -> None:
        c = self.novo_cidadao()
        with self.assertRaises(ValidacaoError):
            self.app.solicitacoes.abrir(c.id_usuario, "   ")

    def test_campo_inexistente_na_edicao(self) -> None:
        c = self.novo_cidadao()
        with self.assertRaises(ValidacaoError):
            self.app.cidadaos.atualizar(c.id_usuario, id_usuario=50)        # RN13: id nao muda

    def test_itens_repetidos_somam_a_quantidade(self) -> None:
        c = self.novo_cidadao()
        p = self.app.produtos.cadastrar("Luva", "g", 10, "EPI")
        ped = self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 2), (p.id_produto, 3)])
        self.assertEqual((len(ped), ped.itens[0].quantidade, ped.valor_total), (1, 5, 50.0))

    def test_atribuir_equipe_e_especie_na_solicitacao(self) -> None:
        c = self.novo_cidadao()
        es = self.app.especies.cadastrar("Sagui", "Callithrix", "Baixo", "Chamar a equipe")
        eq = self.app.equipes.cadastrar("Alfa", "Sul")
        s = self.app.solicitacoes.abrir(c.id_usuario, "Sagui no telhado", id_especie=es.id_especie)
        self.app.solicitacoes.atribuir_equipe(s.id_solicitacao, eq.id_equipe)
        lida = self.app.solicitacoes.buscar(s.id_solicitacao)
        self.assertEqual((lida.especie.nome_popular, lida.equipe.nome_equipe), ("Sagui", "Alfa"))
