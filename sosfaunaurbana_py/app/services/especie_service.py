"""Casos de uso de Especie e MaterialEducativo."""
from app.models.especie import Especie
from app.models.material_educativo import MaterialEducativo
from app.repositories.especie_repository import EspecieRepository
from app.repositories.material_repository import MaterialRepository
from app.services.base import aplicar_campos, exigir_existente

CAMPOS_EDITAVEIS = ("nome_popular", "nome_cientifico", "nivel_risco", "orientacoes_captura")


class EspecieService:
    def __init__(self, repositorio: EspecieRepository, repositorio_materiais: MaterialRepository) -> None:
        self._repo = repositorio
        self._materiais = repositorio_materiais

    def cadastrar(self, nome_popular: str, nome_cientifico: str, nivel_risco: str,
                  orientacoes_captura: str) -> Especie:
        return self._repo.inserir(Especie(None, nome_popular, nome_cientifico, nivel_risco, orientacoes_captura))

    def listar(self) -> list[Especie]:
        return self._repo.listar()

    def buscar(self, id_especie: int) -> Especie:
        return exigir_existente(self._repo.buscar_por_id(id_especie), "Especie", id_especie)

    def atualizar(self, id_especie: int, /, **campos: str) -> Especie:
        especie = self.buscar(id_especie)
        aplicar_campos(especie, campos, CAMPOS_EDITAVEIS)
        self._repo.atualizar(especie)
        return especie

    def excluir(self, id_especie: int) -> None:
        self.buscar(id_especie)
        self._repo.excluir(id_especie)

    # ---------- materiais educativos ----------
    def cadastrar_material(self, titulo: str, conteudo: str, tipo_midia: str) -> MaterialEducativo:
        return self._materiais.inserir(MaterialEducativo(None, titulo, conteudo, tipo_midia))

    def listar_materiais(self) -> list[MaterialEducativo]:
        return self._materiais.listar()

    def vincular_material(self, id_especie: int, id_material: int) -> None:
        self.buscar(id_especie)
        exigir_existente(self._materiais.buscar_por_id(id_material), "Material", id_material)
        self._repo.vincular_material(id_especie, id_material)
