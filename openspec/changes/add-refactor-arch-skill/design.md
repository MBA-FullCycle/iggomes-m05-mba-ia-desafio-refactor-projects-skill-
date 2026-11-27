# Design: Skill `refactor-arch`

## Context

A motivação está em `proposal.md` (seção Why), e os requisitos estão nas cinco especificações em `specs/`. Este documento registra como construir a Skill e como executá-la.

**Estado atual dos projetos-alvo** (verificado no código, commit `6d1ce62`):

| Projeto | Stack | Organização | Endpoints | Como roda hoje |
|---|---|---|---|---|
| `code-smells-project/` | Python, Flask 3.1.1, `sqlite3` direto | 4 arquivos na raiz, sem camadas; conexão global em `database.py` | 19 | `pip install -r requirements.txt` + `python app.py` (porta 5000 fixa no código) |
| `ecommerce-api-legacy/` | Node.js, Express `^4.18.2`, `sqlite3` em memória | 3 arquivos em `src/`; a classe `AppManager` concentra banco, rotas e regras | 3 | `npm install` + `npm start` (porta em `src/utils.js`) |
| `task-manager-api/` | Python, Flask 3.0.0, Flask-SQLAlchemy 3.1.1 | 15 arquivos em `models/`, `routes/`, `services/` e `utils/`; `services/` e `utils/` sem uso | 22 | `pip install -r requirements.txt` + `python seed.py` + `python app.py` (porta 5000 fixa) |

**Restrições observadas:**
- Nenhum projeto tem testes automatizados.
- O `.gitignore` já ignora `.venv/`, `venv/`, `node_modules/`, `*.db` e `instance/`.
- Nesta máquina, a porta 5000 já está ocupada pelo AirPlay Receiver do macOS (o processo `ControlCenter`). Um bind em `0.0.0.0:5000` falha com `Errno 48 Address already in use`, então os dois projetos Flask originais não sobem como estão.
- A Análise Manual (`docs/analise-manual.md`, com 44 achados verificados) é a referência para medir a cobertura da Fase 2.

**Decisões tomadas com o usuário antes deste design:**
1. A Skill é criada em `code-smells-project/.claude/skills/refactor-arch/` e copiada para os outros dois projetos, como o enunciado pede.
2. Rotas e formato das respostas de sucesso são preservados. As correções de segurança podem tirar dados sensíveis das respostas e bloquear operações perigosas, sem criar autenticação.
3. A cobertura mínima é de 5 achados correspondentes à Análise Manual por projeto.
4. A Fase 2 só imprime o relatório. A saída é salva em `reports/` durante a execução.
5. Tudo em pt-BR.

## Goals / Non-Goals

**Goals:**
- Um único texto de Skill que funcione nas três stacks sem edição específica por projeto.
- Saídas verificáveis: todo achado aponta `arquivo:linhas` conferíveis no código, e toda validação compara com uma linha de base medida.
- `SKILL.md` enxuto, com cada arquivo de referência carregado só na fase que precisa dele.

**Non-Goals:**
- Validar a Skill em stacks além das três do desafio. As heurísticas são genéricas, mas só essas três são testadas.
- Criar autenticação ou autorização. Achados que dependem disso ficam como não corrigidos, com o motivo.
- Escrever suítes de testes automatizados para os projetos. A validação é feita iniciando a aplicação e chamando os endpoints por HTTP.
- Zerar todos os anti-patterns (o exemplo do enunciado mostra "Zero anti-patterns remaining", mas isso não é requisito). A meta é que cada achado seja corrigido ou justificado.
- Adicionar dependências externas novas. As correções usam a biblioteca padrão ou o que o framework já traz, como `werkzeug.security` no Flask e `crypto` no Node.

## Decisions

### D1. Estrutura de arquivos da Skill

