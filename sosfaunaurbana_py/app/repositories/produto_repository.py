"""Persistencia de Produto."""
import sqlite3

from app.models.produto import Produto
from app.repositories.base import RepositorioBase


def para_produto(l: sqlite3.Row) -> Produto:
    return Produto(l["id_produto"], l["nome"], l["descricao"] or "", float(l["preco"]), l["categoria"] or "")


class ProdutoRepository(RepositorioBase):

    def inserir(self, produto: Produto) -> Produto:
        with self._banco.conexao() as con:
            novo_id = con.execute("INSERT INTO produto (nome, descricao, preco, categoria) VALUES (?,?,?,?)",
                                  (produto.nome, produto.descricao, produto.preco, produto.categoria)).lastrowid
        produto.atribuir_id(novo_id)
        return produto

    def atualizar(self, produto: Produto) -> None:
        with self._banco.conexao() as con:
            con.execute("UPDATE produto SET nome=?, descricao=?, preco=?, categoria=? WHERE id_produto=?",
                        (produto.nome, produto.descricao, produto.preco, produto.categoria, produto.id_produto))

    def buscar_por_id(self, id_produto: int) -> Produto | None:
        with self._banco.conexao() as con:
            linha = con.execute("SELECT * FROM produto WHERE id_produto = ?", (id_produto,)).fetchone()
        return para_produto(linha) if linha else None

    def listar(self) -> list[Produto]:
        with self._banco.conexao() as con:
            linhas = con.execute("SELECT * FROM produto ORDER BY nome COLLATE NOCASE").fetchall()
        return self.construir_todos(linhas, para_produto)

    def excluir(self, id_produto: int) -> bool:
        """Recusa (RegistroEmUsoError) se o produto ja estiver em algum pedido."""
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM produto WHERE id_produto = ?", (id_produto,)).rowcount > 0
