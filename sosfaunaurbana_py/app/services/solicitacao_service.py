"""Casos de uso de SolicitacaoResgate."""
from datetime import datetime

from app.models.solicitacao_resgate import SolicitacaoResgate
from app.repositories.cidadao_repository import CidadaoRepository
from app.repositories.equipe_repository import EquipeRepository
from app.repositories.especie_repository import EspecieRepository
from app.repositories.solicitacao_repository import SolicitacaoRepository
from app.services.base import aplicar_campos, exigir_existente

CAMPOS_EDITAVEIS = ("descricao", "status", "rua", "bairro", "cidade", "cep", "referencia")


class SolicitacaoService:
    def __init__(self, repositorio: SolicitacaoRepository, cidadaos: CidadaoRepository,
                 equipes: EquipeRepository, especies: EspecieRepository) -> None:
        self._repo = repositorio
        self._cidadaos = cidadaos
        self._equipes = equipes
        self._especies = especies

    def abrir(self, id_cidadao: int, descricao: str, id_especie: int | None = None,
              rua: str | None = None, bairro: str | None = None, cidade: str | None = None,
              cep: str | None = None, referencia: str | None = None) -> SolicitacaoResgate:
        """Abre uma solicitacao com status 'Aberta' (RN11: cidadao e descricao obrigatorios)."""
        cidadao = exigir_existente(self._cidadaos.buscar_por_id(id_cidadao), "Cidadao", id_cidadao)
        solicitacao = SolicitacaoResgate(None, datetime.now(), descricao, "Aberta", cidadao,
                                         rua, bairro, cidade, cep, referencia)
        if id_especie is not None:
            solicitacao.especie = exigir_existente(self._especies.buscar_por_id(id_especie), "Especie", id_especie)
        return self._repo.inserir(solicitacao)

    def listar(self) -> list[SolicitacaoResgate]:
        return self._repo.listar()

    def buscar(self, id_solicitacao: int) -> SolicitacaoResgate:
        return exigir_existente(self._repo.buscar_por_id(id_solicitacao), "Solicitacao", id_solicitacao)

    def atualizar(self, id_solicitacao: int, /, **campos: str) -> SolicitacaoResgate:
        solicitacao = self.buscar(id_solicitacao)
        aplicar_campos(solicitacao, campos, CAMPOS_EDITAVEIS)  # status invalido -> StatusInvalidoError
        self._repo.atualizar(solicitacao)
        return solicitacao

    def atribuir_equipe(self, id_solicitacao: int, id_equipe: int) -> SolicitacaoResgate:
        solicitacao = self.buscar(id_solicitacao)
        solicitacao.equipe = exigir_existente(self._equipes.buscar_por_id(id_equipe), "Equipe", id_equipe)
        self._repo.atualizar(solicitacao)
        return solicitacao

    def excluir(self, id_solicitacao: int) -> None:
        self.buscar(id_solicitacao)
        self._repo.excluir(id_solicitacao)
