"""Exceções de domínio e handler central de erros."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)
ERROR_KEY = "error"  # mesma chave que o projeto já usava


class AppError(Exception):
    status = 500

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class ValidationError(AppError):
    status = 400


class UnauthorizedError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404


class ConflictError(AppError):
    status = 409


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(error):
        return jsonify({ERROR_KEY: error.message}), error.status

    @app.errorhandler(HTTPException)
    def _http_error(error):
        return jsonify({ERROR_KEY: error.description}), error.code

    @app.errorhandler(Exception)
    def _unexpected(error):
        logger.exception("Erro inesperado")
        return jsonify({ERROR_KEY: "Erro interno do servidor"}), 500
