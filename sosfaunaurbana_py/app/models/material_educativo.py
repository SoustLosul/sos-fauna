from app.exceptions.erros import ValidacaoError
from app.models.validadores import exigir_texto


class MaterialEducativo:
    """Conteudo educativo (texto, video etc.) sobre uma especie."""
    def __init__(self, id_material: int | None, titulo: str, conteudo: str, tipo_midia: str) -> None:
        self._id_material = id_material
        self.titulo = titulo
        self.conteudo = conteudo
        self.tipo_midia = tipo_midia

    @property
    def id_material(self) -> int | None:
        return self._id_material

    def atribuir_id(self, novo_id: int) -> None:
        """Usado pelo repositorio logo apos o INSERT: grava o id gerado pelo banco.
        Funciona uma unica vez; depois disso o id nao pode mais ser alterado (RN13)."""
        if self._id_material is not None:
            raise ValidacaoError("O ID ja foi definido e nao pode ser alterado.")
        self._id_material = novo_id

    @property
    def titulo(self) -> str:
        return self._titulo

    @titulo.setter
    def titulo(self, valor: str) -> None:
        self._titulo = exigir_texto(valor, "Titulo")

    def __str__(self) -> str:
        return f"MaterialEducativo({self.titulo}, {self.tipo_midia})"
