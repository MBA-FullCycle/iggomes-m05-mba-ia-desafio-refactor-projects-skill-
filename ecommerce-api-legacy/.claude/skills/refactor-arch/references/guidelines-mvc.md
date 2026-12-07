# Guidelines de arquitetura MVC (Fase 3)

O alvo é uma API em camadas **Models**, **Views/Routes** e **Controllers**, com módulo de configuração, tratamento de erros central e um ponto de entrada que monta tudo. Como as APIs devolvem JSON e não têm templates, a "View" é a camada HTTP: rotas mais montagem da resposta.

## 1. Responsabilidades

| Camada | Contém | Não contém | Pode depender de |
|---|---|---|---|
| **Models** | Entidades e acesso a dados: consultas parametrizadas ou ORM, criação de esquema e seed. Também invariantes simples da entidade e a serialização da entidade com lista explícita de campos públicos. | Objetos de requisição e resposta do framework, códigos HTTP, `jsonify`/`res`, regras de fluxo entre entidades. | Conexão ou sessão recebida da composição; configuração. |
| **Controllers** | Casos de uso e fluxo da aplicação: validação de entrada, regras de negócio, orquestração de vários models, transações, decisões de status de domínio. Recebem dados simples (dicionários/objetos) e devolvem dados simples ou levantam exceções de domínio. | Objetos de requisição e resposta do framework, SQL direto, montagem de resposta HTTP. | Models; exceções de domínio; configuração. |
| **Views/Routes** | Declaração das rotas (método e caminho idênticos aos originais), leitura de parâmetros e corpo, chamada de um controller, conversão do resultado em resposta HTTP (status e JSON). | SQL, regras de negócio, laços sobre dados de domínio, `try/except` genérico. | Controllers. |
| **Configuração** | Leitura de variáveis de ambiente, valores padrão não secretos, geração de segredo efêmero quando ausente. | Lógica de negócio. | Nada da aplicação. |
| **Erros** | Exceções de domínio (`ValidationError` → 400, `UnauthorizedError` → 401, `ForbiddenError` → 403, `NotFoundError` → 404, `ConflictError` → 409) e o handler central que as converte em resposta, com 500 genérico para o resto. | Regras de negócio. | Nada além do framework. |
| **Ponto de entrada** | A composição: carrega a configuração, cria a conexão ou sessão, registra rotas e handler de erros e inicia o servidor. | Rotas, SQL, regras. | Todas as camadas. |

### Direção das dependências

```
ponto de entrada ──► views/routes ──► controllers ──► models ──► banco
        │                                  │
        └──► config, errors ◄──────────────┘
```

Nenhuma camada importa o ponto de entrada nem uma camada acima dela. Models não importam controllers; controllers não importam rotas.

## 2. Configuração

- Um único módulo (`config.py`, `config/settings.py`, `src/config/index.js` ou equivalente) lê **todas** as configurações do ambiente.
- **Valores padrão não secretos** continuam iguais aos atuais: a mesma porta, o mesmo caminho ou URL do banco, o mesmo banco em memória. Assim o comando de execução original continua funcionando.
- **Debug** desligado por padrão e ligado só por variável de ambiente. O host de bind também sai da configuração, mantendo o mesmo padrão de antes.
- **Segredos** não têm valor literal no código:
  - **Chave de sessão ou assinatura:** se a variável não existir, gere uma aleatória no boot (`secrets.token_hex(32)` ou `crypto.randomBytes(32).toString('hex')`). A aplicação sobe sem configuração.
  - **Credenciais de serviços externos** (senha de banco, chave de gateway, SMTP): só do ambiente; sem a variável, o valor fica vazio ou nulo. Nunca as escreva em log.
  - **Chave de administração** (`ADMIN_API_KEY`, só quando o PT-08 a exige): só do ambiente, sem valor padrão. Sem a variável, as rotas que dependem dela respondem 403.
- A porta vem de uma variável (`PORT`) com o padrão original.

## 3. Tratamento de erros centralizado

- Controllers e models **levantam** exceções de domínio; não montam respostas de erro.
- Um único handler (em Flask, `app.register_error_handler`/`@app.errorhandler`; em Express, middleware `(err, req, res, next)` registrado por último) converte:
  - exceção de domínio → status correspondente com a mensagem da exceção;
  - corpo JSON ausente ou inválido → 400;
  - 404 e 405 do framework → mesmo formato;
  - qualquer outra exceção → 500 com mensagem genérica e o detalhe só no log, sem stack trace, SQL ou `str(e)` na resposta.
- **Formato:** use o formato de erro que o projeto já usa na maioria das rotas, inclusive o nome da chave (`{"erro": "..."}` ou `{"error": "..."}`). Se o projeto responder erros como texto puro, mantenha texto puro no handler central (`res.status(n).send(mensagem)`): o formato do corpo faz parte do contrato, e a validação por script compara o tipo do corpo. Só troque o formato se o projeto misturar vários e declare a troca em "Mudanças de contrato declaradas".
- Remova os `try/except`/`try/catch` genéricos das rotas. Mantenha um `try` local apenas onde houver ação de compensação (rollback).

