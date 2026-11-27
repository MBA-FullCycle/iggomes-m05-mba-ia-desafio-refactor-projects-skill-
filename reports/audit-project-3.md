````
================================
RELATÓRIO DE AUDITORIA DE ARQUITETURA
================================
Projeto: task-manager-api
Stack:   Python + Flask 3.0.0 + SQLite (Flask-SQLAlchemy 3.1.1)
Arquivos: 15 analisados | ~1158 linhas de código

## Resumo
CRITICAL: 6 | HIGH: 2 | MEDIUM: 11 | LOW: 3
APIs deprecated: 2 encontradas (F-16, F-17)

## Achados

### [F-01] [CRITICAL] Configuração sensível fixa no código — SECRET_KEY e debug em app.py
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: app.py:11-13
         app.py:34
Descrição: `app.config['SECRET_KEY'] = 'super-secret-key-123'` é um literal versionado. A URI do banco também é fixa. O servidor sobe com `app.run(debug=True, host='0.0.0.0', port=5000)`, ou seja, debug ligado e escutando em todas as interfaces, e a porta não pode ser trocada pelo ambiente.
Impacto: quem tem acesso ao repositório conhece a chave de assinatura de sessão. Com debug ligado e exposto na rede, qualquer exceção abre o depurador interativo do Werkzeug, o que permite execução remota de código.
Recomendação: criar um módulo de configuração que leia SECRET_KEY, DATABASE_URL, PORT e DEBUG do ambiente, com SECRET_KEY aleatória quando não definida e debug desligado por padrão.

### [F-02] [CRITICAL] Configuração sensível fixa no código — credenciais SMTP no serviço de notificação
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: services/notification_service.py:7-10
Descrição: o construtor fixa `self.email_host = 'smtp.gmail.com'`, `self.email_user = 'taskmanager@gmail.com'` e `self.email_password = 'senha123'`.
Impacto: a senha da conta de e-mail fica exposta a qualquer pessoa com acesso ao código ou ao histórico do Git. Trocá-la exige alterar o código.
Recomendação: ler host, porta, usuário e senha SMTP do ambiente pela configuração central, sem valor padrão para a senha. O módulo, porém, não é usado (ver F-22).

### [F-03] [CRITICAL] Dados sensíveis em respostas — hash da senha devolvido pela API
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: models/user.py:16-25
         routes/user_routes.py:33
         routes/user_routes.py:85
         routes/user_routes.py:129
         routes/user_routes.py:209
Descrição: `User.to_dict()` inclui `'password': self.password` (linha 21). Esse dicionário é devolvido em GET /users/<id>, POST /users, PUT /users/<id> e POST /login (`'user': user.to_dict()`). Só GET /users, que monta o dicionário à mão, omite o campo.
Impacto: qualquer cliente obtém o hash MD5 sem salt de qualquer usuário (por exemplo, GET /users/1) e pode quebrá-lo por tabela pré-computada em segundos (ver F-06).
Recomendação: remover `password` da serialização pública de User com uma lista explícita de campos permitidos, e usar a mesma serialização em todas as rotas.

### [F-04] [CRITICAL] Operação perigosa exposta sem proteção — papel de administrador definido pelo cliente
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: routes/user_routes.py:52
         routes/user_routes.py:71-78
         routes/user_routes.py:119-125
Descrição: POST /users lê `role = data.get('role', 'user')` e grava `user.role = role` aceitando `'admin'`. PUT /users/<id> troca `role` e `active` de qualquer usuário. Nenhum dos dois verifica quem faz a chamada.
Impacto: qualquer cliente anônimo cria uma conta `admin` ou promove, rebaixa e desativa contas alheias (escalada de privilégio).
Recomendação: no endpoint público de criação, rejeitar ou ignorar o campo de privilégio e gravar sempre o papel padrão. A troca de papel e de status exige autenticação e autorização, que o projeto não tem.

### [F-05] [CRITICAL] Operação perigosa exposta sem proteção — token de login previsível
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: routes/user_routes.py:207-211
Descrição: o login devolve `'token': 'fake-jwt-token-' + str(user.id)`. O token é só o id concatenado a um prefixo fixo, sem assinatura, e nenhuma rota o verifica.
Impacto: qualquer cliente forja o token de qualquer usuário sem senha. Um consumidor que confie nele para autorizar ações fica sem proteção nenhuma.
Recomendação: emitir um token real e assinado, e verificá-lo nas rotas protegidas. Isso significa criar autenticação.

