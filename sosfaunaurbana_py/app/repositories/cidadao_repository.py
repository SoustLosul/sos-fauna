"""Persistencia de Cidadao (tabelas usuario + cidadao)."""
import sqlite3

from app.exceptions.erros import RegistroDuplicadoError
from app.models.cidadao import Cidadao
from app.repositories.base import RepositorioBase, para_data

_SELECT = """
    SELECT u.id_usuario, u.nome, u.email, u.senha, u.telefone, u.data_cadastro,
           c.rua, c.numero, c.bairro, c.cidade, c.cep
    FROM cidadao c JOIN usuario u ON u.id_usuario = c.id_usuario
"""


def _para_cidadao(l: sqlite3.Row) -> Cidadao:
    return Cidadao(l["id_usuario"], l["nome"], l["email"] or "", l["senha"],
                   para_data(l["data_cadastro"]), l["rua"] or "", l["numero"] or "",
                   l["bairro"] or "", l["cidade"] or "", l["cep"] or "", l["telefone"])


class CidadaoRepository(RepositorioBase):

    def garantir_email_unico(self, email: str, ignorar_id: int | None = None) -> None:
        """RN12: levanta RegistroDuplicadoError se outro usuario ja usa este email."""
        email = email.strip().casefold()
        if not email:
            return
        with self._banco.conexao() as con:
            linha = con.execute(
                "SELECT id_usuario FROM usuario WHERE lower(email) = ? AND id_usuario IS NOT ?",
                (email, ignorar_id)).fetchone()
        if linha:
            raise RegistroDuplicadoError(f"Ja existe um usuario com o email '{email}'.")

    def inserir(self, cidadao: Cidadao) -> Cidadao:
        self.garantir_email_unico(cidadao.email)
        with self._banco.conexao() as con:
            cur = con.execute(
                "INSERT INTO usuario (nome, email, senha, telefone, data_cadastro) VALUES (?,?,?,?,?)",
                (cidadao.nome, cidadao.email or None, cidadao.senha, cidadao.telefone,
                 cidadao.data_cadastro.isoformat()))
            novo_id = cur.lastrowid
            con.execute(
                "INSERT INTO cidadao (id_usuario, rua, numero, bairro, cidade, cep) VALUES (?,?,?,?,?,?)",
                (novo_id, cidadao.rua, cidadao.numero, cidadao.bairro, cidadao.cidade, cidadao.cep))
        cidadao.atribuir_id(novo_id)  # so depois do commit
        return cidadao

    def atualizar(self, cidadao: Cidadao) -> None:
        self.garantir_email_unico(cidadao.email, cidadao.id_usuario)
        with self._banco.conexao() as con:
            con.execute("UPDATE usuario SET nome=?, email=?, senha=?, telefone=? WHERE id_usuario=?",
                        (cidadao.nome, cidadao.email or None, cidadao.senha, cidadao.telefone,
                         cidadao.id_usuario))
            con.execute("UPDATE cidadao SET rua=?, numero=?, bairro=?, cidade=?, cep=? WHERE id_usuario=?",
                        (cidadao.rua, cidadao.numero, cidadao.bairro, cidadao.cidade, cidadao.cep,
                         cidadao.id_usuario))

    def buscar_por_id(self, id_usuario: int) -> Cidadao | None:
        with self._banco.conexao() as con:
            linha = con.execute(_SELECT + " WHERE u.id_usuario = ?", (id_usuario,)).fetchone()
        return _para_cidadao(linha) if linha else None

    def listar(self) -> list[Cidadao]:
        with self._banco.conexao() as con:
            linhas = con.execute(_SELECT + " ORDER BY u.nome COLLATE NOCASE").fetchall()
        return self.construir_todos(linhas, _para_cidadao)

    def excluir(self, id_usuario: int) -> bool:
        """Apaga o cidadao. Recusa (RegistroEmUsoError) se ele tiver solicitacoes ou pedidos."""
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM usuario WHERE id_usuario = ?", (id_usuario,)).rowcount > 0
