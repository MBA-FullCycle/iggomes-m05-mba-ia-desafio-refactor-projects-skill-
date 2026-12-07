"""Casos de uso de produtos."""
import logging

from errors.handlers import NotFoundError, ValidationError
from models import produto_model
from models.database import get_db

logger = logging.getLogger(__name__)

PRODUTO_NAO_ENCONTRADO = "Produto não encontrado"


def _numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _validar(dados, regras_de_cadastro):
    """Validação única de produto.

    regras_de_cadastro=True aplica também as regras que só a criação aplicava
    (tamanho do nome e categoria), preservando o contrato do PUT.
    """
    if not dados or not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    if "nome" not in dados:
        raise ValidationError("Nome é obrigatório")
    if "preco" not in dados:
        raise ValidationError("Preço é obrigatório")
    if "estoque" not in dados:
        raise ValidationError("Estoque é obrigatório")

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    preco = dados["preco"]
    estoque = dados["estoque"]
    categoria = dados.get("categoria", produto_model.CATEGORIA_PADRAO)

    if not isinstance(nome, str):
        raise ValidationError("Nome deve ser texto")
    if not isinstance(descricao, str) or not isinstance(categoria, str):
        raise ValidationError("Descrição e categoria devem ser texto")
    if not _numero(preco):
        raise ValidationError("Preço deve ser numérico")
    if not _numero(estoque):
        raise ValidationError("Estoque deve ser numérico")
    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")

    if regras_de_cadastro:
        if len(nome) < produto_model.NOME_MIN:
            raise ValidationError("Nome muito curto")
        if len(nome) > produto_model.NOME_MAX:
            raise ValidationError("Nome muito longo")
        if categoria not in produto_model.CATEGORIAS_VALIDAS:
            raise ValidationError("Categoria inválida. Válidas: " + str(produto_model.CATEGORIAS_VALIDAS))

    return nome, descricao, preco, estoque, categoria


def listar():
    produtos = produto_model.listar(get_db())
    logger.debug("Listando %s produtos", len(produtos))
    return produtos


def obter(produto_id):
    produto = produto_model.obter(get_db(), produto_id)
    if produto is None:
        raise NotFoundError(PRODUTO_NAO_ENCONTRADO, sucesso=False)
    return produto


def criar(dados):
    campos = _validar(dados, regras_de_cadastro=True)
    produto_id = produto_model.criar(get_db(), *campos)
    logger.info("Produto criado: id=%s", produto_id)
    return produto_id


def atualizar(produto_id, dados):
    conexao = get_db()
    if produto_model.obter(conexao, produto_id) is None:
        raise NotFoundError(PRODUTO_NAO_ENCONTRADO)
    campos = _validar(dados, regras_de_cadastro=False)
    produto_model.atualizar(conexao, produto_id, *campos)


def excluir(produto_id):
    conexao = get_db()
    if produto_model.obter(conexao, produto_id) is None:
        raise NotFoundError(PRODUTO_NAO_ENCONTRADO)
    produto_model.excluir(conexao, produto_id)
    logger.info("Produto excluído: id=%s", produto_id)


def buscar(termo, categoria, preco_min, preco_max):
    try:
        preco_min = float(preco_min) if preco_min else preco_min
        preco_max = float(preco_max) if preco_max else preco_max
    except ValueError:
        raise ValidationError("Filtro de preço inválido")
    return produto_model.buscar(get_db(), termo, categoria, preco_min, preco_max)
