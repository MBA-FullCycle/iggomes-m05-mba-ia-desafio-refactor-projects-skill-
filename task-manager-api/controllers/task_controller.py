import logging
from datetime import datetime

from database import commit, db, utc_now
from errors.handlers import NotFoundError, ValidationError
from models.category import Category
from models.task import (
    DEFAULT_PRIORITY,
    DUE_DATE_FORMAT,
    MAX_TITLE_LENGTH,
    MIN_TITLE_LENGTH,
    STATUS_CANCELLED,
    STATUS_DONE,
    STATUS_IN_PROGRESS,
    STATUS_PENDING,
    Task,
)
from models.user import User

logger = logging.getLogger(__name__)

TASK_NOT_FOUND = 'Task não encontrada'
INVALID_DATA = 'Dados inválidos'


def _get_or_404(task_id):
    task = Task.get(task_id)
    if task is None:
        raise NotFoundError(TASK_NOT_FOUND)
    return task


def _check_title(title):
    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')


def _check_status(status):
    if not Task.is_valid_status(status):
        raise ValidationError('Status inválido')


def _check_priority(priority):
    if not Task.is_valid_priority(priority):
        raise ValidationError('Prioridade deve ser entre 1 e 5')


def _check_user_exists(user_id):
    if User.get(user_id) is None:
        raise NotFoundError('Usuário não encontrado')


def _check_category_exists(category_id):
    if Category.get(category_id) is None:
        raise NotFoundError('Categoria não encontrada')


def _parse_due_date(value, error_message):
    try:
        return datetime.strptime(value, DUE_DATE_FORMAT)
    except (TypeError, ValueError):
        raise ValidationError(error_message)


def _with_overdue(task, now=None):
    data = task.to_dict()
    data['overdue'] = task.is_overdue(now)
    return data


def list_tasks():
    now = utc_now()
    result = []
    for task in Task.list_with_relations():
        data = _with_overdue(task, now)
        data['user_name'] = task.user.name if task.user else None
        data['category_name'] = task.category.name if task.category else None
        result.append(data)
    return result


def get_task(task_id):
    return _with_overdue(_get_or_404(task_id))


def create_task(data):
    if not data:
        raise ValidationError(INVALID_DATA)

    title = data.get('title')
    if not title:
        raise ValidationError('Título é obrigatório')
    _check_title(title)

    status = data.get('status', STATUS_PENDING)
    priority = data.get('priority', DEFAULT_PRIORITY)
    user_id = data.get('user_id')
    category_id = data.get('category_id')
    due_date = data.get('due_date')
    tags = data.get('tags')

    _check_status(status)
    _check_priority(priority)
    if user_id:
        _check_user_exists(user_id)
    if category_id:
        _check_category_exists(category_id)

    task = Task(
        title=title,
        description=data.get('description', ''),
        status=status,
        priority=priority,
        user_id=user_id,
        category_id=category_id,
    )
    if due_date:
        task.due_date = _parse_due_date(due_date, 'Formato de data inválido. Use YYYY-MM-DD')
    if tags:
        task.set_tags(tags)

    db.session.add(task)
    commit()
    logger.info('Task criada: id=%s', task.id)
    return task.to_dict()


def update_task(task_id, data):
    task = _get_or_404(task_id)
    if not data:
        raise ValidationError(INVALID_DATA)

    if 'title' in data:
        _check_title(data['title'])
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'status' in data:
        _check_status(data['status'])
        task.status = data['status']
    if 'priority' in data:
        _check_priority(data['priority'])
        task.priority = data['priority']
    if 'user_id' in data:
        if data['user_id']:
            _check_user_exists(data['user_id'])
        task.user_id = data['user_id']
    if 'category_id' in data:
        if data['category_id']:
            _check_category_exists(data['category_id'])
        task.category_id = data['category_id']
    if 'due_date' in data:
        due_date = data['due_date']
        task.due_date = _parse_due_date(due_date, 'Formato de data inválido') if due_date else None
    if 'tags' in data:
        task.set_tags(data['tags'])

    task.updated_at = utc_now()
    commit()
    logger.info('Task atualizada: id=%s', task.id)
    return task.to_dict()


def delete_task(task_id):
    task = _get_or_404(task_id)
    db.session.delete(task)
    commit()
    logger.info('Task deletada: id=%s', task_id)
    return {'message': 'Task deletada com sucesso'}


def search_tasks(text, status, priority, user_id):
    tasks = Task.search(
        text=text or None,
        status=status or None,
        priority=int(priority) if priority else None,
        user_id=int(user_id) if user_id else None,
    )
    return [task.to_dict() for task in tasks]


def task_stats():
    by_status = Task.counts_by_status()
    total = Task.count()
    done = by_status.get(STATUS_DONE, 0)
    now = utc_now()
    overdue = sum(1 for task in Task.list_all() if task.is_overdue(now))
    return {
        'total': total,
        'pending': by_status.get(STATUS_PENDING, 0),
        'in_progress': by_status.get(STATUS_IN_PROGRESS, 0),
        'done': done,
        'cancelled': by_status.get(STATUS_CANCELLED, 0),
        'overdue': overdue,
        'completion_rate': completion_rate(done, total),
    }


def completion_rate(done, total):
    return round((done / total) * 100, 2) if total > 0 else 0
