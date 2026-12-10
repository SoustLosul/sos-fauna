"""Casos de uso de Produto."""
from app.models.produto import Produto
from app.repositories.produto_repository import ProdutoRepository
from app.services.base import aplicar_campos, exigir_existente

CAMPOS_EDITAVEIS = ("nome", "descricao", "preco", "categoria")


class ProdutoService:
    def __init__(self, repositorio: ProdutoRepository) -> None:
        self._repo = repositorio

    def cadastrar(self, nome: str, descricao: str, preco: float, categoria: str) -> Produto:
        return self._repo.inserir(Produto(None, nome, descricao, preco, categoria))

    def listar(self) -> list[Produto]:
        return self._repo.listar()

    def buscar(self, id_produto: int) -> Produto:
        return exigir_existente(self._repo.buscar_por_id(id_produto), "Produto", id_produto)

    def atualizar(self, id_produto: int, /, **campos: object) -> Produto:
        produto = self.buscar(id_produto)
        aplicar_campos(produto, campos, CAMPOS_EDITAVEIS)
        self._repo.atualizar(produto)
        return produto

    def excluir(self, id_produto: int) -> None:
        self.buscar(id_produto)
        self._repo.excluir(id_produto)
