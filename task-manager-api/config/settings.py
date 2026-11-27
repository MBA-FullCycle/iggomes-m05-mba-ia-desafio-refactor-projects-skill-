"""Configuração da aplicação, lida do ambiente.

Os valores padrão não secretos são os mesmos de antes da refatoração (porta 5000,
banco sqlite:///tasks.db, bind em 0.0.0.0). Segredos não têm valor literal.
"""
import os
import secrets


def _env_bool(name, default="false"):
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes", "on")


class Settings:
    # Sem SECRET_KEY no ambiente, gera uma chave efêmera a cada boot.
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///tasks.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = _env_bool("DEBUG")
