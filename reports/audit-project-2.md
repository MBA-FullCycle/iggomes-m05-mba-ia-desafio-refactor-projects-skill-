````
================================
RELATÓRIO DE AUDITORIA DE ARQUITETURA
================================
Projeto: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4 + SQLite (sqlite3, :memory:)
Arquivos: 3 analisados | ~180 linhas de código

## Resumo
CRITICAL: 6 | HIGH: 5 | MEDIUM: 6 | LOW: 3
APIs deprecated: nenhuma encontrada

## Achados

### [F-01] [CRITICAL] Configuração sensível fixa no código — credenciais de banco e chave de gateway de pagamento
Anti-pattern: AP-01 | Correção: PT-01
Arquivo: src/utils.js:1-7
Descrição: o objeto `config` traz literais `dbUser: "admin_master"`, `dbPass: "senha_super_secreta_prod_123"`, `paymentGatewayKey: "pk_live_1234567890abcdef"` (prefixo de chave real `pk_live_`) e `smtpUser`, além de `port: 3000` fixa.
Impacto: quem lê o repositório obtém a senha do banco e a chave de produção do gateway; trocar o segredo exige um novo deploy, e a porta não pode ser configurada pelo ambiente.
Recomendação: criar `src/config/index.js` que lê `process.env` (PORT com padrão 3000; segredos sem valor literal, `null` se ausentes).

### [F-02] [CRITICAL] God Class — `AppManager` reúne dados, regras e rotas
Anti-pattern: AP-03 | Correção: PT-03, PT-04, PT-05
Arquivo: src/AppManager.js:4-139
Descrição: a mesma classe abre a conexão (`new sqlite3.Database(':memory:')`, linha 7), cria tabelas e seed (`initDb`, linhas 10-23), registra rotas (`setupRoutes`, linhas 25-138) e decide regras de negócio (aprovação do cartão na linha 46, cálculo de receita nas linhas 108-110).
Impacto: nenhuma regra pode ser testada sem HTTP e banco; qualquer mudança em um domínio arrisca os outros; o arquivo concentra 78% do código.
Recomendação: separar em `models/` (conexão, esquema/seed e acesso por entidade), `controllers/` (checkout, relatório, usuários) e `routes/` (somente HTTP), compostos em `app.js`.

### [F-03] [CRITICAL] Dados sensíveis em log — número do cartão e chave do gateway
Anti-pattern: AP-04 | Correção: PT-07
Arquivo: src/AppManager.js:45
Descrição: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`)` grava o número completo do cartão e a chave de produção do gateway.
Impacto: qualquer pessoa com acesso aos logs (agregadores, suporte) obtém cartões de clientes e a chave do gateway, o que também viola o PCI-DSS.
Recomendação: remover a chave do log e mascarar o cartão (`****1234`).

### [F-04] [CRITICAL] Operação perigosa exposta sem proteção — rota administrativa e exclusão de usuário públicas
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: src/AppManager.js:80-129
         src/AppManager.js:131-137
Descrição: `GET /api/admin/financial-report` devolve a receita e o nome e o valor pago por cada aluno, e `DELETE /api/users/:id` executa `DELETE FROM users WHERE id = ?`, ambos sem nenhuma verificação de quem chama.
Impacto: qualquer cliente anônimo lê dados financeiros e pessoais de todos os alunos e apaga qualquer conta.
Recomendação: o projeto não tem login, então aplicar a linha "não tem login" do PT-08: exigir `Authorization: Bearer <ADMIN_API_KEY>` comparada em tempo constante (401 sem chave ou com chave errada; 403 se a variável não estiver configurada).

### [F-05] [CRITICAL] Operação perigosa exposta sem proteção — checkout ignora a senha de conta existente
Anti-pattern: AP-05 | Correção: PT-08
Arquivo: src/AppManager.js:40
         src/AppManager.js:66-75
Descrição: o checkout recebe `pwd`, mas quando o e-mail já existe (`SELECT id FROM users WHERE email = ?`) segue direto para `processPaymentAndEnroll(user.id)` sem conferir a senha.
Impacto: qualquer pessoa que conheça o e-mail de um aluno cria matrículas e cobranças em nome da conta dele.
Recomendação: aplicar a linha "credencial enviada e não conferida" do PT-08: para e-mail existente, verificar `pwd` contra o hash (PT-09) e responder 401 se não conferir.

### [F-06] [CRITICAL] Senha em texto puro ou com hash fraco
Anti-pattern: AP-06 | Correção: PT-09
Arquivo: src/utils.js:17-23
         src/AppManager.js:68
         src/AppManager.js:18
Descrição: `badCrypto` repete `Buffer.from(pwd).toString('base64').substring(0, 2)` e trunca o resultado em 10 caracteres, um "hash" caseiro sem salt e reversível na prática; `badCrypto(p || "123456")` atribui uma senha padrão quando `pwd` não vem; o seed grava a senha `'123'` em texto puro.
Impacto: um vazamento do banco expõe as senhas (base64 dos 2 primeiros caracteres); contas criadas sem senha recebem a senha conhecida "123456".
Recomendação: `crypto.scryptSync` com salt aleatório (PT-09), aplicado também ao seed; senha ausente para usuário novo → 400.

