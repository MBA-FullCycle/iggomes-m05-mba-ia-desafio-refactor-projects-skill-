````
================================
RELATÓRIO DE AUDITORIA DE ARQUITETURA
================================
Projeto: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4 + SQLite (sqlite3, :memory:)
Arquivos: 3 analisados | ~180 linhas de código

## Resumo
CRITICAL: 5 | HIGH: 4 | MEDIUM: 6 | LOW: 3
APIs deprecated: nenhuma encontrada

## Achados

### [F-01] [CRITICAL] Configuração sensível fixa no código — credenciais de banco e chave live do gateway
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: src/utils.js:1-7
Descrição: O objeto `config` tem segredos literais: `dbPass: "senha_super_secreta_prod_123"`, `paymentGatewayKey: "pk_live_1234567890abcdef"` (prefixo de chave real `pk_live_`), além de `dbUser: "admin_master"`, `smtpUser` e `port: 3000` fixos. Nada é lido de `process.env`.
Impacto: Quem lê o repositório ou o histórico do Git recebe a senha de produção do banco e a chave live do gateway de pagamento. Trocar um segredo exige alterar o código e publicar de novo, e não existe configuração diferente por ambiente.
Recomendação: Criar um módulo de configuração que leia `process.env` (PORT com padrão 3000, PAYMENT_GATEWAY_KEY e credenciais sem valor literal), remover os literais e rotacionar as chaves expostas.

### [F-02] [CRITICAL] God Class — AppManager concentra dados, regras e rotas
Anti-pattern: AP-03 | Correção: PT-03, PT-04, PT-05
Arquivo: src/AppManager.js:4-139
Descrição: Uma só classe abre a conexão (`new sqlite3.Database(':memory:')`, linha 7), cria as tabelas e o seed (`initDb`, linhas 10-23), registra as três rotas (`setupRoutes`, linhas 25-138) e implementa as regras: aprovação de pagamento (`cc.startsWith("4") ? "PAID" : "DENIED"`, linha 46), criação implícita de usuário, matrícula e auditoria, e cálculo de receita por curso (linhas 108-110). Os domínios usuários, cursos, matrículas e pagamentos ficam todos no mesmo arquivo.
Impacto: Não dá para testar uma regra sem subir HTTP e banco juntos. Qualquer mudança num domínio mexe no arquivo de todos, e o arquivo cresce a cada funcionalidade nova.
Recomendação: Separar em config/, models/ (SQL por entidade), controllers/ (checkout, relatório, usuários) e routes/ (só HTTP), com a conexão criada num ponto único de composição e injetada.

### [F-03] [CRITICAL] Dados sensíveis em logs — número do cartão e chave do gateway no console
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: src/AppManager.js:45
Descrição: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`)` grava o número completo do cartão recebido em `req.body.card` e a chave live do gateway a cada checkout.
Impacto: Quem tem acesso aos logs (agregadores, terceiros, backups) obtém números de cartão em claro, o que viola o PCI-DSS, e também a chave do gateway.
Recomendação: Nunca registrar o PAN nem segredos. Se for preciso rastrear, registrar só os 4 últimos dígitos mascarados, e nunca a chave.

### [F-04] [CRITICAL] Operações perigosas sem proteção — rota admin, exclusão de usuário e checkout em nome de terceiros
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: src/AppManager.js:80-129
         src/AppManager.js:131-137
         src/AppManager.js:73-75
Descrição: `GET /api/admin/financial-report` devolve a receita e os nomes dos alunos de cada curso sem nenhuma verificação de identidade. `DELETE /api/users/:id` apaga qualquer usuário sem checar quem chama. No checkout, quando o e-mail já existe, `processPaymentAndEnroll(user.id)` matricula e cobra na conta existente sem conferir o `pwd` enviado: o campo de senha nunca é verificado.
Impacto: Qualquer cliente anônimo lê dados financeiros e pessoais, apaga contas por id sequencial e cria matrículas e pagamentos na conta de outra pessoa sabendo só o e-mail dela.
Recomendação: Proteger as rotas administrativas e destrutivas com autenticação e autorização, e exigir identidade verificada no checkout de conta existente. Isso exige criar autenticação, o que fica fora do escopo da refatoração (PT-08).

### [F-05] [CRITICAL] Senha com "hash" caseiro, senha padrão e seed em texto puro
Anti-pattern: AP-06 | Correção: PT-09
Arquivo: src/utils.js:17-23
         src/AppManager.js:68-69
         src/AppManager.js:18
