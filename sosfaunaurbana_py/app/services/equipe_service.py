"""Casos de uso de EquipeResgate (inclui vincular agentes)."""
from app.models.agente_resgate import AgenteResgate
from app.models.equipe_resgate import EquipeResgate
from app.repositories.agente_repository import AgenteRepository
from app.repositories.equipe_repository import EquipeRepository
from app.services.base import aplicar_campos, exigir_existente


class EquipeService:
    def __init__(self, repositorio: EquipeRepository, repositorio_agentes: AgenteRepository) -> None:
        self._repo = repositorio
        self._agentes = repositorio_agentes

    def cadastrar(self, nome_equipe: str, area_atuacao: str) -> EquipeResgate:
        return self._repo.inserir(EquipeResgate(None, nome_equipe, area_atuacao))

    def listar(self) -> list[EquipeResgate]:
        return self._repo.listar()

    def buscar(self, id_equipe: int) -> EquipeResgate:
        return exigir_existente(self._repo.buscar_por_id(id_equipe), "Equipe", id_equipe)

    def atualizar(self, id_equipe: int, /, **campos: str) -> EquipeResgate:
        equipe = self.buscar(id_equipe)
        aplicar_campos(equipe, campos, ("nome_equipe", "area_atuacao"))
        self._repo.atualizar(equipe)
        return equipe

    def excluir(self, id_equipe: int) -> None:
        self.buscar(id_equipe)
        self._repo.excluir(id_equipe)

    def adicionar_agente(self, id_equipe: int, id_agente: int) -> None:
        """Coloca o agente na equipe usando o comportamento do modelo e grava o vinculo."""
        equipe = self.buscar(id_equipe)
        agente = exigir_existente(self._agentes.buscar_por_id(id_agente), "Agente", id_agente)
        equipe.adicionar_agente(agente)  # regra do dominio: vincula agente.equipe
        self._agentes.atualizar(agente)

    def agentes_da_equipe(self, id_equipe: int) -> list[AgenteResgate]:
        self.buscar(id_equipe)
        return self._agentes.listar_por_equipe(id_equipe)
