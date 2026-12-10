"""Persistencia de Especie e da relacao N:N com MaterialEducativo."""
import sqlite3

from app.models.especie import Especie
from app.repositories.base import RepositorioBase
from app.repositories.conexao import Banco
from app.repositories.material_repository import MaterialRepository


def _para_especie(l: sqlite3.Row) -> Especie:
    return Especie(l["id_especie"], l["nome_popular"], l["nome_cientifico"] or "",
                   l["nivel_risco"] or "", l["orientacoes_captura"] or "")


class EspecieRepository(RepositorioBase):

    def __init__(self, banco: Banco) -> None:
        super().__init__(banco)
        self._materiais = MaterialRepository(banco)

    def _carregar_materiais(self, especies: list[Especie]) -> list[Especie]:
        for especie in especies:
            for material in self._materiais.listar_por_especie(especie.id_especie):
                especie.adicionar_material(material)
        return especies

    def inserir(self, especie: Especie) -> Especie:
        with self._banco.conexao() as con:
            novo_id = con.execute(
                "INSERT INTO especie (nome_popular, nome_cientifico, nivel_risco, orientacoes_captura) "
                "VALUES (?,?,?,?)",
                (especie.nome_popular, especie.nome_cientifico, especie.nivel_risco,
                 especie.orientacoes_captura)).lastrowid
        especie.atribuir_id(novo_id)
        return especie

    def atualizar(self, especie: Especie) -> None:
        with self._banco.conexao() as con:
            con.execute("UPDATE especie SET nome_popular=?, nome_cientifico=?, nivel_risco=?, "
                        "orientacoes_captura=? WHERE id_especie=?",
                        (especie.nome_popular, especie.nome_cientifico, especie.nivel_risco,
                         especie.orientacoes_captura, especie.id_especie))

    def buscar_por_id(self, id_especie: int) -> Especie | None:
        with self._banco.conexao() as con:
            linha = con.execute("SELECT * FROM especie WHERE id_especie = ?", (id_especie,)).fetchone()
        return self._carregar_materiais([_para_especie(linha)])[0] if linha else None

    def listar(self) -> list[Especie]:
        with self._banco.conexao() as con:
            linhas = con.execute("SELECT * FROM especie ORDER BY nome_popular COLLATE NOCASE").fetchall()
        return self._carregar_materiais(self.construir_todos(linhas, _para_especie))

    def excluir(self, id_especie: int) -> bool:
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM especie WHERE id_especie = ?", (id_especie,)).rowcount > 0

    def vincular_material(self, id_especie: int, id_material: int) -> None:
        """Liga uma especie a um material (ignora se a ligacao ja existe)."""
        with self._banco.conexao() as con:
            con.execute("INSERT OR IGNORE INTO especie_material (id_especie, id_material) VALUES (?,?)",
                        (id_especie, id_material))

    def desvincular_material(self, id_especie: int, id_material: int) -> None:
        with self._banco.conexao() as con:
            con.execute("DELETE FROM especie_material WHERE id_especie = ? AND id_material = ?",
                        (id_especie, id_material))