Descrição: `badCrypto` repete `Buffer.from(pwd).toString('base64').substring(0, 2)` 10000 vezes e trunca o resultado em 10 caracteres. Isso não tem salt, é determinístico e só depende dos 2 primeiros caracteres do Base64, ou seja, praticamente dos 2 primeiros bytes da senha. Quando `pwd` não vem, entra a senha padrão `"123456"` (linha 68). O seed grava `'123'` em texto puro na coluna `pass` (linha 18).
Impacto: Com um vazamento do banco, as senhas são triviais de recuperar ou de colidir: todas as senhas que começam igual geram o mesmo "hash". Contas criadas sem senha têm senha conhecida.
Recomendação: Usar `crypto.scrypt` (ou `pbkdf2`) com salt aleatório por usuário, que está no núcleo do Node e não exige dependência nova. Remover a senha padrão e gravar o seed com hash.

### [F-06] [HIGH] Regra de negócio na camada de rotas — checkout e relatório financeiro
Anti-pattern: AP-07 | Correção: PT-04
Arquivo: src/AppManager.js:28-78
         src/AppManager.js:80-129
Descrição: O handler de `POST /api/checkout` (51 linhas) decide a aprovação do pagamento (`cc.startsWith("4")`, linha 46), cria o usuário se ele não existir, matricula, registra o pagamento e a auditoria. O handler de `GET /api/admin/financial-report` (50 linhas) consulta o banco várias vezes e soma a receita com laços e condicionais (`if (payment && payment.status === 'PAID') courseData.revenue += payment.amount`, linhas 108-110).
Impacto: As regras de pagamento e de receita só podem ser exercitadas por HTTP e não podem ser reaproveitadas nem testadas isoladamente.
Recomendação: Mover o fluxo de checkout e a montagem do relatório para controllers que usam os models, e deixar nas rotas só a leitura da entrada e a resposta.

### [F-07] [HIGH] Estado global mutável — cache de módulo que cresce a cada checkout
Anti-pattern: AP-08 | Correção: PT-05
Arquivo: src/utils.js:9-15
         src/AppManager.js:59
Descrição: `let globalCache = {}` é um objeto de módulo em que `logAndCache` grava `globalCache[key] = data` a cada checkout (`logAndCache(\`last_checkout_${userId}\`, course.title)`). `let totalRevenue = 0` também é estado de módulo exportado.
Impacto: A memória cresce sem limite, uma chave por usuário, e nunca é liberada. O estado é compartilhado entre requisições e não fica isolado nos testes.
Recomendação: Remover o cache global, que ninguém lê, e o contador sem uso. Se algum estado for necessário, injetá-lo como dependência com limite e ciclo de vida explícitos.

### [F-08] [HIGH] Acoplamento sem injeção de dependência — classe cria a própria conexão
Anti-pattern: AP-09 | Correção: PT-05
Arquivo: src/AppManager.js:7
         src/AppManager.js:2
         src/app.js:8-10
Descrição: O construtor faz `this.db = new sqlite3.Database(':memory:')`, então a classe escolhe sozinha o driver e o banco. As regras importam `config` direto de `./utils`. `app.js` monta a aplicação chamando `initDb()` e `setupRoutes(app)` sobre esse objeto, sem receber a conexão.
Impacto: Não é possível trocar o banco (arquivo, teste, outro SGBD) nem injetar um dublê nos testes sem mexer na classe.
Recomendação: Criar a conexão num módulo de banco e compô-la no ponto de entrada, passando-a por parâmetro aos models e controllers.

### [F-09] [HIGH] Operações de várias etapas sem transação — checkout parcial e exclusão com órfãos
Anti-pattern: AP-10 | Correção: PT-10
Arquivo: src/AppManager.js:48-75
         src/AppManager.js:131-137
