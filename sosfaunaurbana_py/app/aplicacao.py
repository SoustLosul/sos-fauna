"""Monta repositorios e servicos (um unico lugar que conhece todas as pecas)."""
from app.repositories.agente_repository import AgenteRepository
from app.repositories.cidadao_repository import CidadaoRepository
from app.repositories.conexao import Banco
from app.repositories.equipe_repository import EquipeRepository
from app.repositories.especie_repository import EspecieRepository
from app.repositories.material_repository import MaterialRepository
from app.repositories.pedido_repository import PedidoRepository
from app.repositories.produto_repository import ProdutoRepository
from app.repositories.solicitacao_repository import SolicitacaoRepository
from app.services.agente_service import AgenteService
from app.services.cidadao_service import CidadaoService
from app.services.equipe_service import EquipeService
from app.services.especie_service import EspecieService
from app.services.pedido_service import PedidoService
from app.services.produto_service import ProdutoService
from app.services.solicitacao_service import SolicitacaoService


class Aplicacao:
    """Ponto unico de acesso aos casos de uso: `app.cidadaos.cadastrar(...)`, `app.pedidos.criar(...)`."""

    def __init__(self, banco: Banco | None = None) -> None:
        self.banco = banco or Banco()
        self.banco.inicializar()  # cria as tabelas se ainda nao existirem

        repo_cidadao = CidadaoRepository(self.banco)
        repo_agente = AgenteRepository(self.banco)
        repo_equipe = EquipeRepository(self.banco)
        repo_especie = EspecieRepository(self.banco)
        repo_material = MaterialRepository(self.banco)
        repo_produto = ProdutoRepository(self.banco)

        self.cidadaos = CidadaoService(repo_cidadao)
        self.agentes = AgenteService(repo_agente)
        self.equipes = EquipeService(repo_equipe, repo_agente)
        self.especies = EspecieService(repo_especie, repo_material)
        self.produtos = ProdutoService(repo_produto)
        self.solicitacoes = SolicitacaoService(SolicitacaoRepository(self.banco), repo_cidadao,
                                               repo_equipe, repo_especie)
        self.pedidos = PedidoService(PedidoRepository(self.banco), repo_cidadao, repo_produto)
