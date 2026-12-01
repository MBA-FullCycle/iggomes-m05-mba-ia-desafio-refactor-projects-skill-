"""Casos de uso de tasks: listagem, busca, CRUD e estatísticas."""
import logging
from datetime import datetime

from controllers.validation import is_integer, is_optional_text, parse_int_param, require_object
from database import utc_now
from errors.handlers import NotFoundError, ValidationError
from models.category import Category
from models.task import (
    DEFAULT_PRIORITY,
    DEFAULT_STATUS,
    DUE_DATE_FORMAT,
    MAX_PRIORITY,
    MAX_TITLE_LENGTH,
    MIN_PRIORITY,
    MIN_TITLE_LENGTH,
    STATUS_DONE,
    TASK_STATUSES,
    Task,
    completion_rate,
    join_tags,
)
from models.user import User

logger = logging.getLogger(__name__)

TASK_NOT_FOUND = "Task não encontrada"
USER_NOT_FOUND = "Usuário não encontrado"
CATEGORY_NOT_FOUND = "Categoria não encontrada"
INVALID_DATE_CREATE = "Formato de data inválido. Use YYYY-MM-DD"
INVALID_DATE_UPDATE = "Formato de data inválido"


# --- validação --------------------------------------------------------------

def _check_title(title):
    if not isinstance(title, str):
        raise ValidationError("Título deve ser um texto")
    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError("Título muito curto")
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError("Título muito longo")


def _check_description(description):
    if not is_optional_text(description):
        raise ValidationError("Descrição inválida")


def _check_status(status):
    if not Task.is_valid_status(status):
        raise ValidationError("Status inválido")


def _check_priority(priority):
    if not is_integer(priority) or not Task.is_valid_priority(priority):
        raise ValidationError(f"Prioridade deve ser entre {MIN_PRIORITY} e {MAX_PRIORITY}")


def _check_reference(model, entity_id, not_found_message):
    """Valida user_id/category_id: inteiro ou vazio; se informado, precisa existir."""
    if entity_id is None:
        return
    if not is_integer(entity_id):
        raise ValidationError("Identificador inválido")
    if entity_id and model.get_by_id(entity_id) is None:
        raise NotFoundError(not_found_message)


def _parse_due_date(value, error_message):
    try:
        return datetime.strptime(value, DUE_DATE_FORMAT)
    except (TypeError, ValueError):
        raise ValidationError(error_message) from None


def _check_tags(tags):
    valid = tags is None or isinstance(tags, str) or (
        isinstance(tags, list) and all(isinstance(tag, str) for tag in tags)
    )
    if not valid:
        raise ValidationError("Tags inválidas")


def _get_task_or_404(task_id):
    task = Task.get_by_id(task_id)
    if task is None:
        raise NotFoundError(TASK_NOT_FOUND)
    return task


# --- casos de uso -----------------------------------------------------------

def list_tasks():
    now = utc_now()
    result = []
    for task in Task.list_with_relations():
        data = task.to_dict()
        data["overdue"] = task.is_overdue(now)
        data["user_name"] = task.user.name if task.user else None
        data["category_name"] = task.category.name if task.category else None
        result.append(data)
    return result


def get_task(task_id):
    task = _get_task_or_404(task_id)
    data = task.to_dict()
    data["overdue"] = task.is_overdue()
    return data


def create_task(data):
    require_object(data)
    title = data.get("title")
    if not title:
        raise ValidationError("Título é obrigatório")
    _check_title(title)

    description = data.get("description", "")
    status = data.get("status", DEFAULT_STATUS)
    priority = data.get("priority", DEFAULT_PRIORITY)
    user_id = data.get("user_id")
    category_id = data.get("category_id")
    due_date = data.get("due_date")
    tags = data.get("tags")

    _check_description(description)
    _check_status(status)
    _check_priority(priority)
    _check_reference(User, user_id, USER_NOT_FOUND)
    _check_reference(Category, category_id, CATEGORY_NOT_FOUND)
    _check_tags(tags)

    task = Task(
        title=title,
        description=description,
        status=status,
        priority=priority,
        user_id=user_id,
        category_id=category_id,
    )
    if due_date:
        task.due_date = _parse_due_date(due_date, INVALID_DATE_CREATE)
    if tags:
        task.tags = join_tags(tags)

    task.save()
    logger.info("Task criada: id=%s", task.id)
    return task.to_dict()


def update_task(task_id, data):
    task = _get_task_or_404(task_id)
    require_object(data)

    changes = {}
    if "title" in data:
        _check_title(data["title"])
        changes["title"] = data["title"]
    if "description" in data:
        _check_description(data["description"])
        changes["description"] = data["description"]
    if "status" in data:
        _check_status(data["status"])
        changes["status"] = data["status"]
    if "priority" in data:
        _check_priority(data["priority"])
        changes["priority"] = data["priority"]
    if "user_id" in data:
        _check_reference(User, data["user_id"], USER_NOT_FOUND)
        changes["user_id"] = data["user_id"]
    if "category_id" in data:
        _check_reference(Category, data["category_id"], CATEGORY_NOT_FOUND)
        changes["category_id"] = data["category_id"]
    if "due_date" in data:
        due_date = data["due_date"]
        changes["due_date"] = _parse_due_date(due_date, INVALID_DATE_UPDATE) if due_date else None
    if "tags" in data:
        _check_tags(data["tags"])
        changes["tags"] = join_tags(data["tags"])

    for field, value in changes.items():
        setattr(task, field, value)
    task.updated_at = utc_now()
    task.save()
    logger.info("Task atualizada: id=%s", task.id)
    return task.to_dict()


def delete_task(task_id):
    task = _get_task_or_404(task_id)
    task.delete()
    logger.info("Task deletada: id=%s", task_id)
    return {"message": "Task deletada com sucesso"}


def search_tasks(text, status, priority, user_id):
    tasks = Task.search(
        text=text,
        status=status,
        priority=parse_int_param(priority, "priority"),
        user_id=parse_int_param(user_id, "user_id"),
    )
    return [task.to_dict() for task in tasks]


def count_tasks_by_status():
    """Contagem de tasks para cada status válido (0 quando não há nenhuma)."""
    by_status = Task.count_by_status()
    return {status: by_status.get(status, 0) for status in TASK_STATUSES}


def task_stats():
    total = Task.count_all()
    by_status = count_tasks_by_status()
    now = utc_now()
    overdue = sum(1 for task in Task.list_all() if task.is_overdue(now))
    return {
        "total": total,
        **by_status,
        "overdue": overdue,
        "completion_rate": completion_rate(by_status[STATUS_DONE], total),
    }
