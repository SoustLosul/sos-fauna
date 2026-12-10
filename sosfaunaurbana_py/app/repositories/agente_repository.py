"""Persistencia de AgenteResgate (tabelas usuario + agente_resgate)."""
import sqlite3

from app.exceptions.erros import RegistroDuplicadoError
from app.models.agente_resgate import AgenteResgate
from app.models.equipe_resgate import EquipeResgate
from app.repositories.base import RepositorioBase, para_data

_SELECT = """
    SELECT u.id_usuario, u.nome, u.email, u.senha, u.telefone, u.data_cadastro,
           a.matricula, a.cargo, a.id_equipe, e.nome_equipe, e.area_atuacao
    FROM agente_resgate a
    JOIN usuario u ON u.id_usuario = a.id_usuario
    LEFT JOIN equipe_resgate e ON e.id_equipe = a.id_equipe
"""


def _para_agente(l: sqlite3.Row) -> AgenteResgate:
    agente = AgenteResgate(l["id_usuario"], l["nome"], l["email"] or "", l["senha"],
                           para_data(l["data_cadastro"]), l["matricula"], l["cargo"] or "", l["telefone"])
    if l["id_equipe"] is not None:
        agente.equipe = EquipeResgate(l["id_equipe"], l["nome_equipe"], l["area_atuacao"] or "")
    return agente


class AgenteRepository(RepositorioBase):

    def garantir_matricula_unica(self, matricula: str, ignorar_id: int | None = None) -> None:
        """RN12: levanta RegistroDuplicadoError se outro agente ja usa esta matricula."""
        matricula = matricula.strip().casefold()
        with self._banco.conexao() as con:
            linha = con.execute(
                "SELECT id_usuario FROM agente_resgate WHERE lower(matricula) = ? AND id_usuario IS NOT ?",
                (matricula, ignorar_id)).fetchone()
        if linha:
            raise RegistroDuplicadoError(f"Ja existe um agente com a matricula '{matricula}'.")

    def garantir_email_unico(self, email: str, ignorar_id: int | None = None) -> None:
        email = email.strip().casefold()
        if not email:
            return
        with self._banco.conexao() as con:
            linha = con.execute(
                "SELECT id_usuario FROM usuario WHERE lower(email) = ? AND id_usuario IS NOT ?",
                (email, ignorar_id)).fetchone()
        if linha:
            raise RegistroDuplicadoError(f"Ja existe um usuario com o email '{email}'.")

    def inserir(self, agente: AgenteResgate) -> AgenteResgate:
        self.garantir_matricula_unica(agente.matricula)
        self.garantir_email_unico(agente.email)
        id_equipe = agente.equipe.id_equipe if agente.equipe is not None else None
        with self._banco.conexao() as con:
            novo_id = con.execute(
                "INSERT INTO usuario (nome, email, senha, telefone, data_cadastro) VALUES (?,?,?,?,?)",
                (agente.nome, agente.email or None, agente.senha, agente.telefone,
                 agente.data_cadastro.isoformat())).lastrowid
            con.execute("INSERT INTO agente_resgate (id_usuario, matricula, cargo, id_equipe) VALUES (?,?,?,?)",
                        (novo_id, agente.matricula, agente.cargo, id_equipe))
        agente.atribuir_id(novo_id)
        return agente

    def atualizar(self, agente: AgenteResgate) -> None:
        self.garantir_matricula_unica(agente.matricula, agente.id_usuario)
        self.garantir_email_unico(agente.email, agente.id_usuario)
        id_equipe = agente.equipe.id_equipe if agente.equipe is not None else None
        with self._banco.conexao() as con:
            con.execute("UPDATE usuario SET nome=?, email=?, senha=?, telefone=? WHERE id_usuario=?",
                        (agente.nome, agente.email or None, agente.senha, agente.telefone, agente.id_usuario))
            con.execute("UPDATE agente_resgate SET matricula=?, cargo=?, id_equipe=? WHERE id_usuario=?",
                        (agente.matricula, agente.cargo, id_equipe, agente.id_usuario))

    def buscar_por_id(self, id_usuario: int) -> AgenteResgate | None:
        with self._banco.conexao() as con:
            linha = con.execute(_SELECT + " WHERE u.id_usuario = ?", (id_usuario,)).fetchone()
        return _para_agente(linha) if linha else None

    def listar(self) -> list[AgenteResgate]:
        with self._banco.conexao() as con:
            linhas = con.execute(_SELECT + " ORDER BY u.nome COLLATE NOCASE").fetchall()
        return self.construir_todos(linhas, _para_agente)

    def listar_por_equipe(self, id_equipe: int) -> list[AgenteResgate]:
        with self._banco.conexao() as con:
            linhas = con.execute(_SELECT + " WHERE a.id_equipe = ? ORDER BY u.nome COLLATE NOCASE",
                                 (id_equipe,)).fetchall()
        return self.construir_todos(linhas, _para_agente)

    def excluir(self, id_usuario: int) -> bool:
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM usuario WHERE id_usuario = ?", (id_usuario,)).rowcount > 0