### [F-07] [HIGH] Regra de negócio na camada de rotas — checkout e relatório financeiro
Anti-pattern: AP-07 | Correção: PT-04
Arquivo: src/AppManager.js:28-78
         src/AppManager.js:80-129
Descrição: o handler de checkout (51 linhas) cria usuário, decide a aprovação do pagamento (`cc.startsWith("4") ? "PAID" : "DENIED"`) e grava matrícula, pagamento e auditoria; o handler do relatório (50 linhas) consulta o banco em laços e soma a receita (`courseData.revenue += payment.amount`).
Impacto: as regras não podem ser reutilizadas nem testadas sem subir o Express.
Recomendação: mover as regras para `checkout.controller` e `report.controller`; a rota só lê a entrada e devolve a resposta.

### [F-08] [HIGH] Estado global mutável — cache em memória que cresce a cada checkout
Anti-pattern: AP-08 | Correção: PT-05
Arquivo: src/utils.js:9
         src/utils.js:12-15
         src/AppManager.js:59
Descrição: `let globalCache = {}` é alterado a cada checkout (`globalCache[key] = data` via `logAndCache(\`last_checkout_${userId}\`, ...)`) e nunca é lido.
Impacto: o uso de memória cresce sem limite enquanto o processo vive, e o estado compartilhado fica oculto para testes.
Recomendação: remover o cache, que ninguém lê (PT-05 + PT-18).

### [F-09] [HIGH] Acoplamento sem injeção de dependência — conexão criada dentro da classe
Anti-pattern: AP-09 | Correção: PT-05
Arquivo: src/AppManager.js:5-8
         src/app.js:8-10
Descrição: o construtor faz `this.db = new sqlite3.Database(':memory:')`; `app.js` instancia `AppManager` e chama `initDb`/`setupRoutes` por efeito colateral, sem uma raiz de composição que receba a conexão.
Impacto: não é possível trocar o banco (por exemplo, um banco de teste) nem testar regras isoladamente.
Recomendação: criar a conexão em `models/database.js`, chamada pela composição em `app.js`, e passar `db` às fábricas de model/controller.

### [F-10] [HIGH] Operação de várias etapas sem transação — checkout
Anti-pattern: AP-10 | Correção: PT-10
Arquivo: src/AppManager.js:50-61
         src/AppManager.js:69-71
Descrição: o checkout faz até 4 gravações (`INSERT INTO users`, `enrollments`, `payments`, `audit_logs`) em callbacks separados, sem `BEGIN`/`COMMIT`/`ROLLBACK`; uma falha em `payments` (linha 55) responde 500 e deixa a matrícula gravada.
Impacto: matrícula sem pagamento e usuário sem matrícula ficam no banco após falhas parciais.
Recomendação: executar as gravações do checkout numa transação (`emTransacao`) com rollback em caso de erro.

### [F-11] [HIGH] Operação de várias etapas sem transação — exclusão de usuário deixa órfãos
Anti-pattern: AP-10 | Correção: PT-10
Arquivo: src/AppManager.js:131-137
Descrição: `DELETE FROM users WHERE id = ?` apaga só o pai; a própria resposta admite: "as matrículas e pagamentos ficaram sujos no banco."
Impacto: `enrollments` e `payments` órfãos distorcem o relatório financeiro (o aluno aparece como 'Unknown' com valor pago).
Recomendação: apagar `payments` → `enrollments` → `users` na mesma transação, mantendo a resposta da rota.

### [F-12] [MEDIUM] Consultas N+1 no relatório financeiro
Anti-pattern: AP-11 | Correção: PT-11
Arquivo: src/AppManager.js:83-106
Descrição: para cada curso há um `SELECT * FROM enrollments WHERE course_id = ?` (linha 92), e para cada matrícula um `SELECT ... FROM users` (104) e um `SELECT ... FROM payments` (106).
Impacto: 1 + C + 2·M consultas por requisição; o tempo cresce linearmente com as matrículas.
Recomendação: uma consulta com `LEFT JOIN` ordenada por curso e matrícula, agrupada em memória, mantendo os mesmos campos e a mesma ordem.

### [F-13] [MEDIUM] Validação de entrada ausente no checkout e na exclusão
Anti-pattern: AP-12 | Correção: PT-12
Arquivo: src/AppManager.js:29-35
         src/AppManager.js:46
         src/AppManager.js:131-136
Descrição: só a presença de `usr`, `eml`, `c_id` e `card` é checada; `card` não tipado leva a `cc.startsWith` (linha 46), que lança `TypeError` se o cartão vier como número, dentro de um callback do sqlite e fora de qualquer tratamento; `DELETE` de um id inexistente responde sucesso.
Impacto: um único `"card": 4111...` numérico derruba o processo inteiro (negação de serviço); clientes não distinguem exclusão real de id inexistente.
Recomendação: função de validação no controller que aceite tudo o que hoje é válido e rejeite com 400 os tipos inválidos (`card` não string).

