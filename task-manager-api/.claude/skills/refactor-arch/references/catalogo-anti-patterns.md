# Catálogo de anti-patterns (Fase 2)

## Como usar

1. Percorra **todas** as entradas deste catálogo em **todos** os arquivos-fonte listados na Fase 1. Não pare quando encontrar "achados suficientes".
2. Use os sinais de detecção como ponto de partida (`grep -rnE ...`) e **confirme lendo o código**. Um sinal sem confirmação não vira achado.
3. Registre um achado por anti-pattern e por causa. Várias ocorrências da mesma causa formam um único achado com todas as localizações. Causas diferentes viram achados separados.
4. A severidade vem da entrada do catálogo. Ela só muda quando a própria entrada prevê a variação, como em AP-03.
5. Cada achado aponta o padrão de correção do [playbook](playbook-refatoracao.md) indicado na entrada.

## Escala de severidade

| Severidade | Critério |
|---|---|
| **CRITICAL** | Falha grave de segurança ou arquitetura: credenciais no código, SQL Injection, dados sensíveis expostos, ou violação total da separação de responsabilidades (God Class com dados, regras e rotas). |
| **HIGH** | Forte violação de MVC ou SOLID que dificulta manutenção e testes: regra de negócio pesada na camada de rotas, acoplamento sem injeção de dependência, estado global mutável, operação sem transação. |
| **MEDIUM** | Padronização, duplicação, performance moderada (N+1), validação ausente, tratamento de erro inadequado, uso de API deprecated. |
| **LOW** | Legibilidade, nomenclatura, magic numbers, código morto. |

## Resumo do catálogo

| ID | Anti-pattern | Severidade | Correção |
|---|---|---|---|
| AP-01 | Configuração sensível fixa no código | CRITICAL | PT-01 |
| AP-02 | SQL montado com entrada externa (SQL Injection) | CRITICAL | PT-02 |
| AP-03 | God Class / God Module | CRITICAL ou HIGH | PT-03, PT-04, PT-05 |
| AP-04 | Dados sensíveis em respostas ou logs | CRITICAL | PT-07 |
| AP-05 | Operação perigosa exposta sem proteção | CRITICAL | PT-08 |
| AP-06 | Senha em texto puro ou com hash fraco | CRITICAL | PT-09 |
| AP-07 | Regra de negócio na camada de rotas | HIGH | PT-04 |
| AP-08 | Estado global mutável | HIGH | PT-05 |
| AP-09 | Acoplamento sem injeção de dependência | HIGH | PT-05 |
| AP-10 | Operação de várias etapas sem transação | HIGH | PT-10 |
| AP-11 | Consultas N+1 e listagens sem limite | MEDIUM | PT-11 |
| AP-12 | Validação de entrada ausente ou inconsistente | MEDIUM | PT-12 |
| AP-13 | Tratamento de erro genérico ou espalhado | MEDIUM | PT-06 |
| AP-14 | Regras e código duplicados | MEDIUM | PT-13 |
| AP-15 | Uso de API deprecated | MEDIUM | PT-14 |
| AP-16 | Callbacks aninhados e erro assíncrono ignorado | MEDIUM | PT-15 |
| AP-17 | `print`/`console.log` como log | MEDIUM | PT-16 |
| AP-18 | Responsabilidade no módulo errado | MEDIUM | PT-03 |
| AP-19 | Magic numbers e strings mágicas | LOW | PT-13 |
| AP-20 | Nomes pouco descritivos e código verboso | LOW | PT-17 |
| AP-21 | Código morto, imports e dependências sem uso | LOW | PT-18 |

---

## CRITICAL

### AP-01 — Configuração sensível fixa no código

