"""Testes da interface web (HTML + CSS + JavaScript) abertas num navegador de verdade.

Usam o Playwright (opcional). Se ele nao estiver instalado, estes testes sao pulados:
    pip install playwright
    playwright install chromium
"""
import os
import unittest

try:
    from playwright.sync_api import sync_playwright
    TEM_PLAYWRIGHT = True
except ImportError:  # pragma: no cover
    TEM_PLAYWRIGHT = False

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "file://" + os.path.join(RAIZ, "templates") + "/"
PAGINAS = ["index", "cidadaos", "agentes", "equipes", "especies", "produtos", "solicitacoes", "pedidos"]


@unittest.skipUnless(TEM_PLAYWRIGHT, "Playwright nao instalado")
class TestInterfaceWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._pw = sync_playwright().start()
        try:
            cls._navegador = cls._pw.chromium.launch()
        except Exception as erro:  # navegador nao instalado
            cls._pw.stop()
            raise unittest.SkipTest(f"Chromium indisponivel: {erro}")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._navegador.close()
        cls._pw.stop()

    def setUp(self) -> None:
        # contexto novo = localStorage vazio = dados de exemplo originais
        self.contexto = self._navegador.new_context(viewport={"width": 1200, "height": 900})
        self.pg = self.contexto.new_page()
        self.erros_js: list[str] = []
        self.pg.on("pageerror", lambda e: self.erros_js.append(str(e)))
        self.pg.on("console", lambda m: self.erros_js.append(m.text) if m.type == "error" else None)

    def tearDown(self) -> None:
        self.contexto.close()
        self.assertEqual(self.erros_js, [], "a pagina nao deve gerar erros no console")

    def abrir(self, nome: str) -> None:
        self.pg.goto(BASE + nome + ".html")

    def texto(self, seletor: str) -> str:
        return self.pg.inner_text(seletor)

    def confirmar_dialogo(self) -> None:
        self.pg.click("#dialogo-confirmar button[value='sim']")
        self.pg.wait_for_timeout(150)

    # ------------------------------------------------------------------
    def test_todas_as_paginas_abrem(self) -> None:
        for nome in PAGINAS:
            self.abrir(nome)
            self.assertTrue(self.pg.title().endswith("SOS Fauna Urbana"), nome)
            self.assertEqual(self.pg.get_attribute("a[aria-current='page']", "href"), nome + ".html")

    def test_cidadaos_validacoes_e_crud(self) -> None:
        self.abrir("cidadaos")
        self.assertEqual(self.pg.locator("#tabela tbody tr").count(), 2)

        self.pg.click("[data-salvar]")  # campos obrigatorios (RN01)
        self.assertIn('Preencha o campo "Nome"', self.texto("#erro-nome"))
        self.assertIn('Preencha o campo "E-mail"', self.texto("#erro-email"))
        self.assertEqual(self.pg.get_attribute("#nome", "aria-invalid"), "true")

        self.pg.fill("#nome", "Ana Lima")
        self.pg.fill("#email", "maria@email.com")  # ja existe (RN12)
        self.pg.fill("#senha", "123")
        self.pg.click("[data-salvar]")
        self.assertIn("Já existe", self.texto("#erro-email"))
        self.assertIn("pelo menos 4", self.texto("#erro-senha"))

        self.pg.fill("#email", "ana@email.com")
        self.pg.fill("#senha", "1234")
        self.pg.fill("#cep", "59000-000")
        self.pg.click("[data-salvar]")
        self.assertEqual(self.pg.locator("#tabela tbody tr").count(), 3)
        self.assertIn("sucesso", self.texto("#mensagem"))
        guardado = self.pg.evaluate("localStorage.getItem('sosfauna:cidadaos')")
        self.assertNotIn("1234", guardado)  # a senha nao e guardada no navegador

        self.pg.click("button[aria-label='Editar Ana Lima']")  # editar (senha em branco e permitido)
        self.pg.fill("#nome", "Ana Lima Souza")
        self.pg.click("[data-salvar]")
        self.assertIn("Ana Lima Souza", self.texto("#tabela"))

        self.pg.click("button[aria-label='Excluir Maria Silva']")  # tem solicitacao: bloqueado
        self.assertIn("Não é possível excluir", self.texto("#mensagem"))

        self.pg.click("button[aria-label='Excluir Ana Lima Souza']")
        self.confirmar_dialogo()
        self.assertEqual(self.pg.locator("#tabela tbody tr").count(), 2)

        self.pg.reload()  # os dados continuam depois de recarregar
        self.assertEqual(self.pg.locator("#tabela tbody tr").count(), 2)

    def test_produtos_preco(self) -> None:
        self.abrir("produtos")
        self.pg.fill("#nome", "Caixa")
        self.pg.fill("#preco", "-5")
        self.pg.click("[data-salvar]")
        self.assertIn("não pode ser negativo", self.texto("#erro-preco"))  # RN05
        self.pg.fill("#preco", "19.9")
        self.pg.click("[data-salvar]")
        self.assertIn("19,90", self.texto("#tabela"))

    def test_agentes_e_equipes(self) -> None:
        self.abrir("agentes")
        self.pg.fill("#nome", "Beto")
        self.pg.fill("#matricula", "mat001")  # igual a MAT001, sem diferenciar maiusculas (RN12)
        self.pg.fill("#senha", "1234")
        self.pg.click("[data-salvar]")
        self.assertIn("Já existe", self.texto("#erro-matricula"))
        self.pg.fill("#matricula", "MAT002")
        self.pg.select_option("#id_equipe", label="Equipe Alfa")
        self.pg.click("[data-salvar]")
        self.assertIn("Equipe Alfa", self.texto("#tabela"))

        self.abrir("equipes")  # excluir a equipe deixa os agentes sem equipe
        self.pg.click("button[aria-label='Excluir Equipe Alfa']")
        self.confirmar_dialogo()
        self.abrir("agentes")
        self.assertNotIn("Equipe Alfa", self.texto("#tabela"))

    def test_solicitacoes(self) -> None:
        self.abrir("solicitacoes")
        self.pg.click("[data-salvar]")  # RN11
        self.assertIn("Preencha", self.texto("#erro-id_cidadao"))
        self.assertIn("Preencha", self.texto("#erro-descricao"))
        self.pg.select_option("#id_cidadao", label="João Souza")
        self.pg.fill("#descricao", "Jiboia no quintal")
        self.pg.select_option("#id_especie", label="Jiboia")
        self.pg.select_option("#status", value="Em atendimento")
        self.pg.click("[data-salvar]")
        self.assertIn("Jiboia no quintal", self.texto("#tabela"))
        self.assertIn("Em atendimento", self.texto("#tabela"))

    def test_pedidos(self) -> None:
        self.abrir("pedidos")
        self.pg.click("#form-pedido button[type=submit]")
        self.assertIn("Selecione o cidadão", self.texto("#erro-id_cidadao"))
        self.assertIn("termo de responsabilidade", self.texto("#erro-aceite_termo"))  # RN07
        self.assertIn("ao menos um item", self.texto("#mensagem"))  # RN08

        self.pg.select_option("#id_cidadao", label="Maria Silva")
        self.pg.select_option("#id_produto", index=1)
        self.pg.fill("#quantidade", "0")
        self.pg.click("#adicionar-item")
        self.assertIn("maior que zero", self.texto("#erro-quantidade"))  # RN06
        self.pg.fill("#quantidade", "2")
        self.pg.click("#adicionar-item")
        self.pg.fill("#quantidade", "3")
        self.pg.click("#adicionar-item")  # mesmo produto soma a quantidade
        self.assertEqual(self.pg.locator("#tabela-carrinho tbody tr").count(), 1)

        self.pg.check("#aceite_termo")
        self.pg.click("#form-pedido button[type=submit]")
        self.assertIn("criado", self.texto("#mensagem"))
        self.assertEqual(self.pg.locator("#tabela tbody tr").count(), 2)
        self.pg.locator("#tabela tbody tr").first.locator("select").select_option("Confirmado")
        self.assertIn("alterado para Confirmado", self.texto("#mensagem"))  # RN10

    def test_celular_sem_rolagem_horizontal(self) -> None:
        pagina = self._navegador.new_context(viewport={"width": 375, "height": 800}).new_page()
        pagina.goto(BASE + "cidadaos.html")
        self.assertLessEqual(pagina.evaluate("document.documentElement.scrollWidth"), 376)