Descrição: O checkout faz até 4 `INSERT` independentes (users na linha 69, enrollments na 50, payments na 54, audit_logs na 57) sem `BEGIN`/`COMMIT`/`ROLLBACK`. O usuário é criado (69-71) antes da decisão de pagamento, e com `DENIED` (linha 48) a resposta é 400, mas o usuário fica gravado. Se o insert de pagamento falhar, a matrícula já gravada fica sem pagamento. `DELETE FROM users WHERE id = ?` não trata matrículas e pagamentos, e a própria resposta admite: "as matrículas e pagamentos ficaram sujos no banco".
Impacto: Dados inconsistentes: usuários criados por checkouts recusados, matrículas sem pagamento e matrículas e pagamentos órfãos de usuários apagados, que continuam aparecendo no relatório financeiro como "Unknown".
Recomendação: Envolver o checkout numa transação (`BEGIN`/`COMMIT`/`ROLLBACK`), decidir o pagamento antes de gravar e apagar os registros dependentes dentro da mesma transação da exclusão.

### [F-10] [MEDIUM] Consultas N+1 no relatório financeiro
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: src/AppManager.js:83-128
Descrição: Para cada curso (`SELECT * FROM courses`, linha 83) roda um `SELECT * FROM enrollments WHERE course_id = ?` (92), e para cada matrícula rodam `SELECT ... FROM users WHERE id = ?` (104) e `SELECT ... FROM payments WHERE enrollment_id = ?` (106). São 1 + C + 2·M consultas.
Impacto: O tempo de resposta cresce linearmente com o número de matrículas, já que cada checkout aumenta o custo do relatório.
Recomendação: Substituir por uma única consulta com `JOIN` entre courses, enrollments, users e payments, montando o mesmo formato de resposta em memória.

### [F-11] [MEDIUM] Validação de entrada ausente ou inconsistente
Anti-pattern: AP-12 | Correção: PT-12
Arquivo: src/AppManager.js:29-35
         src/AppManager.js:46
         src/AppManager.js:132-136
Descrição: O checkout só checa se os campos são verdadeiros (`if (!u || !e || !cid || !cc)`). Não confere tipo nem formato: `card` numérico chega a `cc.startsWith("4")` e gera `TypeError` dentro do callback do sqlite3, fora do ciclo do Express. Também não há validação de e-mail nem de `c_id` inteiro. `DELETE /api/users/:id` não valida o id e responde sucesso mesmo quando nenhum usuário existe.
Impacto: Uma entrada malformada vira erro não tratado (exceção não capturada no processo) em vez de 400, e o cliente recebe "Usuário deletado" para ids inexistentes.
Recomendação: Validar tipo e formato de `usr`, `eml`, `c_id`, `card` e `:id` no controller e responder 400 para entrada inválida, sem mudar os nomes dos campos.

### [F-12] [MEDIUM] Tratamento de erro espalhado e em formatos diferentes
Anti-pattern: AP-13 | Correção: PT-06
Arquivo: src/AppManager.js:35-70
         src/AppManager.js:84
         src/AppManager.js:133-135
Descrição: Cada callback monta a própria resposta de erro em texto puro (`res.status(500).send("Erro DB")`, `"Erro Matrícula"`, `"Erro Pagamento"`, `"Erro ao criar usuário"`), enquanto os sucessos são JSON. A linha 38 junta erro de banco e "não encontrado" num 404 (`if (err || !course)`). O `err` do DELETE (133) é ignorado e a resposta é sempre de sucesso. Não existe handler central.
Impacto: Os clientes precisam tratar formatos diferentes, falhas de banco aparecem como 404 ou como sucesso e cada rota nova repete o tratamento.
Recomendação: Criar classes de erro de domínio e um middleware de erro central do Express, mantendo os status e os textos que fazem parte do contrato atual.

### [F-13] [MEDIUM] Callbacks aninhados, contadores manuais e `err` ignorado
Anti-pattern: AP-16 | Correção: PT-15
Arquivo: src/AppManager.js:37-77
         src/AppManager.js:83-128
         src/AppManager.js:133
Descrição: O checkout tem 5 níveis de callback (`db.get` → `db.get` → `db.run` → `db.run` → `db.run`), alternando `this` e `self` (linha 26). O relatório sincroniza à mão com `coursesPending--` / `enrPending--` (86, 93, 97, 117-121) e duplica o bloco de finalização (95-99 e 118-122). `err` é ignorado nas linhas 57, 92, 104, 106 e 133; na 92, um erro deixa `enrollments` indefinido e `enrollments.length` lança exceção.
Impacto: O fluxo fica difícil de ler e de alterar. Um erro de banco no relatório derruba o processo ou deixa a requisição sem resposta.
Recomendação: Envolver o driver em funções que devolvem Promise (`get`, `all`, `run`) e reescrever com `async/await` e `try/catch`, encaminhando os erros ao handler central.

