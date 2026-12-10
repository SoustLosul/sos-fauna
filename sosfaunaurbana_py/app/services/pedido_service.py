"""Casos de uso de Pedido."""
from datetime import date

from app.exceptions.erros import ValidacaoError
from app.models.item_pedido import ItemPedido
from app.models.pedido import Pedido
from app.repositories.cidadao_repository import CidadaoRepository
from app.repositories.pedido_repository import PedidoRepository
from app.repositories.produto_repository import ProdutoRepository
from app.services.base import exigir_existente


class PedidoService:
    def __init__(self, repositorio: PedidoRepository, cidadaos: CidadaoRepository,
                 produtos: ProdutoRepository) -> None:
        self._repo = repositorio
        self._cidadaos = cidadaos
        self._produtos = produtos

    def _montar_item(self, id_produto: int, quantidade: int) -> ItemPedido:
        produto = exigir_existente(self._produtos.buscar_por_id(id_produto), "Produto", id_produto)
        try:
            return produto * int(quantidade)  # sobrecarga de *: Produto * int -> ItemPedido (RN06)
        except (TypeError, ValueError) as erro:
            if isinstance(erro, ValidacaoError):
                raise
            raise ValidacaoError("Quantidade invalida: informe um numero inteiro.") from erro

    def criar(self, id_cidadao: int, aceite_termo: bool, itens: list[tuple[int, int]]) -> Pedido:
        """Cria o pedido. `itens` e uma lista de (id_produto, quantidade).
        RN07: exige o aceite do termo. RN08: exige pelo menos um item."""
        cidadao = exigir_existente(self._cidadaos.buscar_por_id(id_cidadao), "Cidadao", id_cidadao)
        pedido = Pedido(None, date.today(), "Pendente", aceite_termo, cidadao)  # RN07 dentro do modelo
        if not itens:
            raise ValidacaoError("O pedido precisa de pelo menos um item.")
        for id_produto, quantidade in itens:
            pedido += self._montar_item(id_produto, quantidade)  # item repetido soma a quantidade
        return self._repo.inserir(pedido)

    def adicionar_item(self, id_pedido: int, id_produto: int, quantidade: int) -> Pedido:
        pedido = self.buscar(id_pedido)
        pedido += self._montar_item(id_produto, quantidade)  # RN09: so se Pendente (decorador do modelo)
        self._repo.atualizar(pedido)
        return pedido

    def alterar_status(self, id_pedido: int, novo_status: str) -> Pedido:
        pedido = self.buscar(id_pedido)
        pedido.status_pedido = novo_status  # RN10: status invalido -> StatusInvalidoError
        self._repo.atualizar(pedido)
        return pedido

    def listar(self) -> list[Pedido]:
        return self._repo.listar()

    def buscar(self, id_pedido: int) -> Pedido:
        return exigir_existente(self._repo.buscar_por_id(id_pedido), "Pedido", id_pedido)

    def excluir(self, id_pedido: int) -> None:
        self.buscar(id_pedido)
        self._repo.excluir(id_pedido)
