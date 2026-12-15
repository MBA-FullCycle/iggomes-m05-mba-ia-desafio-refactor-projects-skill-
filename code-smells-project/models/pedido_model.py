"""Acesso a dados de pedidos e itens de pedido."""
STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_ENVIADO = "enviado"
STATUS_ENTREGUE = "entregue"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = [STATUS_PENDENTE, STATUS_APROVADO, STATUS_ENVIADO, STATUS_ENTREGUE, STATUS_CANCELADO]

PRODUTO_DESCONHECIDO = "Desconhecido"


def obter_produto_para_pedido(conexao, produto_id):
    return conexao.execute(
        "SELECT id, nome, preco, estoque FROM produtos WHERE id = ?", (produto_id,)
    ).fetchone()


def registrar(conexao, usuario_id, total, itens_com_preco):
    """Grava pedido, itens e baixa de estoque numa única transação.

    itens_com_preco: lista de (produto_id, quantidade, preco_unitario).
    """
    with conexao:  # commit no fim; rollback automático em caso de exceção
        cursor = conexao.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, STATUS_PENDENTE, total),
        )
        pedido_id = cursor.lastrowid
        for produto_id, quantidade, preco_unitario in itens_com_preco:
            conexao.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, produto_id, quantidade, preco_unitario),
            )
            conexao.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (quantidade, produto_id),
            )
    return pedido_id


def _montar_pedidos(conexao, linhas_pedidos):
    """Monta pedidos com itens usando uma única consulta de itens (sem N+1)."""
    pedidos = []
    por_id = {}
    for linha in linhas_pedidos:
        pedido = {
            "id": linha["id"],
            "usuario_id": linha["usuario_id"],
            "status": linha["status"],
            "total": linha["total"],
            "criado_em": linha["criado_em"],
            "itens": [],
        }
        pedidos.append(pedido)
        por_id[linha["id"]] = pedido
    if not por_id:
        return pedidos
    marcadores = ",".join("?" * len(por_id))
    itens = conexao.execute(
        "SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario, p.nome AS produto_nome "
        "FROM itens_pedido ip LEFT JOIN produtos p ON p.id = ip.produto_id "
        f"WHERE ip.pedido_id IN ({marcadores}) ORDER BY ip.id",
        list(por_id),
    ).fetchall()
    for item in itens:
        por_id[item["pedido_id"]]["itens"].append({
            "produto_id": item["produto_id"],
            "produto_nome": item["produto_nome"] if item["produto_nome"] is not None else PRODUTO_DESCONHECIDO,
            "quantidade": item["quantidade"],
            "preco_unitario": item["preco_unitario"],
        })
    return pedidos


def listar_por_usuario(conexao, usuario_id):
    linhas = conexao.execute(
        "SELECT id, usuario_id, status, total, criado_em FROM pedidos WHERE usuario_id = ? ORDER BY id",
        (usuario_id,),
    ).fetchall()
    return _montar_pedidos(conexao, linhas)


def listar(conexao):
    linhas = conexao.execute(
        "SELECT id, usuario_id, status, total, criado_em FROM pedidos ORDER BY id"
    ).fetchall()
    return _montar_pedidos(conexao, linhas)


def atualizar_status(conexao, pedido_id, novo_status):
    with conexao:
        conexao.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))


def totais_vendas(conexao):
    """Agregados usados pelo relatório de vendas, numa única consulta."""
    linha = conexao.execute(
        "SELECT COUNT(*) AS total_pedidos, SUM(total) AS faturamento, "
        "SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS pendentes, "
        "SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS aprovados, "
        "SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS cancelados "
        "FROM pedidos",
        (STATUS_PENDENTE, STATUS_APROVADO, STATUS_CANCELADO),
    ).fetchone()
    return {
        "total_pedidos": linha["total_pedidos"],
        "faturamento": linha["faturamento"] or 0,
        "pendentes": linha["pendentes"] or 0,
        "aprovados": linha["aprovados"] or 0,
        "cancelados": linha["cancelados"] or 0,
    }


def contar(conexao):
    return conexao.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