```
refactor-arch/
├── SKILL.md                         # orquestração das 3 fases e pausa de confirmação
└── references/
    ├── analise-de-projeto.md        # heurísticas da Fase 1
    ├── catalogo-anti-patterns.md    # anti-patterns, sinais, severidade e padrão do playbook
    ├── apis-deprecated.md           # APIs obsoletas e equivalentes modernos
    ├── template-relatorio.md        # formato das saídas das Fases 1, 2 e 3
    ├── guidelines-mvc.md            # responsabilidades e dependências das camadas
    └── playbook-refatoracao.md      # padrões de transformação com antes/depois
```

**Por quê:** um arquivo por área obrigatória torna a cobertura fácil de conferir, e cada fase lê só o que usa: a Fase 1 lê `analise-de-projeto`; a Fase 2 lê o catálogo, `apis-deprecated` e o template; a Fase 3 lê as guidelines e o playbook.

**Alternativas descartadas:**
- Tudo no `SKILL.md`: contexto grande demais e difícil de ajustar entre iterações.
- Juntar áreas em menos arquivos: fica mais difícil mostrar a cobertura de cada área.

### D2. `SKILL.md` como orquestrador

O `SKILL.md` contém o frontmatter (`name: refactor-arch` e uma `description` que diz quando usar) e os passos numerados de cada fase, com o momento exato de ler cada referência.

Também traz regras explícitas:
- as Fases 1 e 2 só leem;
- a Fase 2 termina a resposta com a pergunta de confirmação;
- só uma resposta afirmativa explícita (`s`, `sim`, `y` ou `yes`) inicia a Fase 3.

Uso `disable-model-invocation: true`, para que a Skill só rode quando o usuário digitar `/refactor-arch` e nunca por iniciativa do modelo, já que ela reescreve código.

**O que a documentação oficial confirma** (code.claude.com/docs/en/skills, consultada na tarefa 1.1):
- `name`, `description` e `disable-model-invocation` são campos suportados. `description` é cortada em 1.536 caracteres na listagem de skills.
- `allowed-tools` libera ferramentas só durante o turno em que a skill é invocada; a liberação acaba na mensagem seguinte do usuário. Como a Fase 3 começa no turno da confirmação, o campo não cobre a Fase 3. Por isso não o uso: as permissões da Fase 3 vêm da sessão, seja pela aprovação interativa, seja por `--permission-mode` ou `--allowedTools` no modo não interativo.
- Skills de projeto são carregadas de `.claude/skills/` no diretório onde a sessão começa e em cada diretório acima dele, até a raiz do repositório. Uma sessão iniciada em `ecommerce-api-legacy/` não enxerga `code-smells-project/.claude/skills/`, o que confirma a necessidade da cópia por projeto.
- Arquivos de apoio são referenciados no `SKILL.md` por links relativos e lidos quando necessário. A recomendação é manter o `SKILL.md` com menos de 500 linhas.

### D3. Detecção baseada em evidências

As heurísticas são organizadas por tipo de sinal, e cada linha da tabela diz qual sinal confirma a conclusão. Os tipos de sinal são:
- manifesto de dependências e versões;
- extensões de arquivo;
- imports;
- declaração de rotas: decorators, `add_url_rule`, `app.get/post/...`, blueprints e routers;
- acesso ao banco: driver direto, ORM, string de conexão, `CREATE TABLE`.

A tabela traz exemplos das três stacks do desafio e uma regra de fallback: se nenhum sinal for reconhecido, a Fase 1 descreve o que encontrou e marca o campo como "não identificado", em vez de chutar.

A contagem de arquivos considera os arquivos-fonte da aplicação. Ela exclui `.claude/`, dependências, bancos, manifestos e documentação. O inventário de endpoints sai da leitura estática das declarações de rota.

### D4. Catálogo de anti-patterns

O catálogo generaliza os problemas da Análise Manual em entradas independentes de stack. Cada entrada tem: nome, severidade com a justificativa pela escala do enunciado, sinais de detecção com exemplos em Python e JavaScript, e o padrão do playbook que corrige o problema. Entradas previstas:

