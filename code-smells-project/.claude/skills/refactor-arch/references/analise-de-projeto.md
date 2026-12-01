# Heurísticas de análise de projeto (Fase 1)

Toda conclusão da Fase 1 precisa de um sinal observável no projeto. Se nenhum sinal confirmar um campo, escreva **"não identificado"** e diga o que foi encontrado. Não preencha por suposição.

A Fase 1 só lê: não crie arquivos, não instale dependências e não inicie a aplicação.

## 1. Conjunto de arquivos analisados

1. Liste os arquivos do projeto (o diretório onde a sessão começou):
   - com Git: `git ls-files -co --exclude-standard .`
   - sem Git: `find . -type f`
2. **Exclua sempre:**
   - `.claude/` (a própria Skill) e `.git/`;
   - dependências e artefatos: `node_modules/`, `.venv/`, `venv/`, `env/`, `vendor/`, `__pycache__/`, `dist/`, `build/`, `target/`, `instance/`;
   - bancos de dados: `*.db`, `*.sqlite`, `*.sqlite3`;
   - manifestos e lockfiles: `package.json`, `package-lock.json`, `yarn.lock`, `requirements*.txt`, `pyproject.toml`, `Pipfile*`, `poetry.lock`, `pom.xml`, `build.gradle*`, `go.mod`, `go.sum`, `Gemfile*`, `composer.*`;
   - documentação e coleções de requisições: `*.md`, `*.txt`, `*.http`, `*.rest`, `*.json` de exemplo;
   - ambiente e configuração local: `.env*`, `.gitignore`, `.editorconfig`.
3. **Arquivos-fonte** são os que sobram com extensão de código: `.py`, `.js`, `.mjs`, `.cjs`, `.ts`, `.java`, `.go`, `.rb`, `.php` ou `.cs`.
   - Conte todos, inclusive módulos vazios como `__init__.py`.
   - Esse número é o campo "arquivos analisados".
   - Some as linhas desses arquivos com `wc -l` para o cabeçalho do relatório.
4. Leia **todos** os arquivos-fonte por inteiro. Leia também os manifestos e o README do projeto: eles são evidência, mesmo fora da contagem.

## 2. Linguagem

| Sinal | Conclusão |
|---|---|
| Arquivos `.py` + `requirements.txt`, `pyproject.toml`, `setup.py` ou `Pipfile` | Python |
| Arquivos `.js`/`.mjs`/`.cjs` + `package.json` | JavaScript (Node.js) |
| Arquivos `.ts` + `tsconfig.json` | TypeScript (Node.js) |
| `.java` + `pom.xml` ou `build.gradle` | Java |
| `.go` + `go.mod` | Go |
| `.rb` + `Gemfile` | Ruby |
| `.php` + `composer.json` | PHP |
| `.cs` + `*.csproj` | C# |

Se houver mais de uma linguagem, informe a dominante pela contagem de arquivos-fonte e cite as demais.

## 3. Framework e dependências

1. Leia as dependências declaradas no manifesto. Informe a versão **como está declarada** (`==3.1.1`, `^4.18.2`). Se houver lockfile, a versão resolvida pode ir entre parênteses.
2. Confirme o framework pelos imports e pela forma de declarar rotas:

| Dependência ou import | Framework | Sinal de rota |
|---|---|---|
| `flask` / `from flask import Flask` | Flask | `@<app>.route(...)`, `@<blueprint>.route(...)`, `<app>.add_url_rule(...)`, `Blueprint(...)` |
| `fastapi` / `from fastapi import FastAPI` | FastAPI | `@<app>.get/post/put/delete(...)`, `APIRouter` |
| `django` | Django | `path(...)` / `re_path(...)` em `urls.py` |
| `express` / `require('express')` ou `import express` | Express | `<app>.get/post/put/patch/delete(...)`, `express.Router()`, `<router>.<método>(...)` |
| `fastify`, `koa`, `@nestjs/core` | Fastify, Koa, NestJS | `fastify.<método>`, `router.<método>`, decorators `@Get()` |
| `spring-boot-starter-web` | Spring Boot | `@RestController`, `@GetMapping`, `@PostMapping` |

3. Liste as demais dependências de execução (extensões do framework, drivers, utilitários), como "Dependencies" no exemplo do relatório.

## 4. Banco de dados

