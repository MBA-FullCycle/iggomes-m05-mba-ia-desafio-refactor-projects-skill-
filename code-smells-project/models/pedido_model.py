"""Acesso a dados de pedidos e itens de pedido.

As funções recebem a conexão e não fazem commit: a transação é aberta pelo
controller.
"""

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_ENVIADO = "enviado"
STATUS_ENTREGUE = "entregue"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = (STATUS_PENDENTE, STATUS_APROVADO, STATUS_ENVIADO, STATUS_ENTREGUE, STATUS_CANCELADO)

PRODUTO_DESCONHECIDO = "Desconhecido"

CAMPOS = ("id", "usuario_id", "status", "total", "criado_em")


def serializar(row, itens):
    pedido = {campo: row[campo] for campo in CAMPOS}
    pedido["itens"] = itens
    return pedido


def _serializar_item(row):
    return {
        "produto_id": row["produto_id"],
        "produto_nome": row["produto_nome"] if row["produto_encontrado"] is not None else PRODUTO_DESCONHECIDO,
        "quantidade": row["quantidade"],
        "preco_unitario": row["preco_unitario"],
    }


def listar(conn, usuario_id=None):
    """Lista pedidos (todos ou de um usuário) com os itens, em duas consultas."""
    filtro = {"usuario_id": usuario_id}
    pedidos = conn.execute("""
        SELECT id, usuario_id, status, total, criado_em
        FROM pedidos
        WHERE (:usuario_id IS NULL OR usuario_id = :usuario_id)
        ORDER BY id
    """, filtro).fetchall()
    itens = conn.execute("""
        SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario,
               p.id AS produto_encontrado, p.nome AS produto_nome
        FROM itens_pedido i
        JOIN pedidos pe ON pe.id = i.pedido_id
        LEFT JOIN produtos p ON p.id = i.produto_id
        WHERE (:usuario_id IS NULL OR pe.usuario_id = :usuario_id)
        ORDER BY i.id
    """, filtro).fetchall()

    itens_por_pedido = {}
    for item in itens:
        itens_por_pedido.setdefault(item["pedido_id"], []).append(_serializar_item(item))
    return [serializar(pedido, itens_por_pedido.get(pedido["id"], [])) for pedido in pedidos]


def inserir(conn, usuario_id, total):
    cursor = conn.execute(
        "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
        (usuario_id, STATUS_PENDENTE, total),
    )
    return cursor.lastrowid


def inserir_item(conn, pedido_id, produto_id, quantidade, preco_unitario):
    conn.execute(
        "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
        (pedido_id, produto_id, quantidade, preco_unitario),
    )


def atualizar_status(conn, pedido_id, status):
    """Devolve False quando o pedido não existe."""
    cursor = conn.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))
    return cursor.rowcount == 1


def contar(conn):
    return conn.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]


def estatisticas_vendas(conn):
    row = conn.execute("""
        SELECT COUNT(*) AS total_pedidos,
               COALESCE(SUM(total), 0) AS faturamento,
               COALESCE(SUM(CASE WHEN status = :pendente THEN 1 ELSE 0 END), 0) AS pendentes,
               COALESCE(SUM(CASE WHEN status = :aprovado THEN 1 ELSE 0 END), 0) AS aprovados,
               COALESCE(SUM(CASE WHEN status = :cancelado THEN 1 ELSE 0 END), 0) AS cancelados
        FROM pedidos
    """, {"pendente": STATUS_PENDENTE, "aprovado": STATUS_APROVADO, "cancelado": STATUS_CANCELADO}).fetchone()
    return dict(row)
