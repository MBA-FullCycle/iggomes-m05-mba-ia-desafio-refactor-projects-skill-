"""Exceções de domínio e handler central de erros."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)

CHAVE_ERRO = "erro"  # a mesma chave que o projeto já usava

MENSAGENS_HTTP = {
    400: "Requisição inválida",
    404: "Recurso não encontrado",
    405: "Método não permitido",
    415: "Content-Type deve ser application/json",
}


class AppError(Exception):
    status = 500

    def __init__(self, mensagem, com_sucesso=False):
        super().__init__(mensagem)
        self.mensagem = mensagem
        # Alguns endpoints originais incluem "sucesso": false no corpo do erro.
        self.com_sucesso = com_sucesso

    def corpo(self):
        corpo = {CHAVE_ERRO: self.mensagem}
        if self.com_sucesso:
            corpo["sucesso"] = False
        return corpo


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
    def _erro_de_dominio(erro):
        return jsonify(erro.corpo()), erro.status

    @app.errorhandler(HTTPException)
    def _erro_http(erro):
        mensagem = MENSAGENS_HTTP.get(erro.code, erro.name)
        return jsonify({CHAVE_ERRO: mensagem}), erro.code

    @app.errorhandler(Exception)
    def _erro_inesperado(_erro):
        logger.exception("Erro inesperado")
        return jsonify({CHAVE_ERRO: "Erro interno do servidor"}), 500