- **Severidade:** CRITICAL. São credenciais e segredos hardcoded, exemplo literal da escala. Debug ligado com servidor exposto permite execução remota de código pelo console de depuração.
- **Sinais de detecção:**
  - Literal atribuído a chave sensível: `SECRET_KEY = '...'`, `app.config['SECRET_KEY'] = '...'`, `config = { dbPass: '...', apiKey: '...' }`.
  - Nomes que contêm `secret`, `passw`, `pwd`, `pass`, `token`, `api_key`, `apikey`, `key` ou `credential` recebendo string literal não vazia:
    `grep -rniE "(secret|passw|pwd|token|api_?key|credential)[a-z_]*['\"]?\s*[:=]\s*['\"][^'\"]+['\"]"`
  - Prefixos de chaves reais: `pk_live_`, `sk_live_`, `AKIA`, `ghp_`, `xox`.
  - Debug ligado no código (`debug=True`, `DEBUG = True`, `app.run(debug=True)`), em especial junto com `host='0.0.0.0'`.
  - Segredo devolvido por endpoint: o valor da configuração aparece no corpo de uma resposta. Nesse caso registre também AP-04.
- **Não é achado:** ler o ambiente sem valor padrão literal (`os.environ['X']`, `process.env.X`), ou credenciais de usuários de exemplo em scripts de seed. Essas credenciais entram em AP-06 se a senha for guardada sem hash.
- **Correção:** PT-01.

### AP-02 — SQL montado com entrada externa (SQL Injection)

- **Severidade:** CRITICAL. SQL Injection é exemplo literal da escala.
- **Sinais de detecção:**
  - Concatenação ou interpolação em texto SQL:
    - `"SELECT ... WHERE x = '" + valor + "'"`
    - `f"SELECT ... {valor}"`
    - `"... %s" % valor`
    - `` `SELECT ... ${valor}` ``
    - `.format(...)` em string SQL

    `grep -rnE "(SELECT|INSERT|UPDATE|DELETE)[^\"']*[\"']\s*(\+|%)|f[\"'](SELECT|INSERT|UPDATE|DELETE)|\\$\\{[^}]+\\}[^\`]*(FROM|WHERE|VALUES)"`
  - Execução de SQL recebido da requisição: `cursor.execute(payload['query'])`, `db.run(req.body.statement)`. Esse caso também é AP-05.
- **Confirme** que a origem do valor é externa (requisição, parâmetro de rota, query string) ou chega por uma função que recebe esse valor. Se o valor for constante interna, registre como AP-14 ou ignore.
- **Não é achado:** placeholders `?`, `%s` ou `:nome` com os valores passados à parte (`execute(sql, params)`), ou consultas do ORM.
- **Correção:** PT-02.

### AP-03 — God Class / God Module

- **Severidade:**
  - **CRITICAL** quando a mesma classe ou módulo reúne as três responsabilidades: acesso a dados (SQL, conexão, criação de tabelas), regras de negócio e roteamento HTTP. É o exemplo literal da escala.
  - **HIGH** quando reúne duas das três, por exemplo acesso a dados e regras de negócio de vários domínios num só arquivo, sem rotas.
- **Sinais de detecção:**
  - O mesmo arquivo ou classe registra rotas (`app.get(`, `@app.route`, `add_url_rule`) **e** executa SQL ou abre conexão **e** decide regras (cálculos, mudanças de status, validações de negócio).
  - Um módulo concentra funções de vários domínios (entidades diferentes) com SQL e regras misturados.
  - Classe com método de setup do banco (`CREATE TABLE`, seed) e método que registra rotas.
  - Arquivo muito maior que os demais, com funções de responsabilidades diferentes.
- **Correção:** PT-03, com PT-04 e PT-05.

### AP-04 — Dados sensíveis em respostas ou logs

- **Severidade:** CRITICAL. Expõe dados sensíveis, critério literal da escala.
- **Sinais de detecção:**
  - Serialização que inclui campo de senha ou de hash (nomes como `senha`, `password`, `pass`, `pwd`, `hash`): `'password': self.password`, `SELECT *` de tabela de usuários devolvido direto, `to_dict()` sem lista de campos permitidos.
  - Segredo da aplicação no corpo de uma resposta: chave de sessão, credenciais, chaves de API.
  - Log ou `print` com senha, número de cartão, chave de API ou token:
    - `console.log(\`... ${card} ... ${apiKey}\`)`
    - `print("senha: " + senha)`
  - Mensagens de erro com detalhes internos (`str(e)` com SQL ou caminho de arquivo) também expõem dados. Registre esses casos em AP-13.
