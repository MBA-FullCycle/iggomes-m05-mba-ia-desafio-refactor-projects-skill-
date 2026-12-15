# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Configuração (variáveis de ambiente)

| Variável | Uso | Padrão |
|---|---|---|
| `PORT` | porta HTTP | `5000` |
| `HOST` | interface de bind | `0.0.0.0` |
| `DEBUG` | modo debug do Flask (`true`/`false`) | `false` |
| `DATABASE_URL` | URI do banco | `sqlite:///tasks.db` |
| `SECRET_KEY` | assinatura dos tokens de login | gerada aleatoriamente no boot (tokens expiram ao reiniciar) |
| `TOKEN_MAX_AGE_SECONDS` | validade do token | `28800` (8 h) |

## Autenticação

`POST /login` devolve um `token` assinado. `PUT /users/<id>` e `DELETE /users/<id>` exigem `Authorization: Bearer <token>` do próprio usuário ou de um admin; trocar `role` ou `active` exige admin. `POST /users` cria apenas usuários com `role` `user`.

## Estrutura

```
app.py          create_app + execução
config/         settings.py (ambiente)
errors/         exceções de domínio e handler central
database.py     instância do SQLAlchemy, utc_now e commit
models/         entidades, regras simples e acesso a dados
controllers/    casos de uso (tasks, users, categories, reports, auth)
routes/         blueprints HTTP
```
