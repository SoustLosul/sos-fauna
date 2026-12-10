"""Pedacos reaproveitados pelos repositorios."""
import logging
import sqlite3
from datetime import date, datetime
from typing import Callable, TypeVar

from app.repositories.conexao import Banco

registro = logging.getLogger("sosfauna")
T = TypeVar("T")


class RepositorioBase:
    """Guarda o Banco e oferece a conversao de linhas em objetos do modelo."""

    def __init__(self, banco: Banco) -> None:
        self._banco = banco

    @staticmethod
    def construir_todos(linhas: list[sqlite3.Row], construir: Callable[[sqlite3.Row], T]) -> list[T]:
        """Converte cada linha em objeto. Linha que o modelo recusa e ignorada com aviso no log
        (RN14), sem derrubar o programa."""
        objetos: list[T] = []
        for linha in linhas:
            try:
                objetos.append(construir(linha))
            except ValueError as erro:  # inclui ValidacaoError
                registro.warning("Registro ignorado (dados invalidos no banco): %s", erro)
        return objetos


def para_data(texto: str) -> date:
    return date.fromisoformat(texto[:10])


def para_data_hora(texto: str) -> datetime:
    return datetime.fromisoformat(texto)
