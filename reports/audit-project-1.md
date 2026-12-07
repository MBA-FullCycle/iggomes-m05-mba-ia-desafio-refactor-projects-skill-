````
================================
RELATÓRIO DE AUDITORIA DE ARQUITETURA
================================
Projeto: code-smells-project
Stack:   Python + Flask 3.1.1 + SQLite (sqlite3)
Arquivos: 4 analisados | ~780 linhas de código

## Resumo
CRITICAL: 6 | HIGH: 5 | MEDIUM: 6 | LOW: 3
APIs deprecated: nenhuma encontrada

## Achados

### [F-01] [CRITICAL] Configuração sensível fixa no código — SECRET_KEY literal e debug ligado em 0.0.0.0
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: app.py:7-8
         app.py:88
         controllers.py:287-289
Descrição: `app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"` e `app.config["DEBUG"] = True` estão fixos no código. O servidor sobe com `app.run(host="0.0.0.0", port=5000, debug=True)`. O mesmo segredo aparece de novo, como literal, em `controllers.py:289`.
Impacto: quem tem acesso ao repositório conhece a chave de sessão. Com o debugger do Werkzeug exposto em todas as interfaces, um atacante pode executar código remotamente pelo console de depuração.
Recomendação: criar um módulo de configuração que leia `SECRET_KEY`, `DEBUG`, `PORT` e o caminho do banco do ambiente. A chave deve ser aleatória quando não vier do ambiente, e o debug deve ficar desligado por padrão.

### [F-02] [CRITICAL] SQL Injection — consultas montadas por concatenação com entrada externa
Anti-pattern: AP-02 | Correção: PT-02
Arquivo: models.py:28
         models.py:47-50
         models.py:57-61
         models.py:68
         models.py:92
         models.py:109-111
         models.py:126-129
         models.py:140
         models.py:148-151
         models.py:155-166
         models.py:174
         models.py:188-192
         models.py:220-224
         models.py:279-281
         models.py:289-299
Descrição: valores vindos da requisição entram direto no texto SQL. Exemplos: `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"` no login, `"... nome LIKE '%" + termo + "%'"` na busca, `"INSERT INTO produtos ... VALUES ('" + nome + "', ..."` e `"UPDATE pedidos SET status = '" + novo_status + "'"`. Ids e quantidades do corpo do pedido (`item["produto_id"]`, `item["quantidade"]`) também são concatenados.
Impacto: o login pode ser burlado com `' OR '1'='1`. Pela busca `?q=` é possível ler, alterar ou apagar qualquer tabela, inclusive as senhas.
Recomendação: usar placeholders `?` com os parâmetros passados à parte em todas as consultas (`cursor.execute(sql, params)`).

### [F-03] [CRITICAL] Dados sensíveis em respostas — senha dos usuários devolvida pela API
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: models.py:79-86
         models.py:95-102
Descrição: `get_todos_usuarios` e `get_usuario_por_id` serializam `"senha": row["senha"]`, e o resultado é devolvido por `GET /usuarios` e `GET /usuarios/<id>`.
Impacto: qualquer cliente anônimo obtém o e-mail e a senha em texto puro de todos os usuários, inclusive do admin.
Recomendação: serializar os usuários com uma lista de campos permitidos, sem `senha`.

### [F-04] [CRITICAL] Dados sensíveis em respostas — segredo da aplicação exposto no `/health`
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: controllers.py:276-290
Descrição: `health_check` devolve `"secret_key": "minha-chave-super-secreta-123"`, além de `"db_path"` e `"debug": True`.
Impacto: qualquer cliente obtém a chave de sessão e detalhes internos sem se autenticar.
Recomendação: remover `secret_key`, `db_path` e `debug` da resposta e manter só o status e as contagens.

### [F-05] [CRITICAL] Operação perigosa exposta sem proteção — rotas `/admin` sem autenticação
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: app.py:47-57
         app.py:59-78
