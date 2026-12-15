````
================================
FASE 3: REFATORAÇÃO CONCLUÍDA
================================
## Nova estrutura do projeto
```
ecommerce-api-legacy/
├── README.md                          (+ seção de variáveis de ambiente)
├── api.http                           (+ header Authorization nas rotas protegidas)
├── package.json / package-lock.json   (sem alterações; nenhuma dependência nova)
└── src/
    ├── app.js                         raiz de composição: createApp({ db }) + listen
    ├── config/index.js                PORT, DB_FILE, ADMIN_API_KEY (lidos do ambiente)
    ├── errors/index.js                AppError/Validation/Unauthorized/Forbidden/NotFound/Database + asyncHandler + errorHandler (texto puro)
    ├── models/
    │   ├── database.js                conexão, esquema, seed, get/all/run com Promise, transação enfileirada
    │   ├── password.js                hash scrypt com salt + verificação em tempo constante
    │   ├── user.model.js  course.model.js  enrollment.model.js  payment.model.js  auditLog.model.js
    ├── controllers/
    │   ├── auth.controller.js         requireAdmin (ADMIN_API_KEY, timingSafeEqual)
    │   ├── checkout.controller.js     validação, credencial, aprovação, transação
    │   ├── report.controller.js       relatório com 1 consulta JOIN
    │   └── user.controller.js         exclusão em cascata transacional
    └── views/
        ├── checkout.routes.js  report.routes.js  user.routes.js
```
(`src/AppManager.js` e `src/utils.js` foram removidos.)

## Validação
  ✓ Aplicação inicia sem erros (`PORT=3101 ADMIN_API_KEY=… npm start`, porta 3101); o processo ficou de pé e os logs não têm traceback nem erro
  ✓ Endpoints originais: 3/3 endpoints (8/8 requisições do cenário) coerentes com a linha de base em status, tipo e chaves. Os valores do JSON são idênticos; a única diferença é a ordem dos cursos no relatório quando todos têm matrícula, e essa ordem já variava entre execuções no original (5 execuções medidas, alternando entre as duas ordens)
  ✓ Nenhum segredo literal no código (`grep` de AP-01: só as mensagens "Credenciais inválidas"/"Senha é obrigatória")
  ✓ Achados CRITICAL corrigidos: 6/6
  ✓ Rotas protegidas: 2 recusam sem credencial (401), com chave errada (401) e sem `ADMIN_API_KEY` configurada (403), e respondem como a linha de base com credencial; o checkout de conta existente recusa sem senha ou com senha errada (401) e responde 200 com a senha do seed

## Mudanças de contrato declaradas
| Endpoint | O que mudou | Achado |
|---|---|---|
| GET /api/admin/financial-report | Exige `Authorization: Bearer <ADMIN_API_KEY>`: 401 sem chave ou com chave errada; 403 se a variável não estiver configurada | F-04 |
| DELETE /api/users/:id | Exige `Authorization: Bearer <ADMIN_API_KEY>`: 401 sem chave ou com chave errada; 403 se a variável não estiver configurada | F-04 |
| POST /api/checkout | E-mail já cadastrado com `pwd` ausente ou errado → 401 "Credenciais inválidas" | F-05 |
| POST /api/checkout | Usuário novo sem `pwd` → 400 "Senha é obrigatória" (antes recebia a senha padrão "123456") | F-06 |
| POST /api/checkout | `card` que não é string → 400 "Bad Request" (antes derrubava o processo) | F-13 |

