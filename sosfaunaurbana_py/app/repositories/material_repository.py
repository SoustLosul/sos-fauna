"""Persistencia de MaterialEducativo."""
import sqlite3

from app.models.material_educativo import MaterialEducativo
from app.repositories.base import RepositorioBase


def para_material(l: sqlite3.Row) -> MaterialEducativo:
    return MaterialEducativo(l["id_material"], l["titulo"], l["conteudo"] or "", l["tipo_midia"] or "")


class MaterialRepository(RepositorioBase):

    def inserir(self, material: MaterialEducativo) -> MaterialEducativo:
        with self._banco.conexao() as con:
            novo_id = con.execute(
                "INSERT INTO material_educativo (titulo, conteudo, tipo_midia) VALUES (?,?,?)",
                (material.titulo, material.conteudo, material.tipo_midia)).lastrowid
        material.atribuir_id(novo_id)
        return material

    def atualizar(self, material: MaterialEducativo) -> None:
        with self._banco.conexao() as con:
            con.execute("UPDATE material_educativo SET titulo=?, conteudo=?, tipo_midia=? WHERE id_material=?",
                        (material.titulo, material.conteudo, material.tipo_midia, material.id_material))

    def buscar_por_id(self, id_material: int) -> MaterialEducativo | None:
        with self._banco.conexao() as con:
            linha = con.execute("SELECT * FROM material_educativo WHERE id_material = ?",
                                (id_material,)).fetchone()
        return para_material(linha) if linha else None

    def listar(self) -> list[MaterialEducativo]:
        with self._banco.conexao() as con:
            linhas = con.execute("SELECT * FROM material_educativo ORDER BY titulo COLLATE NOCASE").fetchall()
        return self.construir_todos(linhas, para_material)

    def listar_por_especie(self, id_especie: int) -> list[MaterialEducativo]:
        with self._banco.conexao() as con:
            linhas = con.execute(
                """SELECT m.* FROM material_educativo m
                   JOIN especie_material em ON em.id_material = m.id_material
                   WHERE em.id_especie = ? ORDER BY m.titulo COLLATE NOCASE""", (id_especie,)).fetchall()
        return self.construir_todos(linhas, para_material)

    def excluir(self, id_material: int) -> bool:
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM material_educativo WHERE id_material = ?",
                               (id_material,)).rowcount > 0
