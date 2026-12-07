````
================================
FASE 3: REFATORAÇÃO CONCLUÍDA
================================
## Nova estrutura do projeto
```
.
├── app.py                         (raiz de composição: create_app() + execução)
├── config/
│   └── settings.py                (lê PORT, HOST, DEBUG, SECRET_KEY, DATABASE_PATH e LOG_LEVEL do ambiente)
├── errors/
│   └── handlers.py                (exceções de domínio + handler central {"erro": ...})
├── models/
│   ├── database.py                (conexão por requisição via g, esquema, seed com hash, migração de senhas)
│   ├── produto_model.py
│   ├── usuario_model.py
│   └── pedido_model.py
├── controllers/
│   ├── produto_controller.py
│   ├── usuario_controller.py
│   ├── pedido_controller.py
│   ├── relatorio_controller.py
│   └── sistema_controller.py
├── views/                         (um Blueprint por domínio)
│   ├── produto_routes.py
│   ├── usuario_routes.py
│   ├── pedido_routes.py
│   └── sistema_routes.py
├── README.md
└── requirements.txt               (sem alterações; nenhuma dependência nova)
```
Os arquivos `models.py`, `controllers.py` e `database.py` foram removidos. O conteúdo deles foi distribuído entre as camadas. Os pacotes novos ocupam os mesmos nomes, então os arquivos antigos não podiam coexistir com eles.

## Validação
  ✓ Aplicação inicia sem erros (`PORT=5055 .venv/bin/python app.py`, porta 5055). O processo ficou de pé, respondeu à primeira requisição e o log não teve traceback nem erro.
  ✓ Endpoints originais: 25/25 requisições coerentes com a linha de base, cobrindo os 19 endpoints do inventário. Nos endpoints sem mudança declarada, o corpo inteiro (sem `criado_em`) é idêntico ao original, inclusive totais de pedidos e relatório.
  ✓ Nenhum segredo literal no código (o grep de AP-01 não encontrou nada).
  ✓ Achados CRITICAL corrigidos: 6/6
  ✓ Rotas protegidas: nenhuma rota passou a exigir credencial. Pela primeira linha da tabela do PT-08, as 2 rotas `/admin` foram bloqueadas: respondem 403 sem executar nada.

Testes extras feitos contra a aplicação refatorada:
  - **Login com SQL Injection** (`' OR '1'='1`): 401.
  - **Busca com `' OR 1=1--`:** 0 resultados, nenhuma injeção.
  - **Login do seed** (`admin@loja.com` / `admin123`): 200.
  - **Senhas no banco:** todas gravadas como `scrypt:...`.
  - **`loja.db` antigo com senha em texto puro:** foi migrado para hash no boot, e o login continuou funcionando.

## Mudanças de contrato declaradas
| Endpoint | O que mudou | Achado |
|---|---|---|
| GET /usuarios | campo `dados[].senha` removido | F-03 |
| GET /usuarios/<id> | campo `dados.senha` removido | F-03 |
| GET /health | campo `secret_key` removido. `debug` passa a refletir a configuração (`false` por padrão) | F-04, F-01 |
| POST /admin/query | passa a responder 403 `{"erro": "Operação desabilitada por segurança"}` sem executar o SQL | F-05 |
| POST /admin/reset-db | passa a responder 403 no mesmo formato, sem apagar dados | F-05 |
| POST /pedidos | quantidade negativa ou não inteira passa a responder 400. Antes era aceita e aumentava o estoque | F-13 |
| Entradas inválidas em geral | corpo ausente, preço em texto ou filtro de preço inválido passam de 500 (com `str(e)`) para 400. Rota inexistente responde 404 em JSON `{"erro": ...}` em vez de HTML | F-13, F-14 |

