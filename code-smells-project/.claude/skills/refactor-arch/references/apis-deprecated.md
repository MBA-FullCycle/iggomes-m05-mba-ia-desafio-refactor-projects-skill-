# APIs deprecated (Fase 2, anti-pattern AP-15)

## Regras

1. **Confirme a versão.** Só reporte uma API como deprecated se a versão declarada no manifesto (ou no lockfile) da dependência for igual ou superior à versão em que a API ficou obsoleta.
   - Para APIs da linguagem cuja versão o projeto não fixa (por exemplo, o Python), reporte indicando "deprecated a partir de X" e recomende o equivalente, que funciona também nas versões anteriores.
2. **Confirme o uso.** Cada ocorrência precisa de `arquivo:linha`. Use o sinal da tabela com `grep -rnE` e leia a linha para descartar falsos positivos, como um método homônimo de outra classe.
3. **Um achado por API.** Junte todas as ocorrências da mesma API num achado AP-15 (MEDIUM), com todas as localizações e o equivalente moderno na recomendação.
4. **Sem casos, diga isso.** Se nenhuma API desta tabela (ou outra que você comprove obsoleta pela documentação da versão declarada) aparecer, o relatório traz `APIs deprecated: nenhuma encontrada`. Não invente achados.
5. **A correção é o padrão PT-14 do playbook.** Preste atenção às notas de compatibilidade abaixo: a troca não pode mudar o comportamento.

## Python (biblioteca padrão)

| API obsoleta | Situação | Equivalente moderno | Sinal |
|---|---|---|---|
| `datetime.utcnow()` | deprecated no Python 3.12 | `datetime.now(timezone.utc)` (ver nota 1) | `utcnow\(` e `default=datetime.utcnow` |
| `datetime.utcfromtimestamp(ts)` | deprecated no Python 3.12 | `datetime.fromtimestamp(ts, timezone.utc)` | `utcfromtimestamp\(` |
| `asyncio.get_event_loop()` sem loop em execução | deprecated nos Pythons 3.10–3.12 | `asyncio.run(...)` / `asyncio.get_running_loop()` | `get_event_loop\(` |
| `imp` | removido no Python 3.12 | `importlib` | `import imp\b` |
| `distutils` | removido no Python 3.12 | `setuptools` / `packaging` | `distutils` |
| `ssl.wrap_socket(...)` | removido no Python 3.12 | `ssl.SSLContext().wrap_socket(...)` | `ssl\.wrap_socket` |
| `unittest` `assertEquals`, `assertNotEquals`, `assertRegexpMatches` | removidos no Python 3.12 | `assertEqual`, `assertNotEqual`, `assertRegex` | `assert(Equals\|NotEquals\|RegexpMatches)\(` |
| `cgi`, `cgitb` | removidos no Python 3.13 | `email.message`, `urllib.parse` ou o framework web | `import cgi` |
| `locale.getdefaultlocale()` | deprecated no Python 3.11 | `locale.getlocale()` | `getdefaultlocale\(` |
| `pkg_resources` | deprecated pelo setuptools | `importlib.metadata` / `importlib.resources` | `pkg_resources` |

**Nota 1, sobre `utcnow`:** `datetime.utcnow()` devolve um datetime **sem** fuso (naive), e `datetime.now(timezone.utc)` devolve um **com** fuso (aware). Comparar os dois tipos gera `TypeError`, e colunas de data sem fuso do ORM (por exemplo `DateTime` do SQLAlchemy no SQLite) devolvem valores naive. Para trocar sem mudar o comportamento:
- crie uma função única `utc_now()` que retorna `datetime.now(timezone.utc).replace(tzinfo=None)`, ou seja, UTC sem fuso como antes;
- use essa função nos `default=`/`onupdate=` e nas comparações.

Só passe a usar datetimes com fuso se todas as colunas e comparações forem migradas juntas.

## SQLAlchemy 2.x e Flask-SQLAlchemy 3.x