- **Correção:** PT-07.

### AP-05 — Operação perigosa exposta sem proteção

- **Severidade:** CRITICAL. Permite que qualquer cliente execute ações destrutivas ou obtenha privilégios, uma falha grave de segurança.
- **Sinais de detecção:**
  - Endpoint que executa SQL ou código recebido na requisição: `execute(<valor da requisição>)`, `eval`, `exec`, `child_process.exec(req...)`.
  - Endpoint que apaga ou reinicia dados em massa (`DELETE FROM <tabela>` sem `WHERE`, `drop_all`, reset), sem nenhuma verificação de quem chama.
  - Endpoint público de criação ou atualização que aceita campo de privilégio do corpo da requisição (`role`, `is_admin`, `tipo`, `permissions`) e o grava sem restrição.
  - "Autenticação" que não autentica: token fixo ou previsível (`'token-' + id`), senha padrão quando o campo vem vazio, verificação de token que nunca é chamada.
  - Rotas administrativas (`/admin`, `/reset`, `/query`, `/debug`) sem verificação de identidade.
- **Correção:** PT-08, e PT-19 para token previsível. O achado é sempre corrigido; se a correção exigir identidade, a recomendação indica qual linha da tabela do PT-08 se aplica (conferir a credencial enviada, token assinado ou chave de administração).

### AP-06 — Senha em texto puro ou com hash fraco

- **Severidade:** CRITICAL. Um vazamento do banco expõe as senhas dos usuários, dado sensível pela escala.
- **Sinais de detecção:**
  - Coluna de senha gravada com o valor recebido, sem hash: `INSERT ... (senha) VALUES (?)` com o texto puro, ou comparação `WHERE senha = ?` com o texto recebido.
  - Hash rápido e sem salt: `hashlib.md5(`, `hashlib.sha1(`, `sha256` sem salt, `crypto.createHash('md5'|'sha1')`.
  - "Hash" caseiro: Base64, inversão ou repetição de string, truncamento (`Buffer.from(x).toString('base64').substring(...)`).
  - Senha padrão atribuída quando o campo não vem na requisição.
- **Correção:** PT-09.

---

## HIGH

### AP-07 — Regra de negócio na camada de rotas

- **Severidade:** HIGH. É lógica de negócio pesada presa na camada HTTP, exemplo literal da escala.
- **Sinais de detecção:**
  - Função de rota ou controller HTTP com cálculos (descontos, totais, estatísticas), mudanças de estado (estoque, status) ou regras condicionais de negócio além de ler a entrada e devolver a resposta.
  - A rota consulta o model ou o banco várias vezes e monta o resultado com laços e condicionais.
  - Funções de rota com mais de cerca de 30 linhas, ou com `if`/`for` aninhados sobre dados de domínio.
  - Regras de domínio que já existem como método no model, mas são reimplementadas na rota.
- **Correção:** PT-04.

### AP-08 — Estado global mutável

- **Severidade:** HIGH. Estado global mutável compartilhado pela aplicação é exemplo literal da escala.
- **Sinais de detecção:**
  - Conexão de banco em variável de módulo reaproveitada por todas as requisições (`conn = None` em nível de módulo + `global conn`, `check_same_thread=False`).
  - Dicionários ou listas de módulo que crescem durante a execução (`cache = {}` com `cache[chave] = ...` a cada requisição, `sessoes.push(...)`).
  - Palavra-chave `global` em funções; contadores ou flags de módulo alterados por requisições.
- **Correção:** PT-05.

### AP-09 — Acoplamento sem injeção de dependência

