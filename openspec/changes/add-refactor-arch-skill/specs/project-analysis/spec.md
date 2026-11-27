# Spec Delta: project-analysis

## Purpose

Fase 1 da Skill `refactor-arch`. Detecta a stack, mapeia a arquitetura atual e resume o projeto antes de qualquer auditoria ou modificação.

## ADDED Requirements

### Requirement: Heurísticas de análise de projeto
A Skill MUST ter um arquivo de referência com heurísticas para detectar linguagem, framework, banco de dados e arquitetura. Cada heurística indica o sinal observável que a sustenta, como manifesto de dependências, extensão de arquivo, import ou declaração de rota.

#### Scenario: Heurísticas baseadas em sinais
- **WHEN** o arquivo de heurísticas é inspecionado
- **THEN** cada critério de detecção de linguagem, framework, banco e arquitetura cita o sinal observável que o sustenta

### Requirement: Detecção de linguagem e framework
A Fase 1 MUST informar a linguagem e o framework do projeto, com a versão do framework quando ela estiver declarada no manifesto de dependências.

#### Scenario: Projeto Python/Flask monolítico
- **WHEN** a Fase 1 é executada em `code-smells-project/`
- **THEN** informa Python e Flask 3.1.1

#### Scenario: Projeto Node.js/Express
- **WHEN** a Fase 1 é executada em `ecommerce-api-legacy/`
- **THEN** informa JavaScript (Node.js) e Express 4 (declarado como `^4.18.2`)

#### Scenario: Projeto Python/Flask com camadas
- **WHEN** a Fase 1 é executada em `task-manager-api/`
- **THEN** informa Python, Flask 3.0.0 e Flask-SQLAlchemy 3.1.1

### Requirement: Identificação do banco de dados
A Fase 1 MUST identificar o banco de dados e a forma de acesso a ele, por exemplo driver direto ou ORM, e as tabelas quando elas forem declaradas no código.

#### Scenario: SQLite com driver direto
- **WHEN** a Fase 1 é executada em `code-smells-project/`
- **THEN** informa SQLite acessado diretamente, com as tabelas produtos, usuarios, pedidos e itens_pedido

#### Scenario: SQLite em memória
- **WHEN** a Fase 1 é executada em `ecommerce-api-legacy/`
- **THEN** informa SQLite em memória

#### Scenario: SQLite via ORM
- **WHEN** a Fase 1 é executada em `task-manager-api/`
- **THEN** informa SQLite acessado por meio de ORM (SQLAlchemy)

### Requirement: Identificação do domínio
A Fase 1 MUST descrever o domínio da aplicação a partir das entidades e rotas encontradas.

#### Scenario: Domínios dos três projetos
- **WHEN** a Fase 1 é executada em cada projeto
- **THEN** descreve o domínio como API de E-commerce em `code-smells-project/`, LMS com fluxo de checkout em `ecommerce-api-legacy/` e Task Manager em `task-manager-api/`

### Requirement: Mapeamento da arquitetura atual
A Fase 1 MUST descrever a organização de diretórios e a separação de responsabilidades que já existe, reconhecendo as camadas presentes sem supor que todos os projetos têm a mesma organização.

#### Scenario: Projeto sem camadas
- **WHEN** a Fase 1 é executada em `code-smells-project/`
- **THEN** descreve uma arquitetura monolítica com acesso a dados, regras e rotas misturados em arquivos na raiz

#### Scenario: Projeto concentrado em uma classe
- **WHEN** a Fase 1 é executada em `ecommerce-api-legacy/`
- **THEN** descreve que rotas, acesso ao banco e regras de negócio estão concentrados em uma única classe

#### Scenario: Projeto parcialmente organizado
- **WHEN** a Fase 1 é executada em `task-manager-api/`
- **THEN** reconhece as camadas existentes `models/`, `routes/`, `services/` e `utils/`

### Requirement: Inventário de endpoints
A Fase 1 MUST listar todos os endpoints declarados no projeto, com método HTTP e caminho. Essa lista é a referência da validação na Fase 3.

#### Scenario: Contagem de endpoints
- **WHEN** a Fase 1 é executada nos três projetos
- **THEN** lista 19 endpoints em `code-smells-project/`, 3 em `ecommerce-api-legacy/` e 22 em `task-manager-api/`

### Requirement: Contagem de arquivos analisados
A Fase 1 MUST informar quantos arquivos-fonte da aplicação foram analisados. A contagem exclui a própria Skill (`.claude/`), dependências instaladas, bancos de dados, manifestos e documentação.

#### Scenario: Quantidade condizente com a realidade
- **WHEN** a Fase 1 é executada nos três projetos
- **THEN** informa 4 arquivos em `code-smells-project/`, 3 em `ecommerce-api-legacy/` e 15 em `task-manager-api/`

### Requirement: Resumo da análise
A Fase 1 MUST imprimir um resumo com linguagem, framework, dependências, banco de dados, domínio, arquitetura, quantidade de arquivos analisados e endpoints, antes de iniciar a Fase 2.

#### Scenario: Resumo antes da auditoria
- **WHEN** a Fase 1 termina
- **THEN** o resumo com todos esses campos aparece antes de qualquer saída da Fase 2

### Requirement: Fase 1 sem modificações
A Fase 1 MUST apenas ler o projeto: não cria, altera nem remove arquivos, não instala dependências e não inicia a aplicação.

#### Scenario: Árvore de trabalho intacta
- **WHEN** a Fase 1 termina
- **THEN** `git status` do projeto mostra os mesmos arquivos que mostrava antes da invocação
