# Spec Delta: refactoring-validation

## Purpose

Garante, ao fim da Fase 3 da Skill `refactor-arch`, que a aplicação refatorada inicia sem erros e que os endpoints originais continuam respondendo como antes.

## ADDED Requirements

### Requirement: Linha de base antes da refatoração
Depois da confirmação e antes de alterar qualquer código, a Fase 3 MUST:
- iniciar a aplicação original;
- chamar cada endpoint do inventário da Fase 1 com uma requisição válida;
- registrar o status e os nomes de campo de cada resposta.

#### Scenario: Linha de base registrada primeiro
- **WHEN** o usuário confirma a Fase 3
- **THEN** a linha de base de todos os endpoints do inventário é registrada antes da primeira alteração no código

#### Scenario: Porta padrão ocupada
- **WHEN** a porta fixa da aplicação original já está em uso na máquina
- **THEN** a linha de base inicia a aplicação original em outra porta, sem alterar o código original

### Requirement: Ambiente de execução isolado
A validação MUST instalar as dependências declaradas no manifesto do projeto em um ambiente isolado dentro do projeto e já ignorado pelo controle de versão. O banco de dados é preparado pelo mecanismo do próprio projeto, como a criação no boot ou o script de seed.

#### Scenario: Dependências isoladas
- **WHEN** a validação prepara o ambiente
- **THEN** as dependências são instaladas apenas no ambiente isolado do projeto, e `git status` não mostra esse ambiente nem os arquivos de banco

#### Scenario: Banco populado pelo projeto
- **WHEN** o README do projeto manda executar um script de seed antes do primeiro boot
- **THEN** a validação executa esse script antes de iniciar a aplicação

### Requirement: Inicialização sem erros
Depois da refatoração, a aplicação MUST iniciar pelos comandos de execução do projeto sem erros e passar a aceitar requisições.

#### Scenario: Boot da aplicação refatorada
- **WHEN** a aplicação refatorada é iniciada em cada um dos três projetos
- **THEN** o processo continua em execução, sem erro na saída, e responde à primeira requisição

#### Scenario: Processo encerrado ao final
- **WHEN** a validação termina
- **THEN** os processos de servidor iniciados por ela são encerrados

### Requirement: Endpoints originais respondendo
A validação MUST repetir, na aplicação refatorada, as requisições da linha de base para todos os endpoints do inventário e comparar o status e os nomes de campo. Só são aceitas divergências que estejam na lista de mudanças de segurança declaradas.

#### Scenario: Todos os endpoints verificados
- **WHEN** a validação é executada
- **THEN** ela verifica 19 endpoints em `code-smells-project/`, 3 em `ecommerce-api-legacy/` e 22 em `task-manager-api/`, e cada um bate com a linha de base ou com uma mudança declarada

### Requirement: Validação com falha não é declarada como sucesso
Se a aplicação não iniciar, ou se algum endpoint divergir da linha de base sem mudança declarada, a Fase 3 MUST corrigir a causa e repetir a validação. Se não conseguir, informa a falha em vez de declarar sucesso.

#### Scenario: Divergência não declarada
- **WHEN** um endpoint responde com status ou campos diferentes da linha de base sem mudança de segurança declarada
- **THEN** a Fase 3 corrige o código e repete a validação daquele projeto

#### Scenario: Falha persistente
- **WHEN** a divergência ou o erro de inicialização continuam depois das correções
- **THEN** o resumo final marca a validação como falha e mostra o endpoint ou o erro envolvido

### Requirement: Resumo final da Fase 3
A Fase 3 MUST terminar imprimindo:
- a nova estrutura de diretórios;
- o resultado da inicialização;
- o resultado da verificação dos endpoints, com verificados e aprovados;
- a lista de mudanças de contrato declaradas;
- a situação de cada achado da auditoria.

#### Scenario: Resumo completo
- **WHEN** a Fase 3 termina
- **THEN** o resumo mostra a árvore de diretórios, o resultado da inicialização, a contagem de endpoints aprovados sobre o total, as mudanças declaradas e a situação de cada achado
