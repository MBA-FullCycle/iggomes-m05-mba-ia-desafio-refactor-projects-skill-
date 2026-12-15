# Playbook de refatoração (Fase 3)

Cada padrão diz qual anti-pattern do [catálogo](catalogo-anti-patterns.md) corrige, como aplicar e mostra código **antes** e **depois**. Os exemplos usam um domínio neutro (biblioteca: livros, membros, empréstimos). Adapte nomes e estrutura ao projeto real seguindo as [guidelines](guidelines-mvc.md).

## Regras que valem para todos os padrões

1. **Contrato HTTP:** mesmos métodos, caminhos, status e nomes de campo para requisições válidas. As exceções são as de segurança listadas nas guidelines (seção 7), todas declaradas no resumo. Ao unificar validações duplicadas (criação e atualização, por exemplo), mantenha em cada rota **as mesmas regras que ela já aplicava**: se a atualização original não checava um campo que a criação checava, a função única recebe um parâmetro para preservar essa diferença. Endurecer a validação muda status de respostas e é mudança de contrato.
2. **Todo CRITICAL é corrigido.** Nenhum achado CRITICAL fica como "Não corrigido" ou "fora do escopo". Quando a correção depende de identidade, aplique a autenticação mínima do PT-08 e do PT-19 só nas rotas apontadas pelo achado. Não crie cadastro novo, sessão por cookie, OAuth nem tela de login. Achados HIGH, MEDIUM e LOW podem ficar sem correção, sempre com o motivo.
3. **Sem dependência externa nova.** Use a biblioteca padrão ou o que o framework já instala (por exemplo `werkzeug.security` e `itsdangerous` vêm com o Flask; `crypto` vem com o Node).
4. **Mesmo comando de execução.** O que o README manda rodar continua funcionando.
5. **Confira depois de aplicar.** Rode de novo o `grep` do sinal de detecção do anti-pattern: o sinal não deve aparecer mais. A validação da Fase 3 confirma o comportamento.

## Ordem de aplicação recomendada

1. PT-01 (configuração)
2. PT-06 (erros)
3. PT-05 (composição e conexão)
4. PT-03 (dividir por camada)
5. PT-04 (rotas finas)
6. Segurança: PT-02, PT-07, PT-09, PT-19 e PT-08 (o PT-08 usa o hash do PT-09 e o token do PT-19)
7. Os demais padrões
8. PT-18 (remover código morto) por último

## Índice

| Padrão | Corrige |
|---|---|
| PT-01 Extrair configuração para módulo de config | AP-01 |
| PT-02 Parametrizar consultas | AP-02 |
| PT-03 Separar God Class/Module em camadas | AP-03, AP-18 |
| PT-04 Rota fina: regra de negócio no controller | AP-03, AP-07 |
| PT-05 Raiz de composição e injeção de dependências | AP-03, AP-08, AP-09 |
| PT-06 Tratamento de erros centralizado | AP-13 |
| PT-07 Remover dados sensíveis de respostas e logs | AP-04, AP-17 |
| PT-08 Proteger operação perigosa | AP-05 |
| PT-09 Hash de senha com salt | AP-06 |
| PT-10 Transação para operações de várias etapas | AP-10 |
| PT-11 Eliminar consultas N+1 | AP-11 |
| PT-12 Validação de entrada na borda | AP-12 |
| PT-13 Regra única e constantes nomeadas | AP-14, AP-19 |
| PT-14 Substituir API deprecated | AP-15 |
| PT-15 Callbacks aninhados para async/await | AP-16 |
| PT-16 Logging no lugar de print/console.log | AP-17 |
| PT-17 Renomear identificadores internos | AP-20 |
| PT-18 Remover código morto | AP-21 |
| PT-19 Token assinado e verificado | AP-05 |

---

## PT-01 — Extrair configuração para módulo de config

**Corrige:** AP-01. **Como:** mova toda configuração para um módulo que lê o ambiente. Os padrões não secretos continuam iguais aos atuais; os segredos não têm literal; o debug fica desligado por padrão.

**Antes (Python):**
```python
app = Flask(__name__)
app.config["SECRET_KEY"] = "chave-fixa-123"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
```

**Depois (Python):**
```python
# config/settings.py
import os
import secrets


class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "biblioteca.db")
    HOST = os.environ.get("HOST", "0.0.0.0")       # mesmo padrão de antes
    PORT = int(os.environ.get("PORT", "8000"))     # mesmo padrão de antes
    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"


# app.py
from config.settings import Settings


def create_app(settings=Settings):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.SECRET_KEY
    app.config["DATABASE_PATH"] = settings.DATABASE_PATH
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=Settings.HOST, port=Settings.PORT, debug=Settings.DEBUG)
```

**Antes (JavaScript):**
```js
const config = { dbPass: "senha-fixa", gatewayKey: "pk_live_abc123", port: 4000 };
```

**Depois (JavaScript):**
```js
// src/config/index.js
module.exports = {
  port: Number(process.env.PORT) || 4000,       // mesmo padrão de antes
  dbPass: process.env.DB_PASS || null,          // segredo: só do ambiente
  gatewayKey: process.env.GATEWAY_KEY || null,  // segredo: só do ambiente
};
```

