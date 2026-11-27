# Spec Delta: refactor-arch-skill

## Purpose

Define a identidade, a forma de execução e a distribuição da Skill `refactor-arch`, que analisa, audita e refatora projetos para o padrão MVC independentemente da tecnologia.

## ADDED Requirements

### Requirement: Identidade e formato da Skill
A Skill MUST se chamar `refactor-arch`, ter `SKILL.md` como arquivo principal e ser escrita inteiramente em Markdown, com instruções e saídas em pt-BR.

#### Scenario: Invocação pelo nome
- **WHEN** o usuário executa `/refactor-arch` no Claude Code dentro de um projeto que contém a Skill
- **THEN** a Skill é carregada a partir de `SKILL.md` e inicia pela Fase 1

#### Scenario: Arquivos em Markdown
- **WHEN** os arquivos da pasta `refactor-arch/` são listados
- **THEN** o arquivo principal é `SKILL.md` e todos os arquivos de referência têm extensão `.md`

### Requirement: Execução sequencial das três fases
A Skill MUST executar a Fase 1 (Análise), a Fase 2 (Auditoria) e a Fase 3 (Refatoração) nessa ordem. Nenhuma fase começa antes de a anterior terminar.

#### Scenario: Ordem das fases
- **WHEN** a Skill é invocada em um projeto
- **THEN** ela imprime o resumo da Fase 1, depois o relatório da Fase 2, e só depois disso pode iniciar a Fase 3

#### Scenario: Fase 3 nunca é a primeira
- **WHEN** a Skill é invocada
- **THEN** nenhuma ação da Fase 3 acontece antes de o relatório da Fase 2 ser exibido

### Requirement: Independência de tecnologia
As instruções e os arquivos de referência da Skill MUST basear cada decisão em evidências encontradas no projeto analisado. Nenhuma regra pode depender de nomes de arquivos, rotas ou da estrutura de um projeto específico.

#### Scenario: Mesmas instruções nas três stacks
- **WHEN** a mesma versão da Skill é executada em `code-smells-project/` (Python/Flask), `ecommerce-api-legacy/` (Node.js/Express) e `task-manager-api/` (Python/Flask com camadas)
- **THEN** as três fases são concluídas nos três projetos, sem edição da Skill específica para cada um

#### Scenario: Sem regras amarradas aos projetos-alvo
- **WHEN** as regras de detecção e de transformação da Skill são inspecionadas
- **THEN** nenhuma delas usa como condição um nome de arquivo, de classe ou de rota de um dos três projetos

### Requirement: Distribuição da Skill nos três projetos
A Skill MUST ser criada em `code-smells-project/.claude/skills/refactor-arch/` e copiada para `ecommerce-api-legacy/.claude/skills/refactor-arch/` e `task-manager-api/.claude/skills/refactor-arch/` antes de ser executada em cada um desses projetos.

#### Scenario: Cópia antes da execução
- **WHEN** a Skill vai ser executada em `ecommerce-api-legacy/` ou em `task-manager-api/`
- **THEN** a pasta `refactor-arch/` de `code-smells-project/.claude/skills/` já foi copiada para `.claude/skills/` desse projeto

#### Scenario: Entrega final
- **WHEN** o repositório final é inspecionado
- **THEN** os três projetos contêm `.claude/skills/refactor-arch/` com `SKILL.md` e todos os arquivos de referência
