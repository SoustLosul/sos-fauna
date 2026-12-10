"""Configuracoes gerais do SOS Fauna Urbana."""
import os

RAIZ = os.path.dirname(os.path.abspath(__file__))

# Arquivo do banco SQLite. Pode ser trocado pela variavel de ambiente SOSFAUNA_DB.
CAMINHO_BANCO = os.environ.get("SOSFAUNA_DB", os.path.join(RAIZ, "database", "sosfauna.db"))

# Script que cria as tabelas (e o de dados de exemplo, opcional).
SCRIPT_SCHEMA = os.path.join(RAIZ, "database", "schema.sql")
SCRIPT_DADOS_EXEMPLO = os.path.join(RAIZ, "database", "dados_exemplo.sql")
