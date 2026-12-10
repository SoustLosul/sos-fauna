"""Apoio comum aos servicos (sem SQL e sem acesso a arquivos)."""
from typing import Any

from app.exceptions.erros import RegistroNaoEncontradoError, ValidacaoError


def exigir_existente(objeto: Any, entidade: str, id_registro: int) -> Any:
    """Devolve o objeto ou levanta RegistroNaoEncontradoError."""
    if objeto is None:
        raise RegistroNaoEncontradoError(f"{entidade} {id_registro} nao encontrado(a).")
    return objeto


def aplicar_campos(objeto: Any, campos: dict[str, Any], permitidos: tuple[str, ...]) -> None:
    """Altera os atributos informados usando os setters do modelo (que validam cada valor)."""
    for nome, valor in campos.items():
        if nome not in permitidos:
            raise ValidacaoError(f"O campo '{nome}' nao pode ser alterado.")
        setattr(objeto, nome, valor)
