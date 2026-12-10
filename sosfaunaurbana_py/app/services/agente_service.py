"""Casos de uso de AgenteResgate."""
from datetime import date

from app.models.agente_resgate import AgenteResgate
from app.repositories.agente_repository import AgenteRepository
from app.services.base import aplicar_campos, exigir_existente

CAMPOS_EDITAVEIS = ("nome", "email", "senha", "telefone", "matricula", "cargo")


class AgenteService:
    def __init__(self, repositorio: AgenteRepository) -> None:
        self._repo = repositorio

    def cadastrar(self, nome: str, matricula: str, cargo: str, senha: str, email: str = "",
                  telefone: str | None = None) -> AgenteResgate:
        agente = AgenteResgate(None, nome, email, senha, date.today(), matricula, cargo, telefone)
        return self._repo.inserir(agente)

    def listar(self) -> list[AgenteResgate]:
        return self._repo.listar()

    def buscar(self, id_usuario: int) -> AgenteResgate:
        return exigir_existente(self._repo.buscar_por_id(id_usuario), "Agente", id_usuario)

    def atualizar(self, id_usuario: int, /, **campos: str) -> AgenteResgate:
        agente = self.buscar(id_usuario)
        aplicar_campos(agente, campos, CAMPOS_EDITAVEIS)
        self._repo.atualizar(agente)
        return agente

    def excluir(self, id_usuario: int) -> None:
        self.buscar(id_usuario)
        self._repo.excluir(id_usuario)
