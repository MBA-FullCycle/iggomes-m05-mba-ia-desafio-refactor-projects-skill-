# Tarefas

## 1. Base da análise dos projetos

- [x] 1.1 Conferir na documentação oficial de Skills do Claude Code:
  - os campos de frontmatter usados no D2 (`name`, `description`, `disable-model-invocation`);
  - a descoberta de skills em `<projeto>/.claude/skills/`.

  Verificar registrando o resultado no `design.md` (D2) e ajustando o design se algum campo não existir.
- [x] 1.2 Criar cópias descartáveis dos três projetos fora do repositório e preparar os ambientes isolados (`.venv/` com `pip install -r requirements.txt` e `npm install`). Verificar que as instalações terminam sem erro e que `git status` do repositório não mostra arquivos novos dentro dos projetos.
- [x] 1.3 Iniciar cada projeto original nas cópias, usando porta alternativa nos projetos Flask (`flask --app app run --port <livre>`), depois de `python seed.py` no projeto 3. Verificar que `GET /` ou `GET /health` responde nos três.
- [x] 1.4 Montar, fora do repositório, um roteiro de verificação independente da Skill. Ele deve ter uma requisição válida por endpoint (19, 3 e 22) e registrar status e nomes de campo. Verificar executando-o contra os três originais e obtendo uma linha de base com 44 endpoints respondendo.
- [x] 1.5 Levar o conteúdo de `docs/analise-manual.md` para a seção "Análise Manual" do `README.md`. Verificar que a seção traz, para cada projeto, os achados com severidade e justificativa, e que os mínimos (5 achados, 1 CRITICAL ou HIGH, 2 MEDIUM e 2 LOW) aparecem por projeto.

## 2. Construção da Skill

- [x] 2.1 Escrever `references/analise-de-projeto.md` com as heurísticas por tipo de sinal (D3), a regra de fallback "não identificado", a regra de contagem de arquivos e a regra do inventário de endpoints. Verificar que cada critério cita o sinal observável e que nenhum usa nome de arquivo dos projetos-alvo como condição.
- [x] 2.2 Escrever `references/catalogo-anti-patterns.md` com as entradas do D4. Cada entrada traz severidade justificada pela escala, sinais de detecção com exemplos em Python e JavaScript e o padrão do playbook correspondente. Verificar que há pelo menos 8 entradas e pelo menos uma por severidade, e que a regra de God Class (CRITICAL ou HIGH) está explícita.
- [x] 2.3 Escrever `references/apis-deprecated.md` com a tabela (API, versão, equivalente, sinal), a regra de checar a versão no manifesto e a regra "declarar quando não houver nenhuma" (D5). Verificar que `Query.get` → `Session.get` e `datetime.utcnow` → `datetime.now(timezone.utc)` estão presentes e que o catálogo aponta para o arquivo.
- [x] 2.4 Escrever `references/template-relatorio.md` com os formatos das Fases 1, 2 e 3 (D6). Verificar, campo a campo, contra os requisitos "Resumo da análise", "Conteúdo de cada achado", "Relatório no template padronizado" e "Resumo final da Fase 3".
- [x] 2.5 Escrever `references/guidelines-mvc.md` com:
  - a responsabilidade e as dependências permitidas de cada camada;
  - as regras de módulo de configuração (D9), tratamento de erros centralizado e ponto de entrada;
  - a regra de localização e nomes de diretórios (D10).

  Verificar contra os cenários da especificação `mvc-refactoring`.
- [x] 2.6 Escrever `references/playbook-refatoracao.md` com pelo menos 8 padrões de transformação, cada um com código antes e depois em exemplos neutros. Incluir as regras de preservação do contrato, de mudanças por segurança (D8) e de não criar autenticação. Verificar que cada anti-pattern do catálogo aponta para pelo menos um padrão existente.
- [x] 2.7 Escrever o `SKILL.md` em `code-smells-project/.claude/skills/refactor-arch/` com:
  - o frontmatter;
  - os passos de cada fase e o momento de ler cada referência;
  - as Fases 1 e 2 só de leitura;
  - a pausa de confirmação;
  - a linha de base, a refatoração e a validação (D11);
  - o resumo final.

  Verificar que todos os arquivos da pasta são `.md` e que a Fase 3 só começa depois de uma confirmação explícita.
- [x] 2.8 Conferir a independência de tecnologia buscando na pasta da Skill nomes próprios dos projetos usados como condição, como `AppManager`, `produtos`, `task_bp` e `loja.db`. Verificar que a busca não encontra nenhuma regra que dependa deles.
- [x] 2.9 Escrever a seção "Construção da Skill" do `README.md`: decisões de design, estrutura do `SKILL.md` e das referências, anti-patterns do catálogo e por que foram escolhidos, e como a Skill se mantém independente de tecnologia. Verificar que os quatro itens pedidos pelo enunciado estão presentes.

