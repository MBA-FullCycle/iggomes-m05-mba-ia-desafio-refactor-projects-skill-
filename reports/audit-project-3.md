````
================================
RELATÓRIO DE AUDITORIA DE ARQUITETURA
================================
Projeto: task-manager-api
Stack:   Python + Flask 3.0.0 + SQLite (Flask-SQLAlchemy 3.1.1)
Arquivos: 15 analisados | ~1158 linhas de código

## Resumo
CRITICAL: 6 | HIGH: 3 | MEDIUM: 9 | LOW: 3
APIs deprecated: 2 encontradas (F-14, F-15)

## Achados

### [F-01] [CRITICAL] Configuração sensível fixa no código — SECRET_KEY e senha SMTP literais
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: app.py:13
         services/notification_service.py:9-10
Descrição: `app.config['SECRET_KEY'] = 'super-secret-key-123'` e `self.email_password = 'senha123'` (com `self.email_user = 'taskmanager@gmail.com'`) estão escritos no código-fonte versionado.
Impacto: Quem tem acesso ao repositório pode forjar sessões ou tokens assinados com a chave e usar a conta SMTP. Para trocar o segredo, é preciso alterar o código.
Recomendação: Centralizar a configuração num módulo `config` lido do ambiente (`SECRET_KEY` gerada no boot se ausente; credenciais SMTP sem valor padrão literal).

### [F-02] [CRITICAL] Configuração sensível fixa no código — debug ligado com servidor exposto
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: app.py:34
Descrição: `app.run(debug=True, host='0.0.0.0', port=5000)` liga o depurador do Werkzeug escutando em todas as interfaces, e a porta é fixa.
Impacto: Qualquer pessoa na rede que provoque uma exceção chega ao console interativo do depurador, que permite execução remota de código.
Recomendação: Ler `DEBUG` (padrão desligado), `HOST` e `PORT` do ambiente no módulo de configuração.

### [F-03] [CRITICAL] Dados sensíveis em respostas — hash de senha serializado
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: models/user.py:16-25
         routes/user_routes.py:33
         routes/user_routes.py:85
         routes/user_routes.py:129
         routes/user_routes.py:209