| API obsoleta | Situação | Equivalente moderno | Sinal |
|---|---|---|---|
| `Query.get(pk)` / `Model.query.get(pk)` / `session.query(M).get(pk)` | legado no SQLAlchemy 2.0 (emite `LegacyAPIWarning`) | `db.session.get(Model, pk)` (`Session.get`) | `\.query\.get\(` e `\)\.get\(` |
| `Model.query.get_or_404(pk)` | usa `Query.get` (legado) | `db.get_or_404(Model, pk)` (Flask-SQLAlchemy 3.0+) | `get_or_404\(` |
| `engine.execute(...)`, `session.execute("SQL em string")` | removidos no SQLAlchemy 2.0 | `with engine.connect() as c: c.execute(text("..."))` | `engine\.execute\(` e `execute\(\s*["']` |
| `from sqlalchemy.ext.declarative import declarative_base` | movido no SQLAlchemy 2.0 (`MovedIn20Warning`) | `from sqlalchemy.orm import DeclarativeBase` | `ext\.declarative` |

O `Model.query` da Flask-SQLAlchemy (API `Query`) é considerado legado, mas **não** emite aviso fora do `.get()`. Não o reporte como deprecated. Ele pode, no máximo, aparecer como recomendação opcional dentro de outro achado.

## Flask e Werkzeug

| API obsoleta | Situação | Equivalente moderno | Sinal |
|---|---|---|---|
| `@app.before_first_request` | removido no Flask 2.3 | executar a inicialização na fábrica da aplicação, dentro de `app.app_context()` | `before_first_request` |
| `flask.json.JSONEncoder` / `app.json_encoder` | removidos no Flask 2.3 | `app.json = MeuProvider(app)` (`flask.json.provider`) | `JSONEncoder` e `json_encoder` |
| `app.env` / `FLASK_ENV` | removidos no Flask 2.3 | `FLASK_DEBUG` ou `flask run --debug` | `app\.env\b` e `FLASK_ENV` |
| `from flask import escape, Markup` | removidos no Flask 3.0 | `from markupsafe import escape, Markup` | `from flask import .*(escape\|Markup)` |
| `flask.__version__` | deprecated no Flask 3.0 | `importlib.metadata.version("flask")` | `flask\.__version__` |
| `send_file(..., attachment_filename=...)` | removido no Flask 2.2 | `download_name=...` | `attachment_filename` |
| `werkzeug.urls.url_quote`, `url_encode` | removidos no Werkzeug 3.0 | `urllib.parse.quote`, `urlencode` | `werkzeug\.urls` |

## Node.js

| API obsoleta | Situação | Equivalente moderno | Sinal |
|---|---|---|---|
| `new Buffer(...)` | deprecated (DEP0005) | `Buffer.from(...)` / `Buffer.alloc(n)` | `new Buffer\(` |
| `fs.exists(path, cb)` | deprecated (DEP0034) | `fs.access(...)` / `fs.existsSync(...)` | `fs\.exists\(` |
| `crypto.createCipher` / `createDecipher` | deprecated (DEP0106), removidos no Node 22 | `crypto.createCipheriv` / `createDecipheriv` | `createCipher\(` e `createDecipher\(` |
| `util.isArray(x)` e demais `util.is*` | deprecated (DEP0044 e seguintes) | `Array.isArray(x)`, `typeof`, `instanceof` | `util\.is[A-Z]` |
| `require('punycode')` do núcleo | deprecated (DEP0040) | pacote `punycode` do npm ou `url.domainToASCII` | `require\(['"]punycode['"]\)` |
| `url.parse(...)` | API legada | `new URL(...)` | `url\.parse\(` |

## Express 4.x

O Express 4 emite `express deprecated ...` no console para estas assinaturas, e o Express 5 as remove.

| API obsoleta | Equivalente moderno | Sinal |
|---|---|---|
| `res.send(status)` com número | `res.sendStatus(status)` | `res\.send\(\s*\d{3}\s*\)` |
| `res.send(body, status)` / `res.json(obj, status)` | `res.status(status).send(body)` / `res.status(status).json(obj)` | `res\.(send\|json)\([^)]*,\s*\d{3}\s*\)` |
| `req.param(name)` | `req.params[name]`, `req.body[name]` ou `req.query[name]` | `req\.param\(` |
| `app.del(...)` | `app.delete(...)` | `app\.del\(` |
| `res.sendfile(...)` | `res.sendFile(...)` | `res\.sendfile\(` |
| `res.redirect(url, status)` | `res.redirect(status, url)` | `res\.redirect\([^,]+,\s*\d{3}\)` |
| `bodyParser()` sem método | `express.json()` / `express.urlencoded({ extended: true })` | `bodyParser\(\)` |