## 4. Ponto de entrada

- Mantenha o arquivo de entrada **no mesmo caminho** que o comando de execução usa (por exemplo `app.py` ou `src/app.js`), porque os comandos de "Como rodar" do README precisam continuar funcionando.
- Esse arquivo vira a raiz de composição:
  - **Python:** função `create_app(config)` que monta a aplicação, e bloco `if __name__ == "__main__":` que lê host, porta e debug da configuração.
  - **Node:** função que monta o `app` (por exemplo `createApp(deps)`), e o `listen` usa a porta da configuração.
- Se o framework tiver CLI (`flask --app app run`), mantenha uma variável de módulo `app = create_app()` para que o CLI continue achando a aplicação.

## 5. Estrutura de diretórios

1. **Onde:** as camadas ficam onde o projeto já guarda o código-fonte: na raiz, se o código está na raiz; em `src/`, se está em `src/`. Não mova tudo para um diretório novo.
2. **Nomes:**
   - `models/`, `controllers/`, `config/` (ou `config.py`) e `errors/` (ou `middlewares/`);
   - a camada de rotas mantém o nome que o projeto já usa (`routes/`); sem nenhum, use `views/`.
3. **Um módulo por domínio em cada camada:** `models/livro_model.py`, `controllers/livro_controller.py`, `views/livro_routes.py`. Em Express, use `routes/livro.routes.js` com `express.Router()`. Em Flask, use um `Blueprint` por domínio.
4. **Pacotes Python** precisam de `__init__.py`. Evite import circular:
   - o objeto de banco do ORM (`db = SQLAlchemy()`) fica num módulo próprio (`database.py` ou `models/__init__.py`), e não no ponto de entrada;
   - registre os blueprints dentro de `create_app`.
5. **Node:** mantenha o sistema de módulos do projeto, CommonJS (`require`) ou ESM (`import`).
6. **Arquivos substituídos:** remova os arquivos monolíticos antigos depois que o conteúdo deles foi distribuído entre as camadas. Um arquivo antigo que só reexporta o novo é código morto.

Exemplo de alvo para um projeto com código na raiz:

```
config/settings.py
models/            livro_model.py, membro_model.py
controllers/       livro_controller.py, emprestimo_controller.py
views/             livro_routes.py, emprestimo_routes.py
errors/handlers.py (exceções de domínio e handler central)
app.py             (composition root: create_app + execução)
```

## 6. Adaptação à organização existente

- **Projeto com camadas:**
  - mantenha os diretórios que já cumprem o papel, como `models/` e `routes/`, e corrija o conteúdo: tire regra e SQL das rotas e passe para os controllers;
  - crie apenas as camadas que faltam;
  - não recrie o projeto do zero.
- **Camadas existentes, mas sem uso** (módulos que ninguém importa): integre o que for útil, como constantes ou validações que eliminam duplicação, e remova o resto, justificando no resumo.
- **Monolito plano ou God Class:** distribua o código por domínio entre as camadas; não crie camadas além de Models, Views/Routes, Controllers, Configuração e Erros.
- **Serviços:** uma camada `services/` usada que já existe pode continuar sendo chamada pelos controllers. Não crie `services/` novos.

## 7. Contrato HTTP

- Cada endpoint do inventário da Fase 1 continua com o **mesmo método e caminho**.
- Para requisições válidas, mantenha o mesmo status e os mesmos **nomes de campos** da resposta, inclusive campos aninhados e envelopes como `{"dados": ..., "sucesso": true}`. Não renomeie campos JSON nem parâmetros.
- **Únicas mudanças permitidas**, sempre por segurança, e todas declaradas no resumo da Fase 3:
  1. **Remover dados sensíveis da resposta:** senha, hash de senha, segredo da aplicação, credenciais.
  2. **Bloquear operação perigosa:** a rota continua existindo e passa a responder **403** no formato de erro do projeto, sem executar. Vale para execução de SQL ou código recebido, reset ou exclusão em massa sem proteção, e concessão de privilégio por endpoint público.
  3. **Recusar com 4xx** uma entrada que hoje é aceita de forma insegura (por exemplo, senha ausente que vira senha padrão, ou senha errada para uma conta que já existe).
  4. **Exigir credencial** nas operações que um achado CRITICAL aponta (PT-08): sem credencial ou com credencial inválida → **401**; com credencial válida, mas sem permissão → **403**. Com credencial válida e permissão, a resposta é a da linha de base.
  5. **Trocar o valor de um token** previsível por um token assinado (PT-19), mantendo o nome do campo.
- **Autenticação mínima, só para fechar CRITICAL:** todo achado CRITICAL é corrigido, mesmo quando isso exige identidade.
  - Use o que o framework ou o runtime já trazem: `itsdangerous` no Flask, `crypto` no Node.
  - Proteja só as rotas apontadas pelos achados.
  - Não crie cadastro novo, sessão por cookie, OAuth nem dependência externa.
