"""Acesso a dados de usuários.

A senha é gravada apenas como hash com salt (werkzeug.security) e nunca é
serializada nas respostas.
"""
from werkzeug.security import check_password_hash, generate_password_hash

TIPO_PADRAO = "cliente"

CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
CAMPOS_LOGIN = ("id", "nome", "email", "tipo")

# Prefixos dos hashes gerados pelo werkzeug.security.
PREFIXOS_HASH = ("scrypt:", "pbkdf2:")

USUARIOS_SEED = [
    ("Admin", "admin@loja.com", "admin123", "admin"),
    ("João Silva", "joao@email.com", "123456", "cliente"),
    ("Maria Santos", "maria@email.com", "senha123", "cliente"),
]


def gerar_hash(senha):
    return generate_password_hash(senha)


def serializar(row, campos=CAMPOS_PUBLICOS):
    return {campo: row[campo] for campo in campos}


def listar(conn):
    rows = conn.execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios ORDER BY id"
    ).fetchall()
    return [serializar(row) for row in rows]


def obter(conn, usuario_id):
    row = conn.execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()
    return serializar(row) if row else None


def autenticar(conn, email, senha):
    """Devolve os dados públicos do usuário cujo hash confere, ou None."""
    rows = conn.execute(
        "SELECT id, nome, email, tipo, senha FROM usuarios WHERE email = ? ORDER BY id", (email,)
    ).fetchall()
    for row in rows:
        if row["senha"] and check_password_hash(row["senha"], senha):
            return serializar(row, CAMPOS_LOGIN)
    return None


def criar(conn, nome, email, senha, tipo=TIPO_PADRAO):
    cursor = conn.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, gerar_hash(senha), tipo),
    )
    return cursor.lastrowid


def contar(conn):
    return conn.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]


def inserir_seed(conn):
    conn.executemany(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        [(nome, email, gerar_hash(senha), tipo) for nome, email, senha, tipo in USUARIOS_SEED],
    )


def migrar_senhas_texto_puro(conn):
    """Converte em hash as senhas que um banco antigo ainda guarda em texto puro."""
    rows = conn.execute("SELECT id, senha FROM usuarios").fetchall()
    for row in rows:
        senha = row["senha"]
        if isinstance(senha, str) and senha and not senha.startswith(PREFIXOS_HASH):
            conn.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (gerar_hash(senha), row["id"]))
