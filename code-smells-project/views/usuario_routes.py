"""Rotas HTTP de usuários e login."""
from flask import Blueprint, jsonify, request

from controllers import usuario_controller

bp = Blueprint("usuarios", __name__)


@bp.route("/usuarios", methods=["GET"])
def listar_usuarios():
    return jsonify({"dados": usuario_controller.listar(), "sucesso": True}), 200


@bp.route("/usuarios/<int:id>", methods=["GET"])
def buscar_usuario(id):
    return jsonify({"dados": usuario_controller.obter(id), "sucesso": True}), 200


@bp.route("/usuarios", methods=["POST"])
def criar_usuario():
    usuario_id = usuario_controller.criar(request.get_json(silent=True))
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


@bp.route("/login", methods=["POST"])
def login():
    usuario = usuario_controller.login(request.get_json(silent=True))
    return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
