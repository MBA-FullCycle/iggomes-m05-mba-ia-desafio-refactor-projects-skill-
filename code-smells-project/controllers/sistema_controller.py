"""Índice da API, health check e operações administrativas bloqueadas."""
import logging

from errors.handlers import ForbiddenError
from models import pedido_model, produto_model, usuario_model
from models.database import get_db

logger = logging.getLogger(__name__)


def indice(versao):
    return {
        "mensagem": "Bem-vindo à API da Loja",
        "versao": versao,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    }


def health(config):
    """Estado da aplicação. Não expõe segredos (a SECRET_KEY saiu da resposta)."""
    conn = get_db()
    return {
        "status": "ok",
        "database": "connected",
        "counts": {
            "produtos": produto_model.contar_ativos(conn),
            "usuarios": usuario_model.contar(conn),
            "pedidos": pedido_model.contar(conn),
        },
        "versao": config["VERSAO_API"],
        "ambiente": config["AMBIENTE"],
        "db_path": config["DATABASE_PATH"],
        "debug": config["DEBUG"],
    }


def bloquear_operacao_administrativa(operacao):
    """Reset do banco e SQL livre não têm forma segura sem autenticação."""
    logger.warning("Operação administrativa bloqueada: %s", operacao)
    raise ForbiddenError("Operação desabilitada por segurança")
