"""Casos de uso de usuários e login."""
import logging

from werkzeug.security import check_password_hash, generate_password_hash

from errors.handlers import NotFoundError, UnauthorizedError, ValidationError
from models import usuario_model
from models.database import get_db

logger = logging.getLogger(__name__)


def _texto(dados, campo):
    valor = dados.get(campo, "")
    return valor if isinstance(valor, str) else None


def listar():
    return usuario_model.listar(get_db())


def obter(usuario_id):
    usuario = usuario_model.obter(get_db(), usuario_id)
    if usuario is None:
        raise NotFoundError("Usuário não encontrado")
    return usuario


def criar(dados):
    if not dados or not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    nome, email, senha = _texto(dados, "nome"), _texto(dados, "email"), _texto(dados, "senha")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    usuario_id = usuario_model.criar(get_db(), nome, email, generate_password_hash(senha))
    logger.info("Usuário criado: id=%s", usuario_id)
    return usuario_id


def login(dados):
    if not isinstance(dados, dict):
        raise ValidationError("Email e senha são obrigatórios")
    email, senha = _texto(dados, "email"), _texto(dados, "senha")
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    for usuario, senha_hash in usuario_model.obter_por_email_com_hash(get_db(), email):
        if senha_hash and check_password_hash(senha_hash, senha):
            logger.info("Login bem-sucedido: usuario_id=%s", usuario["id"])
            return usuario
    logger.info("Falha de login")
    raise UnauthorizedError("Email ou senha inválidos", sucesso=False)
