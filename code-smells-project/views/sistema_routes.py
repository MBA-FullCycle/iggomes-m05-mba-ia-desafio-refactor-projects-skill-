"""Rotas HTTP de sistema: índice, health check e administração (bloqueada)."""
from flask import Blueprint, current_app, jsonify

from controllers import sistema_controller

bp = Blueprint("sistema", __name__)


@bp.route("/", methods=["GET"])
def index():
    return jsonify(sistema_controller.indice(current_app.config["VERSAO_API"]))


@bp.route("/health", methods=["GET"])
def health_check():
    return jsonify(sistema_controller.health(current_app.config)), 200


@bp.route("/admin/reset-db", methods=["POST"])
def reset_database():
    sistema_controller.bloquear_operacao_administrativa("reset-db")


@bp.route("/admin/query", methods=["POST"])
def executar_query():
    sistema_controller.bloquear_operacao_administrativa("query")
