````
================================
RELATÓRIO DE AUDITORIA DE ARQUITETURA
================================
Projeto: code-smells-project
Stack:   Python + Flask 3.1.1 + SQLite (sqlite3)
Arquivos: 4 analisados | ~780 linhas de código

## Resumo
CRITICAL: 7 | HIGH: 6 | MEDIUM: 7 | LOW: 3
APIs deprecated: nenhuma encontrada

## Achados

### [F-01] [CRITICAL] Configuração sensível fixa no código — SECRET_KEY literal e debug ligado em 0.0.0.0
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: app.py:7-8, 88
         controllers.py:286-289
Descrição: `app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"` e `app.config["DEBUG"] = True` estão
           fixos no código, e o boot usa `app.run(host="0.0.0.0", port=5000, debug=True)`. O mesmo segredo e
           `"debug": True` / `"db_path": "loja.db"` aparecem de novo como literais no /health. A porta e o
           caminho do banco (database.py:5) também são fixos.
Impacto: a chave vaza junto com o repositório e permite forjar sessões assinadas. O debugger do Werkzeug,
         exposto em todas as interfaces, permite executar código remotamente a partir de qualquer erro 500.
Recomendação: centralizar a configuração num módulo lido do ambiente (SECRET_KEY, DEBUG, PORT, DB_PATH),
              com debug desligado por padrão e chave aleatória quando a variável estiver ausente.

### [F-02] [CRITICAL] SQL Injection — SQL concatenado com dados da requisição em models.py
Anti-pattern: AP-02 | Correção: PT-02
Arquivo: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155-166, 174, 188, 192, 220, 224, 279-281, 289-299
Descrição: todas as consultas de models.py são montadas por concatenação, por exemplo:
           `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"` (login),
           `" AND (nome LIKE '%" + termo + "%' ..."` (busca), os INSERT/UPDATE com `nome`, `descricao`,
           `categoria` e `senha` vindos do JSON, e `str(item["produto_id"])` em criar_pedido sem checar o
           tipo. As linhas 188, 192, 220 e 224 concatenam valores lidos do banco (injeção de segunda ordem).
Impacto: `POST /login` com `{"email": "admin@loja.com' --", "senha": "x"}` entra como admin sem senha.
         `GET /produtos/busca?q=' UNION SELECT ...` extrai a tabela de usuários. Em `POST /pedidos`, um item
         com `"produto_id": "1 OR 1=1"` faz `UPDATE produtos SET estoque = estoque - n WHERE id = 1 OR 1=1`
         e baixa o estoque de todos os produtos. Um nome com apóstrofo quebra o INSERT e gera 500.
Recomendação: usar placeholders `?` com os parâmetros passados à parte em todas as consultas. Na busca,
              montar a cláusula dinâmica com fragmentos fixos e uma lista de parâmetros.

### [F-03] [CRITICAL] Dados sensíveis em respostas — senha dos usuários em GET /usuarios e GET /usuarios/<id>
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: models.py:83, 99
         controllers.py:130-132, 138-140
Descrição: get_todos_usuarios e get_usuario_por_id serializam `"senha": row["senha"]`, e os controllers
           devolvem o dicionário inteiro em `{"dados": usuarios}`.
Impacto: qualquer cliente anônimo obtém e-mail e senha (em texto puro, ver F-07) de todos os usuários,
         inclusive `admin@loja.com` / `admin123`.
Recomendação: serializar usuários com uma lista de campos permitidos (id, nome, email, tipo, criado_em),
              sem a senha.

### [F-04] [CRITICAL] Dados sensíveis em respostas — SECRET_KEY e configuração interna em GET /health
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: controllers.py:276-290
Descrição: health_check devolve no corpo `"secret_key": "minha-chave-super-secreta-123"`, `"debug": True`,
           `"db_path": "loja.db"` e `"ambiente": "producao"`.
