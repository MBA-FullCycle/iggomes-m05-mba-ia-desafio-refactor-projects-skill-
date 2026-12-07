````
================================
FASE 3: REFATORAÇÃO CONCLUÍDA
================================
## Nova estrutura do projeto
```
app.py                      create_app() + execução (porta, host e debug vindos do ambiente)
config/settings.py          configuração lida do ambiente
errors/handlers.py          exceções de domínio + handler central ({"error": ...})
database.py                 db (SQLAlchemy), utc_now(), commit(), init_db()
models/                     task.py, user.py, category.py (entidade, constantes, regras simples, acesso a dados)
controllers/                task_, user_, category_, report_, auth_controller.py
routes/                     task_, user_, report_, category_routes.py (blueprints finos)
seed.py
requirements.txt            flask, flask-sqlalchemy, flask-cors
```

## Validação
  ✓ A aplicação inicia sem erros (`PORT=5056 python app.py`, porta 5056; a 5000 está ocupada pelo ControlCenter do macOS). O processo ficou de pé e o log não tem traceback; o único aviso é o banner padrão do servidor de desenvolvimento.
  ✓ Endpoints originais: 22/22 coerentes com a linha de base (mesmo status e mesmas chaves, descontadas as remoções declaradas).
  ✓ Nenhum segredo literal no código (o grep não encontra `super-secret`, `senha123`, `debug=True`, `md5`, `fake-jwt` nem `'password': self`).
  ✓ Achados CRITICAL corrigidos: 6/6.
  ✓ Rotas protegidas: 2 (`PUT` e `DELETE /users/<id>`) recusam sem credencial (401) e respondem como a linha de base com o token de admin do seed (`joao@email.com`).
  Verificações extras, todas com o resultado esperado:
  - `POST /users` com `role: admin` → 403.
  - Usuário comum alterando outra conta → 403; tentando se promover → 403; alterando o próprio nome → 200.
  - Token antigo `fake-jwt-token-1` → 401; token adulterado → 401; senha errada → 401.
  - Login sem `password` na resposta; hash gravado como `scrypt:...`.
  - Ao excluir uma categoria, as tasks dela ficam com `category_id: null`.

## Mudanças de contrato declaradas
| Endpoint | O que mudou | Achado |
|---|---|---|
| GET /users/<user_id>, POST /users, PUT /users/<user_id> | campo `password` removido da resposta | F-03 |
| POST /login | campo `user.password` removido; o valor de `token` passa a ser assinado e com prazo (mesmo nome de campo) | F-03, F-04 |
| POST /users | `role` diferente de `user` → 403 | F-05 |
| PUT /users/<user_id> | exige `Authorization: Bearer <token>` (401 sem token ou com token inválido; 403 se não for o próprio usuário nem admin; trocar `role`/`active` exige admin) | F-05 |
| DELETE /users/<user_id> | exige `Authorization: Bearer <token>` (401/403 como acima) | F-05 |
| Erros não tratados (404/405/415/500 do framework) | corpo passa de HTML para JSON `{"error": ...}`, com o mesmo status | F-12 |

