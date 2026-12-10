"""Testes da persistencia: CRUD completo, dados apos reiniciar e tratamento de falhas."""
import io
import os
import tempfile
from contextlib import redirect_stdout

from app.exceptions.erros import (PersistenciaError, RegistroDuplicadoError, RegistroEmUsoError,
                                  RegistroNaoEncontradoError, ValidacaoError)
from app.repositories.conexao import Banco
from tests.base import TesteComBanco


class TestCrud(TesteComBanco):
    def test_cidadao_crud_completo(self) -> None:
        c = self.novo_cidadao()
        self.assertIsNotNone(c.id_usuario)                         # CREATE (id gerado pelo banco)
        self.assertEqual(self.app.cidadaos.buscar(c.id_usuario).nome, "Ana")      # READ
        self.app.cidadaos.atualizar(c.id_usuario, nome="Ana Maria", cidade="Recife")   # UPDATE
        lido = self.app.cidadaos.buscar(c.id_usuario)
        self.assertEqual((lido.nome, lido.cidade), ("Ana Maria", "Recife"))
        self.app.cidadaos.excluir(c.id_usuario)                    # DELETE
        with self.assertRaises(RegistroNaoEncontradoError):
            self.app.cidadaos.buscar(c.id_usuario)

    def test_agente_equipe_especie_produto_crud(self) -> None:
        ag = self.app.agentes.cadastrar("Beto", "M1", "Biologo", "x")
        self.app.agentes.atualizar(ag.id_usuario, cargo="Veterinario")
        self.assertEqual(self.app.agentes.buscar(ag.id_usuario).cargo, "Veterinario")

        eq = self.app.equipes.cadastrar("Alfa", "Zona Sul")
        self.app.equipes.atualizar(eq.id_equipe, area_atuacao="Zona Norte")
        self.assertEqual(self.app.equipes.buscar(eq.id_equipe).area_atuacao, "Zona Norte")

        es = self.app.especies.cadastrar("Sagui", "Callithrix", "Baixo", "Chamar a equipe")
        self.app.especies.atualizar(es.id_especie, nivel_risco="Medio")
        self.assertEqual(self.app.especies.buscar(es.id_especie).nivel_risco, "Medio")

        pr = self.app.produtos.cadastrar("Luva", "grossa", 25.5, "EPI")
        self.app.produtos.atualizar(pr.id_produto, preco=30)
        self.assertEqual(self.app.produtos.buscar(pr.id_produto).preco, 30)

        for servico, objeto, id_ in ((self.app.agentes, ag, ag.id_usuario), (self.app.equipes, eq, eq.id_equipe),
                                     (self.app.especies, es, es.id_especie), (self.app.produtos, pr, pr.id_produto)):
            servico.excluir(id_)
            self.assertEqual(servico.listar(), [])

    def test_solicitacao_e_pedido_crud(self) -> None:
        c = self.novo_cidadao()
        s = self.app.solicitacoes.abrir(c.id_usuario, "Cobra no quintal", bairro="Centro")
        self.app.solicitacoes.atualizar(s.id_solicitacao, status="Em atendimento")
        self.assertEqual(self.app.solicitacoes.buscar(s.id_solicitacao).status, "Em atendimento")

        p = self.app.produtos.cadastrar("Rede", "leve", 40, "Captura")
        ped = self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 2)])
        self.app.pedidos.alterar_status(ped.id_pedido, "Confirmado")
        lido = self.app.pedidos.buscar(ped.id_pedido)
        self.assertEqual((lido.status_pedido, lido.valor_total, len(lido)), ("Confirmado", 80.0, 1))

        self.app.pedidos.excluir(ped.id_pedido)
        self.app.solicitacoes.excluir(s.id_solicitacao)
        self.assertEqual(self.app.pedidos.listar(), [])
        self.assertEqual(self.app.solicitacoes.listar(), [])

    def test_material_ligado_a_especie(self) -> None:
        es = self.app.especies.cadastrar("Jiboia", "Boa constrictor", "Medio", "Isolar a area")
        mat = self.app.especies.cadastrar_material("Como agir", "Mantenha distancia", "texto")
        self.app.especies.vincular_material(es.id_especie, mat.id_material)
        self.app.especies.vincular_material(es.id_especie, mat.id_material)  # repetir nao duplica
        self.assertEqual([m.titulo for m in self.app.especies.buscar(es.id_especie).materiais], ["Como agir"])


