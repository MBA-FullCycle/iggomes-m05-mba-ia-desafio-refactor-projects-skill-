"""Autenticação mínima (PT-08/PT-19): token assinado com SECRET_KEY e prazo de validade."""
from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer

from errors.handlers import ForbiddenError, UnauthorizedError
from models.user import User

TOKEN_SALT = 'task-manager-access-token'
INVALID_TOKEN = 'Token ausente ou inválido'
INSUFFICIENT_PERMISSION = 'Permissão insuficiente'


def _serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt=TOKEN_SALT)


def issue_token(user):
    return _serializer().dumps({'id': user.id})


def authenticate(authorization_header):
    """Devolve o usuário dono do token; 401 se ausente, adulterado, expirado ou de usuário inativo."""
    scheme, _, token = (authorization_header or '').partition(' ')
    if scheme.lower() != 'bearer' or not token:
        raise UnauthorizedError(INVALID_TOKEN)
    try:
        payload = _serializer().loads(token, max_age=current_app.config['TOKEN_MAX_AGE_SECONDS'])
    except BadSignature:  # inclui SignatureExpired
        raise UnauthorizedError(INVALID_TOKEN)
    user = User.get(payload.get('id'))
    if user is None or not user.active:
        raise UnauthorizedError(INVALID_TOKEN)
    return user


def authorize_account(authorization_header, account_id):
    """O próprio usuário ou um administrador."""
    author = authenticate(authorization_header)
    if author.id != account_id and not author.is_admin():
        raise ForbiddenError(INSUFFICIENT_PERMISSION)
    return author


def require_admin(author):
    if not author.is_admin():
        raise ForbiddenError(INSUFFICIENT_PERMISSION)
