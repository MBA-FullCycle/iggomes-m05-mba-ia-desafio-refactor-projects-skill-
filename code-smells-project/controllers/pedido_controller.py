"""Casos de uso de pedidos."""
import logging

from errors.handlers import ValidationError
from models import pedido_model
from models.database import get_db

logger = logging.getLogger(__name__)


def _inteiro(valor):
    """Aceita inteiro ou texto só com dígitos (o original aceitava ambos); senão None."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor
    if isinstance(valor, str) and valor.isdigit():
        return int(valor)
    return None


def _validar_itens(itens):
    if not isinstance(itens, list):
        raise ValidationError("Itens devem ser uma lista")
    validados = []
    for item in itens:
        if not isinstance(item, dict):
            raise ValidationError("Item de pedido inválido")
        produto_id = _inteiro(item.get("produto_id"))
        quantidade = item.get("quantidade")
        if produto_id is None:
            raise ValidationError("produto_id inválido")
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade < 0:
            raise ValidationError("Quantidade deve ser um inteiro não negativo")
        validados.append((produto_id, quantidade))
    return validados


def criar(dados):
    if not dados or not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    usuario_id = _inteiro(usuario_id)
    if usuario_id is None:
        raise ValidationError("Usuario ID inválido")
    itens = _validar_itens(itens)

    conexao = get_db()
    total = 0
    itens_com_preco = []
    for produto_id, quantidade in itens:
        produto = pedido_model.obter_produto_para_pedido(conexao, produto_id)
        if produto is None:
            raise ValidationError("Produto " + str(produto_id) + " não encontrado", sucesso=False)
        if produto["estoque"] < quantidade:
            raise ValidationError("Estoque insuficiente para " + produto["nome"], sucesso=False)
        total = total + (produto["preco"] * quantidade)
        itens_com_preco.append((produto_id, quantidade, produto["preco"]))

    pedido_id = pedido_model.registrar(conexao, usuario_id, total, itens_com_preco)
    _notificar_pedido_criado(pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def _notificar_pedido_criado(pedido_id, usuario_id):
    logger.info("Notificações (e-mail, SMS, push) de pedido criado: pedido_id=%s usuario_id=%s", pedido_id, usuario_id)


def listar_por_usuario(usuario_id):
    return pedido_model.listar_por_usuario(get_db(), usuario_id)


def listar():
    return pedido_model.listar(get_db())


def atualizar_status(pedido_id, dados):
    novo_status = dados.get("status", "") if isinstance(dados, dict) else ""
    if novo_status not in pedido_model.STATUS_VALIDOS:
        raise ValidationError("Status inválido")
    pedido_model.atualizar_status(get_db(), pedido_id, novo_status)
    if novo_status == pedido_model.STATUS_APROVADO:
        logger.info("Pedido %s aprovado: preparar envio", pedido_id)
    elif novo_status == pedido_model.STATUS_CANCELADO:
        logger.info("Pedido %s cancelado: devolver estoque", pedido_id)
