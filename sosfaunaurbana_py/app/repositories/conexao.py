"""Acesso ao banco de dados SQLite: unico lugar que abre conexoes.

Os repositorios usam `Banco.conexao()`; servicos e telas nunca chegam aqui.
Erros do SQLite sao convertidos em excecoes do dominio (app.exceptions.erros):
    UNIQUE      -> RegistroDuplicadoError
    FOREIGN KEY -> RegistroEmUsoError
    CHECK/NOT NULL -> ValidacaoError
    qualquer outro erro tecnico -> PersistenciaError (detalhe vai so para o log)
"""
import logging
import sqlite3
from contextlib import contextmanager
from typing import Iterator

import config
from app.exceptions.erros import (PersistenciaError, RegistroDuplicadoError,
                                  RegistroEmUsoError, ValidacaoError)

registro = logging.getLogger("sosfauna")


class Banco:
    """Representa o arquivo do banco e sabe criar as tabelas."""

    def __init__(self, caminho: str = config.CAMINHO_BANCO,
                 script_schema: str = config.SCRIPT_SCHEMA) -> None:
        self.caminho = caminho
        self.script_schema = script_schema

    @contextmanager
    def conexao(self) -> Iterator[sqlite3.Connection]:
        """Abre uma conexao, confirma (commit) ao final ou desfaz (rollback) se der erro."""
        try:
            con = sqlite3.connect(self.caminho)
        except sqlite3.Error as erro:
            registro.error("Falha ao abrir o banco %s: %s", self.caminho, erro)
            raise PersistenciaError("Nao foi possivel abrir o banco de dados.") from erro
        con.row_factory = sqlite3.Row
        try:
            con.execute("PRAGMA foreign_keys = ON")  # o SQLite so respeita FK se pedirmos
            yield con
            con.commit()
        except sqlite3.IntegrityError as erro:
            con.rollback()
            raise self._traduzir(erro) from erro
        except sqlite3.Error as erro:
            con.rollback()
            registro.error("Erro no banco de dados: %s", erro)  # detalhe tecnico so no log
            raise PersistenciaError("Falha ao acessar o banco de dados.") from erro
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    @staticmethod
    def _traduzir(erro: sqlite3.IntegrityError) -> Exception:
        mensagem = str(erro)
        if "UNIQUE" in mensagem:
            campo = mensagem.rsplit(".", 1)[-1]
            return RegistroDuplicadoError(f"Ja existe um registro com este valor ({campo}).")
        if "FOREIGN KEY" in mensagem:
            return RegistroEmUsoError(
                "Operacao recusada: o registro esta ligado a outros dados (ou a referencia nao existe).")
        return ValidacaoError("O banco de dados recusou o dado informado.")

    def inicializar(self, com_exemplos: bool = False) -> None:
        """Cria as tabelas que ainda nao existem (nao apaga dados)."""
        try:
            with open(self.script_schema, "r", encoding="utf-8") as arquivo:
                script = arquivo.read()
        except OSError as erro:
            registro.error("Nao foi possivel ler %s: %s", self.script_schema, erro)
            raise PersistenciaError("Script de criacao do banco nao encontrado.") from erro
        with self.conexao() as con:
            con.executescript(script)
        if com_exemplos:
            with open(config.SCRIPT_DADOS_EXEMPLO, "r", encoding="utf-8") as arquivo:
                exemplos = arquivo.read()
            with self.conexao() as con:
                con.executescript(exemplos)