## 3. Iterações nas cópias descartáveis

- [x] 3.1 Copiar a Skill para a cópia de `code-smells-project/` e executar `/refactor-arch` numa sessão nova do Claude Code iniciada nesse diretório. Verificar:
  - a Fase 1 mostra Python, Flask 3.1.1, SQLite, e-commerce, 4 arquivos e 19 endpoints;
  - a Fase 2 traz pelo menos 5 achados correspondentes à Análise Manual, pelo menos 1 CRITICAL ou HIGH, linhas corretas no código e a pausa antes de modificar;
  - a Fase 3 termina com 19/19 endpoints aprovados e o roteiro independente (1.4) concorda.
- [x] 3.2 Repetir a 3.1 na cópia de `ecommerce-api-legacy/`. Verificar: JavaScript (Node.js), Express 4, SQLite em memória, LMS com checkout, 3 arquivos, 3 endpoints, os mínimos da Fase 2 e 3/3 endpoints aprovados, confirmados pelo roteiro independente.
- [x] 3.3 Repetir a 3.1 na cópia de `task-manager-api/`. Verificar:
  - Python/Flask 3.0.0 com Flask-SQLAlchemy, Task Manager, 15 arquivos e 22 endpoints;
  - as camadas existentes reconhecidas;
  - as APIs deprecated (`Query.get`, `datetime.utcnow`) reportadas;
  - os mínimos da Fase 2;
  - 22/22 endpoints aprovados, confirmados pelo roteiro independente.
- [x] 3.4 A cada falha encontrada nas tarefas 3.1 a 3.3, ajustar as referências ou o `SKILL.md` em `code-smells-project/.claude/skills/refactor-arch/` e repetir a execução em cópias recriadas dos três projetos. Verificar que a mesma versão da Skill passa nos três antes de seguir para o grupo 4.
- [x] 3.5 Registrar na seção "Construção da Skill" do `README.md` os desafios encontrados nas iterações e como foram resolvidos. Verificar que cada ajuste feito na 3.4 está explicado.

## 4. Execução final nos três projetos

- [x] 4.1 Executar `/refactor-arch` em `code-smells-project/` do repositório, com a versão final da Skill, e confirmar a Fase 3. Salvar a saída da Fase 2, sem edição, em `reports/audit-project-1.md`. Verificar que o roteiro independente aprova 19/19 endpoints contra a linha de base, salvo as mudanças declaradas.
- [x] 4.2 Copiar `code-smells-project/.claude/skills/refactor-arch/` para `ecommerce-api-legacy/.claude/skills/`, executar a Skill e salvar a saída da Fase 2 em `reports/audit-project-2.md`. Verificar 3/3 endpoints com o roteiro independente.
- [x] 4.3 Copiar a Skill para `task-manager-api/.claude/skills/`, executar e salvar a saída da Fase 2 em `reports/audit-project-3.md`. Verificar 22/22 endpoints com o roteiro independente.
- [x] 4.4 Preencher na seção "Resultados" do `README.md`, para cada projeto:
  - os achados por severidade, tirados dos relatórios;
  - a estrutura antes e depois;
  - o checklist de validação do enunciado;
  - os logs das aplicações rodando depois da refatoração;
  - as observações sobre o comportamento da Skill em cada stack.

  Verificar que as contagens batem com `reports/` e que cada item do checklist tem evidência.
- [x] 4.5 Escrever a seção "Como Executar" do `README.md`: pré-requisitos, comando da Skill em cada projeto, variáveis de ambiente (D9) e como validar. Verificar executando os comandos documentados e obtendo o boot dos três projetos.
- [ ] 4.6 Fazer commit do código refatorado de cada projeto, com os relatórios, quando o usuário autorizar. Verificar com `git log` que há um commit por projeto e `git status` limpo nos projetos.

## 5. Verificação integrada

- [ ] 5.1 Comparar as três cópias da Skill com `diff -r`. Verificar que não há diferenças e que cada pasta contém o `SKILL.md` e os seis arquivos de referência.
- [ ] 5.2 Executar o roteiro independente uma última vez nos três projetos refatorados, a partir de ambientes recriados. Verificar 44/44 endpoints coerentes com a linha de base ou com mudanças declaradas.
- [ ] 5.3 Conferir os critérios de aceite do enunciado nos três projetos: stack detectada, pelo menos 5 achados, pelo menos 1 CRITICAL ou HIGH e aplicação funcionando. Verificar marcando o checklist com o link para a evidência de cada item.
- [ ] 5.4 Rodar `openspec validate add-refactor-arch-skill --strict`. Verificar que a mudança continua válida depois das atualizações feitas no design durante a implementação.

## Workflow follow-up

- Arquivar a mudança com `openspec-archive-change` depois da revisão do usuário.
- Conferir que as especificações arquivadas aparecem em `openspec/specs/`.
