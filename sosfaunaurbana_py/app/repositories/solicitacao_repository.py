"""Persistencia de SolicitacaoResgate."""
import sqlite3

from app.models.solicitacao_resgate import SolicitacaoResgate
from app.repositories.base import RepositorioBase, para_data_hora
from app.repositories.cidadao_repository import CidadaoRepository
from app.repositories.conexao import Banco
from app.repositories.equipe_repository import EquipeRepository
from app.repositories.especie_repository import EspecieRepository


class SolicitacaoRepository(RepositorioBase):

    def __init__(self, banco: Banco) -> None:
        super().__init__(banco)
        self._cidadaos = CidadaoRepository(banco)
        self._equipes = EquipeRepository(banco)
        self._especies = EspecieRepository(banco)

    def _montar(self, l: sqlite3.Row) -> SolicitacaoResgate:
        cidadao = self._cidadaos.buscar_por_id(l["id_cidadao"])
        solicitacao = SolicitacaoResgate(
            l["id_solicitacao"], para_data_hora(l["data_hora"]), l["descricao"], l["status"], cidadao,
            l["rua"], l["bairro"], l["cidade"], l["cep"], l["referencia"])
        if l["id_equipe"] is not None:
            solicitacao.equipe = self._equipes.buscar_por_id(l["id_equipe"])
        if l["id_especie"] is not None:
            solicitacao.especie = self._especies.buscar_por_id(l["id_especie"])
        return solicitacao

    def inserir(self, s: SolicitacaoResgate) -> SolicitacaoResgate:
        with self._banco.conexao() as con:
            novo_id = con.execute(
                """INSERT INTO solicitacao_resgate
                   (data_hora, descricao, status, rua, bairro, cidade, cep, referencia,
                    id_cidadao, id_equipe, id_especie) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (s.data_hora.isoformat(sep=" "), s.descricao, s.status, s.rua, s.bairro, s.cidade, s.cep,
                 s.referencia, s.cidadao.id_usuario,
                 s.equipe.id_equipe if s.equipe is not None else None,
                 s.especie.id_especie if s.especie is not None else None)).lastrowid
        s.atribuir_id(novo_id)
        return s

    def atualizar(self, s: SolicitacaoResgate) -> None:
        with self._banco.conexao() as con:
            con.execute(
                """UPDATE solicitacao_resgate SET descricao=?, status=?, rua=?, bairro=?, cidade=?, cep=?,
                   referencia=?, id_equipe=?, id_especie=? WHERE id_solicitacao=?""",
                (s.descricao, s.status, s.rua, s.bairro, s.cidade, s.cep, s.referencia,
                 s.equipe.id_equipe if s.equipe is not None else None,
                 s.especie.id_especie if s.especie is not None else None, s.id_solicitacao))

    def buscar_por_id(self, id_solicitacao: int) -> SolicitacaoResgate | None:
        with self._banco.conexao() as con:
            linha = con.execute("SELECT * FROM solicitacao_resgate WHERE id_solicitacao = ?",
                                (id_solicitacao,)).fetchone()
        return self._montar(linha) if linha else None

    def listar(self) -> list[SolicitacaoResgate]:
        with self._banco.conexao() as con:
            linhas = con.execute("SELECT * FROM solicitacao_resgate ORDER BY data_hora DESC").fetchall()
        return self.construir_todos(linhas, self._montar)

    def excluir(self, id_solicitacao: int) -> bool:
        with self._banco.conexao() as con:
            return con.execute("DELETE FROM solicitacao_resgate WHERE id_solicitacao = ?",
                               (id_solicitacao,)).rowcount > 0