Impacto: um endpoint público entrega a chave de assinatura de sessões e confirma que o debugger está ativo,
         o que facilita forjar sessões e explorar F-01.
Recomendação: o health check devolve só status, conexão com o banco e contagens. Remover secret_key, debug
              e db_path da resposta.

### [F-05] [CRITICAL] Operação perigosa sem proteção — POST /admin/query executa SQL arbitrário
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: app.py:59-78
Descrição: `query = dados.get("sql", "")` seguido de `cursor.execute(query)` e `db.commit()`, sem nenhuma
           verificação de quem chama. `CORS(app)` (app.py:9) libera todas as origens.
Impacto: qualquer cliente lê, altera ou apaga qualquer tabela (`{"sql": "SELECT * FROM usuarios"}`,
         `{"sql": "DROP TABLE produtos"}`) e contorna todas as regras da API.
Recomendação: remover o endpoint ou deixá-lo desligado por padrão, habilitado só por configuração explícita.
              SQL livre não tem forma segura de exposição sem autenticação.

### [F-06] [CRITICAL] Operação perigosa sem proteção — POST /admin/reset-db apaga todas as tabelas
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: app.py:47-57
Descrição: executa `DELETE FROM itens_pedido`, `pedidos`, `produtos` e `usuarios` sem WHERE e sem
           verificação de identidade.
Impacto: uma única requisição anônima apaga o catálogo, os pedidos e os usuários.
Recomendação: deixar a rota desligada por padrão e habilitá-la só por configuração explícita, ou removê-la.
              Autenticação real fica fora do escopo.

### [F-07] [CRITICAL] Senha em texto puro — usuários gravados e comparados sem hash
Anti-pattern: AP-06 | Correção: PT-09
Arquivo: models.py:105-111, 122-131
         database.py:75-83
         controllers.py:153-160
Descrição: criar_usuario grava `senha` exatamente como recebida. login_usuario compara
           `... AND senha = '" + senha + "'"`. O seed grava `"admin123"`, `"123456"` e `"senha123"` em texto puro.
Impacto: qualquer vazamento do loja.db (direto ou via F-03 e F-05) expõe as senhas reais dos usuários, que
         costumam ser reutilizadas em outros serviços.
Recomendação: gravar hash com salt (werkzeug.security, que já vem com o Flask) no cadastro e no seed, e
              verificar com check_password_hash no login.

### [F-08] [HIGH] God Module — models.py junta acesso a dados e regras de negócio de todos os domínios
Anti-pattern: AP-03 | Correção: PT-03, PT-04, PT-05
Arquivo: models.py:133-169, 235-273
Descrição: num só arquivo de 314 linhas, models.py mistura o SQL de quatro domínios (produtos, usuários,
           pedidos, relatório) com regras de negócio. criar_pedido valida estoque, calcula o total e dá baixa
           no estoque. relatorio_vendas decide as faixas de desconto
           (`if faturamento > 10000: desconto = faturamento * 0.1`).
Impacto: as regras de pedido e de desconto não podem ser testadas sem banco, e qualquer mudança num domínio
         exige editar o arquivo de todos.
Recomendação: separar models por domínio (produto, usuário, pedido) com acesso a dados parametrizado, e
              deixar as regras de pedido e relatório no model/controller do próprio domínio.

### [F-09] [HIGH] Regra de negócio na camada de rotas — validações de domínio e efeitos de status nos handlers
Anti-pattern: AP-07 | Correção: PT-04
Arquivo: controllers.py:43-54, 208-210, 242-250
Descrição: os handlers registrados como rotas decidem as regras de domínio: limites de preço, estoque e
           tamanho do nome, `categorias_validas = [...]`, a lista de status válidos e os efeitos de cada
           transição (`if novo_status == "cancelado": print("... Devolver estoque.")`), além das
           "notificações" de pedido criado. O cancelamento anuncia a devolução de estoque, mas nenhum código
           a executa.
