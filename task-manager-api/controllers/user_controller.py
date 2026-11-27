"""Casos de uso de usuários: CRUD, tasks do usuário e login."""
import logging

from controllers.validation import require_object
from database import commit_session, utc_now
from errors.handlers import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
    ValidationError,
)
from models.task import Task
from models.user import DEFAULT_ROLE, MIN_PASSWORD_LENGTH, USER_ROLES, User, is_valid_email

logger = logging.getLogger(__name__)

USER_NOT_FOUND = "Usuário não encontrado"
INVALID_CREDENTIALS = "Credenciais inválidas"
ROLE_FORBIDDEN = "Não é permitido atribuir este papel"

# Achado F-05 (não corrigido): o "token" continua sendo um marcador previsível,
# sem assinatura. Corrigir exige criar autenticação, fora do escopo da refatoração.
PLACEHOLDER_TOKEN_PREFIX = "fake-jwt-token-"


# --- validação --------------------------------------------------------------

def _check_name(name):
    if not isinstance(name, str) or not name:
        raise ValidationError("Nome é obrigatório")


def _check_email(email):
    if not is_valid_email(email):
        raise ValidationError("Email inválido")


def _check_email_available(email, current_user_id=None):
    existing = User.find_by_email(email)
    if existing and existing.id != current_user_id:
        raise ConflictError("Email já cadastrado")


def _check_password(password, too_short_message):
    if not isinstance(password, str):
        raise ValidationError("Senha inválida")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(too_short_message)


def _check_role(role, current_role=None):
    """Papel precisa ser válido; endpoint público não concede papel privilegiado."""
    if role not in USER_ROLES:
        raise ValidationError("Role inválido")
    if role != DEFAULT_ROLE and role != current_role:
        raise ForbiddenError(ROLE_FORBIDDEN)


def _get_user_or_404(user_id):
    user = User.get_by_id(user_id)
    if user is None:
        raise NotFoundError(USER_NOT_FOUND)
    return user


# --- casos de uso -----------------------------------------------------------

def list_users():
    task_counts = Task.count_by_user()
    result = []
    for user in User.list_all():
        data = user.to_dict()
        data["task_count"] = task_counts.get(user.id, 0)
        result.append(data)
    return result


def get_user(user_id):
    user = _get_user_or_404(user_id)
    data = user.to_dict()
    data["tasks"] = [task.to_dict() for task in Task.list_by_user(user_id)]
    return data


def create_user(data):
    require_object(data)
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", DEFAULT_ROLE)

    if not name:
        raise ValidationError("Nome é obrigatório")
    if not email:
        raise ValidationError("Email é obrigatório")
    if not password:
        raise ValidationError("Senha é obrigatória")
    _check_name(name)
    _check_email(email)
    _check_password(password, f"Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres")
    _check_email_available(email)
    _check_role(role)

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    user.save()
    logger.info("Usuário criado: id=%s", user.id)
    return user.to_dict()


def update_user(user_id, data):
    user = _get_user_or_404(user_id)
    require_object(data)

    if "name" in data:
        _check_name(data["name"])
    if "email" in data:
        _check_email(data["email"])
        _check_email_available(data["email"], current_user_id=user_id)
    if "password" in data:
        _check_password(data["password"], "Senha muito curta")
    if "role" in data:
        _check_role(data["role"], current_role=user.role)
    if "active" in data and not isinstance(data["active"], bool):
        raise ValidationError("Campo active inválido")

    for field in ("name", "email", "role", "active"):
        if field in data:
            setattr(user, field, data[field])
    if "password" in data:
        user.set_password(data["password"])

    user.save()
    logger.info("Usuário atualizado: id=%s", user.id)
    return user.to_dict()


def delete_user(user_id):
    """Exclui o usuário e, na mesma transação, todas as tasks atribuídas a ele."""
    user = _get_user_or_404(user_id)
    for task in Task.list_by_user(user_id):
        task.mark_for_deletion()
    user.mark_for_deletion()
    commit_session()
    logger.info("Usuário deletado com suas tasks: id=%s", user_id)
    return {"message": "Usuário deletado com sucesso"}


def list_user_tasks(user_id):
    _get_user_or_404(user_id)
    now = utc_now()
    return [task.to_summary_dict(now) for task in Task.list_by_user(user_id)]


def login(data):
    require_object(data)
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        raise ValidationError("Email e senha são obrigatórios")
    if not isinstance(email, str) or not isinstance(password, str):
        raise ValidationError("Email e senha são obrigatórios")

    user = User.find_by_email(email)
    if user is None or not user.check_password(password):
        raise UnauthorizedError(INVALID_CREDENTIALS)
    if not user.active:
        raise ForbiddenError("Usuário inativo")

    return {
        "message": "Login realizado com sucesso",
        "user": user.to_dict(),
        "token": PLACEHOLDER_TOKEN_PREFIX + str(user.id),
    }