- **Severidade:** HIGH. Forte acoplamento sem injeção de dependência é exemplo literal da escala.
- **Sinais de detecção:**
  - A classe cria suas próprias dependências de infraestrutura no construtor ou nos métodos (`this.db = new sqlite3.Database(...)`, `smtplib.SMTP(...)` dentro da regra).
  - Funções de regra importam e chamam diretamente a conexão ou o cliente concreto, sem receber a dependência por parâmetro.
  - A aplicação é montada por efeitos colaterais de import, sem um ponto que componha as dependências.
- **Correção:** PT-05.

### AP-10 — Operação de várias etapas sem transação

- **Severidade:** HIGH. Uma falha no meio deixa dados inconsistentes (registros órfãos ou parciais), e o fluxo não pode ser testado como unidade.
- **Sinais de detecção:**
  - Vários `INSERT`/`UPDATE`/`DELETE` num mesmo fluxo sem `BEGIN`/`COMMIT`/`ROLLBACK`, ou com `commit()` intermediário.
  - Um erro no meio do fluxo retorna sem desfazer o que já foi gravado.
  - Exclusão de registro pai sem tratar os filhos (matrículas, itens ou pagamentos ficam órfãos).
  - Conexão compartilhada em que o `commit` de uma requisição grava o trabalho incompleto de outra.
- **Correção:** PT-10.

---

## MEDIUM

### AP-11 — Consultas N+1 e listagens sem limite

- **Severidade:** MEDIUM. Gargalo de performance moderada; N+1 é exemplo literal da escala.
- **Sinais de detecção:**
  - Consulta dentro de laço sobre o resultado de outra consulta (`for row in rows: cursor.execute(...)`).
  - No ORM, acesso a relacionamento ou `Model.query.get(x.fk_id)` dentro de laço.
  - Callbacks que disparam uma consulta por item de uma lista.
  - Contagens por item (`.count()` dentro de laço) que poderiam ser uma agregação.
  - Endpoint de listagem que devolve todas as linhas da tabela sem limite.
- **Correção:** PT-11.

### AP-12 — Validação de entrada ausente ou inconsistente

- **Severidade:** MEDIUM. Validação ausente nas rotas é exemplo literal da escala.
- **Sinais de detecção:**
  - Campos da requisição usados sem checar tipo ou faixa: quantidade negativa, prioridade como texto, campo obrigatório ausente.
  - `request.get_json()` ou `req.body` usado sem tratar corpo ausente ou nulo (`dados.get(...)` sobre `None` gera 500).
  - Entrada inválida que resulta em erro 500 em vez de 4xx.
  - Validação diferente entre criação e atualização do mesmo recurso (o PUT aceita o que o POST rejeita).
  - Atualização de recurso inexistente que responde sucesso.
- **Correção:** PT-12.

### AP-13 — Tratamento de erro genérico ou espalhado

- **Severidade:** MEDIUM. Tratamento inconsistente entre rotas, com vazamento de detalhes internos.
- **Sinais de detecção:**
  - `except Exception as e: return {'erro': str(e)}, 500` repetido em várias rotas.
  - `except:` sem tipo, ou exceção engolida em silêncio (`pass`).
  - `try/except` ou `try/catch` em cada rota em vez de um handler central.
  - Respostas de erro em formatos diferentes no mesmo projeto (JSON em umas, texto ou HTML em outras).
- **Correção:** PT-06.

### AP-14 — Regras e código duplicados

- **Severidade:** MEDIUM. Duplicação de código, exemplo literal da escala. Cópias que já divergem são o caso mais grave dentro do nível.
- **Sinais de detecção:**
  - A mesma lista de valores válidos (status, papéis, categorias) escrita em mais de um lugar.
  - O mesmo bloco de serialização (montagem de dicionário com os mesmos campos) repetido em várias rotas.
  - Funções quase idênticas (criar e atualizar, listar e buscar) com regras que divergem.
  - Constantes centralizadas que existem num módulo, mas não são usadas onde a regra se repete.
- **Correção:** PT-13.

### AP-15 — Uso de API deprecated