Impacto: as regras ficam presas ao HTTP e não são reaproveitadas no PUT de produto (que já diverge do POST,
         ver F-16). A regra de cancelamento não é cumprida: o estoque baixado nunca volta.
Recomendação: mover a validação de produto, as transições de status e as notificações para o model/controller
              do domínio. A rota só lê a entrada e devolve a resposta.

### [F-10] [HIGH] Estado global mutável — conexão SQLite única compartilhada entre requisições
Anti-pattern: AP-08 | Correção: PT-05
Arquivo: database.py:4-11
Descrição: `db_connection = None` em nível de módulo, `global db_connection` e
           `sqlite3.connect(db_path, check_same_thread=False)`, reaproveitada por todas as threads do servidor.
Impacto: requisições concorrentes compartilham a mesma transação. O commit de uma grava o trabalho incompleto
         de outra, e o uso simultâneo da conexão entre threads gera erros intermitentes.
Recomendação: uma conexão por requisição (flask.g + teardown_appcontext), com o caminho do banco vindo da
              configuração.

### [F-11] [HIGH] Acoplamento sem injeção de dependência — app montada por efeito de import e get_db() em todo lugar
Anti-pattern: AP-09 | Correção: PT-05
Arquivo: app.py:3-30
         database.py:7-86
         models.py:1
         controllers.py:3, 266
Descrição: app.py cria `app = Flask(__name__)` em nível de módulo e registra as rotas no import. As 15
           funções de models.py, health_check e as rotas /admin chamam `get_db()` diretamente, e o primeiro
           get_db() cria as tabelas e faz o seed como efeito colateral.
Impacto: não há como criar a aplicação com outra configuração ou outro banco (testes, outra porta) sem editar
         o código. Importar qualquer módulo já amarra a aplicação a loja.db.
Recomendação: fábrica `create_app()` que compõe configuração, banco e rotas, com a inicialização do schema e
              do seed explícita na fábrica.

### [F-12] [HIGH] Operação de várias etapas sem transação — criação de pedido
Anti-pattern: AP-10 | Correção: PT-10
Arquivo: models.py:133-169
Descrição: criar_pedido lê o estoque, insere em pedidos, insere cada item e faz
           `UPDATE produtos SET estoque = estoque - ...` em sequência, com um único `db.commit()` no fim e sem
           rollback. Se houver exceção no meio, os INSERTs ficam pendentes na conexão global (F-10) e o próximo
           commit de outra requisição os grava. A checagem de estoque (linha 144) e a baixa (linhas 163-166)
           não são atômicas.
Impacto: podem surgir pedidos sem itens ou estoque baixado sem pedido. Dois pedidos simultâneos podem vender
         o mesmo estoque e deixá-lo negativo.
Recomendação: executar o fluxo numa transação explícita, com commit no sucesso e rollback em qualquer erro.

### [F-13] [HIGH] Operação de várias etapas sem transação — exclusão de produto deixa itens de pedido órfãos
Anti-pattern: AP-10 | Correção: PT-10
Arquivo: models.py:65-70
         controllers.py:98-107
         database.py:46-53
Descrição: `DELETE FROM produtos WHERE id = ...` apaga o produto sem tratar os registros de `itens_pedido`
           que o referenciam. O schema não tem chave estrangeira.
Impacto: pedidos antigos passam a mostrar `"produto_nome": "Desconhecido"` (models.py:196, 228), e o
         histórico de vendas perde a referência ao produto.
Recomendação: tratar os filhos na mesma operação (bloquear a exclusão de produto com pedidos ou desativá-lo
              via `ativo`). Qualquer das duas opções muda o contrato do DELETE.

### [F-14] [MEDIUM] Consultas N+1 — listagem de pedidos e criação de pedido
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: models.py:139-141, 154-156, 187-199, 219-231
Descrição: get_pedidos_usuario e get_todos_pedidos fazem uma consulta de itens por pedido (`cursor2`) e uma
           consulta de nome por item (`cursor3`). criar_pedido consulta cada produto duas vezes.