Descrição: `POST /admin/query` executa `cursor.execute(query)` com o SQL recebido em `dados.get("sql")`. `POST /admin/reset-db` roda `DELETE FROM` em todas as tabelas. Nenhuma das duas verifica quem faz a chamada.
Impacto: qualquer cliente anônimo pode ler, alterar ou apagar o banco inteiro.
Recomendação: exigir a chave de administração definida no ambiente (linha "chave de administração" da tabela do PT-08), comparada em tempo constante, e responder 401 sem ela. Se a chave não estiver configurada, as rotas ficam fechadas.

### [F-06] [CRITICAL] Senha em texto puro — gravação e comparação sem hash
Anti-pattern: AP-06 | Correção: PT-09
Arquivo: models.py:126-129
         models.py:109-111
         database.py:75-83
Descrição: `criar_usuario` grava a `senha` recebida sem hash, o login compara `WHERE ... senha = '<texto>'` e o seed insere `"admin123"`, `"123456"` e `"senha123"` em texto puro.
Impacto: um vazamento do banco, que hoje é trivial via F-02, F-03 ou F-05, expõe as senhas reais de todos os usuários.
Recomendação: gravar o hash com salt (`werkzeug.security.generate_password_hash`, que já vem com o Flask), conferir no login com `check_password_hash` e aplicar o hash também ao seed.

### [F-07] [HIGH] God Module — `models.py` junta acesso a dados e regras de vários domínios
Anti-pattern: AP-03 | Correção: PT-03, PT-04, PT-05
Arquivo: models.py:1-314
Descrição: um único módulo concentra o SQL e as regras de produtos, usuários, pedidos e relatórios. A verificação de estoque e o cálculo do total do pedido estão em `models.py:139-146`, e as faixas de desconto do relatório em `models.py:256-262`.
Impacto: nenhuma regra pode ser testada sem banco, e mudar um domínio exige mexer num arquivo que afeta todos os outros.
Recomendação: separar models por domínio, com o acesso a dados, e mover as regras para controllers por domínio.

### [F-08] [HIGH] Regra de negócio na camada HTTP — notificações e regras de status nos controllers
Anti-pattern: AP-07 | Correção: PT-04
Arquivo: controllers.py:52-54
         controllers.py:203-210
         controllers.py:242-250
Descrição: as funções HTTP decidem regras de domínio: a lista de categorias válidas, a lista de status, as reações a `"aprovado"` e `"cancelado"` e as "notificações" de e-mail, SMS e push após criar um pedido, tudo misturado com `request` e `jsonify`.
Impacto: as regras ficam presas ao Flask, não podem ser reaproveitadas nem testadas sem HTTP e tendem a se duplicar.
Recomendação: deixar as rotas só com entrada e saída HTTP e mover as regras para controllers de domínio que não dependem do Flask.

### [F-09] [HIGH] Estado global mutável — conexão SQLite única compartilhada
Anti-pattern: AP-08 | Correção: PT-05
Arquivo: database.py:4-11
Descrição: `db_connection = None` fica no módulo, é atribuída com `global db_connection` e aberta com `check_same_thread=False`. Todas as requisições e threads usam a mesma conexão.
Impacto: requisições concorrentes compartilham cursores e transações, e o `commit` de uma grava o trabalho parcial de outra.
Recomendação: abrir uma conexão por requisição (`flask.g`) e fechá-la no `teardown_appcontext`.

### [F-10] [HIGH] Acoplamento sem injeção de dependência — montagem por efeito de import
Anti-pattern: AP-09 | Correção: PT-05
Arquivo: app.py:1-9
         models.py:1
         controllers.py:3
