from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def utc_now():
    """UTC sem fuso: o mesmo tipo de valor que datetime.utcnow() devolvia."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def commit():
    """Confirma a transação da sessão; em falha desfaz tudo e propaga o erro ao handler central."""
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


def init_db(app):
    db.init_app(app)
    with app.app_context():
        import models  # noqa: F401  registra os models antes de criar as tabelas
        db.create_all()
