"""Casos de uso de pedidos: criação transacional, listagem e status."""
import logging

from errors.handlers import NotFoundError, ValidationError
from models import pedido_model, produto_model
from models.database import get_db

logger = logging.getLogger(__name__)


def _inteiro(valor, mensagem):
    """Aceita inteiro ou texto só com dígitos (formato aceito pela versão original)."""
    if isinstance(valor, bool):
        raise ValidationError(mensagem)
    if isinstance(valor, int):
        return valor
    if isinstance(valor, str) and valor.strip().isdigit():
        return int(valor)
    raise ValidationError(mensagem)


def validar_pedido(dados):
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    usuario_id = _inteiro(usuario_id, "Usuario ID inválido")
    if not isinstance(itens, list):
        raise ValidationError("Itens do pedido devem ser uma lista")

    itens_validos = []
    for item in itens:
        if not isinstance(item, dict) or "produto_id" not in item or "quantidade" not in item:
            raise ValidationError("Cada item deve ter produto_id e quantidade")
        produto_id = _inteiro(item["produto_id"], "produto_id inválido")
        quantidade = item["quantidade"]
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade < 1:
            raise ValidationError("Quantidade deve ser um inteiro positivo")
        itens_validos.append({"produto_id": produto_id, "quantidade": quantidade})
    return usuario_id, itens_validos


def criar(dados):
    usuario_id, itens = validar_pedido(dados)
    conn = get_db()
    with conn:  # commit no fim; rollback automático em qualquer exceção
        produtos = {}
        total = 0
        for item in itens:
            produto = produto_model.obter(conn, item["produto_id"])
            if produto is None:
                raise ValidationError(f"Produto {item['produto_id']} não encontrado", com_sucesso=True)
            if produto["estoque"] < item["quantidade"]:
                raise ValidationError("Estoque insuficiente para " + produto["nome"], com_sucesso=True)
            total += produto["preco"] * item["quantidade"]
            produtos[item["produto_id"]] = produto

        pedido_id = pedido_model.inserir(conn, usuario_id, total)
        for item in itens:
            produto = produtos[item["produto_id"]]
            pedido_model.inserir_item(conn, pedido_id, produto["id"], item["quantidade"], produto["preco"])
            if not produto_model.baixar_estoque(conn, produto["id"], item["quantidade"]):
                raise ValidationError("Estoque insuficiente para " + produto["nome"], com_sucesso=True)

    logger.info("Notificação (email, SMS, push): pedido %s criado para usuario %s", pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def listar_todos():
    return pedido_model.listar(get_db())


def listar_por_usuario(usuario_id):
    return pedido_model.listar(get_db(), usuario_id=usuario_id)


def atualizar_status(pedido_id, dados):
    if not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    novo_status = dados.get("status", "")
    if novo_status not in pedido_model.STATUS_VALIDOS:
        raise ValidationError("Status inválido")

    conn = get_db()
    with conn:
        if not pedido_model.atualizar_status(conn, pedido_id, novo_status):
            raise NotFoundError("Pedido não encontrado")

    if novo_status == pedido_model.STATUS_APROVADO:
        logger.info("Notificação: pedido %s aprovado, preparar envio", pedido_id)
    elif novo_status == pedido_model.STATUS_CANCELADO:
        logger.info("Notificação: pedido %s cancelado", pedido_id)