### [F-14] [MEDIUM] console.log como mecanismo de log
Anti-pattern: AP-17 | Correção: PT-16
Arquivo: src/AppManager.js:45
         src/utils.js:13
         src/app.js:13
Descrição: Os logs são `console.log` soltos, sem nível nem forma de desligar: o log do cartão no checkout (o conteúdo sensível está em F-03), `[LOG] Salvando no cache: ${key}` com o id do usuário e a mensagem de boot.
Impacto: Não há como filtrar por nível nem silenciar em teste, e identificadores de usuário vão para a saída padrão.
Recomendação: Centralizar num logger mínimo com níveis (sem dependência nova), registrando só o necessário e sem dados pessoais.

### [F-15] [MEDIUM] Responsabilidades no módulo errado — utils.js com configuração, estado e hash de senha
Anti-pattern: AP-18 | Correção: PT-03
Arquivo: src/utils.js:1-25
Descrição: O módulo "utils" guarda a configuração da aplicação (1-7), o estado global (9-10), uma função chamada de "log" que na verdade grava em cache (`logAndCache`, 12-15) e o hash de senha (`badCrypto`, 17-23).
Impacto: A configuração e a segurança de senhas ficam onde ninguém procura, e o nome `logAndCache` esconde o efeito colateral de escrita em memória.
Recomendação: Mover a configuração para config/, o hash de senha para o model de usuário (ou um helper de segurança) e eliminar o cache.

### [F-16] [LOW] Magic numbers e strings mágicas
Anti-pattern: AP-19 | Correção: PT-13
Arquivo: src/AppManager.js:21
         src/AppManager.js:46-48
         src/AppManager.js:68
         src/AppManager.js:108
         src/utils.js:19-22
Descrição: Os status `"PAID"`/`"DENIED"` aparecem como literais em 4 pontos (21, 46, 48, 108). A regra de aprovação é o prefixo mágico `"4"` (46). A senha padrão `"123456"` está em 68. O "hash" usa `10000`, `substring(0, 2)` e `substring(0, 10)` (19-22).
Impacto: Mudar um status ou a regra de aprovação exige caçar literais, e um erro de digitação quebra a regra em silêncio.
Recomendação: Declarar constantes nomeadas (por exemplo `PAYMENT_STATUS.PAID`, `APPROVED_CARD_PREFIX`) num único lugar e usá-las no model e no controller.

### [F-17] [LOW] Nomes pouco descritivos e código verboso
Anti-pattern: AP-20 | Correção: PT-17
Arquivo: src/AppManager.js:26-33
         src/AppManager.js:43-52
         src/utils.js:17
         src/app.js:13
Descrição: As variáveis `u`, `e`, `p`, `cid` e `cc` guardam nome, e-mail, senha, curso e cartão. `const self = this` convive com `this` no mesmo fluxo. `let` é usado em valores nunca reatribuídos (29-33, 43, 46, 52). A função se chama `badCrypto` e a mensagem de boot diz "Frankenstein LMS".
Impacto: A leitura exige reconstruir o significado de cada variável, e a mistura de `this`/`self` com `function` e arrow facilita erros de contexto.
Recomendação: Usar nomes descritivos e `const`, mantendo intactos os nomes dos campos JSON (`usr`, `eml`, `pwd`, `c_id`, `card`), que fazem parte do contrato.

### [F-18] [LOW] Código morto e valores sem uso
Anti-pattern: AP-21 | Correção: PT-18
Arquivo: src/AppManager.js:2
         src/utils.js:2-5
         src/utils.js:9-10
         src/utils.js:25
         src/AppManager.js:104
Descrição: `totalRevenue` é declarado, exportado e importado em AppManager.js:2, mas nunca é usado. `globalCache` é exportado e só recebe escrita. `config.dbUser`, `config.dbPass` e `config.smtpUser` não são lidos em lugar nenhum (o `grep` só encontra `config.paymentGatewayKey` e `config.port`). A coluna `email` é selecionada na linha 104 e não é usada.
Impacto: Os leitores acham que existe controle de receita, SMTP e credencial de banco em uso, o que não é verdade, e segredos inúteis ficam no código.
Recomendação: Remover imports, exports, chaves de configuração e colunas sem uso. As dependências `express` e `sqlite3` estão em uso e permanecem.

================================
Total: 18 achados
================================

Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]
````