| Severidade | Anti-patterns |
|---|---|
| CRITICAL | Segredos e credenciais no código; SQL montado por concatenação ou interpolação (SQL Injection); God Class com dados, regras e rotas na mesma unidade; dados sensíveis em respostas ou logs; endpoint perigoso sem proteção; armazenamento de senha em texto puro ou com hash fraco |
| HIGH | Regra de negócio na camada de rotas; estado global mutável ou conexão compartilhada; acoplamento sem injeção de dependência; operação de várias etapas sem transação |
| MEDIUM | Query N+1; validação de entrada ausente; tratamento de erro genérico ou espalhado; regras duplicadas; uso de API deprecated; erro assíncrono ignorado ou callbacks aninhados; log com `print` ou `console.log` contendo dados pessoais |
| LOW | Magic numbers; nomes pouco descritivos; código morto e imports sem uso |

A regra para God Class segue a Análise Manual: é CRITICAL quando a mesma unidade tem dados, regras e rotas, e HIGH quando falta uma dessas partes, como o `models.py` do projeto 1, que não tem rotas.

### D5. APIs deprecated

Fica em um arquivo separado, com a tabela: API obsoleta, desde qual versão, equivalente moderno e sinal de detecção. O catálogo tem uma entrada "Uso de API deprecated" que aponta para essa tabela.

Regras:
- só reportar quando a versão declarada no manifesto confirmar a obsolescência;
- quando não houver nenhum caso, declarar isso no relatório.

A tabela inclui os casos confirmados no projeto 3:
- `Query.get` → `Session.get`, legado desde o SQLAlchemy 2.0;
- `datetime.utcnow` → `datetime.now(timezone.utc)`, deprecated desde o Python 3.12.

Também inclui outras APIs conhecidamente obsoletas das stacks Flask, Express e Node. Exemplos:
- `res.send(status)` → `res.sendStatus`;
- `new Buffer()` → `Buffer.from`;
- `body-parser` avulso → `express.json()`.

A Fase 2 não executa código, então a detecção é estática.

### D6. Template das saídas

Segue a estrutura do exemplo do enunciado, com os títulos em pt-BR:
- **Fase 1:** "FASE 1: ANÁLISE DO PROJETO", com linguagem, framework, dependências, banco/tabelas, domínio, arquitetura, arquivos analisados e endpoints.
- **Fase 2:** "RELATÓRIO DE AUDITORIA DE ARQUITETURA", com:
  - cabeçalho com projeto, stack, arquivos e linhas;
  - `## Resumo` com `CRITICAL: n | HIGH: n | MEDIUM: n | LOW: n` e a linha de APIs deprecated;
  - `## Achados`, ordenados de CRITICAL a LOW;
  - total;
  - a pergunta final `Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]`.
- **Formato de cada achado:**
  ```
  ### [SEVERIDADE] Nome
  Arquivo: caminho:linha-inicial-linha-final
  Descrição: ...
  Impacto: ...
  Recomendação: ...
  ```
- **Fase 3:** "FASE 3: REFATORAÇÃO CONCLUÍDA", com a árvore nova, a validação, as mudanças de contrato e a situação de cada achado.

Os rótulos de severidade continuam em inglês porque são os nomes da escala do enunciado. A alternativa, títulos em inglês como no exemplo, foi descartada pela decisão de usar pt-BR.

### D7. Pausa de confirmação e ausência de escrita nas Fases 1 e 2

As Fases 1 e 2 não escrevem arquivos, não instalam dependências e não iniciam a aplicação. Iniciar a aplicação também conta como escrita: o projeto 1 cria `loja.db` e o projeto 3 cria `instance/tasks.db` no boot. Por isso, a linha de base de endpoints fica no começo da Fase 3, depois da confirmação (D11).

A Fase 2 termina a resposta logo depois da pergunta, e a Fase 3 só começa na mensagem seguinte do usuário.

### D8. Mudanças de contrato por segurança

