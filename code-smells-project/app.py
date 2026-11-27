"""Ponto de entrada: compõe configuração, banco, rotas e tratamento de erros."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from errors.handlers import register_error_handlers
from models import database
from views import pedido_routes, produto_routes, relatorio_routes, sistema_routes, usuario_routes

logger = logging.getLogger(__name__)

BLUEPRINTS = (
    sistema_routes.bp,
    produto_routes.bp,
    usuario_routes.bp,
    pedido_routes.bp,
    relatorio_routes.bp,
)


def create_app(settings=Settings):
    logging.basicConfig(level=logging.DEBUG if settings.DEBUG else logging.INFO)

    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=settings.SECRET_KEY,
        DEBUG=settings.DEBUG,
        DATABASE_PATH=settings.DATABASE_PATH,
        AMBIENTE=settings.AMBIENTE,
        VERSAO_API=settings.VERSAO_API,
    )
    CORS(app)
    register_error_handlers(app)
    database.init_app(app)
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
    return app


app = create_app()

if __name__ == "__main__":
    logger.info("Servidor iniciado em http://localhost:%s", Settings.PORT)
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