---

## PT-02 — Parametrizar consultas

**Corrige:** AP-02. **Como:** todo valor externo entra por placeholder (`?`, `%s`, `:nome`) e é passado à parte. Nomes de coluna e `ORDER BY` não aceitam placeholder; use uma lista de valores permitidos. No login, busque pelo e-mail e compare a senha no código (PT-09), nunca com `WHERE senha = ...`.

**Antes:**
```python
def buscar_livros(termo, autor=None):
    sql = "SELECT * FROM livros WHERE titulo LIKE '%" + termo + "%'"
    if autor:
        sql += " AND autor = '" + autor + "'"
    return conn.execute(sql).fetchall()
```

**Depois:**
```python
def buscar_livros(conn, termo, autor=None):
    clausulas, params = ["titulo LIKE ?"], [f"%{termo}%"]
    if autor:
        clausulas.append("autor = ?")
        params.append(autor)
    sql = "SELECT id, titulo, autor FROM livros WHERE " + " AND ".join(clausulas)
    return conn.execute(sql, params).fetchall()
```

**JavaScript:**
```js
// antes
db.all(`SELECT * FROM livros WHERE id = ${req.params.id}`, cb);
// depois
db.all("SELECT * FROM livros WHERE id = ?", [req.params.id], cb);
```

---

## PT-03 — Separar God Class/Module em camadas

**Corrige:** AP-03 e AP-18. **Como:** separe por responsabilidade e por domínio. Acesso a dados vai para `models/<dominio>`, regras e fluxo para `controllers/<dominio>`, rotas para `views|routes/<dominio>`. A criação de tabelas e o seed ficam num módulo de banco chamado pela composição. Recursos declarados no módulo de outro domínio vão para o módulo do próprio domínio, com o mesmo método e caminho.

**Antes (uma classe faz tudo):**
```js
class Biblioteca {
  constructor() { this.db = new sqlite3.Database(":memory:"); }
  initDb() { this.db.run("CREATE TABLE livros (id INTEGER PRIMARY KEY, titulo TEXT, exemplares INTEGER)"); }
  setupRoutes(app) {
    app.post("/emprestimos", (req, res) => {
      this.db.get("SELECT * FROM livros WHERE id = ?", [req.body.livro], (err, livro) => {
        if (livro.exemplares < 1) return res.status(400).send("Indisponível");
        this.db.run("UPDATE livros SET exemplares = exemplares - 1 WHERE id = ?", [livro.id]);
        res.json({ ok: true });
      });
    });
  }
}
```

**Depois (uma responsabilidade por módulo):**
```js
// src/models/database.js — conexão, esquema e seed
function createDatabase(config) {
  const db = new sqlite3.Database(config.dbFile);
  db.serialize(() => db.run("CREATE TABLE IF NOT EXISTS livros (id INTEGER PRIMARY KEY, titulo TEXT, exemplares INTEGER)"));
  return db;
}

// src/models/livro.model.js — só acesso a dados
function createLivroModel(db) {
  return {
    findById: (id) => get(db, "SELECT id, titulo, exemplares FROM livros WHERE id = ?", [id]),
    decrementarExemplares: (id) => run(db, "UPDATE livros SET exemplares = exemplares - 1 WHERE id = ?", [id]),
  };
}

// src/controllers/emprestimo.controller.js — regra de negócio
function createEmprestimoController({ livroModel }) {
  return {
    async emprestar({ livro }) {
      const encontrado = await livroModel.findById(livro);
      if (!encontrado) throw new NotFoundError("Livro não encontrado");
      if (encontrado.exemplares < 1) throw new ValidationError("Indisponível");
      await livroModel.decrementarExemplares(encontrado.id);
      return { ok: true };
    },
  };
}

// src/routes/emprestimo.routes.js — só HTTP
function createEmprestimoRoutes(controller) {
  const router = express.Router();
  router.post("/emprestimos", asyncHandler(async (req, res) => res.json(await controller.emprestar(req.body))));
  return router;
}
```

---

## PT-04 — Rota fina: regra de negócio no controller

**Corrige:** AP-07 e AP-03. **Como:** a rota lê a entrada, chama um controller e transforma o retorno em resposta. Cálculos, mudanças de estado e verificações de negócio vão para o controller, que levanta exceções de domínio em vez de montar respostas de erro. Se o model já tem um método com a regra, reaproveite-o em vez de reimplementar.

**Antes:**
```python
@bp.route("/emprestimos", methods=["POST"])
def emprestar():
    dados = request.get_json()
    livro = Livro.query.get(dados["livro_id"])
    if livro.exemplares < 1:
        return jsonify({"erro": "Indisponível"}), 400
    membro = Membro.query.get(dados["membro_id"])
    prazo = 14 if membro.categoria == "premium" else 7
    livro.exemplares -= 1
    emprestimo = Emprestimo(livro_id=livro.id, membro_id=membro.id, prazo_dias=prazo)
    db.session.add(emprestimo)
    db.session.commit()
    return jsonify(emprestimo.to_dict()), 201
```