A regra geral está na especificação `mvc-refactoring`. A partir da Análise Manual, estas são as mudanças esperadas. A lista definitiva é a que a Skill declara em cada execução.

| Projeto | Endpoint | Mudança esperada |
|---|---|---|
| 1 | `GET /usuarios`, `GET /usuarios/<id>` | campo `senha` sai da resposta; as senhas passam a ser guardadas com hash |
| 1 | `GET /health` | campo `secret_key` sai da resposta |
| 1 | `POST /admin/query` | passa a responder 403 no formato de erro do projeto, sem executar SQL |
| 1 | `POST /admin/reset-db` | passa a responder 403 no formato de erro do projeto, sem resetar o banco |
| 2 | `POST /api/checkout` | sem `pwd`, a requisição é recusada com 400, em vez de criar o usuário com senha padrão; cartão e chave do gateway saem dos logs |
| 3 | respostas de usuários e `POST /login` | campo `password` (hash MD5) sai da resposta; o hash passa a ter salt (`werkzeug.security`) |
| 3 | `POST /users`, `PUT /users/<id>` | atribuir um papel diferente do padrão `user` passa a responder 403 |

Continuam como não corrigidos, porque dependem de autenticação:
- `DELETE /api/users/:id` e `GET /api/admin/financial-report` no projeto 2;
- `DELETE /users/<id>` e o token falso de `POST /login` no projeto 3.

O bloqueio responde sempre 403, sem opção de reativar por configuração. Uma opção de reativação seria uma funcionalidade nova.

### D9. Configuração

Cada projeto ganha um módulo de configuração que lê variáveis de ambiente.

- **Valores padrão não secretos:** continuam os atuais: porta 5000 ou 3000, caminho ou URL do banco e banco em memória no projeto 2.
- **Debug:** desligado por padrão.
- **Segredos:** não têm valor no código. A chave de sessão é gerada aleatoriamente no boot quando a variável não existe, para que a aplicação suba sem configuração. As credenciais do projeto 2 (senha do banco e chave do gateway) vêm só do ambiente.
- **Documentação:** as variáveis aparecem no resumo da Fase 3 e na seção Como Executar do README.

**Alternativa descartada:** manter valores padrão para os segredos. Isso continuaria sendo um segredo escrito no código.

### D10. Estrutura alvo e ponto de entrada

As camadas ficam onde o projeto já guarda o código-fonte: na raiz nos projetos 1 e 3, e em `src/` no projeto 2. O arquivo de entrada continua no caminho que o comando de execução usa (`app.py`, `src/app.js`) e passa a ser a raiz de composição.

A camada Views/Routes mantém o nome que o projeto já usa (`routes/` no projeto 3). Quando não houver nenhum, usa `views/`, como no exemplo do enunciado. Os diretórios de configuração e do tratamento de erros seguem as guidelines.

**Alternativa descartada:** mover tudo para `src/`, como no exemplo do enunciado. Isso mudaria os comandos de "Como rodar" e quebraria imports nos projetos Python.

### D11. Validação por HTTP com o processo real

A validação é igual nas três stacks:
1. Ler os comandos de execução no README e no manifesto do projeto.
2. Instalar as dependências em ambiente isolado: `.venv/` com `pip install -r requirements.txt`, ou `npm install`.
3. Preparar o banco pelo mecanismo do projeto: boot ou `seed.py`.
4. Iniciar a aplicação original e registrar a linha de base.
5. Refatorar.
6. Iniciar a aplicação refatorada pelos mesmos comandos e repetir as requisições com `curl`.

**Requisições:** uma requisição válida por endpoint, montada a partir do código e dos exemplos (`api.http` no projeto 2). A ordem é leitura, criação, atualização e, por último, as operações destrutivas, para que os IDs usados ainda existam.

**Comparação:** status HTTP e nomes de campo, inclusive do primeiro item de listas. Valores como IDs e datas são ignorados.

**Arquivos:** a linha de base fica num diretório temporário fora do repositório.