### [F-06] [CRITICAL] Senha com hash fraco — MD5 sem salt
Anti-pattern: AP-06 | Correção: PT-09
Arquivo: models/user.py:27-32
Descrição: `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()`, e `check_password` compara com o mesmo MD5. Não há salt, e a comparação não é de tempo constante.
Impacto: um vazamento do banco, ou a própria API (F-03), expõe senhas recuperáveis por rainbow table. Senhas iguais geram hashes iguais.
Recomendação: usar um hash lento com salt, como `werkzeug.security.generate_password_hash`/`check_password_hash`, que o Flask já instala. Os hashes MD5 legados devem continuar sendo aceitos no login e ser migrados no primeiro acesso.

### [F-07] [HIGH] Regra de negócio na camada de rotas — validações, estatísticas e cascata nas funções de rota
Anti-pattern: AP-07 | Correção: PT-04
Arquivo: routes/task_routes.py:11-63
         routes/task_routes.py:85-154
         routes/task_routes.py:156-223
         routes/task_routes.py:273-299
         routes/report_routes.py:12-101
         routes/report_routes.py:103-155
         routes/user_routes.py:42-90
         routes/user_routes.py:134-151
Descrição: as funções de rota têm de 20 a 90 linhas, com `if`/`for` aninhados sobre dados de domínio. `summary_report` faz 17 consultas e calcula atraso, produtividade e taxas de conclusão. `create_task` e `update_task` validam título, status, prioridade, datas e tags. `delete_user` apaga todas as tasks do usuário (`for t in tasks: db.session.delete(t)`) como regra implícita da rota.
Impacto: as regras não podem ser testadas sem HTTP nem reaproveitadas, e cada endpoint reimplementa as mesmas regras com pequenas divergências (F-13 a F-15).
Recomendação: mover as regras e as consultas para controllers por domínio (tasks, users, categories, reports) e para métodos dos models. As rotas só leem a entrada, chamam o controller e devolvem a resposta.

### [F-08] [HIGH] Acoplamento sem injeção de dependência — aplicação montada por efeito de import
Anti-pattern: AP-09 | Correção: PT-05
Arquivo: app.py:9-31
         services/notification_service.py:12-17
Descrição: `app = Flask(__name__)`, a configuração, o registro dos blueprints e `db.create_all()` rodam no nível do módulo, então importar `app` (como faz seed.py:2) já cria tabelas. Não existe fábrica de aplicação. `NotificationService.send_email` instancia `smtplib.SMTP(...)` dentro do método.
Impacto: não dá para criar a aplicação com outra configuração (teste, outro banco) sem efeitos colaterais, e o envio de e-mail não pode ser substituído por um dublê.
Recomendação: criar `create_app(config)` que componha configuração, extensões, blueprints e handlers e crie as tabelas dentro do contexto. O ponto de entrada `app.py` continua expondo `app`.

### [F-09] [MEDIUM] Consultas N+1 — consulta por item em listagens e relatórios
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: routes/task_routes.py:41-57
         routes/user_routes.py:22
         routes/report_routes.py:53-56
         routes/report_routes.py:159-163
         routes/report_routes.py:15-28
         routes/task_routes.py:275-281
Descrição: GET /tasks faz `User.query.get(t.user_id)` e `Category.query.get(t.category_id)` para cada task. GET /users faz `len(u.tasks)` com carga preguiçosa por usuário. O relatório faz `Task.query.filter_by(user_id=u.id).all()` por usuário, e GET /categories faz `.count()` por categoria. Além disso, há 12 e 5 `count()` separados que caberiam numa agregação `GROUP BY`.
Impacto: o número de consultas cresce linearmente com o volume (1 + 2N em GET /tasks) e degrada a latência.
Recomendação: usar eager loading (`joinedload`/`selectinload`) e agregações (`func.count` com `group_by`) no controller.