**Depois:**
```python
# controllers/emprestimo_controller.py
PRAZO_PADRAO_DIAS = 7
PRAZO_PREMIUM_DIAS = 14


def emprestar(dados):
    validar_emprestimo(dados)                      # PT-12
    livro = livro_model.obter(dados["livro_id"])
    if livro is None:
        raise NotFoundError("Livro não encontrado")
    if livro.exemplares < 1:
        raise ValidationError("Indisponível")
    membro = membro_model.obter(dados["membro_id"])
    if membro is None:
        raise NotFoundError("Membro não encontrado")
    prazo = PRAZO_PREMIUM_DIAS if membro.categoria == "premium" else PRAZO_PADRAO_DIAS
    return emprestimo_model.registrar(livro, membro, prazo).to_dict()


# views/emprestimo_routes.py
@bp.route("/emprestimos", methods=["POST"])
def emprestar():
    return jsonify(emprestimo_controller.emprestar(request.get_json(silent=True))), 201
```

---

## PT-05 — Raiz de composição e injeção de dependências

**Corrige:** AP-08, AP-09 e AP-03. **Como:** elimine conexões e caches globais mutáveis. A conexão é criada por requisição (Flask: `g` + `teardown_appcontext`) ou criada uma vez na composição e **passada** às camadas (Node: fábricas que recebem `db`). Caches globais que ninguém lê são removidos (PT-18).

**Antes (Python):**
```python
conn = None

def get_db():
    global conn
    if conn is None:
        conn = sqlite3.connect("biblioteca.db", check_same_thread=False)
    return conn
```

**Depois (Python):**
```python
# models/database.py
import sqlite3
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        criar_tabelas(get_db())   # esquema e seed, se o projeto já fazia isso no boot
```

**Antes (JavaScript):**
```js
const cache = {};
class Biblioteca { constructor() { this.db = new sqlite3.Database(":memory:"); } }
```

**Depois (JavaScript):**
```js
// src/app.js — raiz de composição
function createApp({ db }) {
  const livroModel = createLivroModel(db);
  const emprestimoController = createEmprestimoController({ livroModel });
  const app = express();
  app.use(express.json());
  app.use(createEmprestimoRoutes(emprestimoController));
  app.use(errorHandler);            // sempre por último
  return app;
}

if (require.main === module) {
  const db = createDatabase(config);
  createApp({ db }).listen(config.port, () => console.info(`Servidor na porta ${config.port}`));
}
module.exports = { createApp };
```

---

## PT-06 — Tratamento de erros centralizado

**Corrige:** AP-13. **Como:** crie exceções de domínio e um handler único registrado na composição. Tire os `try/except` genéricos das rotas. Use a chave de erro que o projeto já usa (`erro` ou `error`); sem padrão JSON, use `error` e declare a mudança.

**Antes:**
```python
@bp.route("/livros/<int:id>")
def obter(id):
    try:
        livro = livro_model.obter(id)
        if not livro:
            return jsonify({"erro": "Não encontrado"}), 404
        return jsonify(livro), 200
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
```

**Depois:**
```python
# errors/handlers.py
import logging
from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)
CHAVE_ERRO = "erro"   # a mesma chave que o projeto já usava


class AppError(Exception):
    status = 500

    def __init__(self, mensagem):
        super().__init__(mensagem)
        self.mensagem = mensagem


class ValidationError(AppError):
    status = 400


class UnauthorizedError(AppError):   # credencial ausente ou inválida (PT-08, PT-19)
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404


class ConflictError(AppError):
    status = 409


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def _app_error(e):
        return jsonify({CHAVE_ERRO: e.mensagem}), e.status

    @app.errorhandler(HTTPException)
    def _http_error(e):
        return jsonify({CHAVE_ERRO: e.description}), e.code

    @app.errorhandler(Exception)
    def _inesperado(e):
        logger.exception("Erro inesperado")
        return jsonify({CHAVE_ERRO: "Erro interno do servidor"}), 500


# views/livro_routes.py
@bp.route("/livros/<int:id>")
def obter(id):
    return jsonify(livro_controller.obter(id)), 200   # NotFoundError -> 404 no handler
```

**JavaScript (Express 4):** erros lançados em funções `async` não chegam ao handler sozinhos. Envolva as rotas com `asyncHandler`.
```js
// src/errors/index.js
class AppError extends Error { constructor(message, status) { super(message); this.status = status; } }
class ValidationError extends AppError { constructor(m) { super(m, 400); } }
class UnauthorizedError extends AppError { constructor(m) { super(m, 401); } }
class ForbiddenError extends AppError { constructor(m) { super(m, 403); } }
class NotFoundError extends AppError { constructor(m) { super(m, 404); } }

const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

function errorHandler(err, req, res, next) {
  if (err instanceof AppError) return res.status(err.status).json({ error: err.message });
  if (err.type === "entity.parse.failed") return res.status(400).json({ error: "JSON inválido" });
  console.error("Erro inesperado:", err.message);
  return res.status(500).json({ error: "Erro interno do servidor" });
}

module.exports = { AppError, ValidationError, UnauthorizedError, ForbiddenError, NotFoundError, asyncHandler, errorHandler };
```