**Porta ocupada:** os originais Flask fixam a porta 5000 no código. Se ela estiver ocupada, a linha de base usa o comando do próprio framework com outra porta (`flask --app app run --port <livre>`), sem editar o código. Os dois projetos Flask criam o banco ao importar o módulo ou na primeira requisição, então esse modo funciona. A aplicação refatorada recebe a porta pela variável de ambiente (D9).

**Alternativa descartada:** os clientes de teste dos frameworks. Eles dependem da stack e não provam que a aplicação inicia de verdade.

### D12. Como executar a Skill nos projetos

Cada execução usa uma sessão nova do Claude Code, iniciada no diretório do projeto, como no enunciado. Assim a Skill é carregada de `<projeto>/.claude/skills/` e não aproveita o contexto desta conversa nem a Análise Manual, o que mantém o teste justo.

- **Iterações de ajuste:** rodam em cópias descartáveis dos projetos fora do repositório. Assim o original não precisa ser restaurado a cada tentativa.
- **Execução final:** roda no repositório.
- **Relatório:** a saída da Fase 2 da execução final é salva sem edição em `reports/audit-project-N.md` (1 = code-smells, 2 = ecommerce, 3 = task-manager).
- **Commits:** um por projeto, apenas quando o usuário pedir.

A sessão pode ser interativa, rodada pelo usuário, ou em modo não interativo (`claude -p` e depois `--continue` com a resposta de confirmação), rodada por mim com a autorização do usuário.

## Risks / Trade-offs

- **[A Skill se ajustar demais aos três projetos]** → As regras usam sinais genéricos, uma das especificações proíbe condições com nomes dos projetos, e os exemplos do playbook usam código neutro, não trechos dos projetos.
- **[Resultados variam entre execuções: linhas erradas ou achados perdidos]** → Depois de cada execução, conferir as linhas citadas no código, como foi feito na Análise Manual, e comparar com `docs/analise-manual.md`. O enunciado prevê de 2 a 4 iterações nos arquivos de referência.
- **[Quebrar endpoints sem perceber]** → A linha de base e a comparação cobrem os 44 endpoints. Qualquer divergência não declarada reprova a validação.
- **[Porta 5000 ocupada no macOS]** → Porta configurável na versão refatorada e porta alternativa pelo CLI do framework na linha de base. Outra saída é desligar o AirPlay Receiver nos Ajustes do Sistema.
- **[Chamadas destrutivas na linha de base]** → Ordem das requisições (D11) e banco recriado a cada execução.
- **[Cópias da Skill ficarem diferentes]** → Os ajustes são feitos sempre na cópia de `code-smells-project/`, que é copiada de novo antes de cada execução. No final, `diff -r` confirma que as três pastas são iguais.
- **[Mudança assíncrona no projeto 2 alterar o fluxo do checkout]** → O checkout passa a usar uma transação, e a validação compara o fluxo completo com a linha de base.
- **[Mudanças de segurança quebrarem clientes]** → Restritas à lista de D8 e declaradas no resumo da Fase 3 e na seção Resultados do README.
- **[Achados de autenticação continuarem abertos]** → Ficam como não corrigidos, com motivo, e são explicados no README. Criar autenticação está fora do escopo (decisão 2).
- **[Refatoração no lugar apagar o original]** → O original está no commit `6d1ce62`, e as iterações rodam em cópias (D12).

## Migration Plan

1. Construir a Skill em `code-smells-project/.claude/skills/refactor-arch/`.
2. Rodar as iterações em cópias descartáveis dos três projetos e ajustar as referências até atingir os critérios.
3. Fazer a execução final em cada projeto do repositório: copiar a Skill, executar, salvar o relatório, validar e fazer commit quando o usuário pedir.
4. Atualizar o `README.md`.

**Rollback:** reverter o commit do projeto afetado. Antes do commit, restaurar o diretório do projeto a partir do Git, com confirmação do usuário porque descarta o trabalho não commitado.
