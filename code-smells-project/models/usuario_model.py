"""Acesso a dados de usuários. A senha (hash) nunca sai deste módulo nas listagens."""
CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
CAMPOS_LOGIN = ("id", "nome", "email", "tipo")
TIPO_PADRAO = "cliente"


def _publico(linha, campos=CAMPOS_PUBLICOS):
    return {campo: linha[campo] for campo in campos}


def listar(conexao):
    linhas = conexao.execute("SELECT id, nome, email, tipo, criado_em FROM usuarios ORDER BY id").fetchall()
    return [_publico(linha) for linha in linhas]


def obter(conexao, usuario_id):
    linha = conexao.execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()
    return _publico(linha) if linha else None


def obter_por_email_com_hash(conexao, email):
    """Devolve (dados públicos de login, hash da senha) dos usuários com o e-mail, na ordem de criação."""
    linhas = conexao.execute(
        "SELECT id, nome, email, tipo, senha FROM usuarios WHERE email = ? ORDER BY id", (email,)
    ).fetchall()
    return [(_publico(linha, CAMPOS_LOGIN), linha["senha"]) for linha in linhas]


def criar(conexao, nome, email, senha_hash, tipo=TIPO_PADRAO):
    with conexao:
        cursor = conexao.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        )
    return cursor.lastrowid


def contar(conexao):
    return conexao.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