### [F-10] [MEDIUM] Listagens sem limite — endpoints devolvem a tabela inteira
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: routes/task_routes.py:14
         routes/task_routes.py:266
         routes/user_routes.py:12
         routes/report_routes.py:159
Descrição: GET /tasks, GET /tasks/search, GET /users e GET /categories executam `.all()` sem `limit`/`offset`. O próprio seed registra a pendência ("Endpoints retornam todos os registros").
Impacto: com volume real, as respostas ficam grandes, consomem memória e tempo, e abrem espaço para negação de serviço.
Recomendação: aceitar paginação opcional por query string sem mudar o formato da resposta padrão (lista JSON).

### [F-11] [MEDIUM] Validação de entrada ausente ou inconsistente — tipos não checados e PUT mais permissivo que POST
Anti-pattern: AP-12 | Correção: PT-12
Arquivo: routes/task_routes.py:96-100
         routes/task_routes.py:113
         routes/task_routes.py:166-170
         routes/task_routes.py:182
         routes/task_routes.py:261
         routes/task_routes.py:264
         routes/report_routes.py:180
         routes/report_routes.py:196-202
         routes/user_routes.py:102-103
         routes/user_routes.py:124-125
Descrição: `priority < 1` com `priority` em texto e `len(title)` com título numérico ou nulo geram `TypeError`. `int(priority)`/`int(user_id)` na busca geram `ValueError`. PUT /categories usa `'name' in data` sem checar se `data` é nulo e aceita nome vazio, que o POST rejeita. `color` não é validada, embora `is_valid_color` exista. PUT /users aceita `name` vazio ou nulo e `active` de qualquer tipo.
Impacto: entradas inválidas resultam em 500 (em HTML, fora do formato JSON da API) em vez de 400, e o banco aceita dados que a criação rejeitaria.
Recomendação: centralizar a validação por recurso no controller, com as mesmas regras para criação e atualização, checando tipo e faixa, e respondendo 400 com `{'error': ...}`.

### [F-12] [MEDIUM] Tratamento de erro genérico e espalhado — `except:` sem tipo e sem handler central
Anti-pattern: AP-13 | Correção: PT-06
Arquivo: routes/task_routes.py:62
         routes/task_routes.py:137
         routes/task_routes.py:151-153
         routes/task_routes.py:204
         routes/task_routes.py:221-223
         routes/task_routes.py:236
         routes/user_routes.py:87-89
         routes/user_routes.py:130
         routes/user_routes.py:149
         routes/report_routes.py:186
         routes/report_routes.py:207
         routes/report_routes.py:221
         utils/helpers.py:46-50
         utils/helpers.py:88
Descrição: são 12 `except:` sem tipo, que engolem inclusive `KeyboardInterrupt`/`SystemExit`, e vários `except Exception as e` que imprimem `str(e)`. Cada rota tem seu próprio `try/except`, e app.py não registra nenhum `errorhandler`. `get_tasks` embrulha a função inteira e devolve `'Erro interno'` para qualquer falha.
Impacto: erros reais ficam mascarados, sem log útil, e exceções não previstas (F-11) saem como página HTML 500 do Flask em vez de JSON.
Recomendação: criar exceções de domínio (validação, não encontrado, conflito) e handlers centrais que devolvam `{'error': ...}` com o status correto. Capturar só exceções específicas onde há recuperação, como o rollback de `SQLAlchemyError`.

### [F-13] [MEDIUM] Regras duplicadas — cálculo de "atrasada" reimplementado em seis rotas
Anti-pattern: AP-14 | Correção: PT-13
Arquivo: routes/task_routes.py:30-39
         routes/task_routes.py:71-80
         routes/task_routes.py:283-287
         routes/user_routes.py:171-180
         routes/report_routes.py:33-37
         routes/report_routes.py:132-135
         models/task.py:50-60
Descrição: o bloco `if t.due_date: if t.due_date < datetime.utcnow(): if t.status != 'done' and t.status != 'cancelled'` aparece seis vezes nas rotas, enquanto `Task.is_overdue()` implementa a mesma regra e nunca é chamado.
Impacto: mudar a regra (por exemplo, contar até o fim do dia) exige alterar sete lugares, e qualquer esquecimento gera números divergentes entre /tasks, /tasks/stats e /reports.
Recomendação: usar `Task.is_overdue()` (ou uma consulta derivada dele) em todos os pontos.

