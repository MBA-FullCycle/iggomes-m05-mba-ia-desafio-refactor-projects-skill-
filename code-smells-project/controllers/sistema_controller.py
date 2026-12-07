"""Índice, health check e operações administrativas."""
import logging

from flask import current_app

from errors.handlers import ForbiddenError
from models import pedido_model, produto_model, usuario_model
from models.database import get_db

logger = logging.getLogger(__name__)

VERSAO = "1.0.0"
AMBIENTE = "producao"
OPERACAO_DESABILITADA = "Operação desabilitada por segurança"


def indice():
    return {
        "mensagem": "Bem-vindo à API da Loja",
        "versao": VERSAO,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    }


def health():
    conexao = get_db()
    return {
        "status": "ok",
        "database": "connected",
        "counts": {
            "produtos": produto_model.contar(conexao),
            "usuarios": usuario_model.contar(conexao),
            "pedidos": pedido_model.contar(conexao),
        },
        "versao": VERSAO,
        "ambiente": AMBIENTE,
        "db_path": current_app.config["DATABASE_PATH"],
        "debug": current_app.debug,
    }


def bloquear_operacao_administrativa(nome):
    """Execução de SQL recebido e reset em massa não têm uso legítimo por HTTP (PT-08)."""
    logger.warning("Operação administrativa bloqueada: %s", nome)
    raise ForbiddenError(OPERACAO_DESABILITADA)