---

## PT-07 — Remover dados sensíveis de respostas e logs

**Corrige:** AP-04 e AP-17. **Como:** serialize com uma **lista explícita** de campos públicos e selecione colunas explícitas em vez de `SELECT *`. Remova segredos de respostas como health-checks. Nos logs, não registre senha, cartão, chave ou token; mascare quando for preciso identificar (`****1234`). Declare cada campo removido em "Mudanças de contrato declaradas".

**Antes:**
```python
def to_dict(self):
    return {"id": self.id, "nome": self.nome, "email": self.email, "senha": self.senha}

@bp.route("/status")
def status():
    return jsonify({"status": "ok", "secret": current_app.config["SECRET_KEY"]})
```
```js
console.log(`Cobrando cartão ${cartao} com a chave ${config.gatewayKey}`);
```

**Depois:**
```python
CAMPOS_PUBLICOS = ("id", "nome", "email")

def to_dict(self):
    return {campo: getattr(self, campo) for campo in CAMPOS_PUBLICOS}

@bp.route("/status")
def status():
    return jsonify({"status": "ok"})          # campo "secret" removido (declarado)
```
```js
console.info(`Cobrança iniciada para o cartão ****${String(cartao).slice(-4)}`);
```

---

## PT-08 — Proteger operação perigosa

**Corrige:** AP-05. **Como:** todo achado AP-05 termina **corrigido**. Para cada operação apontada, use a primeira linha da tabela que resolve o caso. A rota continua existindo, com o mesmo método e caminho, e responde no formato de erro do projeto. Declare cada novo status no resumo.

| Caso | Correção | Nova resposta |
|---|---|---|
| Executa SQL ou código recebido, ou faz reset ou exclusão em massa: não existe uso legítimo por HTTP | Bloquear: a rota não executa a operação. | 403 |
| Campo de privilégio (papel, `is_admin`) recebido em endpoint público de criação | Aceitar só o valor padrão. | 403 para outro valor |
| O cliente já envia uma credencial que ninguém confere (por exemplo, a senha no corpo de uma operação sobre conta existente) | Conferir a credencial com o hash (PT-09) antes de agir. | 401 se não conferir |
| Token de login previsível ou sem assinatura | Emitir token assinado com prazo e verificá-lo (PT-19). | o valor do token muda; o nome do campo, não |
| Operação legítima que exige identidade (rota administrativa, alteração ou exclusão de conta de outra pessoa, troca de papel ou de status) e o projeto **tem login** | Exigir o token do PT-19 no header `Authorization: Bearer <token>`: papel administrativo para operação administrativa ou de privilégio; o próprio usuário ou um administrador para operação sobre uma conta. | 401 sem token ou com token inválido; 403 sem permissão |
| Mesmo caso e o projeto **não tem login** | Exigir a chave de administração lida do ambiente (`ADMIN_API_KEY`) no header `Authorization: Bearer <chave>`, comparada em tempo constante. Sem a variável configurada, a rota fica desabilitada. | 401 sem chave ou com chave errada; 403 sem a variável |

Limites:
- Proteja só as rotas apontadas pelos achados; as demais continuam públicas como antes.
- A verificação fica num controller de autenticação (`auth_controller`). A rota lê o header e passa o valor ao controller antes de chamar o caso de uso, e o controller levanta `UnauthorizedError` (401) ou `ForbiddenError` (403).
- Nunca registre token, chave ou senha em log (PT-07).

**Antes:**
```python
@bp.route("/admin/executar-sql", methods=["POST"])
def executar_sql():
    sql = request.get_json()["sql"]
    return jsonify([dict(r) for r in get_db().execute(sql).fetchall()])

def criar_membro(dados):
    membro = Membro(nome=dados["nome"], papel=dados.get("papel", "leitor"))
```

**Depois:**
```python
@bp.route("/admin/executar-sql", methods=["POST"])
def executar_sql():
    raise ForbiddenError("Operação desabilitada por segurança")


PAPEL_PADRAO = "leitor"

def criar_membro(dados):
    papel = dados.get("papel", PAPEL_PADRAO)
    if papel != PAPEL_PADRAO:
        raise ForbiddenError("Não é permitido atribuir este papel")
    return membro_model.criar(nome=dados["nome"], papel=papel)
```

**Credencial enviada e não conferida (antes):** a reserva em nome de um e-mail que já existe ignora a senha recebida.
```js
const membro = await membroModel.buscarPorEmail(email);
const membroId = membro ? membro.id : await membroModel.criar({ nome, email, senhaHash: await hashSenha(senha) });
```

**Depois:**
```js
const SENHA_INVALIDA = "Credenciais inválidas";

async function obterOuCriarMembro({ nome, email, senha }) {
  const membro = await membroModel.buscarPorEmail(email);          // devolve também o hash
  if (membro) {
    if (!senha || !(await verificarSenha(senha, membro.senhaHash))) throw new UnauthorizedError(SENHA_INVALIDA);
    return membro.id;
  }
  if (!senha) throw new ValidationError("Senha é obrigatória");
  return membroModel.criar({ nome, email, senhaHash: await hashSenha(senha) });
}
```