| Sinal | Conclusão |
|---|---|
| `import sqlite3`, `sqlite3.connect(...)` | SQLite com driver direto (SQL escrito à mão) |
| `require('sqlite3')`, `new sqlite3.Database(...)` | SQLite com driver direto; o caminho `':memory:'` indica banco em memória |
| `flask_sqlalchemy`, `SQLALCHEMY_DATABASE_URI`, `create_engine(...)` | SQLAlchemy (ORM); o banco sai do prefixo da URI: `sqlite:///`, `postgresql://`, `mysql://` |
| `psycopg2`, `pg`, `mysql2`, `pymysql` | PostgreSQL ou MySQL com driver direto |
| `mongoose`, `pymongo`, `mongodb` | MongoDB |
| `sequelize`, `typeorm`, `prisma`, `django.db` | ORM correspondente; o banco sai da configuração de conexão |

- **Tabelas:** procure `CREATE TABLE <nome>`, classes de model do ORM (`class X(db.Model)` e `__tablename__`) e migrations.
- **Local do arquivo:** informe onde fica o arquivo do banco quando for SQLite, por exemplo o nome do arquivo ou `:memory:`.

## 5. Domínio

Descreva o domínio em uma linha a partir dos substantivos dominantes em tabelas, models, prefixos de rota e dados de seed. Exemplos:
- livros, autores e empréstimos → biblioteca;
- faturas, clientes e pagamentos → faturamento.

Liste as entidades principais entre parênteses. Se o fluxo principal tiver nome próprio nas rotas (por exemplo `/reservas` ou `/assinaturas`), mencione-o.

## 6. Arquitetura atual

Descreva a árvore de diretórios (até dois níveis, já com as exclusões) e classifique pelo que o código **faz**, não pelo nome dos arquivos:

| Classificação | Sinais |
|---|---|
| **Monolito plano** | Poucos arquivos na raiz. O mesmo arquivo declara rotas e executa SQL, ou acessa dados e aplica regras de negócio. Nomes como `models.py` ou `controllers.py` podem existir, mas sem cumprir a responsabilidade do nome. |
| **God Class / God Module** | Uma única classe ou módulo registra rotas, abre conexão com o banco, cria tabelas e implementa as regras. |
| **Camadas parciais** | Diretórios por camada (`models/`, `routes/`, `services/`, `utils/` e outros). Verifique se cada camada é usada e se respeita a responsabilidade. |
| **MVC completo** | Models, Views/Routes e Controllers separados, com dependências numa só direção, configuração e tratamento de erros centralizados. |

Para cada diretório ou módulo que pareça uma camada:
- Confirme se ele é importado por alguém. Busque o nome do módulo nos imports com `grep -rn "import <nome>\|from <pacote>.<nome>\|require(.*<nome>"`. Uma camada que ninguém importa é **"existente, mas sem uso"**.
- Anote o que cada camada realmente contém (SQL? regras? HTTP?). Isso alimenta a Fase 2.

Se o projeto já tem separação de responsabilidades, diga isso com as palavras do relatório, por exemplo "já possui camadas `models/` e `routes/`".

## 7. Inventário de endpoints

Liste **cada combinação de método HTTP e caminho** declarada no projeto. Essa lista é a referência da validação da Fase 3.

| Forma de declaração | Como contar |
|---|---|
| `@app.route('/x')` sem `methods` | 1 endpoint `GET /x` |
| `@app.route('/x', methods=['GET', 'POST'])` | 2 endpoints: `GET /x` e `POST /x` |
| `app.add_url_rule('/x', 'nome', func, methods=['PUT'])` | 1 endpoint `PUT /x`; sem `methods`, `GET` |
| `Blueprint(..., url_prefix='/api')` + `@bp.route('/x')` | caminho final `/api/x` |
| `app.get('/x', ...)`, `router.post('/x', ...)` | 1 endpoint por chamada; some o prefixo de `app.use('/prefixo', router)` |
| `app.use(...)` sem método e sem caminho de recurso | middleware, não é endpoint |

Confira a contagem com `grep -rnE` sobre os padrões da tabela antes de imprimir. Informe o total e a lista no formato `MÉTODO /caminho`.

## 8. Como executar (só registrar)

Registre, sem executar, como a aplicação é iniciada, para uso na Fase 3:
- **Comandos:** a seção de execução do README ("Como rodar", "Usage", "Getting started"), `scripts.start` do `package.json`, o bloco `if __name__ == '__main__':` com `app.run(...)`, e scripts de seed citados no README.
- **Porta:** a porta usada e se ela está fixa no código ou vem do ambiente.
- **Banco:** onde o banco é criado: no import, no boot, na primeira requisição ou por script.
