"""Acesso a dados de produtos."""
CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")
COLUNAS = ", ".join(CAMPOS)

CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
CATEGORIA_PADRAO = "geral"
NOME_MIN = 2
NOME_MAX = 200


def para_dict(linha):
    return {campo: linha[campo] for campo in CAMPOS}


def listar(conexao):
    linhas = conexao.execute(f"SELECT {COLUNAS} FROM produtos ORDER BY id").fetchall()
    return [para_dict(linha) for linha in linhas]


def obter(conexao, produto_id):
    linha = conexao.execute(f"SELECT {COLUNAS} FROM produtos WHERE id = ?", (produto_id,)).fetchone()
    return para_dict(linha) if linha else None


def criar(conexao, nome, descricao, preco, estoque, categoria):
    with conexao:
        cursor = conexao.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
    return cursor.lastrowid


def atualizar(conexao, produto_id, nome, descricao, preco, estoque, categoria):
    with conexao:
        conexao.execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )


def excluir(conexao, produto_id):
    with conexao:
        conexao.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))


def buscar(conexao, termo, categoria=None, preco_min=None, preco_max=None):
    clausulas, parametros = [], []
    if termo:
        clausulas.append("(nome LIKE ? OR descricao LIKE ?)")
        parametros += [f"%{termo}%", f"%{termo}%"]
    if categoria:
        clausulas.append("categoria = ?")
        parametros.append(categoria)
    if preco_min:
        clausulas.append("preco >= ?")
        parametros.append(preco_min)
    if preco_max:
        clausulas.append("preco <= ?")
        parametros.append(preco_max)
    filtro = "".join(" AND " + clausula for clausula in clausulas)
    linhas = conexao.execute(f"SELECT {COLUNAS} FROM produtos WHERE 1=1{filtro} ORDER BY id", parametros).fetchall()
    return [para_dict(linha) for linha in linhas]


def contar(conexao):
    return conexao.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
