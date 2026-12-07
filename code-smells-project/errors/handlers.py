"""Exceções de domínio e tratamento de erros centralizado."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)
CHAVE_ERRO = "erro"


class AppError(Exception):
    status = 500

    def __init__(self, mensagem, **extras):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.extras = extras


class ValidationError(AppError):
    status = 400


class UnauthorizedError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(erro):
        return jsonify({CHAVE_ERRO: erro.mensagem, **erro.extras}), erro.status

    @app.errorhandler(HTTPException)
    def _http_error(erro):
        return jsonify({CHAVE_ERRO: erro.description}), erro.code

    @app.errorhandler(Exception)
    def _inesperado(erro):
        logger.exception("Erro inesperado")
        return jsonify({CHAVE_ERRO: "Erro interno do servidor"}), 500
