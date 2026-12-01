"""Instância do ORM e utilidades de persistência compartilhadas pelos models."""
from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import SQLAlchemyError

db = SQLAlchemy()


def utc_now():
    """UTC sem fuso: o mesmo tipo de valor que datetime.utcnow() devolvia."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def commit_session():
    """Confirma a transação atual; em caso de erro desfaz tudo e propaga a exceção."""
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        raise


class PersistenceMixin:
    """Operações de persistência comuns aos models."""

    @classmethod
    def get_by_id(cls, entity_id):
        return db.session.get(cls, entity_id)

    @classmethod
    def list_all(cls):
        return db.session.scalars(db.select(cls).order_by(cls.id)).all()

    @classmethod
    def count_all(cls):
        return db.session.scalar(db.select(db.func.count()).select_from(cls))

    def save(self):
        db.session.add(self)
        commit_session()
        return self

    def mark_for_deletion(self):
        """Inclui a exclusão na transação atual, sem confirmar."""
        db.session.delete(self)

    def delete(self):
        self.mark_for_deletion()
        commit_session()