- **Severidade:** MEDIUM. É padronização e manutenção: funciona hoje, emite avisos e pode ser removida em versões futuras.
- **Sinais de detecção:** veja a tabela em [apis-deprecated.md](apis-deprecated.md). Só registre quando a versão declarada da dependência ou do runtime confirmar a obsolescência. Quando não houver nenhum caso, o relatório diz isso.
- **Correção:** PT-14.

### AP-16 — Callbacks aninhados e erro assíncrono ignorado

- **Severidade:** MEDIUM. Prejudica a padronização e a manutenção, e um erro ignorado no fluxo assíncrono pode derrubar o processo.
- **Sinais de detecção:**
  - Três ou mais níveis de callbacks aninhados (`db.get(..., (err, row) => { db.run(..., (err) => { ... }) })`).
  - Parâmetro `err` recebido e não verificado; uso de `row.campo` sem checar se `row` existe.
  - Sincronização manual de callbacks com contadores (`pending--; if (pending === 0)`).
  - Promises sem `catch` ou `await` sem `try` na camada que precisa tratar o erro.
- **Correção:** PT-15.

### AP-17 — `print`/`console.log` como log

- **Severidade:** MEDIUM. Falta de padronização: não há níveis, a saída não pode ser desligada e costuma carregar dados pessoais. Se o conteúdo logado for senha, cartão ou chave, registre também AP-04 (CRITICAL).
- **Sinais de detecção:** `print(` e `console.log(` em rotas, controllers ou models, principalmente com e-mails, nomes ou identificadores de usuários.
- **Correção:** PT-16.

### AP-18 — Responsabilidade no módulo errado

- **Severidade:** MEDIUM. É padronização da organização: o recurso fica onde ninguém espera e os efeitos colaterais ficam escondidos.
- **Sinais de detecção:**
  - Rotas ou CRUD de um recurso declarados no módulo de outro domínio (por exemplo, o CRUD de uma entidade inteira declarado no módulo de outra).
  - Regra de exclusão ou cascata implícita: apagar um registro altera outros sem que a rota deixe isso claro.
  - Models com regras de negócio que nenhuma parte do código chama, enquanto a rota reimplementa a mesma regra.
- **Correção:** PT-03.

---

## LOW

### AP-19 — Magic numbers e strings mágicas

- **Severidade:** LOW. Magic numbers soltos no código, exemplo literal da escala.
- **Sinais de detecção:**
  - Literais numéricos em regras de negócio: limites, faixas de desconto, prazos, tamanhos mínimos e máximos, códigos de status de domínio.
  - Strings de domínio repetidas ("pendente", "admin", "PAID") em comparações.
  - **Ignore** `0`, `1` e `-1` usados como neutros, códigos HTTP na camada de rotas, e porta ou URL dentro do módulo de configuração.
- **Correção:** PT-13.

### AP-20 — Nomes pouco descritivos e código verboso

- **Severidade:** LOW. Legibilidade e nomenclatura ruins, exemplo literal da escala.
- **Sinais de detecção:**
  - Variáveis de uma ou duas letras fora de laços curtos (`u`, `e`, `p`, `cc`, `d`), abreviações obscuras e nomes que contradizem o comportamento.
  - Construções verbosas: `if cond: return True else: return False`, `type(x) == list` em vez de `isinstance`, ifs aninhados que poderiam ser guard clauses.
  - `let` ou `var` para valores nunca reatribuídos (JavaScript).
- **Atenção:** nomes de campos JSON, parâmetros de rota e de query fazem parte do contrato HTTP e **não** devem ser renomeados.
- **Correção:** PT-17.

### AP-21 — Código morto, imports e dependências sem uso

- **Severidade:** LOW. Não afeta o comportamento, mas confunde a leitura e a manutenção.
- **Sinais de detecção:**
  - Imports não usados no arquivo: `import os, sys, json` em que `os.` não aparece.
  - Funções, classes ou módulos inteiros que ninguém importa ou chama. Confirme com `grep -rn "<nome>"` no projeto.
  - Dependências do manifesto que nenhum arquivo importa.
  - Código comentado, variáveis atribuídas e nunca lidas.
- **Correção:** PT-18.