Descrição: `User.to_dict()` inclui `'password': self.password` (linha 21). Esse dicionário é devolvido em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`.
Impacto: Qualquer cliente obtém o hash MD5 da senha de qualquer usuário (F-06) e pode quebrá-lo offline em segundos.
Recomendação: Remover `password` da serialização (lista de campos permitidos) e declarar a remoção do campo como mudança de contrato de segurança.

### [F-04] [CRITICAL] Operação perigosa sem proteção — token de login previsível
Anti-pattern: AP-05 | Correção: PT-08 (linha "Token de login previsível") + PT-19
Arquivo: routes/user_routes.py:207-211
Descrição: O login devolve `'token': 'fake-jwt-token-' + str(user.id)`, um token sem assinatura e sem prazo, derivado só do id.
Impacto: Qualquer um fabrica o token de qualquer usuário, inclusive do administrador, sem saber a senha. O token não garante identidade.
Recomendação: Emitir um token assinado com `SECRET_KEY` e com validade (`itsdangerous.URLSafeTimedSerializer`, que já vem com o Flask), no mesmo campo `token`, e verificá-lo nas rotas protegidas por F-05.

### [F-05] [CRITICAL] Operação perigosa sem proteção — papel e contas alterados sem identidade
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: routes/user_routes.py:52
         routes/user_routes.py:71-78
         routes/user_routes.py:92-132
         routes/user_routes.py:134-151
Descrição: O `POST /users` público grava `role = data.get('role', 'user')` aceitando `'admin'`. O `PUT /users/<id>` troca `role`, `active`, `email` e senha de qualquer conta (linhas 102-125), e o `DELETE /users/<id>` apaga qualquer conta e as tasks dela. Nenhuma das três rotas verifica quem chama.
Impacto: Qualquer cliente se cadastra como admin, promove ou desativa contas alheias, troca a senha de outra pessoa (tomada de conta) ou apaga usuários.
Recomendação: Segundo a tabela do PT-08, no `POST /users` aceitar só o papel padrão `user` (403 para outro valor). O projeto tem login, então `PUT` e `DELETE /users/<id>` passam a exigir `Authorization: Bearer <token>` do PT-19: só o próprio usuário ou um admin, e troca de `role`/`active` só por admin (401 sem token, 403 sem permissão).

### [F-06] [CRITICAL] Senha com hash fraco — MD5 sem salt
Anti-pattern: AP-06 | Correção: PT-09
Arquivo: models/user.py:27-32
Descrição: `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()` e `check_password` compara com o mesmo MD5, sem salt.
Impacto: Num vazamento do banco (ou pela exposição de F-03), as senhas são recuperadas por tabela pré-computada. Senhas iguais geram o mesmo hash.
Recomendação: Usar `werkzeug.security.generate_password_hash`/`check_password_hash` (o Werkzeug já vem com o Flask), com salt e derivação lenta. O seed volta a gravar hashes no novo formato.

### [F-07] [HIGH] Regra de negócio na camada de rotas — estatísticas, atraso e validação nas rotas
Anti-pattern: AP-07 | Correção: PT-04
Arquivo: routes/task_routes.py:11-63
         routes/task_routes.py:85-154
         routes/task_routes.py:156-223
         routes/task_routes.py:273-299
         routes/report_routes.py:12-101
         routes/report_routes.py:103-155
         routes/user_routes.py:153-183
Descrição: As funções de rota calculam atraso com `if` aninhados, contam por status e prioridade, calculam `completion_rate` e validam e montam entidades. `summary_report` tem 90 linhas de consultas e laços, e `create_task` tem 70 linhas de validação e montagem.
Impacto: Não dá para testar as regras sem HTTP. Qualquer mudança de regra precisa ser feita em várias rotas, e a camada de rotas fica acoplada ao ORM.
Recomendação: Criar controllers por domínio (tasks, users, reports, categories) que recebem dados já extraídos e devolvem dicionários, deixando as rotas finas.

### [F-08] [HIGH] Acoplamento sem injeção de dependência — app montada por efeitos de import
Anti-pattern: AP-09 | Correção: PT-05
Arquivo: app.py:9-31
         seed.py:2
         services/notification_service.py:5-20
Descrição: A aplicação é criada em nível de módulo e executa `db.create_all()` no import (app.py:30-31). O `seed.py` importa `app` e com isso cria tabelas como efeito colateral. `NotificationService` instancia `smtplib.SMTP(...)` dentro do próprio método, sem receber a dependência.
Impacto: Não é possível montar a app com outra configuração (teste, outro banco), e importar o módulo já toca o banco. O serviço de e-mail não pode ser substituído em testes.
Recomendação: Criar uma fábrica `create_app(config)` como raiz de composição, mantendo `app = create_app()` em `app.py` para o comando `python app.py` e para o seed.

### [F-09] [HIGH] Operação sem consistência — exclusão de categoria deixa tasks órfãs
Anti-pattern: AP-10 | Correção: PT-10
Arquivo: routes/report_routes.py:211-223
         models/task.py:14
Descrição: `delete_category` faz `db.session.delete(cat)` sem tratar as tasks com `category_id` igual (FK `categories.id`, não imposta no SQLite padrão).
Impacto: As tasks ficam apontando para uma categoria inexistente: `category_id` inválido em `/tasks` e contagens inconsistentes em relatórios.
Recomendação: Na mesma transação, desassociar as tasks (`category_id = None`) antes de excluir a categoria, com rollback em falha.

### [F-10] [MEDIUM] Consultas N+1 e listagens sem limite
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: routes/task_routes.py:41-57
         routes/user_routes.py:14-22
         routes/report_routes.py:55-56
         routes/report_routes.py:161-163
Descrição: `GET /tasks` faz `User.query.get` e `Category.query.get` para cada task. `GET /users` acessa `len(u.tasks)` (lazy load) por usuário. O relatório consulta as tasks de cada usuário e `GET /categories` faz um `.count()` por categoria. Todas as listagens devolvem a tabela inteira.
Impacto: O número de consultas cresce linearmente com os registros, e a latência e a carga crescem com a base.
Recomendação: Carregar os relacionamentos de uma vez (eager loading/`joinedload`) ou agregar com `GROUP BY`. Paginação ficaria fora, porque mudaria o contrato.

### [F-11] [MEDIUM] Validação de entrada ausente ou inconsistente
Anti-pattern: AP-12 | Correção: PT-12
Arquivo: routes/task_routes.py:113
         routes/task_routes.py:166-171
         routes/task_routes.py:181-184
         routes/task_routes.py:260-264
         routes/report_routes.py:196-202
         routes/user_routes.py:102-103
         routes/user_routes.py:124-125
Descrição: `priority < 1` com prioridade em texto gera `TypeError` (500). `len(data['title'])` com `null` também. `int(priority)`/`int(user_id)` na busca, com texto, gera `ValueError` (500). `update_category` usa `'name' in data` sem checar corpo nulo (500). `name` e `active` no PUT de usuário são gravados sem validação, e o `color` da categoria nunca é validado.
Impacto: Entrada inválida derruba a requisição com 500 em vez de 4xx e grava dados inconsistentes (nome vazio, `active` como texto).
Recomendação: Validar tipo e faixa na borda (controller), com a mesma regra em criação e atualização, levantando `ValidationError` (400).

### [F-12] [MEDIUM] Tratamento de erro genérico e espalhado
Anti-pattern: AP-13 | Correção: PT-06
Arquivo: routes/task_routes.py:62
         routes/task_routes.py:137
         routes/task_routes.py:151
         routes/task_routes.py:204
         routes/task_routes.py:221
         routes/task_routes.py:236
         routes/user_routes.py:87
         routes/user_routes.py:130
         routes/user_routes.py:149
         routes/report_routes.py:186
         routes/report_routes.py:207
         routes/report_routes.py:221
         utils/helpers.py:46-50
         utils/helpers.py:88
Descrição: Há `except:` sem tipo e `try/except` repetido em cada rota. Não existe handler central, e 404/405/500 não tratados caem nas páginas HTML padrão do Flask, enquanto as rotas respondem JSON `{'error': ...}`.
Impacto: Os erros reais são engolidos (difícil diagnosticar) e o formato da resposta de erro é inconsistente.
Recomendação: Criar exceções de domínio e registrar error handlers centrais que respondem `{'error': mensagem}` com o status adequado.

### [F-13] [MEDIUM] Regras e código duplicados
Anti-pattern: AP-14 | Correção: PT-13
Arquivo: routes/task_routes.py:110
         routes/task_routes.py:177
         models/task.py:39
         utils/helpers.py:75
         utils/helpers.py:110-116
         routes/user_routes.py:61
         routes/user_routes.py:71
         routes/user_routes.py:106
         routes/user_routes.py:120
         routes/task_routes.py:17-39
         routes/task_routes.py:71-80
         routes/task_routes.py:283-287
         routes/user_routes.py:171-180
         routes/report_routes.py:34-36
         routes/report_routes.py:132-135
Descrição: A lista de status aparece em 5 lugares, a de papéis e a regex de e-mail em 3 cada, e a regra de "atrasada" em 6 cópias (além de `Task.is_overdue`). A serialização de task em `get_tasks` repete `Task.to_dict()`. As constantes de `utils/helpers.py` existem, mas não são usadas.
Impacto: Mudar uma regra (por exemplo, um novo status) exige editar várias cópias, com risco de divergência.
Recomendação: Uma fonte única de constantes e regras (no model) usada por todos os controllers.

### [F-14] [MEDIUM] Uso de API deprecated — `datetime.utcnow()`
Anti-pattern: AP-15 | Correção: PT-14
Arquivo: models/task.py:15-16
         models/task.py:52
         models/user.py:14
         models/category.py:11
         routes/task_routes.py:31
         routes/task_routes.py:72
         routes/task_routes.py:215
         routes/task_routes.py:285
         routes/user_routes.py:172
         routes/report_routes.py:35
         routes/report_routes.py:42
         routes/report_routes.py:45
         routes/report_routes.py:71
         routes/report_routes.py:133
         services/notification_service.py:35
         utils/helpers.py:38
         seed.py:66-74
Descrição: `datetime.utcnow` é usado em defaults de colunas e em comparações. A API é deprecated a partir do Python 3.12, e o projeto não fixa a versão do Python.
Impacto: Gera `DeprecationWarning` no 3.12+ e corre risco de remoção futura.
Recomendação: Uma função única `utc_now()` que devolve `datetime.now(timezone.utc).replace(tzinfo=None)` (mantém naive, sem mudar o comportamento).

### [F-15] [MEDIUM] Uso de API deprecated — `Model.query.get()`
Anti-pattern: AP-15 | Correção: PT-14
Arquivo: routes/task_routes.py:42
         routes/task_routes.py:51
         routes/task_routes.py:67
         routes/task_routes.py:117
         routes/task_routes.py:122
         routes/task_routes.py:158
         routes/task_routes.py:188
         routes/task_routes.py:195
         routes/task_routes.py:227
         routes/user_routes.py:29
         routes/user_routes.py:94
         routes/user_routes.py:136
         routes/user_routes.py:155
         routes/report_routes.py:105
         routes/report_routes.py:192
         routes/report_routes.py:213
Descrição: `Query.get(pk)` é legado no SQLAlchemy 2.0, que é exigido pelo flask-sqlalchemy==3.1.1, e emite `LegacyAPIWarning`.
Impacto: Gera avisos em execução, e a API será removida em versões futuras.
Recomendação: Trocar por `db.session.get(Model, pk)`.

### [F-16] [MEDIUM] `print` como log
Anti-pattern: AP-17 | Correção: PT-16
Arquivo: routes/task_routes.py:149
         routes/task_routes.py:153
         routes/task_routes.py:219
         routes/task_routes.py:234
         routes/user_routes.py:83
         routes/user_routes.py:89
         routes/user_routes.py:147
         services/notification_service.py:21
         services/notification_service.py:24
         utils/helpers.py:39-41
Descrição: `print(f"Usuário criado: {user.id} - {user.name}")`, `print(f"ERRO: {str(e)}")`, `print(f"Email enviado para {to}")` e similares.
Impacto: Não há nível nem como desligar a saída, que carrega dados pessoais (nome, e-mail) e detalhes de exceção.
Recomendação: Usar `logging` com logger por módulo, sem dados pessoais.

### [F-17] [MEDIUM] Responsabilidade no módulo errado — CRUD de categorias em report_routes
Anti-pattern: AP-18 | Correção: PT-03
Arquivo: routes/report_routes.py:157-223
Descrição: `GET/POST /categories` e `PUT/DELETE /categories/<cat_id>` são declarados no blueprint `reports`.
Impacto: Quem procura o recurso categoria não o encontra no módulo esperado, e mudanças em relatórios e categorias se misturam.
Recomendação: Mover para rotas e controller próprios de categorias, com os mesmos caminhos.

### [F-18] [MEDIUM] Responsabilidade no módulo errado — regras do model sem uso e reimplementadas nas rotas
Anti-pattern: AP-18 | Correção: PT-03
Arquivo: models/task.py:38-60
         models/user.py:34-38
Descrição: `Task.validate_status`, `Task.validate_priority`, `Task.is_overdue` e `User.is_admin` não são chamados por nenhum código. As rotas reimplementam as mesmas regras (ver F-13).
Impacto: O model parece ser a fonte da regra, mas não é. Corrigir o model não muda o comportamento.
Recomendação: Fazer os controllers usarem as regras do model e remover as cópias.

### [F-19] [LOW] Magic numbers e strings mágicas
Anti-pattern: AP-19 | Correção: PT-13
Arquivo: routes/task_routes.py:96
         routes/task_routes.py:99
         routes/task_routes.py:104
         routes/task_routes.py:113
         routes/user_routes.py:64
         routes/user_routes.py:115
         routes/report_routes.py:45
         routes/report_routes.py:129
         routes/report_routes.py:180
         models/task.py:46
Descrição: Limites `3`/`200` do título, `4` da senha, faixa `1`–`5` de prioridade, `days=7`, `priority <= 2` como "alta prioridade" e `'#000000'` aparecem como literais soltos.
Impacto: O significado fica implícito, e um limite pode ser alterado numa cópia e esquecido em outra.
Recomendação: Constantes nomeadas no model (`MIN_TITLE_LENGTH`, `HIGH_PRIORITY_MAX`, `RECENT_DAYS`, ...).

### [F-20] [LOW] Nomes pouco descritivos e código verboso
Anti-pattern: AP-20 | Correção: PT-17
Arquivo: models/task.py:38-60
         models/user.py:34-38
         utils/helpers.py:21-23
         utils/helpers.py:53-55
         routes/task_routes.py:141
         routes/task_routes.py:210
         utils/helpers.py:103
         routes/report_routes.py:24-28
Descrição: `if cond: return True else: return False`, `if` aninhados em `is_overdue`, `type(tags) == list` em vez de `isinstance` e nomes como `p1`…`p5`, `t`, `u`, `cat`, `d`.
Impacto: Leitura mais lenta e mais chance de erro em manutenção.
Recomendação: Retornar a expressão booleana, usar guard clauses e `isinstance`, e dar nomes descritivos às variáveis internas (sem mexer nas chaves JSON).

### [F-21] [LOW] Código morto, imports e dependências sem uso
Anti-pattern: AP-21 | Correção: PT-18
Arquivo: app.py:7
         routes/task_routes.py:7
         routes/user_routes.py:6
         routes/report_routes.py:7-8
         models/task.py:3
         utils/helpers.py:1-116
         services/notification_service.py:1-48
         requirements.txt:4-6
Descrição: Há imports não usados (`os, sys, json` em app.py; `json, os, sys, time` em task_routes; `hashlib, json` em user_routes; `format_date, calculate_percentage, json` em report_routes; `json` em models/task.py). `NotificationService` nunca é importado, nenhuma função ou constante de `utils/helpers.py` é chamada, e `marshmallow`, `requests` e `python-dotenv` não são importados por nenhum arquivo.
Impacto: Confunde a leitura, sugere funcionalidades (notificação) que não existem e infla as dependências instaladas.
Recomendação: Remover imports, módulos e dependências sem uso.

================================
Total: 21 achados
================================

Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]
````