**Rota administrativa num projeto sem login (antes):**
```js
router.delete("/api/membros/:id", asyncHandler(async (req, res) => {
  await membroController.excluir(req.params.id);
  res.send("Membro excluído");
}));
```

**Depois:**
```js
// src/config/index.js: sem valor padrão; ausente, as rotas administrativas ficam desabilitadas
const config = { adminApiKey: process.env.ADMIN_API_KEY || null };

// src/controllers/auth.controller.js
const crypto = require("crypto");
const { UnauthorizedError, ForbiddenError } = require("../errors");

const resumo = (valor) => crypto.createHash("sha256").update(String(valor)).digest();

function createAuthController({ adminApiKey }) {
  return {
    exigirAdmin(cabecalho) {
      if (!adminApiKey) throw new ForbiddenError("Operação desabilitada: ADMIN_API_KEY não configurada");
      const recebida = (cabecalho || "").replace(/^Bearer\s+/i, "");
      // resumo de tamanho fixo antes do timingSafeEqual, que exige buffers do mesmo tamanho
      if (!recebida || !crypto.timingSafeEqual(resumo(recebida), resumo(adminApiKey))) {
        throw new UnauthorizedError("Credencial inválida");
      }
    },
  };
}

// src/views/membro.routes.js
router.delete("/api/membros/:id", asyncHandler(async (req, res) => {
  authController.exigirAdmin(req.get("Authorization"));
  await membroController.excluir(req.params.id);
  res.send("Membro excluído");
}));
```

---

## PT-09 — Hash de senha com salt

**Corrige:** AP-06. **Como:** grave apenas o hash com salt, gerado por função lenta (`werkzeug.security` no Flask, `crypto.scrypt` no Node). O login busca o usuário pelo e-mail e verifica o hash no código.
- Aplique o mesmo hash às senhas do seed, para que as credenciais de exemplo continuem funcionando.
- Confirme que a coluna comporta o hash: o hash do Werkzeug tem cerca de 160 caracteres, e `TEXT` ou `String(255)` bastam.
- Senha ausente vira **400**, nunca senha padrão.

**Antes:**
```python
usuario.senha = hashlib.md5(senha.encode()).hexdigest()
ok = usuario.senha == hashlib.md5(tentativa.encode()).hexdigest()
```
```js
const hash = Buffer.from(senha || "123456").toString("base64").substring(0, 10);
```

**Depois (Python):**
```python
from werkzeug.security import check_password_hash, generate_password_hash

usuario.senha = generate_password_hash(senha)
ok = check_password_hash(usuario.senha, tentativa)
```

**Depois (JavaScript):**
```js
const crypto = require("crypto");

function hashSenha(senha) {
  const salt = crypto.randomBytes(16).toString("hex");
  return `${salt}:${crypto.scryptSync(senha, salt, 64).toString("hex")}`;
}

function verificarSenha(senha, armazenado) {
  const [salt, hash] = armazenado.split(":");
  return crypto.timingSafeEqual(Buffer.from(hash, "hex"), crypto.scryptSync(senha, salt, 64));
}

if (!senha) throw new ValidationError("Senha é obrigatória");   // sem senha padrão
```

---

## PT-10 — Transação para operações de várias etapas

**Corrige:** AP-10. **Como:** todas as gravações de um caso de uso acontecem numa transação. Em caso de erro, `rollback` e a exceção sobe para o handler. Uma exclusão de registro pai trata os filhos na mesma transação, mantendo a mesma resposta da rota.

**Antes:**
```python
conn.execute("UPDATE livros SET exemplares = exemplares - 1 WHERE id = ?", (livro_id,))
conn.commit()
conn.execute("INSERT INTO emprestimos (livro_id, membro_id) VALUES (?, ?)", (livro_id, membro_id))  # pode falhar
conn.commit()
```

**Depois (Python, sqlite3):**
```python
def registrar_emprestimo(conn, livro_id, membro_id):
    with conn:   # commit no fim; rollback automático se houver exceção
        conn.execute("UPDATE livros SET exemplares = exemplares - 1 WHERE id = ?", (livro_id,))
        cur = conn.execute("INSERT INTO emprestimos (livro_id, membro_id) VALUES (?, ?)", (livro_id, membro_id))
    return cur.lastrowid
```

**Depois (SQLAlchemy):**
```python
try:
    db.session.add(emprestimo)
    livro.exemplares -= 1
    db.session.commit()
except Exception:
    db.session.rollback()
    raise
```

**Depois (Node, sqlite3 com promessas):**
```js
async function emTransacao(db, trabalho) {
  await run(db, "BEGIN");
  try {
    const resultado = await trabalho();
    await run(db, "COMMIT");
    return resultado;
  } catch (err) {
    await run(db, "ROLLBACK");
    throw err;
  }
}
```

---

## PT-11 — Eliminar consultas N+1

