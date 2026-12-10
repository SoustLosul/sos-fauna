"""Excecoes personalizadas do SOS Fauna Urbana.

Hierarquia:
    SosFaunaError                    (base de todos os erros do sistema)
    ├── ValidacaoError               (dado invalido; tambem e um ValueError)
    │   ├── StatusInvalidoError      (status inexistente ou operacao nao permitida no status atual)
    │   ├── RegistroDuplicadoError   (email/matricula ja cadastrados)
    │   ├── RegistroNaoEncontradoError (nao existe registro com o ID informado)
    │   └── RegistroEmUsoError       (nao da para excluir: outros registros dependem dele)
    └── PersistenciaError            (falha tecnica ao acessar o banco de dados)
"""


class SosFaunaError(Exception):
    """Erro base do sistema."""


class ValidacaoError(SosFaunaError, ValueError):
    """Dado invalido. Herda tambem de ValueError, entao `except ValueError` continua funcionando."""


class StatusInvalidoError(ValidacaoError):
    """Status inexistente ou operacao nao permitida no status atual."""


class RegistroDuplicadoError(ValidacaoError):
    """Tentativa de cadastrar um valor que deveria ser unico (email, matricula)."""


class RegistroNaoEncontradoError(ValidacaoError):
    """Nao existe registro com o ID informado."""


class RegistroEmUsoError(ValidacaoError):
    """Registro nao pode ser excluido porque outros registros dependem dele."""


class PersistenciaError(SosFaunaError):
    """Falha tecnica ao ler ou gravar no banco de dados (a mensagem nao expoe detalhes internos)."""