Impacto: GET /pedidos com P pedidos e I itens executa 1 + P + I consultas, e o tempo cresce com o histórico.
Recomendação: buscar os itens com JOIN em produtos numa única consulta e agrupar em memória; reaproveitar o
              produto lido no primeiro laço de criar_pedido.

### [F-15] [MEDIUM] Listagens sem limite — GET /produtos, /usuarios e /pedidos devolvem a tabela inteira
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: models.py:7, 75, 206
Descrição: `SELECT * FROM produtos`, `SELECT * FROM usuarios` e `SELECT * FROM pedidos` não têm LIMIT nem
           paginação.
Impacto: o tamanho da resposta e o uso de memória crescem com a tabela, e as listagens ficam lentas e pesadas.
Recomendação: paginação opcional (limit/offset) com um padrão que preserve a resposta atual.

### [F-16] [MEDIUM] Validação de entrada ausente ou inconsistente
Anti-pattern: AP-12 | Correção: PT-12
Arquivo: controllers.py:39-50, 81-90, 118-121, 169-170, 195-201, 239-245
         app.py:61-62
         models.py:139-146, 279-283
Descrição: (a) `dados.get(...)` sobre `request.get_json()` sem tratar corpo ausente (login, status do pedido
           e /admin/query); (b) `preco` e `estoque` sem checagem de tipo (`"10" < 0` gera TypeError); (c) o PUT
           de produto não aplica as regras de nome e de categoria do POST; (d) `float(preco_min)` com texto
           inválido estoura; (e) itens do pedido sem validação de `produto_id`/`quantidade`; (f) PUT
           /pedidos/<id>/status de pedido inexistente responde 200 "Status atualizado".
Impacto: entradas inválidas viram 500 com mensagem interna ou gravam dados incoerentes: uma quantidade
         negativa aumenta o estoque e gera total negativo, e o PUT aceita uma categoria que o POST rejeita.
Recomendação: validar corpo, tipos e faixas num ponto único por recurso, com a mesma regra no POST e no PUT,
              respondendo 400/404.

### [F-17] [MEDIUM] Tratamento de erro genérico e espalhado
Anti-pattern: AP-13 | Correção: PT-06
Arquivo: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292
         app.py:77-78
Descrição: há 17 blocos `except Exception as e: return jsonify({"erro": str(e)}), 500` (16 em controllers.py,
           1 em app.py). O /health usa outro formato (`{"status": "erro", "detalhes": ...}`). Erros fora do try
           (app.py:61-62) e rotas inexistentes caem na página HTML padrão do Flask, com o debugger ativo.
Impacto: mensagens internas do SQLite, inclusive trechos do SQL injetado, chegam ao cliente e ajudam a
         explorar F-02. Erros de cliente viram 500, e o formato de erro muda de rota para rota.
Recomendação: handler central (errorhandler para HTTPException e Exception) que responda JSON `{"erro": ...}`,
              com mensagem genérica no 500 e o detalhe registrado no log.

### [F-18] [MEDIUM] Regras e código duplicados — serialização, validação e listagem de pedidos
Anti-pattern: AP-14 | Correção: PT-13
Arquivo: models.py:12-21, 31-40, 79-86, 95-102, 171-201, 203-233, 304-313
         controllers.py:26-50, 66-90
Descrição: o dicionário de produto é montado três vezes e o de usuário duas. get_pedidos_usuario e
           get_todos_pedidos são cópias que só diferem no WHERE. A validação de produto está copiada entre
           criar_produto e atualizar_produto e já divergiu: o PUT perdeu as regras de nome e de categoria.
Impacto: incluir um campo ou corrigir uma regra exige lembrar de todas as cópias, e a divergência existente
         deixa o PUT aceitar o que o POST rejeita.
