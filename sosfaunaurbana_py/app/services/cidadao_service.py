"""Casos de uso de Cidadao."""
from datetime import date

from app.models.cidadao import Cidadao
from app.repositories.cidadao_repository import CidadaoRepository
from app.services.base import aplicar_campos, exigir_existente

CAMPOS_EDITAVEIS = ("nome", "email", "senha", "telefone", "rua", "numero", "bairro", "cidade", "cep")


class CidadaoService:
    def __init__(self, repositorio: CidadaoRepository) -> None:
        self._repo = repositorio

    def cadastrar(self, nome: str, email: str, senha: str, rua: str, numero: str, bairro: str,
                  cidade: str, cep: str, telefone: str | None = None) -> Cidadao:
        cidadao = Cidadao(None, nome, email, senha, date.today(), rua, numero, bairro, cidade, cep, telefone)
        return self._repo.inserir(cidadao)  # as regras RN01 e RN12 sao aplicadas aqui dentro

    def listar(self) -> list[Cidadao]:
        return self._repo.listar()

    def buscar(self, id_usuario: int) -> Cidadao:
        return exigir_existente(self._repo.buscar_por_id(id_usuario), "Cidadao", id_usuario)

    def atualizar(self, id_usuario: int, /, **campos: str) -> Cidadao:
        cidadao = self.buscar(id_usuario)
        aplicar_campos(cidadao, campos, CAMPOS_EDITAVEIS)
        self._repo.atualizar(cidadao)
        return cidadao

    def excluir(self, id_usuario: int) -> None:
        self.buscar(id_usuario)
        self._repo.excluir(id_usuario)