## Situação dos achados
| Achado | Severidade | Situação | Como |
|---|---|---|---|
| F-01 Configuração sensível no código | CRITICAL | Corrigido | PT-01: `src/config/index.js` lê `PORT`/`DB_FILE`/`ADMIN_API_KEY`; `dbUser`, `dbPass`, `paymentGatewayKey` e `smtpUser` removidos (nenhum código os usava fora do log do F-03) |
| F-02 God Class `AppManager` | CRITICAL | Corrigido | PT-03/04/05: dividido em models, controllers e views por domínio, compostos em `app.js`; validado por 8/8 requisições |
| F-03 Cartão e chave no log | CRITICAL | Corrigido | PT-07: o log mostra só `****4444` e não tem chave; conferido no log do boot refatorado |
| F-04 Rotas admin/exclusão públicas | CRITICAL | Corrigido | PT-08 (projeto sem login): `authController.requireAdmin` com `ADMIN_API_KEY`; sem credencial → 401, sem a variável → 403, com chave → igual à linha de base |
| F-05 Checkout ignora senha de conta existente | CRITICAL | Corrigido | PT-08 + PT-09: `verifyPassword` antes de matricular; senha errada ou ausente → 401, `leonan`/`123` → 200 |
| F-06 Hash fraco e senha padrão | CRITICAL | Corrigido | PT-09: scrypt com salt (`models/password.js`), seed com hash, sem senha padrão (400) |
| F-07 Regra de negócio nas rotas | HIGH | Corrigido | PT-04: as rotas só leem a entrada e chamam o controller |
| F-08 Cache global mutável | HIGH | Corrigido | PT-05/PT-18: `globalCache`/`logAndCache` removidos (ninguém lia) |
| F-09 Conexão criada dentro da classe | HIGH | Corrigido | PT-05: `createDatabase(config)` na composição; `db` injetado nas fábricas |
| F-10 Checkout sem transação | HIGH | Corrigido | PT-10: usuário, matrícula, pagamento e auditoria em `db.transaction` (BEGIN/COMMIT/ROLLBACK, enfileirada); pagamento recusado não grava mais o usuário novo |
| F-11 Exclusão deixa órfãos | HIGH | Corrigido | PT-10: `payments` → `enrollments` → `users` numa transação; o relatório pós-exclusão não tem mais "Unknown". O texto da resposta foi mantido por contrato, embora agora não seja mais verdadeiro |
| F-12 N+1 no relatório | MEDIUM | Corrigido | PT-11: 2 consultas (cursos + JOIN de matrícula/aluno/1º pagamento); os mesmos campos e valores. Sem paginação: mudaria o contrato |
| F-13 Validação ausente | MEDIUM | Corrigido (parcial) | PT-12: `card` não string → 400. `DELETE` de id inexistente continua 200, porque responder 404 mudaria o contrato |
| F-14 Erros espalhados e inconsistentes | MEDIUM | Corrigido | PT-06: handler central em texto puro com as mesmas mensagens; erro de banco agora é 500 em vez de virar 404 |
| F-15 Callbacks aninhados e `err` ignorado | MEDIUM | Corrigido | PT-15: wrappers com Promise + `async/await`; erros propagados ao handler |
| F-16 `console.log` como log | MEDIUM | Corrigido | PT-16: `console.info`/`console.error` sem dados pessoais nem segredos |
| F-17 `utils.js` com responsabilidades misturadas | MEDIUM | Corrigido | PT-03: config → `config/`, hash → `models/password.js`, cache removido |
| F-18 Magic numbers e strings | LOW | Corrigido | PT-13: `PAYMENT_STATUS`, `APPROVED_CARD_PREFIX` e constantes de mensagem |
| F-19 Nomes pouco descritivos | LOW | Corrigido | PT-17: nomes internos descritivos, `const`, sem `self`; os campos JSON `usr/eml/pwd/c_id/card` foram mantidos |
| F-20 Código morto | LOW | Corrigido | PT-18: `totalRevenue`, `dbUser`/`dbPass`/`smtpUser`, `globalCache`, `AppManager.js` e `utils.js` removidos |

## Configuração
| Variável de ambiente | Uso | Padrão |
|---|---|---|
| PORT | porta HTTP | 3000 |
| DB_FILE | arquivo SQLite | `:memory:` (com seed a cada boot, como antes) |
| ADMIN_API_KEY | chave exigida em `Authorization: Bearer` no relatório financeiro e na exclusão de usuário | nenhum (sem ela, essas rotas respondem 403) |
================================

Observações:
- O `git status --short` mostra só código-fonte, `README.md` e `api.http`. `node_modules/` está no `.gitignore` e nenhum arquivo de banco foi criado.
- Usei `git rm` por engano e já desfiz com `git reset`: as remoções aparecem como mudanças não staged e nada foi commitado.
- O `npm start` continua funcionando como antes. Para usar o relatório e a exclusão, defina `ADMIN_API_KEY`.
````
