"""Conexão SQLite por requisição, criação do esquema e seed."""
import sqlite3

from flask import current_app, g

from models import produto_model, usuario_model

ESQUEMA = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        descricao TEXT,
        preco REAL,
        estoque INTEGER,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        email TEXT,
        senha TEXT,
        tipo TEXT DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER,
        status TEXT DEFAULT 'pendente',
        total REAL,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER,
        produto_id INTEGER,
        quantidade INTEGER,
        preco_unitario REAL
    )
    """,
)


def conectar(caminho):
    conn = sqlite3.connect(caminho)
    conn.row_factory = sqlite3.Row
    return conn


def get_db():
    """Conexão da requisição atual, aberta sob demanda e fechada no teardown."""
    if "db" not in g:
        g.db = conectar(current_app.config["DATABASE_PATH"])
    return g.db


def close_db(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def inicializar(conn):
    """Cria as tabelas e, com o catálogo vazio, insere os dados de exemplo."""
    with conn:
        for ddl in ESQUEMA:
            conn.execute(ddl)
    if produto_model.contar_todos(conn) == 0:
        with conn:
            produto_model.inserir_seed(conn)
            usuario_model.inserir_seed(conn)
    with conn:
        usuario_model.migrar_senhas_texto_puro(conn)


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        inicializar(get_db())
