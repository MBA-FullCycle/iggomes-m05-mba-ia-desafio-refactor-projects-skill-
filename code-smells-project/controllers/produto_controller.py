"""Casos de uso de produtos: validação, regras e transações."""
import logging

from errors.handlers import NotFoundError, ValidationError
from models import produto_model
from models.database import get_db

logger = logging.getLogger(__name__)


def _eh_numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def validar_produto(dados, validar_nome_e_categoria=True):
    """Valida o corpo de criação/atualização e devolve os campos normalizados.

    A atualização original não checava tamanho do nome nem categoria; para
    preservar o contrato HTTP, ela passa validar_nome_e_categoria=False.
    """
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    for campo, mensagem in (
        ("nome", "Nome é obrigatório"),
        ("preco", "Preço é obrigatório"),
        ("estoque", "Estoque é obrigatório"),
    ):
        if campo not in dados:
            raise ValidationError(mensagem)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", produto_model.CATEGORIA_PADRAO)

    if not isinstance(nome, str):
        raise ValidationError("Nome deve ser texto")
    if not isinstance(descricao, str):
        raise ValidationError("Descrição deve ser texto")
    if not _eh_numero(preco):
        raise ValidationError("Preço deve ser numérico")
    if not _eh_numero(estoque):
        raise ValidationError("Estoque deve ser numérico")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if validar_nome_e_categoria:
        if len(nome) < produto_model.NOME_MIN_CARACTERES:
            raise ValidationError("Nome muito curto")
        if len(nome) > produto_model.NOME_MAX_CARACTERES:
            raise ValidationError("Nome muito longo")
        if categoria not in produto_model.CATEGORIAS_VALIDAS:
            raise ValidationError("Categoria inválida. Válidas: " + str(produto_model.CATEGORIAS_VALIDAS))

    return {"nome": nome, "descricao": descricao, "preco": preco, "estoque": estoque, "categoria": categoria}


def _filtro_preco(valor, parametro):
    """Converte o filtro de preço; vazio ou zero não filtra, como na versão original."""
    if not valor:
        return None
    try:
        preco = float(valor)
    except ValueError:
        raise ValidationError(f"Parâmetro {parametro} inválido") from None
    return preco or None


def _exigir_produto(conn, produto_id, com_sucesso=False):
    produto = produto_model.obter(conn, produto_id)
    if produto is None:
        raise NotFoundError("Produto não encontrado", com_sucesso=com_sucesso)
    return produto


def listar():
    produtos = produto_model.listar(get_db())
    logger.debug("Listando %s produtos", len(produtos))
    return produtos


def obter(produto_id):
    return _exigir_produto(get_db(), produto_id, com_sucesso=True)


def buscar(termo, categoria, preco_min, preco_max):
    return produto_model.buscar(
        get_db(),
        termo=termo or None,
        categoria=categoria or None,
        preco_min=_filtro_preco(preco_min, "preco_min"),
        preco_max=_filtro_preco(preco_max, "preco_max"),
    )


def criar(dados):
    produto = validar_produto(dados)
    conn = get_db()
    with conn:
        produto_id = produto_model.criar(conn, **produto)
    logger.info("Produto criado: id=%s", produto_id)
    return produto_id


def atualizar(produto_id, dados):
    conn = get_db()
    _exigir_produto(conn, produto_id)
    produto = validar_produto(dados, validar_nome_e_categoria=False)
    with conn:
        produto_model.atualizar(conn, produto_id, **produto)
    logger.info("Produto atualizado: id=%s", produto_id)


def deletar(produto_id):
    conn = get_db()
    _exigir_produto(conn, produto_id)
    with conn:
        produto_model.desativar(conn, produto_id)
    logger.info("Produto deletado: id=%s", produto_id)