**Corrige:** AP-11. **Como:** troque a consulta dentro do laço por um `JOIN`, por um `IN (...)` agrupado em memória ou por eager loading do ORM. Contagens por item viram agregação (`GROUP BY`).
- **Mesma resposta:** mesmos campos e mesma ordem dos itens. Use `ORDER BY` explícito igual à ordem anterior, normalmente a do id.
- **Paginação:** não acrescente; mudaria o contrato da listagem. Se o achado pedir, registre "Não corrigido — mudaria o contrato".

**Antes:**
```python
emprestimos = conn.execute("SELECT * FROM emprestimos").fetchall()
resultado = []
for e in emprestimos:
    livro = conn.execute("SELECT titulo FROM livros WHERE id = ?", (e["livro_id"],)).fetchone()
    resultado.append({"id": e["id"], "titulo": livro["titulo"]})
```

**Depois (SQL):**
```python
rows = conn.execute(
    "SELECT e.id, l.titulo FROM emprestimos e JOIN livros l ON l.id = e.livro_id ORDER BY e.id"
).fetchall()
resultado = [{"id": r["id"], "titulo": r["titulo"]} for r in rows]
```

**Depois (1:N com `IN`):**
```python
ids = [e["id"] for e in emprestimos]
marcadores = ",".join("?" * len(ids))
itens = conn.execute(f"SELECT * FROM itens WHERE emprestimo_id IN ({marcadores})", ids).fetchall() if ids else []
por_emprestimo = {}
for item in itens:
    por_emprestimo.setdefault(item["emprestimo_id"], []).append(dict(item))
```
A string formatada contém só os marcadores `?`. Os valores continuam parametrizados.

**Depois (ORM):**
```python
from sqlalchemy import func
from sqlalchemy.orm import selectinload

livros = Livro.query.options(selectinload(Livro.autor)).order_by(Livro.id).all()
contagens = dict(db.session.query(Emprestimo.livro_id, func.count()).group_by(Emprestimo.livro_id).all())
```

---

## PT-12 — Validação de entrada na borda

**Corrige:** AP-12. **Como:** uma função de validação por recurso, chamada pelo controller **na criação e na atualização**, levanta `ValidationError` (400). Ela trata corpo ausente ou nulo (`request.get_json(silent=True)`), tipos, faixas e campos obrigatórios. Atualizar um recurso inexistente responde 404.
- A validação precisa **aceitar tudo o que a linha de base usou como requisição válida**. Não restrinja formatos que já funcionavam.
- Mantenha as mensagens de erro existentes quando houver.

**Antes:**
```python
def criar_livro():
    dados = request.get_json()
    livro_model.criar(dados["titulo"], dados["exemplares"])        # exemplares = -3 aceito; corpo nulo -> 500

def atualizar_livro(id):
    dados = request.get_json()
    livro_model.atualizar(id, dados["titulo"], dados["exemplares"])  # sem nenhuma validação
```

**Depois:**
```python
def validar_livro(dados):
    if not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    titulo = dados.get("titulo")
    if not isinstance(titulo, str) or len(titulo.strip()) < 2:
        raise ValidationError("Título é obrigatório")
    exemplares = dados.get("exemplares")
    if isinstance(exemplares, bool) or not isinstance(exemplares, int) or exemplares < 0:
        raise ValidationError("Exemplares deve ser um inteiro não negativo")


def criar(dados):
    validar_livro(dados)
    return livro_model.criar(dados["titulo"], dados["exemplares"])


def atualizar(id, dados):
    validar_livro(dados)
    if livro_model.obter(id) is None:
        raise NotFoundError("Livro não encontrado")
    return livro_model.atualizar(id, dados["titulo"], dados["exemplares"])
```

---

## PT-13 — Regra única e constantes nomeadas

**Corrige:** AP-14 e AP-19. **Como:** cada regra, lista de valores válidos e número de negócio fica num só lugar (no model do domínio ou num módulo de constantes que já exista) e é importada onde for usada. Funções duplicadas com divergência passam a compartilhar a mesma validação (PT-12) e a mesma serialização.

**Antes:**
```python
# em views/livros.py
if dias_atraso > 7:
    multa = valor * 0.02 * dias_atraso
# em views/relatorios.py
if dias_atraso > 7:
    multa = valor * 0.03 * dias_atraso        # cópia que já divergiu
STATUS = ["ativo", "suspenso"]                # repetido em três arquivos
```

**Depois:**
```python
# models/emprestimo_model.py
DIAS_TOLERANCIA = 7
TAXA_MULTA_DIARIA = 0.02
STATUS_VALIDOS = ("ativo", "suspenso")


def calcular_multa(valor, dias_atraso):
    if dias_atraso <= DIAS_TOLERANCIA:
        return 0
    return valor * TAXA_MULTA_DIARIA * dias_atraso
```
Quando as cópias divergem, mantenha o comportamento **observável** de cada endpoint. Se cada rota devolvia um valor diferente, preserve isso parametrizando a função única, e registre a divergência no resumo.

---

## PT-14 — Substituir API deprecated

**Corrige:** AP-15. **Como:** troque pela API indicada em [apis-deprecated.md](apis-deprecated.md), sem mudar o comportamento. Confira tipo de retorno, fuso horário e exceções.

**Antes:**
```python
livro = Livro.query.get(livro_id)
criado_em = db.Column(db.DateTime, default=datetime.utcnow)
if devolucao < datetime.utcnow():
    ...
```

