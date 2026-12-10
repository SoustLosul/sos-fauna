"""Persistencia de Pedido e dos seus ItemPedido (gravados juntos, na mesma transacao)."""
import sqlite3

from app.models.item_pedido import ItemPedido
from app.models.pedido import Pedido
from app.repositories.base import RepositorioBase, para_data
from app.repositories.cidadao_repository import CidadaoRepository
from app.repositories.conexao import Banco
from app.repositories.produto_repository import ProdutoRepository, para_produto


class PedidoRepository(RepositorioBase):

    def __init__(self, banco: Banco) -> None:
        super().__init__(banco)
        self._cidadaos = CidadaoRepository(banco)
        self._produtos = ProdutoRepository(banco)

    def _montar(self, l: sqlite3.Row) -> Pedido:
        cidadao = self._cidadaos.buscar_por_id(l["id_cidadao"])
        # O pedido nasce "Pendente" porque so pedidos pendentes aceitam itens (@requer_status_pedido);
        # o status gravado no banco e restaurado depois dos itens.
        pedido = Pedido(l["id_pedido"], para_data(l["data_pedido"]), "Pendente",
                        bool(l["aceite_termo_resp"]), cidadao)
        with self._banco.conexao() as con:
            itens = con.execute(
                """SELECT i.quantidade, i.preco_unitario, p.*
                   FROM item_pedido i JOIN produto p ON p.id_produto = i.id_produto
                   WHERE i.id_pedido = ? ORDER BY p.nome COLLATE NOCASE""", (l["id_pedido"],)).fetchall()
        for item in itens:
            pedido += ItemPedido(para_produto(item), item["quantidade"], float(item["preco_unitario"]))
        pedido.status_pedido = l["status_pedido"]
        return pedido

    @staticmethod
    def _gravar_itens(con: sqlite3.Connection, pedido: Pedido, id_pedido: int) -> None:
        con.executemany(
            "INSERT INTO item_pedido (id_pedido, id_produto, quantidade, preco_unitario) VALUES (?,?,?,?)",
            [(id_pedido, i.produto.id_produto, i.quantidade, i.preco_unitario) for i in pedido.itens])

    def inserir(self, pedido: Pedido) -> Pedido:
        with self._banco.conexao() as con:
            novo_id = con.execute(
                "INSERT INTO pedido (data_pedido, status_pedido, aceite_termo_resp, id_cidadao) VALUES (?,?,?,?)",
                (pedido.data_pedido.isoformat(), pedido.status_pedido, int(pedido.aceite_termo_resp),
                 pedido.cidadao.id_usuario)).lastrowid
            self._gravar_itens(con, pedido, novo_id)
        pedido.atribuir_id(novo_id)
        return pedido

    def atualizar(self, pedido: Pedido) -> None:
        """Atualiza o status e regrava os itens (so o status e os itens mudam depois de criado)."""
        with self._banco.conexao() as con:
            con.execute("UPDATE pedido SET status_pedido = ? WHERE id_pedido = ?",
                        (pedido.status_pedido, pedido.id_pedido))
            con.execute("DELETE FROM item_pedido WHERE id_pedido = ?", (pedido.id_pedido,))
            self._gravar_itens(con, pedido, pedido.id_pedido)

    def buscar_por_id(self, id_pedido: int) -> Pedido | None:
        with self._banco.conexao() as con:
            linha = con.execute("SELECT * FROM pedido WHERE id_pedido = ?", (id_pedido,)).fetchone()
        return self._montar(linha) if linha else None

    def listar(self) -> list[Pedido]:
        with self._banco.conexao() as con:
            linhas = con.execute("SELECT * FROM pedido ORDER BY id_pedido DESC").fetchall()
        return self.construir_todos(linhas, self._montar)

    def excluir(self, id_pedido: int) -> bool:
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM pedido WHERE id_pedido = ?", (id_pedido,)).rowcount > 0
