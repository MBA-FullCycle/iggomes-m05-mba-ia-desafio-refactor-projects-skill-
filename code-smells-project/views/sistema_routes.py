"""Rotas HTTP de índice, health check e administração."""
from flask import Blueprint, jsonify

from controllers import sistema_controller

bp = Blueprint("sistema", __name__)


@bp.route("/", methods=["GET"])
def index():
    return jsonify(sistema_controller.indice())


@bp.route("/health", methods=["GET"])
def health_check():
    return jsonify(sistema_controller.health()), 200


@bp.route("/admin/reset-db", methods=["POST"])
def reset_database():
    sistema_controller.bloquear_operacao_administrativa("reset-db")


@bp.route("/admin/query", methods=["POST"])
def executar_query():
    sistema_controller.bloquear_operacao_administrativa("query")
