# Spec Delta: architecture-audit

## Purpose

Fase 2 da Skill `refactor-arch`. Compara o código com um catálogo de anti-patterns, gera um relatório de auditoria padronizado e obtém confirmação humana antes de qualquer modificação.

## ADDED Requirements

### Requirement: Catálogo de anti-patterns
A Skill MUST ter um catálogo com no mínimo 8 anti-patterns. Cada um traz nome, sinais de detecção concretos e severidade, e cada nível (CRITICAL, HIGH, MEDIUM e LOW) é usado por pelo menos um anti-pattern.

#### Scenario: Catálogo completo
- **WHEN** o catálogo é inspecionado
- **THEN** contém pelo menos 8 anti-patterns, cada um com sinais de detecção e severidade, e pelo menos um anti-pattern em cada nível

#### Scenario: Sinais acionáveis
- **WHEN** um sinal de detecção do catálogo é lido
- **THEN** ele descreve um padrão observável no código, como "query SQL montada por concatenação de string com entrada do usuário", e não uma qualidade vaga como "código ruim"

### Requirement: Escala de severidade
A Skill MUST classificar cada achado pela escala do enunciado:
- CRITICAL: falhas graves de segurança ou arquitetura, como credenciais no código, SQL Injection e God Class;
- HIGH: fortes violações de MVC ou SOLID;
- MEDIUM: padronização, duplicação, N+1 e validação ausente;
- LOW: legibilidade, nomes ruins e magic numbers.

#### Scenario: Classificação pela escala
- **WHEN** a auditoria encontra SQL montado com entrada do usuário, query dentro de laço e número mágico
- **THEN** classifica esses achados como CRITICAL, MEDIUM e LOW, respectivamente

### Requirement: Detecção de APIs deprecated
A Fase 2 MUST identificar o uso de APIs obsoletas da linguagem, do framework ou das bibliotecas do projeto e recomendar o equivalente moderno. Quando não houver nenhuma, o relatório informa isso em vez de inventar achados.

#### Scenario: APIs deprecated presentes
- **WHEN** a Fase 2 é executada em `task-manager-api/`
- **THEN** o relatório aponta o uso de `Query.get`, recomendando `Session.get`, e de `datetime.utcnow`, recomendando `datetime.now(timezone.utc)`, com arquivo e linhas de cada ocorrência

#### Scenario: Nenhuma API deprecated
- **WHEN** a Fase 2 é executada em um projeto sem uso de API deprecated
- **THEN** o relatório declara que nenhuma API deprecated foi encontrada

### Requirement: Conteúdo de cada achado
Cada achado do relatório MUST trazer nome, severidade, arquivo, linhas exatas, descrição, impacto e recomendação.

#### Scenario: Achado completo e localizável
- **WHEN** um achado é lido no relatório
- **THEN** ele tem todos esses campos, e as linhas indicadas no arquivo contêm o código descrito

### Requirement: Relatório no template padronizado
A Skill MUST ter um template de relatório, e a Fase 2 MUST imprimir o relatório nesse formato: cabeçalho com projeto, stack e arquivos analisados, resumo com a contagem por severidade, achados ordenados de CRITICAL a LOW e total de achados.

#### Scenario: Ordem por severidade
- **WHEN** o relatório é impresso
- **THEN** todos os achados CRITICAL aparecem antes dos HIGH, que aparecem antes dos MEDIUM, que aparecem antes dos LOW

#### Scenario: Resumo coerente
- **WHEN** o relatório é impresso
- **THEN** a contagem por severidade no resumo e o total batem com os achados listados

### Requirement: Cobertura mínima da auditoria
Em cada um dos três projetos, a Fase 2 MUST encontrar pelo menos 5 achados que correspondam a problemas documentados na Análise Manual (`docs/analise-manual.md`), e pelo menos um deles MUST ser CRITICAL ou HIGH.

#### Scenario: Mínimo atingido nos três projetos
- **WHEN** a Fase 2 é executada em `code-smells-project/`, `ecommerce-api-legacy/` e `task-manager-api/`
- **THEN** cada relatório tem pelo menos 5 achados correspondentes à Análise Manual daquele projeto, incluindo pelo menos um CRITICAL ou HIGH

#### Scenario: Projeto parcialmente organizado
- **WHEN** a Fase 2 é executada em `task-manager-api/`, que já tem camadas
- **THEN** o relatório traz problemas de segurança, de qualidade e de arquitetura, e não só de organização de pastas

### Requirement: Confirmação humana antes de modificar
Ao terminar o relatório, a Fase 2 MUST pedir confirmação explícita para iniciar a Fase 3 e aguardar a resposta. Até essa confirmação, nenhum arquivo é criado, alterado ou removido, e o relatório é apenas impresso.

#### Scenario: Pausa para confirmação
- **WHEN** o relatório da Fase 2 termina de ser impresso
- **THEN** a Skill pergunta se deve prosseguir com a refatoração (Fase 3) e encerra a resposta aguardando o usuário

#### Scenario: Resposta negativa
- **WHEN** o usuário responde qualquer coisa que não seja uma confirmação explícita
- **THEN** a Skill termina sem modificar nenhum arquivo

#### Scenario: Nada gravado na Fase 2
- **WHEN** a Fase 2 termina
- **THEN** `git status` do projeto não mostra arquivos novos nem alterados, e o relatório existe apenas na saída do terminal