**Depois:**
```python
from datetime import datetime, timezone


def utc_now():
    """UTC sem fuso: mesmo tipo de valor que utcnow() devolvia."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


livro = db.session.get(Livro, livro_id)
criado_em = db.Column(db.DateTime, default=utc_now)
if devolucao < utc_now():
    ...
```

**Express:**
```js
res.send(204);                 // antes (deprecated)
res.sendStatus(204);           // depois
res.json({ id }, 201);         // antes (deprecated)
res.status(201).json({ id });  // depois
```

---

## PT-15 — Callbacks aninhados para async/await

**Corrige:** AP-16. **Como:**
1. Embrulhe a API de callbacks em funções que devolvem Promise, num módulo do model.
2. Escreva o fluxo com `async/await` no controller.
3. Propague os erros com `throw`; eles chegam ao handler central pelo `asyncHandler` (PT-06).

Use `function` (e não arrow function) no callback do `run` para ler `this.lastID`.

**Antes:**
```js
app.post("/emprestimos", (req, res) => {
  db.get("SELECT * FROM livros WHERE id = ?", [req.body.livro], (err, livro) => {
    db.get("SELECT * FROM membros WHERE id = ?", [req.body.membro], (err, membro) => {
      db.run("INSERT INTO emprestimos (livro_id, membro_id) VALUES (?, ?)", [livro.id, membro.id], function (err) {
        res.json({ id: this.lastID });   // err ignorado; livro pode ser undefined -> processo cai
      });
    });
  });
});
```

**Depois:**
```js
// src/models/db.js
const get = (db, sql, params = []) =>
  new Promise((resolve, reject) => db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row))));
const all = (db, sql, params = []) =>
  new Promise((resolve, reject) => db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows))));
const run = (db, sql, params = []) =>
  new Promise((resolve, reject) =>
    db.run(sql, params, function (err) { return err ? reject(err) : resolve({ lastID: this.lastID, changes: this.changes }); }));

// src/controllers/emprestimo.controller.js
async function emprestar({ livro: livroId, membro: membroId }) {
  const livro = await livroModel.findById(livroId);
  if (!livro) throw new NotFoundError("Livro não encontrado");
  const membro = await membroModel.findById(membroId);
  if (!membro) throw new NotFoundError("Membro não encontrado");
  const { lastID } = await emprestimoModel.create(livro.id, membro.id);
  return { id: lastID };
}

// src/routes/emprestimo.routes.js
router.post("/emprestimos", asyncHandler(async (req, res) => res.json(await controller.emprestar(req.body))));
```

---

## PT-16 — Logging no lugar de print/console.log

**Corrige:** AP-17. **Como:**
- **Python:** use o módulo `logging`, com `logging.getLogger(__name__)` em cada módulo e o nível configurado no ponto de entrada.
- **Node:** use `console.info`/`console.warn`/`console.error` com mensagens sem dados pessoais.
- Não logue senha, cartão, chave nem token (PT-07). Prefira identificadores a e-mails e nomes.

**Antes:**
```python
print("Empréstimo criado para " + membro.email + " livro " + str(livro.id))
```

**Depois:**
```python
import logging

logger = logging.getLogger(__name__)
logger.info("Empréstimo criado: membro_id=%s livro_id=%s", membro.id, livro.id)

# app.py (ponto de entrada)
logging.basicConfig(level=logging.DEBUG if Settings.DEBUG else logging.INFO)
```

---

## PT-17 — Renomear identificadores internos

**Corrige:** AP-20. **Como:** renomeie variáveis, funções e parâmetros **internos** para nomes descritivos; troque construções verbosas pelas idiomáticas; use `const` em JavaScript quando não houver reatribuição. **Nunca** renomeie campos JSON, parâmetros de rota ou de query: eles são contrato.

**Antes:**
```js
let c = req.body.cli;
let q = req.body.qtd;
```
```python
def eh_admin(self):
    if self.papel == "admin":
        return True
    else:
        return False

if type(tags) == list:
    ...
```

**Depois:**
```js
const { cli: cliente, qtd: quantidade } = req.body;   // os campos JSON "cli" e "qtd" continuam iguais
```
```python
PAPEL_ADMIN = "admin"

def eh_admin(self):
    return self.papel == PAPEL_ADMIN

if isinstance(tags, list):
    ...
```

---

## PT-18 — Remover código morto

**Corrige:** AP-21. **Como:** antes de remover, confirme com `grep -rn "<nome>"` que nada usa o import, a função, o módulo ou a dependência. Remova também os arquivos monolíticos antigos depois que o conteúdo foi distribuído e as dependências do manifesto que nenhum arquivo importa. Depois da remoção, a validação precisa continuar passando.

**Antes:**
```python
import os, sys, json, datetime     # só datetime é usado

def formatar_legado(x):            # nenhuma chamada no projeto
    ...
```

**Depois:**
```python
import datetime
```

---

## PT-19 — Token assinado e verificado

