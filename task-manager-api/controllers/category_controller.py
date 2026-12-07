import logging

from database import commit, db
from errors.handlers import NotFoundError, ValidationError
from models.category import DEFAULT_COLOR, Category
from models.task import Task

logger = logging.getLogger(__name__)

CATEGORY_NOT_FOUND = 'Categoria não encontrada'


def _get_or_404(category_id):
    category = Category.get(category_id)
    if category is None:
        raise NotFoundError(CATEGORY_NOT_FOUND)
    return category


def list_categories():
    task_counts = Task.counts_by_category()
    result = []
    for category in Category.list_all():
        data = category.to_dict()
        data['task_count'] = task_counts.get(category.id, 0)
        result.append(data)
    return result


def create_category(data):
    if not data:
        raise ValidationError('Dados inválidos')
    name = data.get('name')
    if not name:
        raise ValidationError('Nome é obrigatório')

    category = Category(
        name=name,
        description=data.get('description', ''),
        color=data.get('color', DEFAULT_COLOR),
    )
    db.session.add(category)
    commit()
    logger.info('Categoria criada: id=%s', category.id)
    return category.to_dict()


def update_category(category_id, data):
    category = _get_or_404(category_id)
    for field in ('name', 'description', 'color'):
        if field in data:
            setattr(category, field, data[field])
    commit()
    return category.to_dict()


def delete_category(category_id):
    category = _get_or_404(category_id)
    # Desassocia as tasks na mesma transação para não deixar category_id órfão (F-09).
    Task.detach_category(category_id)
    db.session.delete(category)
    commit()
    logger.info('Categoria deletada: id=%s', category_id)
    return {'message': 'Categoria deletada'}