### [F-14] [MEDIUM] Regras duplicadas — listas de valores válidos, limites, regex e percentuais repetidos; constantes centrais sem uso
Anti-pattern: AP-14 | Correção: PT-13
Arquivo: models/task.py:39
         routes/task_routes.py:110
         routes/task_routes.py:177
         routes/user_routes.py:61
         routes/user_routes.py:71
         routes/user_routes.py:106
         routes/user_routes.py:120
         routes/task_routes.py:296
         routes/report_routes.py:67
         routes/report_routes.py:151
         utils/helpers.py:14-23
         utils/helpers.py:75
         utils/helpers.py:110-116
Descrição: `['pending', 'in_progress', 'done', 'cancelled']` aparece em quatro lugares, e `['user', 'admin', 'manager']` e o regex de e-mail em três cada. A fórmula `round((x / total) * 100, 2) if total > 0 else 0` está repetida três vezes. `VALID_STATUSES`, `VALID_ROLES`, `calculate_percentage` e `validate_email` já existem em utils/helpers.py, mas ninguém os usa.
Impacto: acrescentar um status ou papel exige editar vários arquivos, e as cópias podem divergir silenciosamente.
Recomendação: definir as constantes e as funções de regra uma só vez, junto ao model do domínio, e usá-las em validação, estatísticas e relatórios.

### [F-15] [MEDIUM] Código duplicado — serialização de Task e User montada à mão nas rotas
Anti-pattern: AP-14 | Correção: PT-13
Arquivo: routes/task_routes.py:17-28
         routes/user_routes.py:162-169
         routes/user_routes.py:15-23
Descrição: GET /tasks recria campo a campo o que `Task.to_dict()` (models/task.py:23-36) já faz. GET /users/<id>/tasks monta um subconjunto diferente (sem `user_id`, `category_id`, `updated_at`, `tags`). GET /users monta o usuário à mão, sem `password`, enquanto `to_dict()` o inclui.
Impacto: o mesmo recurso sai com formatos diferentes conforme o endpoint, e cada mudança de campo precisa ser replicada à mão.
Recomendação: centralizar a serialização nos models (com variantes explícitas quando o formato precisar diferir) e reutilizá-la nas views, mantendo os campos atuais de cada endpoint.

### [F-16] [MEDIUM] Uso de API deprecated — `Model.query.get()`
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
Descrição: 16 chamadas a `X.query.get(id)`. Com flask-sqlalchemy==3.1.1, que exige SQLAlchemy 2.x, `Query.get` é legado e emite `LegacyAPIWarning`.
Impacto: gera avisos a cada requisição e pode ser removido numa versão futura do SQLAlchemy.
Recomendação: trocar por `db.session.get(Model, id)`, que tem o mesmo comportamento (devolve `None` quando não existe).

### [F-17] [MEDIUM] Uso de API deprecated — `datetime.utcnow()`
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
Descrição: `datetime.utcnow` é usado em `default=`/`onupdate=` das colunas, nas comparações de atraso, nos relatórios e no seed. A API é deprecated a partir do Python 3.12, e o projeto não fixa a versão do Python.
Impacto: emite `DeprecationWarning` no Python 3.12+ e será removida no futuro. Uma troca ingênua por datetime com fuso quebra as comparações com as colunas naive do SQLite (`TypeError`).
Recomendação: criar uma função única `utc_now()` que devolva `datetime.now(timezone.utc).replace(tzinfo=None)` e usá-la em defaults e comparações, preservando o comportamento naive.

### [F-18] [MEDIUM] `print` como log — eventos e erros impressos na saída padrão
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
Descrição: rotas e serviço registram eventos com `print(...)`, incluindo dados pessoais (`print(f"Usuário criado: {user.id} - {user.name}")`, `print(f"Email enviado para {to}")`) e `str(e)` de exceções do banco.
Impacto: não há nível nem forma de desligar ou redirecionar a saída, e dados pessoais vão para a saída padrão em produção.
Recomendação: usar o módulo `logging` (`logging.getLogger(__name__)`) com níveis, registrando identificadores em vez de nomes e e-mails.

