"""Apoio aos testes: cada teste usa um banco SQLite novo, num arquivo temporario."""
import os
import tempfile
import unittest

from app.aplicacao import Aplicacao
from app.repositories.conexao import Banco


class TesteComBanco(unittest.TestCase):
    def setUp(self) -> None:
        self._pasta = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self._pasta.name, "teste.db")
        self.app = Aplicacao(Banco(self.caminho))

    def tearDown(self) -> None:
        self._pasta.cleanup()

    def reiniciar(self) -> Aplicacao:
        """Simula fechar e abrir o programa de novo: objetos novos, mesmo arquivo de banco."""
        self.app = Aplicacao(Banco(self.caminho))
        return self.app

    def novo_cidadao(self, nome: str = "Ana", email: str = "ana@x.com"):
        return self.app.cidadaos.cadastrar(nome, email, "123", "Rua A", "10", "Centro", "Natal", "59000")
