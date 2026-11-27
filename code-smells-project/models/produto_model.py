"""Acesso a dados de produtos.

As funções recebem a conexão e não fazem commit: a transação é aberta pelo
controller. A exclusão é lógica (ativo = 0) para não deixar itens de pedido
apontando para um produto inexistente.
"""

CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
CATEGORIA_PADRAO = "geral"
NOME_MIN_CARACTERES = 2
NOME_MAX_CARACTERES = 200

CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")

PRODUTOS_SEED = [
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
]


def serializar(row):
    return {campo: row[campo] for campo in CAMPOS}


def listar(conn):
    rows = conn.execute("""
        SELECT id, nome, descricao, preco, estoque, categoria, ativo, criado_em
        FROM produtos
        WHERE ativo = 1
        ORDER BY id
    """).fetchall()
    return [serializar(row) for row in rows]


def obter(conn, produto_id):
    row = conn.execute("""
        SELECT id, nome, descricao, preco, estoque, categoria, ativo, criado_em
        FROM produtos
        WHERE id = ? AND ativo = 1
    """, (produto_id,)).fetchone()
    return serializar(row) if row else None


def buscar(conn, termo=None, categoria=None, preco_min=None, preco_max=None):
    """Filtros ausentes (None) não restringem o resultado."""
    rows = conn.execute("""
        SELECT id, nome, descricao, preco, estoque, categoria, ativo, criado_em
        FROM produtos
        WHERE ativo = 1
          AND (:padrao IS NULL OR nome LIKE :padrao OR descricao LIKE :padrao)
          AND (:categoria IS NULL OR categoria = :categoria)
          AND (:preco_min IS NULL OR preco >= :preco_min)
          AND (:preco_max IS NULL OR preco <= :preco_max)
        ORDER BY id
    """, {
        "padrao": f"%{termo}%" if termo else None,
        "categoria": categoria,
        "preco_min": preco_min,
        "preco_max": preco_max,
    }).fetchall()
    return [serializar(row) for row in rows]


def criar(conn, nome, descricao, preco, estoque, categoria):
    cursor = conn.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    return cursor.lastrowid


def atualizar(conn, produto_id, nome, descricao, preco, estoque, categoria):
    conn.execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
        (nome, descricao, preco, estoque, categoria, produto_id),
    )


def desativar(conn, produto_id):
    conn.execute("UPDATE produtos SET ativo = 0 WHERE id = ?", (produto_id,))


def baixar_estoque(conn, produto_id, quantidade):
    """Baixa o estoque só se houver saldo; devolve False quando não havia."""
    cursor = conn.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND ativo = 1 AND estoque >= ?",
        (quantidade, produto_id, quantidade),
    )
    return cursor.rowcount == 1


def contar_ativos(conn):
    return conn.execute("SELECT COUNT(*) FROM produtos WHERE ativo = 1").fetchone()[0]


def contar_todos(conn):
    return conn.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]


def inserir_seed(conn):
    conn.executemany(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        PRODUTOS_SEED,
    )
