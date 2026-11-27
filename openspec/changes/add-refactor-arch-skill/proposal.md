# Proposta: Skill `refactor-arch`

## Why

Os três projetos legados do repositório (`code-smells-project/`, `ecommerce-api-legacy/` e `task-manager-api/`) têm problemas graves de arquitetura, segurança e qualidade, documentados em `docs/analise-manual.md`, e revisá-los manualmente leva dias. O desafio pede uma Skill do Claude Code, independente de tecnologia, que analise, audite e refatore esses projetos para o padrão MVC sem quebrar os endpoints existentes.

## What Changes

- Nova Skill `refactor-arch` (arquivo principal `SKILL.md` e arquivos de referência, tudo em Markdown e em pt-BR). Ela executa três fases em sequência:
  - **Fase 1, Análise:** detecta a linguagem, o framework e o banco, mapeia a arquitetura e o domínio, lista os endpoints, conta os arquivos analisados e imprime um resumo. Não altera nada.
  - **Fase 2, Auditoria:** compara o código com um catálogo de anti-patterns que também detecta APIs deprecated, imprime o relatório no template e pede confirmação humana antes de qualquer modificação.
  - **Fase 3, Refatoração:** reestrutura o projeto em Models, Views/Routes e Controllers, cria o módulo de configuração, o tratamento de erros centralizado e o ponto de entrada, corrige os problemas auditados e valida a inicialização e os endpoints originais.
- Arquivos de referência para as seis áreas obrigatórias: heurísticas de análise, catálogo de anti-patterns (no mínimo 8), APIs deprecated, template de relatório, guidelines MVC e playbook de refatoração (no mínimo 8 padrões com código antes/depois).
- A Skill é criada em `code-smells-project/.claude/skills/refactor-arch/` e copiada para `ecommerce-api-legacy/` e `task-manager-api/`, como o enunciado pede.
- Código dos três projetos refatorado no lugar e para MVC, como resultado da execução da Fase 3.
- **BREAKING (intencional e limitado):** correções de segurança mudam algumas respostas. Elas tiram das respostas senhas, hashes e segredos e bloqueiam operações perigosas, como a execução arbitrária de SQL e a atribuição de privilégio por endpoint público. Rotas, métodos e o formato das respostas de sucesso continuam os mesmos. Cada mudança desse tipo fica listada no resumo da Fase 3.
- Três relatórios de auditoria em `reports/audit-project-{1,2,3}.md`, com a saída da Fase 2 de cada projeto.
- `README.md` atualizado com as seções Análise Manual, Construção da Skill, Resultados e Como Executar.

## Capabilities

### New Capabilities

- `refactor-arch-skill`: identidade da Skill (nome, `SKILL.md`, Markdown), a execução das três fases em sequência, a independência de tecnologia e a distribuição nos três projetos.
- `project-analysis`: Fase 1. Detecta a stack, o banco e o domínio, mapeia a arquitetura e a separação de camadas que já existe, lista os endpoints, conta os arquivos e imprime o resumo, sem alterar nada.
- `architecture-audit`: Fase 2. Catálogo de anti-patterns, escala de severidade, detecção de APIs deprecated, conteúdo de cada achado, template do relatório, cobertura mínima por projeto e confirmação humana obrigatória.
- `mvc-refactoring`: Fase 3. Camadas MVC segundo as guidelines, módulo de configuração, tratamento de erros centralizado, ponto de entrada, correção dos achados pelo playbook, adaptação à organização existente e preservação do contrato HTTP.
- `refactoring-validation`: linha de base antes da refatoração, inicialização sem erros, endpoints originais respondendo e relatório da validação.

### Modified Capabilities

Nenhuma. O projeto ainda não tem especificações em `openspec/specs/`.

## Impact

- **Arquivos novos:**
  - `code-smells-project/.claude/skills/refactor-arch/` e as cópias em `ecommerce-api-legacy/.claude/skills/refactor-arch/` e `task-manager-api/.claude/skills/refactor-arch/`;
  - `reports/audit-project-1.md`, `reports/audit-project-2.md` e `reports/audit-project-3.md`.
- **Código reestruturado:**
  - `code-smells-project/` (`app.py`, `controllers.py`, `models.py`, `database.py`);
  - `ecommerce-api-legacy/src/` (`app.js`, `AppManager.js`, `utils.js`);
  - `task-manager-api/` (`app.py`, `database.py`, `seed.py`, `models/`, `routes/`, `services/`, `utils/`).
- **Contrato HTTP:** os 44 endpoints originais continuam existindo, 19 no projeto 1, 3 no projeto 2 e 22 no projeto 3. As respostas só mudam nas correções de segurança descritas acima.
- **Configuração:** segredos, caminho do banco, porta e modo debug passam a ser lidos de um módulo de configuração com variáveis de ambiente. Os valores padrão continuam iguais aos atuais.
- **Documentação:** `README.md` da raiz. O conteúdo de `docs/analise-manual.md` vai para a seção Análise Manual.
- **Ambiente:** a validação instala as dependências em ambientes isolados (`.venv/`, `node_modules/`) e recria os bancos SQLite. Tudo isso já está no `.gitignore`.