## Situação dos achados
| Achado | Severidade | Situação | Como |
|---|---|---|---|
| F-01 Segredos literais (SECRET_KEY, SMTP) | CRITICAL | Corrigido | PT-01: `config/settings.py` lê `SECRET_KEY` do ambiente ou gera uma no boot; o serviço SMTP morto com a senha fixa foi removido |
| F-02 Debug ligado com host exposto | CRITICAL | Corrigido | PT-01: `DEBUG` vem do ambiente e o padrão é `false`; `HOST`/`PORT` também vêm do ambiente |
| F-03 Hash de senha nas respostas | CRITICAL | Corrigido | PT-07: `User.to_dict()` com a lista `PUBLIC_FIELDS`; a validação mostrou o campo ausente |
| F-04 Token previsível | CRITICAL | Corrigido | PT-19: `URLSafeTimedSerializer` com `SECRET_KEY` e validade; o token falso recebe 401 |
| F-05 Papel e contas sem identidade | CRITICAL | Corrigido | PT-08: o cadastro público aceita só `user` (403); PUT e DELETE exigem Bearer do próprio usuário ou de admin; papel e status só por admin |
| F-06 MD5 sem salt | CRITICAL | Corrigido | PT-09: `werkzeug.security` (scrypt com salt); o seed regrava os hashes |
| F-07 Regra de negócio nas rotas | HIGH | Corrigido | PT-04: rotas de uma linha; regras nos controllers |
| F-08 Composição por efeito de import | HIGH | Corrigido | PT-05: `create_app()` como raiz de composição; `db.create_all` dentro de `init_db`; `NotificationService` removido |
| F-09 Categoria excluída deixa tasks órfãs | HIGH | Corrigido | PT-10: `Task.detach_category` e a exclusão no mesmo commit, com rollback |
| F-10 N+1 / listagens sem limite | MEDIUM | Corrigido parcialmente | PT-11: `joinedload` em `/tasks`; `GROUP BY` em `/users`, `/categories` e no relatório. Paginação não foi aplicada porque mudaria o contrato |
| F-11 Validação ausente ou inconsistente | MEDIUM | Não corrigido | Transformar os 500 de entradas inválidas em 400 mudaria status de resposta, o que fica fora das mudanças permitidas (seção 7). Mantive as regras originais, e os casos que quebram agora caem no handler central como 500 em JSON |
| F-12 Tratamento de erro espalhado | MEDIUM | Corrigido | PT-06: exceções de domínio + handler central; nenhum `except:` restante |
| F-13 Regras duplicadas | MEDIUM | Corrigido | PT-13: status, papéis, regex de e-mail e `is_overdue` definidos só nos models e reutilizados |
| F-14 `datetime.utcnow()` | MEDIUM | Corrigido | PT-14: `utc_now()` naive em `database.py`; o seed rodou com `-W error::DeprecationWarning` sem falhar |
| F-15 `Model.query.get()` | MEDIUM | Corrigido | PT-14: `db.session.get(...)` nos métodos `get()` dos models |
| F-16 `print` como log | MEDIUM | Corrigido | PT-16: `logging` com ids e sem nomes ou e-mails (o seed, que é um script de linha de comando, mantém a saída no terminal) |
| F-17 CRUD de categorias em report_routes | MEDIUM | Corrigido | PT-03: `routes/category_routes.py` + `category_controller`, com os mesmos caminhos |
| F-18 Regras do model sem uso | MEDIUM | Corrigido | PT-03: os controllers usam `is_overdue`, `is_valid_status`, `is_valid_priority`, `is_admin` |
| F-19 Magic numbers | LOW | Corrigido | PT-13: `MIN/MAX_TITLE_LENGTH`, `MIN_PASSWORD_LENGTH`, `HIGH_PRIORITY_MAX`, `RECENT_ACTIVITY_DAYS`, `DEFAULT_COLOR`, ... |
| F-20 Código verboso / nomes curtos | LOW | Corrigido | PT-17: retornos booleanos diretos, guard clauses, `isinstance`, nomes descritivos (chaves JSON intactas) |
| F-21 Código morto e dependências sem uso | LOW | Corrigido | PT-18: `services/` e `utils/` removidos, imports limpos, `marshmallow`/`requests`/`python-dotenv` fora do `requirements.txt` |

## Configuração
| Variável de ambiente | Uso | Padrão |
|---|---|---|
| PORT | porta HTTP | 5000 |
| HOST | interface de bind | 0.0.0.0 |
| DEBUG | debug do Flask | false |
| DATABASE_URL | URI do banco | sqlite:///tasks.db |
| SECRET_KEY | assinatura dos tokens de login | gerada aleatoriamente no boot (os tokens deixam de valer ao reiniciar) |
| TOKEN_MAX_AGE_SECONDS | validade do token | 28800 |
================================

Observações:
- **Banco precisa de seed novo:** o banco em `instance/tasks.db` (ignorado pelo Git) foi semeado com os novos hashes. Qualquer banco antigo com senhas em MD5 precisa rodar `python seed.py` de novo, senão o login falha.
- **Ambiente limpo:** o diretório temporário de validação foi apagado e nenhum processo ficou rodando. O `git status` mostra só as alterações de código, sem ambiente nem banco. Nada foi commitado.
- **Comando do README:** `python app.py` ainda usa a porta 5000 por padrão. No macOS ela costuma estar ocupada pelo ControlCenter; nesse caso, use `PORT=<outra>`.
````