Descrição: a aplicação é criada no import do módulo (`app = Flask(__name__)` em nível de módulo). Models e controllers importam e chamam `get_db()` diretamente, com o caminho do banco fixo em `database.py:5`.
Impacto: não dá para criar a aplicação com outra configuração, como um banco de teste ou outra porta, nem substituir a conexão.
Recomendação: usar uma fábrica `create_app(config)` que componha configuração, conexão, rotas e handlers, com a conexão obtida pelo contexto da aplicação.

### [F-11] [HIGH] Operação de várias etapas sem transação — criação de pedido e exclusão de produto
Anti-pattern: AP-10 | Correção: PT-10
Arquivo: models.py:133-169
         models.py:65-70
Descrição: `criar_pedido` faz `INSERT` em pedidos, `INSERT` em itens e `UPDATE` de estoque e só depois chama `db.commit()`, sem `rollback` em caso de erro. Como a conexão é global (F-09), o trabalho parcial fica pendente e é gravado pelo próximo `commit` de qualquer requisição. `deletar_produto` apaga o produto e deixa os `itens_pedido` que o referenciam órfãos.
Impacto: um erro no meio do fluxo pode deixar pedido sem itens ou estoque baixado sem pedido. Itens antigos passam a apontar para produtos inexistentes ("Desconhecido").
Recomendação: executar o fluxo numa transação (`with conn:`) com rollback automático em caso de exceção.

### [F-12] [MEDIUM] Consultas N+1 e listagens sem limite
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: models.py:186-200
         models.py:219-232
         models.py:4-8
         models.py:203-207
Descrição: para cada pedido é feita uma consulta de itens, e para cada item uma consulta do nome do produto (`cursor2`/`cursor3` dentro de laços). As listagens fazem `SELECT *` sem limite.
Impacto: `GET /pedidos` faz 1 + P + I consultas, e o tempo de resposta cresce linearmente com o histórico.
Recomendação: buscar os itens com `JOIN` em uma consulta e agrupar em memória. Paginação mudaria o contrato.

### [F-13] [MEDIUM] Validação de entrada ausente ou inconsistente
Anti-pattern: AP-12 | Correção: PT-12
Arquivo: controllers.py:169-170
         controllers.py:239-240
         controllers.py:43-50
         controllers.py:81-90
         controllers.py:118-121
         models.py:139-146
         models.py:275-283
         app.py:61-62
Descrição:
- `dados.get(...)` sobre `request.get_json()` sem checar `None` no login, no status e no `/admin/query`.
- `preco < 0` com `preco` em texto gera `TypeError`.
- O PUT de produto não valida o tamanho do nome nem a categoria, que o POST valida.
- `float(preco_min)` inválido gera 500.
- Itens do pedido sem `produto_id` ou com `quantidade` negativa ou em texto não são validados.
- O PUT de status responde 200 para pedido inexistente.

Impacto: entradas inválidas viram 500 ou gravam dados incoerentes (estoque aumentado por quantidade negativa).
Recomendação: validar tipo, faixa e presença com as mesmas regras na criação e na atualização, e responder 400 ou 404.

### [F-14] [MEDIUM] Tratamento de erro genérico e espalhado
Anti-pattern: AP-13 | Correção: PT-06
Arquivo: controllers.py:10-12
         controllers.py:21-22
         controllers.py:60-62
         controllers.py:95-96
         controllers.py:108-109
         controllers.py:125-126
         controllers.py:133-134
         controllers.py:143-144
         controllers.py:164-165
         controllers.py:185-186
         controllers.py:218-220
         controllers.py:226-227
         controllers.py:234-235
         controllers.py:254-255
         controllers.py:261-262
         controllers.py:291-292
         app.py:77-78
Descrição: 17 blocos `except Exception as e: return jsonify({"erro": str(e)}), 500`, um em cada rota.
Impacto: mensagens internas, inclusive trechos de SQL do sqlite3, vazam para o cliente, e o formato de erro varia (`/health` usa `"detalhes"`).
Recomendação: centralizar o tratamento num error handler, com exceções de domínio mapeadas para 4xx e 500 genérico com log.

