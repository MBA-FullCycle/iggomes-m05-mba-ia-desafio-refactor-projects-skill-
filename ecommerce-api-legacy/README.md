# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Configuração (variáveis de ambiente)

| Variável | Uso | Padrão |
|---|---|---|
| `PORT` | porta HTTP | `3000` |
| `DB_FILE` | arquivo SQLite | `:memory:` |
| `ADMIN_API_KEY` | chave exigida em `Authorization: Bearer <chave>` nas rotas `GET /api/admin/financial-report` e `DELETE /api/users/:id` | nenhum (sem ela, essas rotas respondem 403) |

No checkout, quando o e-mail já existe, a senha (`pwd`) precisa conferir com a da conta (senão, 401). O usuário do seed é `leonan@fullcycle.com.br` / `123`.
