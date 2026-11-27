"""Configuração da aplicação, lida do ambiente.

Os valores padrão não secretos são os mesmos da versão original (porta 5000,
banco loja.db, bind em 0.0.0.0). Debug fica desligado por padrão e a chave de
sessão, quando não informada, é gerada aleatoriamente no boot.
"""
import os
import secrets


def _ler_booleano(valor):
    return str(valor).strip().lower() in ("1", "true", "yes", "on")


class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = _ler_booleano(os.environ.get("DEBUG", "false"))
    AMBIENTE = os.environ.get("AMBIENTE", "producao")
    VERSAO_API = "1.0.0"