## Situação dos achados
| Achado | Severidade | Situação | Como |
|---|---|---|---|
| F-01 Configuração sensível fixa no código | CRITICAL | Corrigido | PT-01: `config/settings.py`. `SECRET_KEY` vem do ambiente ou é aleatória no boot, debug fica desligado por padrão, `PORT` e `HOST` vêm do ambiente |
| F-02 SQL Injection | CRITICAL | Corrigido | PT-02: todas as consultas usam `?`. Busca, login e pedidos foram testados com payloads de injeção |
| F-03 Senha devolvida pela API | CRITICAL | Corrigido | PT-07: o model de usuário seleciona e serializa só os campos públicos |
| F-04 Segredo no `/health` | CRITICAL | Corrigido | PT-07: `secret_key` saiu da resposta. `db_path` foi mantido para não mudar o contrato; ele vem da configuração |
| F-05 Rotas `/admin` sem proteção | CRITICAL | Corrigido | PT-08, primeira linha da tabela: as rotas foram bloqueadas com 403. Isso substitui a chave de administração que eu tinha sugerido no relatório, porque o playbook manda usar a primeira linha que resolve |
| F-06 Senha em texto puro | CRITICAL | Corrigido | PT-09: `generate_password_hash` no cadastro e no seed, `check_password_hash` no login, e migração automática das senhas antigas |
| F-07 God Module `models.py` | HIGH | Corrigido | PT-03/PT-04: um model por domínio, só com acesso a dados. As regras foram para os controllers |
| F-08 Regra de negócio na camada HTTP | HIGH | Corrigido | PT-04: rotas finas em `views/`. Validação, status e notificações ficam nos controllers |
| F-09 Conexão global compartilhada | HIGH | Corrigido | PT-05: uma conexão por requisição em `g`, fechada no `teardown_appcontext`. Sem `global` e sem `check_same_thread=False` |
| F-10 Montagem por efeito de import | HIGH | Corrigido | PT-05: `create_app(settings)` compõe configuração, banco, blueprints e handlers |
| F-11 Operação sem transação | HIGH | Corrigido (parcial) | PT-10: pedido, itens e baixa de estoque gravam numa única transação `with conexao:`. Não corrigido: a exclusão de produto continua sem cascata nos itens, porque apagar os itens mudaria as respostas de `GET /pedidos` |
| F-12 N+1 e listagens sem limite | MEDIUM | Corrigido (parcial) | PT-11: os itens dos pedidos vêm numa só consulta `IN` + `LEFT JOIN`, e o relatório numa só agregação. Paginação não foi adicionada porque mudaria o contrato |
| F-13 Validação ausente | MEDIUM | Corrigido (parcial) | PT-12: tipos e corpo nulo viram 400, e o PUT de produto mantém as regras originais via parâmetro. Não corrigido: o PUT de status em pedido inexistente continua respondendo 200, porque responder 404 mudaria o contrato |
| F-14 Tratamento de erro espalhado | MEDIUM | Corrigido | PT-06: handler central em `errors/handlers.py`. Nenhum `except Exception` nem `str(e)` sobrou nas rotas |
| F-15 Código duplicado | MEDIUM | Corrigido | PT-13: serialização única por entidade, validação única de produto, constantes `STATUS_VALIDOS` e `CATEGORIAS_VALIDAS` |
| F-16 `print` como log | MEDIUM | Corrigido | PT-16: `logging` com níveis, sem e-mails (os logs registram ids) |
| F-17 SQL fora dos models | MEDIUM | Corrigido | PT-03: as contagens do health ficam nos models. As rotas `/admin` não acessam mais o banco |
| F-18 Magic numbers | LOW | Corrigido | PT-13: `FAIXAS_DESCONTO`, `NOME_MIN`/`NOME_MAX` e constantes de status |
| F-19 Nomes pouco descritivos | LOW | Corrigido | PT-17: `produto_id`/`usuario_id` internos, sem `cursor2`/`cursor3`. O parâmetro de rota `<int:id>` foi mantido porque é contrato |
| F-20 Imports sem uso | LOW | Corrigido | PT-18: os arquivos com `import os` e `import sqlite3` sem uso foram removidos, e os módulos novos não têm imports sem uso |

## Configuração
| Variável de ambiente | Uso | Padrão |
|---|---|---|
| PORT | porta HTTP | 5000 |
| HOST | interface de bind | 0.0.0.0 |
| DEBUG | modo debug do Flask | false |
| SECRET_KEY | chave da aplicação | gerada aleatoriamente no boot |
| DATABASE_PATH | arquivo SQLite | loja.db |
| LOG_LEVEL | nível de log | INFO |
================================

O ambiente de validação temporário foi apagado e nenhum processo ficou rodando. O `.venv/` continua no projeto; ele é ignorado pelo Git e pode ser apagado com `rm -rf .venv`. O `git status` mostra só as alterações no código. Nada foi commitado nem deixado no índice do Git.
````
