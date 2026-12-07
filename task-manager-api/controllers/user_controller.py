import logging

from controllers import auth_controller
from database import commit, db, utc_now
from errors.handlers import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
    ValidationError,
)
from models.task import Task
from models.user import DEFAULT_ROLE, MIN_PASSWORD_LENGTH, User

logger = logging.getLogger(__name__)

USER_NOT_FOUND = 'Usuário não encontrado'
INVALID_DATA = 'Dados inválidos'
INVALID_EMAIL = 'Email inválido'
EMAIL_TAKEN = 'Email já cadastrado'
INVALID_ROLE = 'Role inválido'
INVALID_CREDENTIALS = 'Credenciais inválidas'


def _get_or_404(user_id):
    user = User.get(user_id)
    if user is None:
        raise NotFoundError(USER_NOT_FOUND)
    return user


def list_users():
    task_counts = Task.counts_by_user()
    result = []
    for user in User.list_all():
        data = user.to_dict()
        data['task_count'] = task_counts.get(user.id, 0)
        result.append(data)
    return result


def get_user(user_id):
    data = _get_or_404(user_id).to_dict()
    data['tasks'] = [task.to_dict() for task in Task.list_by_user(user_id)]
    return data


def create_user(data):
    if not data:
        raise ValidationError(INVALID_DATA)

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', DEFAULT_ROLE)

    if not name:
        raise ValidationError('Nome é obrigatório')
    if not email:
        raise ValidationError('Email é obrigatório')
    if not password:
        raise ValidationError('Senha é obrigatória')
    if not User.is_valid_email(email):
        raise ValidationError(INVALID_EMAIL)
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError('Senha deve ter no mínimo 4 caracteres')
    if User.get_by_email(email):
        raise ConflictError(EMAIL_TAKEN)
    if not User.is_valid_role(role):
        raise ValidationError(INVALID_ROLE)
    # Cadastro público: nenhum privilégio pode ser atribuído por aqui (F-05).
    if role != DEFAULT_ROLE:
        raise ForbiddenError('Não é permitido atribuir este papel')

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    commit()
    logger.info('Usuário criado: id=%s', user.id)
    return user.to_dict()


def update_user(user_id, data, author):
    user = _get_or_404(user_id)
    if not data:
        raise ValidationError(INVALID_DATA)

    # Troca de papel ou de status só por administrador, mesmo na própria conta.
    if 'role' in data or 'active' in data:
        auth_controller.require_admin(author)

    if 'name' in data:
        user.name = data['name']
    if 'email' in data:
        if not User.is_valid_email(data['email']):
            raise ValidationError(INVALID_EMAIL)
        existing = User.get_by_email(data['email'])
        if existing and existing.id != user_id:
            raise ConflictError(EMAIL_TAKEN)
        user.email = data['email']
    if 'password' in data:
        if len(data['password']) < MIN_PASSWORD_LENGTH:
            raise ValidationError('Senha muito curta')
        user.set_password(data['password'])
    if 'role' in data:
        if not User.is_valid_role(data['role']):
            raise ValidationError(INVALID_ROLE)
        user.role = data['role']
    if 'active' in data:
        user.active = data['active']

    commit()
    logger.info('Usuário atualizado: id=%s por id=%s', user.id, author.id)
    return user.to_dict()


def delete_user(user_id, author):
    user = _get_or_404(user_id)
    # Exclui as tasks do usuário e o usuário na mesma transação.
    for task in Task.list_by_user(user_id):
        db.session.delete(task)
    db.session.delete(user)
    commit()
    logger.info('Usuário deletado: id=%s por id=%s', user_id, author.id)
    return {'message': 'Usuário deletado com sucesso'}


def get_user_tasks(user_id):
    _get_or_404(user_id)
    now = utc_now()
    result = []
    for task in Task.list_by_user(user_id):
        result.append({
            'id': task.id,
            'title': task.title,
            'description': task.description,
            'status': task.status,
            'priority': task.priority,
            'created_at': str(task.created_at),
            'due_date': str(task.due_date) if task.due_date else None,
            'overdue': task.is_overdue(now),
        })
    return result


def login(data):
    if not data:
        raise ValidationError(INVALID_DATA)

    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        raise ValidationError('Email e senha são obrigatórios')

    user = User.get_by_email(email)
    if user is None or not user.check_password(password):
        raise UnauthorizedError(INVALID_CREDENTIALS)
    if not user.active:
        raise ForbiddenError('Usuário inativo')

    return {
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': auth_controller.issue_token(user),
    }
