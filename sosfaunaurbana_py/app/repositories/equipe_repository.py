"""Persistencia de EquipeResgate."""
import sqlite3

from app.models.equipe_resgate import EquipeResgate
from app.repositories.base import RepositorioBase


def _para_equipe(l: sqlite3.Row) -> EquipeResgate:
    return EquipeResgate(l["id_equipe"], l["nome_equipe"], l["area_atuacao"] or "")


class EquipeRepository(RepositorioBase):

    def inserir(self, equipe: EquipeResgate) -> EquipeResgate:
        with self._banco.conexao() as con:
            novo_id = con.execute("INSERT INTO equipe_resgate (nome_equipe, area_atuacao) VALUES (?,?)",
                                  (equipe.nome_equipe, equipe.area_atuacao)).lastrowid
        equipe.atribuir_id(novo_id)
        return equipe

    def atualizar(self, equipe: EquipeResgate) -> None:
        with self._banco.conexao() as con:
            con.execute("UPDATE equipe_resgate SET nome_equipe=?, area_atuacao=? WHERE id_equipe=?",
                        (equipe.nome_equipe, equipe.area_atuacao, equipe.id_equipe))

    def buscar_por_id(self, id_equipe: int) -> EquipeResgate | None:
        with self._banco.conexao() as con:
            linha = con.execute("SELECT * FROM equipe_resgate WHERE id_equipe = ?", (id_equipe,)).fetchone()
        return _para_equipe(linha) if linha else None

    def listar(self) -> list[EquipeResgate]:
        with self._banco.conexao() as con:
            linhas = con.execute("SELECT * FROM equipe_resgate ORDER BY nome_equipe COLLATE NOCASE").fetchall()
        return self.construir_todos(linhas, _para_equipe)

    def excluir(self, id_equipe: int) -> bool:
        """Agentes da equipe ficam sem equipe; solicitacoes ficam sem equipe atribuida."""
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM equipe_resgate WHERE id_equipe = ?", (id_equipe,)).rowcount > 0