class TestPersistenciaAposReiniciar(TesteComBanco):
    def test_dados_continuam_depois_de_reiniciar(self) -> None:
        c = self.novo_cidadao()
        p = self.app.produtos.cadastrar("Luva", "grossa", 25.5, "EPI")
        ped = self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 2)])
        self.app.pedidos.alterar_status(ped.id_pedido, "Entregue")
        s = self.app.solicitacoes.abrir(c.id_usuario, "Gamba")

        app2 = self.reiniciar()  # objetos novos; so o arquivo do banco permanece
        self.assertEqual([x.nome for x in app2.cidadaos.listar()], ["Ana"])
        self.assertEqual(app2.pedidos.buscar(ped.id_pedido).status_pedido, "Entregue")
        self.assertEqual(app2.pedidos.buscar(ped.id_pedido).valor_total, 51.0)
        self.assertEqual(app2.solicitacoes.buscar(s.id_solicitacao).descricao, "Gamba")

    def test_preco_do_item_guarda_o_valor_da_compra(self) -> None:
        c = self.novo_cidadao()
        p = self.app.produtos.cadastrar("Luva", "grossa", 10, "EPI")
        ped = self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 1)])
        self.app.produtos.atualizar(p.id_produto, preco=99)        # preco muda depois da compra
        self.assertEqual(self.app.pedidos.buscar(ped.id_pedido).valor_total, 10.0)

    def test_equipe_com_agentes_apos_reiniciar(self) -> None:
        eq = self.app.equipes.cadastrar("Alfa", "Sul")
        ag = self.app.agentes.cadastrar("Beto", "M1", "Biologo", "x")
        with redirect_stdout(io.StringIO()):                        # o decorador @registrar imprime um log
            self.app.equipes.adicionar_agente(eq.id_equipe, ag.id_usuario)
        app2 = self.reiniciar()
        self.assertEqual([a.nome for a in app2.equipes.agentes_da_equipe(eq.id_equipe)], ["Beto"])
        self.assertEqual(app2.agentes.buscar(ag.id_usuario).equipe.nome_equipe, "Alfa")


class TestExcecoes(TesteComBanco):
    def test_email_e_matricula_unicos(self) -> None:
        self.novo_cidadao()
        with self.assertRaises(RegistroDuplicadoError):
            self.novo_cidadao(nome="Outra", email="ANA@x.com")     # ignora maiusculas
        self.app.agentes.cadastrar("Beto", "M1", "Biologo", "x")
        with self.assertRaises(RegistroDuplicadoError):
            self.app.agentes.cadastrar("Caio", "m1", "Biologo", "x")

    def test_dois_agentes_sem_email_sao_permitidos(self) -> None:
        self.app.agentes.cadastrar("Beto", "M1", "Biologo", "x")
        self.app.agentes.cadastrar("Caio", "M2", "Biologo", "x")    # email vazio nao conta como duplicado
        self.assertEqual(len(self.app.agentes.listar()), 2)

    def test_nao_exclui_cidadao_com_solicitacao(self) -> None:
        c = self.novo_cidadao()
        self.app.solicitacoes.abrir(c.id_usuario, "Gamba")
        with self.assertRaises(RegistroEmUsoError):
            self.app.cidadaos.excluir(c.id_usuario)
        self.assertEqual(len(self.app.cidadaos.listar()), 1)       # nada foi apagado (rollback)

    def test_nao_exclui_produto_que_esta_em_pedido(self) -> None:
        c = self.novo_cidadao()
        p = self.app.produtos.cadastrar("Luva", "g", 10, "EPI")
        self.app.pedidos.criar(c.id_usuario, True, [(p.id_produto, 1)])
        with self.assertRaises(RegistroEmUsoError):
            self.app.produtos.excluir(p.id_produto)

    def test_excluir_equipe_deixa_agente_sem_equipe(self) -> None:
        eq = self.app.equipes.cadastrar("Alfa", "Sul")
        ag = self.app.agentes.cadastrar("Beto", "M1", "Biologo", "x")
        with redirect_stdout(io.StringIO()):
            self.app.equipes.adicionar_agente(eq.id_equipe, ag.id_usuario)
        self.app.equipes.excluir(eq.id_equipe)
        self.assertIsNone(self.app.agentes.buscar(ag.id_usuario).equipe)

    def test_registro_inexistente(self) -> None:
        with self.assertRaises(RegistroNaoEncontradoError):
            self.app.produtos.buscar(999)
        with self.assertRaises(RegistroNaoEncontradoError):
            self.app.solicitacoes.abrir(999, "Gamba")

    def test_banco_inacessivel_vira_persistencia_error(self) -> None:
        pasta = tempfile.mkdtemp()                                  # um diretorio nao pode ser aberto como banco
        with self.assertRaises(PersistenciaError):
            Banco(pasta).inicializar()

    def test_script_de_criacao_ausente(self) -> None:
        with self.assertLogs("sosfauna", level="ERROR"), self.assertRaises(PersistenciaError):
            Banco(os.path.join(tempfile.mkdtemp(), "x.db"), script_schema="/nao/existe.sql").inicializar()

    def test_id_nao_pode_ser_alterado(self) -> None:
        c = self.novo_cidadao()
        with self.assertRaises(ValidacaoError):
            c.atribuir_id(999)                                      # RN13
