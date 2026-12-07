"""Ponto de entrada e raiz de composição da aplicação."""
import datetime
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import Settings
from database import init_db
from errors.handlers import register_error_handlers
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp


def create_app(settings=Settings):
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = settings.DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = settings.SECRET_KEY
    app.config['TOKEN_MAX_AGE_SECONDS'] = settings.TOKEN_MAX_AGE_SECONDS

    CORS(app)
    init_db(app)
    register_error_handlers(app)

    for blueprint in (task_bp, user_bp, report_bp, category_bp):
        app.register_blueprint(blueprint)

    @app.route('/health')
    def health():
        return {'status': 'ok', 'timestamp': str(datetime.datetime.now())}

    @app.route('/')
    def index():
        return {'message': 'Task Manager API', 'version': '1.0'}

    return app


logging.basicConfig(level=logging.DEBUG if Settings.DEBUG else logging.INFO)
app = create_app()

if __name__ == '__main__':
    app.run(debug=Settings.DEBUG, host=Settings.HOST, port=Settings.PORT)