Recomendação: uma função de serialização por entidade, uma consulta de pedidos parametrizada e uma validação
              única de produto usada por POST e PUT.

### [F-19] [MEDIUM] print como log — e-mails e eventos de negócio no stdout
Anti-pattern: AP-17 | Correção: PT-16
Arquivo: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250
         app.py:56, 83-86
Descrição: há 19 chamadas `print(...)`, algumas com o e-mail do usuário (`print("Login falhou: " + email)`) e
           outras simulando notificações (`print("ENVIANDO EMAIL: ...")`).
Impacto: não há nível nem forma de desligar a saída, e dados pessoais (e-mails, tentativas de login) vão para
         o stdout sem controle.
Recomendação: logging com um logger por módulo e níveis adequados, sem registrar e-mail em claro.

### [F-20] [MEDIUM] Responsabilidade no módulo errado — SQL no ponto de entrada e no controller
Anti-pattern: AP-18 | Correção: PT-03
Arquivo: app.py:47-78
         controllers.py:264-274
Descrição: app.py, que deveria só compor a aplicação, declara rotas próprias e executa `DELETE FROM ...` e SQL
           livre. health_check abre um cursor e faz `SELECT COUNT(*)` em três tabelas em vez de pedir ao model.
Impacto: o acesso a dados fica espalhado em três arquivos, e quem procura o SQL em models.py não encontra
         essas consultas.
Recomendação: mover as consultas para os models e as rotas /admin para o módulo de rotas (ou removê-las, ver
              F-05 e F-06). O ponto de entrada só cria e sobe a app.

### [F-21] [LOW] Magic numbers e strings mágicas — faixas de desconto, limites e status
Anti-pattern: AP-19 | Correção: PT-13
Arquivo: models.py:150, 247, 250, 253, 257-262
         controllers.py:47-50, 242, 247, 249, 285
         app.py:36
Descrição: as faixas `10000/0.1`, `5000/0.05` e `1000/0.02` do relatório, os limites `2` e `200` do nome, os
           status `'pendente'`, `'aprovado'` e `'cancelado'` repetidos em comparações e SQL, e a versão
           `"1.0.0"` repetida em dois arquivos.
Impacto: mudar uma faixa ou um status exige caçar literais em vários arquivos, e um erro de digitação passa
         sem aviso.
Recomendação: constantes nomeadas no model do domínio (status válidos, faixas de desconto, limites do nome).

### [F-22] [LOW] Nomes pouco descritivos e código verboso
Anti-pattern: AP-20 | Correção: PT-17
Arquivo: models.py:146, 187-193, 219-225
         controllers.py:17-20, 200
Descrição: os cursores `cursor2`/`cursor3` e a variável `prod` nas listagens; o teste redundante
           `if not itens or len(itens) == 0`; `total = total + (...)`; e `if produto: return ... else: return ...`
           onde caberia uma guard clause.
Impacto: a leitura fica mais lenta, sem efeito no comportamento.
Recomendação: nomes que digam o conteúdo, `if not itens`, `+=` e guard clauses.

### [F-23] [LOW] Código morto — imports sem uso e retornos nunca lidos
Anti-pattern: AP-21 | Correção: PT-18
Arquivo: database.py:2
         models.py:2, 63, 70, 283
         controllers.py:268
Descrição: `import os` (database.py) e `import sqlite3` (models.py) não são usados. atualizar_produto,
           deletar_produto e atualizar_status_pedido retornam `True`, e nenhum chamador lê o valor.
           `cursor.execute("SELECT 1")` no health é descartado pela consulta seguinte.
Impacto: ruído na leitura. O `return True` sugere um sinal de sucesso que não existe: a atualização de status
         "funciona" mesmo sem nenhuma linha afetada (ver F-16).
Recomendação: remover os imports e os retornos sem uso.

================================
Total: 23 achados
================================

Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]
````