### [F-15] [MEDIUM] Regras e código duplicados
Anti-pattern: AP-14 | Correção: PT-13
Arquivo: models.py:12-21
         models.py:31-40
         models.py:304-313
         models.py:178-199
         models.py:211-231
         controllers.py:28-50
         controllers.py:72-90
         controllers.py:242
         models.py:247-253
Descrição:
- A serialização de produto aparece repetida 3 vezes e a de pedido com itens 2 vezes.
- A validação de criar e atualizar produto é copiada e já diverge.
- A lista de status (`controllers.py:242`) e os literais de status nas consultas do relatório ficam em lugares diferentes.

Impacto: uma mudança num campo ou regra precisa ser feita em vários pontos, e as cópias já divergem (ver F-13).
Recomendação: criar funções únicas de serialização e de validação e constantes de domínio (`STATUS_VALIDOS`, `CATEGORIAS_VALIDAS`).

### [F-16] [MEDIUM] `print` como log
Anti-pattern: AP-17 | Correção: PT-16
Arquivo: controllers.py:8
         controllers.py:11
         controllers.py:57
         controllers.py:61
         controllers.py:106
         controllers.py:161
         controllers.py:179
         controllers.py:182
         controllers.py:208-210
         controllers.py:219
         controllers.py:248
         controllers.py:250
         app.py:56
         app.py:83-86
Descrição: os eventos são registrados com `print`, inclusive com dados pessoais (`"Login falhou: " + email`, `"Usuário criado: " + email`).
Impacto: não há níveis nem como desligar a saída, e os e-mails dos usuários vão para o stdout.
Recomendação: usar `logging` com níveis e sem dados pessoais.

### [F-17] [MEDIUM] Responsabilidade no módulo errado — SQL nas camadas de rota e controller
Anti-pattern: AP-18 | Correção: PT-03
Arquivo: app.py:47-78
         controllers.py:264-274
Descrição: as rotas `/admin` em `app.py` abrem o cursor e executam SQL diretamente, e `health_check` em `controllers.py` faz as próprias contagens via `get_db()`, contornando `models.py`.
Impacto: o acesso a dados fica espalhado em três módulos, e nada mostra quem toca no banco.
Recomendação: mover o SQL para models e deixar as rotas e os controllers sem acesso direto à conexão.

### [F-18] [LOW] Magic numbers e strings mágicas
Anti-pattern: AP-19 | Correção: PT-13
Arquivo: models.py:256-262
         controllers.py:47-50
         models.py:247-253
         models.py:150
Descrição: as faixas de desconto (`10000`/`0.1`, `5000`/`0.05`, `1000`/`0.02`), os limites de nome (`2` e `200`) e os status `'pendente'`, `'aprovado'` e `'cancelado'` aparecem como literais soltos.
Impacto: a regra de desconto e os limites ficam escondidos, e mudá-los exige caçar os literais.
Recomendação: extrair constantes nomeadas no domínio.

### [F-19] [LOW] Nomes pouco descritivos
Anti-pattern: AP-20 | Correção: PT-17
Arquivo: controllers.py:56
         models.py:187-192
         models.py:219-224
Descrição: a variável `id` sombreia o builtin (`id = models.criar_produto(...)`), e `cursor2`/`cursor3` não dizem o que consultam.
Impacto: a leitura fica mais difícil e há risco de usar `id()` sombreado.
Recomendação: renomear as variáveis internas (`produto_id`, `cursor_itens`), sem mudar os parâmetros de rota.

### [F-20] [LOW] Imports sem uso
Anti-pattern: AP-21 | Correção: PT-18
Arquivo: database.py:2
         models.py:2
Descrição: `import os` em `database.py` e `import sqlite3` em `models.py` não são usados nesses arquivos.
Impacto: ruído na leitura e falsa impressão de dependência.
Recomendação: remover os imports.

================================
Total: 20 achados
================================

Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]
````
