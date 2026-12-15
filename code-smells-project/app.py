"""Raiz de composição da API da Loja."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from errors.handlers import register_error_handlers
from models import database
from views import pedido_routes, produto_routes, sistema_routes, usuario_routes

logger = logging.getLogger(__name__)


def create_app(settings=Settings):
    logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL, logging.INFO))
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DATABASE_PATH"] = settings.DATABASE_PATH
    app.config["DEBUG"] = settings.DEBUG
    CORS(app)

    database.init_app(app)
    for modulo in (produto_routes, usuario_routes, pedido_routes, sistema_routes):
        app.register_blueprint(modulo.bp)
    register_error_handlers(app)
    return app


app = create_app()

if __name__ == "__main__":
    logger.info("Servidor iniciado em http://%s:%s", Settings.HOST, Settings.PORT)
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