### [F-19] [MEDIUM] Responsabilidade no módulo errado — CRUD de categorias no módulo de relatórios
Anti-pattern: AP-18 | Correção: PT-03
Arquivo: routes/report_routes.py:157-223
Descrição: GET, POST, PUT e DELETE de /categories estão declarados no blueprint `reports` (report_routes.py), junto dos relatórios, e não num módulo de categorias.
Impacto: quem procura o recurso de categorias não o encontra pelo nome, e o módulo de relatórios mistura leitura agregada com escrita de outro domínio.
Recomendação: mover as rotas de categorias para um módulo próprio (view e controller de categories), mantendo os mesmos caminhos.

### [F-20] [LOW] Magic numbers — limites e faixas de domínio soltos no código
Anti-pattern: AP-19 | Correção: PT-13
Arquivo: routes/task_routes.py:96
         routes/task_routes.py:99
         routes/task_routes.py:113
         routes/task_routes.py:167
         routes/task_routes.py:169
         routes/task_routes.py:182
         routes/user_routes.py:64
         routes/user_routes.py:115
         routes/report_routes.py:24-28
         routes/report_routes.py:45
         routes/report_routes.py:129
         models/task.py:46
Descrição: literais de regra espalhados: título entre `3` e `200`, prioridade entre `1` e `5`, senha mínima de `4`, janela de `7` dias, "alta prioridade" como `priority <= 2` e o mapeamento `priority=1..5` → `critical..minimal`.
Impacto: o significado de cada número fica implícito, e alterar uma regra exige caçar todas as ocorrências.
Recomendação: usar constantes nomeadas no domínio (MIN_TITLE_LENGTH, PRIORITY_RANGE, RECENT_DAYS, HIGH_PRIORITY_MAX, PRIORITY_LABELS).

### [F-21] [LOW] Nomes pouco descritivos e código verboso
Anti-pattern: AP-20 | Correção: PT-17
Arquivo: models/task.py:38-60
         models/user.py:34-38
         utils/helpers.py:21-23
         utils/helpers.py:53-55
         routes/task_routes.py:141
         routes/task_routes.py:210
         utils/helpers.py:103
         routes/report_routes.py:24-28
Descrição: `if cond: return True else: return False` em `validate_status`, `is_admin` e `is_valid_color`. `is_overdue` usa quatro níveis de `if` aninhados. `type(tags) == list` aparece em vez de `isinstance`. Há nomes como `p1..p5`, `t`, `u`, `c`, `cat` e `pwd`, e contadores como `x = x + 1`.
Impacto: o código fica mais longo e mais difícil de ler e revisar.
Recomendação: usar expressões booleanas diretas, guard clauses, `isinstance` e nomes descritivos, sem renomear campos JSON nem parâmetros de rota.

### [F-22] [LOW] Código morto — imports, funções, módulo e dependências sem uso
Anti-pattern: AP-21 | Correção: PT-18
Arquivo: app.py:7
         routes/task_routes.py:7
         routes/user_routes.py:6
         routes/report_routes.py:7-8
         models/task.py:3
         models/task.py:38-48
         models/user.py:34-38
         utils/helpers.py:3-7
         utils/helpers.py:9-116
         services/notification_service.py:1-48
         requirements.txt:4-6
Descrição:
- Imports sem uso: `os, sys, json` (app.py), `json, os, sys, time` (task_routes.py), `hashlib, json` (user_routes.py), `format_date, calculate_percentage, json` (report_routes.py), `json` (models/task.py) e `os, json, sys, math, hashlib` (helpers.py).
- Métodos que ninguém chama: `Task.validate_status`, `Task.validate_priority`, `User.is_admin`.
- utils/helpers.py: nenhuma função ou constante é chamada.
- services/notification_service.py: nunca importado.
- requirements.txt: marshmallow, requests e python-dotenv não são importados.
Impacto: induz o leitor a achar que essas camadas e validações estão em uso, e aumenta superfície e tempo de instalação.
Recomendação: remover imports, funções e módulos mortos depois de mover o que for útil para as camadas novas, e retirar do manifesto as dependências sem uso.

================================
Total: 22 achados
================================

Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]
````
