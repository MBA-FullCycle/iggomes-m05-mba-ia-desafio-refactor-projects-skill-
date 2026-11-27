# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Estrutura

```
app.py          ponto de entrada: create_app() compõe config, banco, rotas e erros
config/         settings.py — configuração lida do ambiente
errors/         handlers.py — exceções de domínio e handler central de erros (JSON)
database.py     instância do SQLAlchemy, utc_now() e operações de persistência
models/         entidades (Task, User, Category), regras da entidade e consultas
controllers/    casos de uso: validação, regras de negócio e transações
routes/         blueprints HTTP (tasks, users, categories, reports, system)
seed.py         dados de exemplo
```

## Configuração

| Variável | Uso | Padrão |
|---|---|---|
| `PORT` | porta HTTP | `5000` |
| `HOST` | interface de bind | `0.0.0.0` |
| `DEBUG` | modo debug do Flask (`true`/`false`) | `false` |
| `SECRET_KEY` | chave de assinatura do Flask | gerada aleatoriamente a cada boot |
| `DATABASE_URL` | URI do banco (SQLAlchemy) | `sqlite:///tasks.db` |

As senhas são gravadas com hash do Werkzeug (salt + função lenta). Bancos criados por versões anteriores (hash MD5) precisam ser recriados com `python seed.py`.
