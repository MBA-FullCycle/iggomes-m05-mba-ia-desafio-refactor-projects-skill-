# Spec Delta: mvc-refactoring

## Purpose

Fase 3 da Skill `refactor-arch`. Reestrutura o projeto para o padrão MVC e corrige os problemas auditados, preservando o contrato HTTP original, salvo as correções de segurança declaradas.

## ADDED Requirements

### Requirement: Guidelines de arquitetura MVC
A Skill MUST ter um arquivo de guidelines que defina a responsabilidade e as dependências permitidas de cada camada:
- Models: dados e persistência;
- Views/Routes: rotas, leitura da requisição e montagem da resposta;
- Controllers: fluxo da aplicação e regras;
- também o módulo de configuração, o tratamento de erros e o ponto de entrada.

#### Scenario: Responsabilidades definidas
- **WHEN** o arquivo de guidelines é inspecionado
- **THEN** ele define o que cada camada pode e não pode conter e em que direção uma camada pode depender da outra

### Requirement: Separação em camadas MVC
Ao fim da Fase 3, o código MUST estar organizado em Models, Views/Routes e Controllers conforme as guidelines, cada camada em seu próprio módulo ou diretório.

#### Scenario: Sem acesso a dados na camada de rotas
- **WHEN** os módulos de Views/Routes são inspecionados depois da Fase 3
- **THEN** eles não contêm SQL nem chamadas diretas de persistência, e delegam o trabalho aos Controllers

#### Scenario: Sem HTTP na camada de dados
- **WHEN** os módulos de Models são inspecionados depois da Fase 3
- **THEN** eles não leem a requisição nem montam respostas HTTP

### Requirement: Módulo de configuração
A Fase 3 MUST centralizar as configurações (segredos, caminho ou URL do banco, porta e modo debug) em um módulo de configuração que lê variáveis de ambiente. Nenhum segredo fica escrito no código, e os valores padrão não secretos continuam iguais aos atuais.

#### Scenario: Segredos fora do código
- **WHEN** o código refatorado é inspecionado
- **THEN** nenhum segredo aparece como valor literal, como chave de sessão, senha de banco ou chave de gateway de pagamento

#### Scenario: Porta configurável
- **WHEN** a aplicação é iniciada com a variável de ambiente de porta definida
- **THEN** ela escuta nessa porta, e sem a variável escuta na mesma porta padrão de antes

#### Scenario: Inicialização sem variáveis de ambiente
- **WHEN** a aplicação é iniciada sem nenhuma variável de ambiente definida
- **THEN** ela inicia sem erros, com debug desligado

### Requirement: Tratamento de erros centralizado
A Fase 3 MUST substituir o tratamento de erros espalhado por rota por um mecanismo central. Esse mecanismo devolve erros em um formato único por projeto e sem detalhes internos como stack trace, SQL ou mensagem crua de exceção.

#### Scenario: Exceção inesperada
- **WHEN** uma exceção não tratada ocorre durante uma requisição
- **THEN** o mecanismo central responde com status 500 no formato de erro do projeto, sem detalhes internos

#### Scenario: Entrada inválida
- **WHEN** uma requisição chega com campos ausentes ou de tipo inválido
- **THEN** a resposta tem status 4xx no formato de erro do projeto, e não 500

### Requirement: Ponto de entrada claro
A Fase 3 MUST deixar um único ponto de entrada que monta a aplicação: carrega a configuração, registra as rotas e o tratamento de erros e inicia o servidor. Os comandos de execução documentados no README do projeto continuam funcionando.

#### Scenario: Comando original de execução
- **WHEN** os comandos de "Como rodar" do README do projeto são executados depois da Fase 3
- **THEN** a aplicação inicia pelo ponto de entrada único

### Requirement: Playbook de refatoração
A Skill MUST ter um playbook com no mínimo 8 padrões de transformação. Cada padrão tem exemplo de código antes e depois, e cada anti-pattern do catálogo é tratado por pelo menos um padrão.

#### Scenario: Playbook completo
- **WHEN** o playbook é inspecionado
- **THEN** contém pelo menos 8 padrões, cada um com código antes e depois

#### Scenario: Catálogo coberto
- **WHEN** o catálogo e o playbook são comparados
- **THEN** cada anti-pattern do catálogo aponta para pelo menos um padrão do playbook

### Requirement: Correção dos achados auditados
A Fase 3 MUST aplicar o padrão do playbook correspondente a cada achado do relatório da Fase 2. O resumo final lista cada achado como corrigido ou não corrigido, e todo achado não corrigido traz o motivo.

#### Scenario: Situação de cada achado
- **WHEN** a Fase 3 termina
- **THEN** o resumo lista todos os achados do relatório, cada um marcado como corrigido ou não corrigido com o motivo

### Requirement: Adaptação à organização existente
A Fase 3 MUST partir da organização que o projeto já tem. Camadas existentes são aproveitadas e ajustadas, e o projeto não é recriado do zero quando já possui separação de responsabilidades.

#### Scenario: Projeto com camadas
- **WHEN** a Fase 3 é executada em `task-manager-api/`
- **THEN** `models/` e `routes/` são mantidos como base, a lógica de negócio sai das rotas para controllers, e os módulos sem uso são integrados ou removidos com justificativa

#### Scenario: Projeto monolítico
- **WHEN** a Fase 3 é executada em `code-smells-project/` ou em `ecommerce-api-legacy/`
- **THEN** o código concentrado nos arquivos ou na classe original é distribuído entre Models, Views/Routes e Controllers

### Requirement: Preservação do contrato HTTP
Cada endpoint do inventário da Fase 1 MUST continuar existindo com o mesmo método e caminho. Para requisições válidas, mantém o mesmo status e os mesmos nomes de campo na resposta, exceto nas mudanças de segurança permitidas.

#### Scenario: Requisição válida após a refatoração
- **WHEN** uma requisição válida registrada na linha de base é repetida depois da Fase 3
- **THEN** a resposta tem o mesmo status e os mesmos nomes de campo da linha de base, salvo uma mudança de segurança declarada

### Requirement: Mudanças de contrato limitadas à segurança
A Fase 3 MUST mudar respostas apenas para:
- remover senhas, hashes e segredos;
- bloquear operações perigosas, como SQL arbitrário, reset de banco sem proteção ou concessão de privilégio por endpoint público.

Cada mudança desse tipo fica listada no resumo final.

#### Scenario: Dados sensíveis removidos
- **WHEN** os endpoints de usuários de `code-smells-project/` e de `task-manager-api/` e o `/health` de `code-smells-project/` são chamados depois da Fase 3
- **THEN** as respostas não trazem senha, hash de senha nem chave secreta

#### Scenario: Operação perigosa bloqueada
- **WHEN** `POST /admin/query` de `code-smells-project/` é chamado depois da Fase 3
- **THEN** a rota responde com erro no formato do projeto e não executa o SQL recebido

#### Scenario: Mudanças declaradas
- **WHEN** a Fase 3 termina
- **THEN** o resumo lista cada mudança de contrato feita, com endpoint, o que mudou e o achado que a motivou

### Requirement: Sem novo sistema de autenticação
A Fase 3 MUST NOT criar um mecanismo de autenticação ou autorização que não exista no projeto original. Achados cuja correção depende de autenticação ficam como não corrigidos, com esse motivo.

#### Scenario: Achado que depende de autenticação
- **WHEN** um achado aponta um endpoint sem autenticação, como a exclusão de usuários
- **THEN** a Fase 3 não cria login, token nem middleware de autenticação, e o resumo marca o achado como não corrigido porque requer autenticação