### [F-14] [MEDIUM] Tratamento de erro espalhado e em formatos diferentes
Anti-pattern: AP-13 | Correção: PT-06
Arquivo: src/AppManager.js:35
         src/AppManager.js:38
         src/AppManager.js:41
         src/AppManager.js:48
         src/AppManager.js:51
         src/AppManager.js:55
         src/AppManager.js:70
         src/AppManager.js:84
Descrição: cada callback monta sua resposta de erro em texto puro (`res.status(500).send("Erro DB")`, `"Erro Matrícula"`, ...), enquanto o sucesso responde JSON; não há handler central, e o `err` da linha 38 vira 404 mesmo quando é falha de banco.
Impacto: clientes precisam tratar formatos diferentes; erros de infraestrutura são mascarados como "não encontrado".
Recomendação: classes de erro de domínio + `errorHandler` central com `asyncHandler`, preservando status e mensagens existentes.

### [F-15] [MEDIUM] Callbacks aninhados e erros assíncronos ignorados
Anti-pattern: AP-16 | Correção: PT-15
Arquivo: src/AppManager.js:37-77
         src/AppManager.js:83-128
         src/AppManager.js:57
         src/AppManager.js:92-93
         src/AppManager.js:104-106
         src/AppManager.js:133
Descrição: até 6 níveis de callbacks; `err` é ignorado nas linhas 57, 92, 104, 106 e 133 (na 93, `enrollments.length` com `enrollments` indefinido derruba o processo); sincronização manual com contadores `coursesPending--`/`enrPending--` (86-121).
Impacto: um erro de banco no relatório encerra o processo; o fluxo é difícil de ler e de alterar.
Recomendação: wrappers `get/all/run` com Promise no model e fluxo `async/await` nos controllers, com erros propagados ao handler.

### [F-16] [MEDIUM] `console.log` como log
Anti-pattern: AP-17 | Correção: PT-16
Arquivo: src/utils.js:13
         src/AppManager.js:45
         src/app.js:13
Descrição: `console.log` sem nível em todo o código; a linha 13 de utils.js loga a chave com o id do usuário a cada checkout (a linha 45 de AppManager.js é o caso grave do F-03).
Impacto: não há níveis nem como filtrar o log, e identificadores de usuários aparecem no log.
Recomendação: `console.info`/`console.error` com mensagens sem dados pessoais nem segredos.

### [F-17] [MEDIUM] Responsabilidade no módulo errado — `utils.js` mistura configuração, cache e criptografia
Anti-pattern: AP-18 | Correção: PT-03
Arquivo: src/utils.js:1-25
Descrição: um módulo chamado "utils" contém a configuração da aplicação (`config`), o cache de checkouts (`logAndCache`) e o hash de senha (`badCrypto`).
Impacto: a configuração e a segurança de senhas ficam onde ninguém procura; mudar uma afeta o import das outras.
Recomendação: configuração em `src/config/`, hash de senha junto ao model/controller de usuários, cache removido (F-08).

### [F-18] [LOW] Magic numbers e strings mágicas
Anti-pattern: AP-19 | Correção: PT-13
Arquivo: src/AppManager.js:21
         src/AppManager.js:46
         src/AppManager.js:48
         src/AppManager.js:68
         src/AppManager.js:108
         src/utils.js:19
Descrição: os status `'PAID'`/`"DENIED"` repetidos em literais (21, 46, 48, 108), o prefixo de aprovação `"4"` (46), a senha padrão `"123456"` (68) e as `10000` iterações (utils.js:19).
Impacto: mudar uma regra exige caçar literais, com risco de cópias divergentes.
Recomendação: constantes nomeadas no model de pagamento (`PAYMENT_STATUS`, `APPROVED_CARD_PREFIX`).

### [F-19] [LOW] Nomes pouco descritivos e código verboso
Anti-pattern: AP-20 | Correção: PT-17
Arquivo: src/AppManager.js:26
         src/AppManager.js:29-33
         src/utils.js:17
Descrição: as variáveis `u`, `e`, `p`, `cid`, `cc`; `const self = this` para alternar entre `this` e `self`; `let` em valores nunca reatribuídos; o nome `badCrypto`.
Impacto: leitura difícil e risco de confundir `e` (e-mail) com erro.
Recomendação: renomear os identificadores internos e usar `const`, mantendo os campos JSON (`usr`, `eml`, `pwd`, `c_id`, `card`).

### [F-20] [LOW] Código morto e variáveis sem uso
Anti-pattern: AP-21 | Correção: PT-18
Arquivo: src/AppManager.js:2
         src/utils.js:2-3
         src/utils.js:5
         src/utils.js:10
         src/utils.js:25
Descrição: `totalRevenue` é importado em AppManager.js:2 e nunca usado (e nunca alterado em utils.js:10); `dbUser`, `dbPass` e `smtpUser` não são lidos em lugar nenhum; `globalCache` é exportado e ninguém o importa.
Impacto: ruído que sugere funcionalidades inexistentes (credenciais de banco num SQLite em memória, SMTP).
Recomendação: remover esses itens depois de confirmar com `grep`.

================================
Total: 20 achados
================================

Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]
````
