"""Ponto de entrada: composição da aplicação (create_app) e execução do servidor."""
import logging

from flask import Flask
from flask_cors import CORS

import models  # noqa: F401  (registra os models antes de criar as tabelas)
from config.settings import Settings
from database import db
from errors.handlers import register_error_handlers
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.system_routes import system_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp

BLUEPRINTS = (system_bp, task_bp, user_bp, category_bp, report_bp)


def create_app(settings=Settings):
    logging.basicConfig(level=logging.DEBUG if settings.DEBUG else logging.INFO)

    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = settings.SQLALCHEMY_DATABASE_URI
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = settings.SQLALCHEMY_TRACK_MODIFICATIONS

    CORS(app)
    db.init_app(app)
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
    register_error_handlers(app)

    with app.app_context():
        db.create_all()
    return app


# Mantido no nível do módulo para `flask --app app run` e para o seed.py.
app = create_app()

if __name__ == "__main__":
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
