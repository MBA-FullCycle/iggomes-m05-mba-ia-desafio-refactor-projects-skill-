"""Casos de uso de categorias."""
import logging

from controllers.validation import is_optional_text, require_object
from errors.handlers import NotFoundError, ValidationError
from models.category import DEFAULT_COLOR, Category, is_valid_color
from models.task import Task

logger = logging.getLogger(__name__)

CATEGORY_NOT_FOUND = "Categoria não encontrada"


def _check_name(name):
    if not isinstance(name, str) or not name:
        raise ValidationError("Nome é obrigatório")


def _check_description(description):
    if not is_optional_text(description):
        raise ValidationError("Descrição inválida")


def _check_color(color):
    if color is not None and not is_valid_color(color):
        raise ValidationError("Cor inválida")


def _get_category_or_404(category_id):
    category = Category.get_by_id(category_id)
    if category is None:
        raise NotFoundError(CATEGORY_NOT_FOUND)
    return category


def list_categories():
    task_counts = Task.count_by_category()
    result = []
    for category in Category.list_all():
        data = category.to_dict()
        data["task_count"] = task_counts.get(category.id, 0)
        result.append(data)
    return result


def create_category(data):
    require_object(data)
    name = data.get("name")
    description = data.get("description", "")
    color = data.get("color", DEFAULT_COLOR)
    _check_name(name)
    _check_description(description)
    _check_color(color)

    category = Category(name=name, description=description, color=color)
    category.save()
    logger.info("Categoria criada: id=%s", category.id)
    return category.to_dict()


def update_category(category_id, data):
    category = _get_category_or_404(category_id)
    require_object(data, allow_empty=True)
    if "name" in data:
        _check_name(data["name"])
    if "description" in data:
        _check_description(data["description"])
    if "color" in data:
        _check_color(data["color"])

    for field in ("name", "description", "color"):
        if field in data:
            setattr(category, field, data[field])
    category.save()
    logger.info("Categoria atualizada: id=%s", category.id)
    return category.to_dict()


def delete_category(category_id):
    """Exclui a categoria; as tasks dela ficam sem categoria (category_id nulo)."""
    category = _get_category_or_404(category_id)
    category.delete()
    logger.info("Categoria deletada: id=%s", category_id)
    return {"message": "Categoria deletada"}