**Corrige:** AP-05 (token previsível) e dá ao PT-08 a identidade de quem chama. **Como:** o login continua no mesmo endpoint e devolve o token no **mesmo campo**. Muda só o valor: em vez de um marcador previsível, passa a ser um token assinado com a chave secreta da aplicação e com prazo de validade.
- **Flask:** use `itsdangerous.URLSafeTimedSerializer`, que vem com o Flask. Não acrescente nada ao manifesto.
- **Node:** use HMAC-SHA256 do `crypto`.
- **Verificação:** só nas rotas apontadas pelo PT-08. O token chega no header `Authorization: Bearer <token>`. Token ausente, adulterado ou expirado → 401; usuário inexistente ou inativo → 401; sem o papel exigido → 403.
- **Chave:** a mesma `SECRET_KEY` da configuração (PT-01). Sem a variável, ela é gerada no boot e os tokens deixam de valer quando o processo reinicia; registre isso na tabela de configuração do resumo.

**Antes:**
```python
return {"membro": membro.to_dict(), "token": "token-" + str(membro.id)}
```

**Depois (Python):**
```python
# controllers/auth_controller.py
from itsdangerous import BadSignature, URLSafeTimedSerializer

from config.settings import Settings
from errors.handlers import ForbiddenError, UnauthorizedError
from models.membro import Membro

TOKEN_SALT = "token-de-acesso"
TOKEN_VALIDADE_SEGUNDOS = 8 * 60 * 60
PAPEL_ADMIN = "admin"
TOKEN_INVALIDO = "Token ausente ou inválido"


def _serializer():
    return URLSafeTimedSerializer(Settings.SECRET_KEY, salt=TOKEN_SALT)


def emitir_token(membro):
    return _serializer().dumps({"id": membro.id})


def autenticar(cabecalho, papel=None):
    """Devolve o membro dono do token; levanta 401/403 conforme o caso."""
    tipo, _, token = (cabecalho or "").partition(" ")
    if tipo.lower() != "bearer" or not token:
        raise UnauthorizedError(TOKEN_INVALIDO)
    try:
        dados = _serializer().loads(token, max_age=TOKEN_VALIDADE_SEGUNDOS)
    except BadSignature:                      # inclui SignatureExpired
        raise UnauthorizedError(TOKEN_INVALIDO)
    membro = Membro.obter(dados.get("id"))
    if membro is None or not membro.ativo:
        raise UnauthorizedError(TOKEN_INVALIDO)
    if papel and membro.papel != papel:
        raise ForbiddenError("Permissão insuficiente")
    return membro


def autorizar_conta(cabecalho, membro_id):
    """O próprio membro ou um administrador."""
    membro = autenticar(cabecalho)
    if membro.id != membro_id and membro.papel != PAPEL_ADMIN:
        raise ForbiddenError("Permissão insuficiente")
    return membro


# controllers/membro_controller.py (login)
return {"membro": membro.to_dict(), "token": auth_controller.emitir_token(membro)}


# views/membro_routes.py
@bp.route("/membros/<int:membro_id>", methods=["PUT"])
def atualizar_membro(membro_id):
    autor = auth_controller.autorizar_conta(request.headers.get("Authorization"), membro_id)
    return jsonify(membro_controller.atualizar(membro_id, request.get_json(silent=True), autor)), 200
```

No controller, troca de papel ou de status exige `autor.papel == PAPEL_ADMIN` (senão `ForbiddenError`), mesmo quando o autor altera a própria conta.

**Depois (JavaScript):**
```js
// src/controllers/auth.controller.js
const crypto = require("crypto");
const { UnauthorizedError } = require("../errors");

const TOKEN_VALIDADE_SEGUNDOS = 8 * 60 * 60;
const TOKEN_INVALIDO = "Token ausente ou inválido";

const assinar = (dados, segredo) => crypto.createHmac("sha256", segredo).update(dados).digest("base64url");

function emitirToken(membroId, segredo) {
  const exp = Math.floor(Date.now() / 1000) + TOKEN_VALIDADE_SEGUNDOS;
  const payload = Buffer.from(JSON.stringify({ id: membroId, exp })).toString("base64url");
  return `${payload}.${assinar(payload, segredo)}`;
}

function verificarToken(cabecalho, segredo) {
  const [payload, assinatura] = (cabecalho || "").replace(/^Bearer\s+/i, "").split(".");
  if (!payload || !assinatura) throw new UnauthorizedError(TOKEN_INVALIDO);
  const esperada = Buffer.from(assinar(payload, segredo));
  const recebida = Buffer.from(assinatura);
  if (esperada.length !== recebida.length || !crypto.timingSafeEqual(esperada, recebida)) {
    throw new UnauthorizedError(TOKEN_INVALIDO);
  }
  const { id, exp } = JSON.parse(Buffer.from(payload, "base64url").toString());
  if (exp < Date.now() / 1000) throw new UnauthorizedError(TOKEN_INVALIDO);
  return id;
}
```

**Confira depois de aplicar:** o `grep` do token previsível (prefixo fixo concatenado ao id, como `'token-' + id`) não encontra nada. Na validação, a rota protegida responde 401 sem token, e responde como a linha de base com o token obtido no login de um usuário do seed.
