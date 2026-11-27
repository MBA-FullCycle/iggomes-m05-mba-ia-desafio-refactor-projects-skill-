"""Casos de uso de usuários e login."""
import logging

from errors.handlers import NotFoundError, UnauthorizedError, ValidationError
from models import usuario_model
from models.database import get_db

logger = logging.getLogger(__name__)


def _texto_preenchido(valor):
    return isinstance(valor, str) and bool(valor)


def listar():
    return usuario_model.listar(get_db())


def obter(usuario_id):
    usuario = usuario_model.obter(get_db(), usuario_id)
    if usuario is None:
        raise NotFoundError("Usuário não encontrado")
    return usuario


def criar(dados):
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not all(_texto_preenchido(valor) for valor in (nome, email, senha)):
        raise ValidationError("Nome, email e senha são obrigatórios")

    conn = get_db()
    with conn:
        usuario_id = usuario_model.criar(conn, nome, email, senha)
    logger.info("Usuário criado: id=%s", usuario_id)
    return usuario_id


def login(dados):
    if not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not _texto_preenchido(email) or not _texto_preenchido(senha):
        raise ValidationError("Email e senha são obrigatórios")

    usuario = usuario_model.autenticar(get_db(), email, senha)
    if usuario is None:
        logger.info("Login falhou")
        raise UnauthorizedError("Email ou senha inválidos", com_sucesso=True)
    logger.info("Login bem-sucedido: usuario_id=%s", usuario["id"])
    return usuario
