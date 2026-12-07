# Criação de Skills — Refatoração Arquitetural Automatizada

Ao longo do curso você aprendeu o que são Skills e como elas permitem que um agente de IA atue como um especialista em tarefas específicas. Agora imagine o seguinte cenário: você herdou 3 projetos legados com problemas de arquitetura, segurança e qualidade de código. Revisar e corrigir tudo manualmente levaria dias.

Neste desafio, você vai criar uma Skill que automatiza esse processo — analisando, auditando e refatorando qualquer projeto para o padrão MVC, independente da tecnologia.

## Objetivo

Você deve entregar uma Skill capaz de:

- Analisar uma codebase detectando linguagem, framework e arquitetura atual
- Identificar anti-patterns e code smells, classificando por severidade com arquivo e linha exatos
- Gerar um relatório de auditoria estruturado com todos os achados
- Refatorar o projeto para o padrão MVC (Model-View-Controller), eliminando os problemas encontrados
- Validar o resultado garantindo que a aplicação continua funcionando após as mudanças

A skill deve ser agnóstica de tecnologia, funcionando com diferentes linguagens e frameworks.

## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Tecnologias obrigatórias

- **Ferramenta:** uma das três opções abaixo (não são aceitas outras ferramentas):
  - Claude Code
  - Gemini CLI
  - OpenAI Codex
- **Recurso:** Custom Skills (ou o equivalente na ferramenta escolhida)
- **Formato dos arquivos de referência:** Markdown
- **Projetos-alvo:** Python/Flask (2 projetos) e Node.js/Express (1 projeto) (fornecidos no repositório base)

> **Nota sobre a ferramenta:** Os exemplos deste documento usam o Claude Code (`.claude/skills/`) como referência, pois é a ferramenta utilizada no curso. Se você optar por Gemini CLI ou Codex, adapte o nome da pasta e o comando de invocação conforme a convenção dela — o conceito de skill e a estrutura interna (SKILL.md + arquivos de referência) permanecem os mesmos.

## Requisitos

### 1. Análise Manual dos Projetos

Antes de criar a skill, você deve entender os problemas que ela vai resolver.

**Tarefas:**

- Analisar o projeto `code-smells-project/` (Python/Flask — API de E-commerce)
- Analisar o projeto `ecommerce-api-legacy/` (Node.js/Express — LMS API com fluxo de checkout)
- Analisar o projeto `task-manager-api/` (Python/Flask — API de Task Manager)

Para cada projeto, identificar e documentar no mínimo 5 problemas, incluindo pelo menos:

- 1 de severidade CRITICAL ou HIGH
- 2 de severidade MEDIUM
- 2 de severidade LOW

Documentar os achados na seção "Análise Manual" do seu `README.md`

> **Dica:** Não precisa encontrar todos os problemas — foque nos que têm maior impacto arquitetural. Use os projetos como insumo para entender quais padrões sua skill precisa detectar.

> **Por que 3 projetos?** Dois são Python/Flask (com níveis de organização diferentes) e um é Node.js/Express. Sua skill precisa funcionar nos 3 para provar que é verdadeiramente agnóstica de tecnologia — lidando tanto com código completamente desestruturado quanto com projetos que já possuem alguma separação de camadas.

### 2. Criação da Skill

Agora que você conhece os problemas, crie uma skill que os detecte, gere um relatório de auditoria e corrija automaticamente.

**Tarefas:**

Criar a skill dentro do projeto `code-smells-project/` e implementar o SKILL.md com 3 fases sequenciais:

- **Fase 1 — Análise:** Detectar stack, mapear arquitetura atual, imprimir resumo
- **Fase 2 — Auditoria:** Cruzar código contra catálogo de anti-patterns, gerar relatório, pedir confirmação
- **Fase 3 — Refatoração:** Reestruturar para o padrão MVC, validar que funciona

Criar arquivos de referência em Markdown que forneçam à skill o conhecimento necessário para executar as 3 fases. Os arquivos devem cobrir **obrigatoriamente** as seguintes áreas de conhecimento:

| Área de conhecimento | O que deve conter |
|---|---|
| Análise de projeto | Heurísticas para detecção de linguagem, framework, banco de dados e mapeamento de arquitetura |
| Catálogo de anti-patterns | Anti-patterns com sinais de detecção e classificação de severidade |
| Template de relatório | Formato padronizado do relatório de auditoria (Fase 2) |
| Guidelines de arquitetura | Regras do padrão MVC alvo (camadas Models, Views/Routes e Controllers, responsabilidades de cada uma) |
| Playbook de refatoração | Padrões concretos de transformação para cada anti-pattern (com exemplos de código) |

> **Nota:** Você tem liberdade para organizar os arquivos de referência como preferir — pode usar os nomes e a quantidade de arquivos que fizer sentido para sua skill. O importante é que todas as 5 áreas de conhecimento estejam cobertas. O nome da skill (`refactor-arch`) e o arquivo `SKILL.md` são obrigatórios e não devem ser alterados. O path da skill segue a convenção da ferramenta escolhida (no Claude Code, por exemplo, é `.claude/skills/refactor-arch/`).

**Requisitos da skill:**

- Deve ser agnóstica de tecnologia — deve funcionar corretamente nos 3 projetos fornecidos, independente da stack ou nível de organização
- O catálogo de anti-patterns deve conter no mínimo 8 anti-patterns com severidade distribuída (CRITICAL, HIGH, MEDIUM, LOW)
- O catálogo deve incluir detecção de APIs deprecated — identificar uso de APIs obsoletas e recomendar o equivalente moderno
- O playbook deve ter no mínimo 8 padrões de transformação com exemplos de código antes/depois
- A Fase 2 deve pausar e pedir confirmação antes de modificar qualquer arquivo
- A Fase 3 deve validar o resultado (boot da aplicação + endpoints funcionando)

### 3. Execução da Skill

Execute sua skill nos 3 projetos e valide que ela funciona em todas as stacks.

#### Projeto 1 — code-smells-project (Python/Flask)

Invocar a skill no Claude Code:

```bash
claude "/refactor-arch"
```

> **Nota:** O comando acima é o exemplo com Claude Code. Se você estiver usando Gemini CLI ou Codex, utilize o comando equivalente para invocar uma skill na sua ferramenta.

- Verificar que a Fase 1 detecta corretamente a stack e imprime o resumo
- Verificar que a Fase 2 encontra no mínimo 5 dos problemas documentados na sua análise manual
- Confirmar a execução da Fase 3
- Verificar que a Fase 3:
  - Cria a estrutura de diretórios baseada em MVC
  - A aplicação inicia sem erros
  - Os endpoints originais continuam respondendo
- Salvar o relatório de auditoria (output da Fase 2) em `reports/audit-project-1.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 2 — ecommerce-api-legacy (Node.js/Express)

Prove que sua skill é reutilizável em outro projeto de backend, mas com stack diferente.

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `ecommerce-api-legacy/`
- Invocar a skill:

```bash
cd ../ecommerce-api-legacy
claude "/refactor-arch"
```

- Verificar que as 3 fases executam corretamente neste projeto
- Salvar o relatório em `reports/audit-project-2.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 3 — task-manager-api (Python/Flask)

Agora o teste com um projeto Python/Flask que já possui alguma organização de camadas (models, routes, services, utils).

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `task-manager-api/`
- Invocar a skill:

```bash
cd ../task-manager-api
claude "/refactor-arch"
```

- Verificar que:
  - A Fase 1 detecta corretamente Python/Flask como stack e identifica o domínio de Task Manager
  - A Fase 2 identifica problemas mesmo em um projeto parcialmente organizado
  - A Fase 3 melhora a estrutura sem quebrar a aplicação (todos os endpoints devem continuar respondendo)
- Salvar o relatório em `reports/audit-project-3.md`
- Commitar o código refatorado do projeto no repositório

> **Nota:** Este projeto já possui alguma separação de camadas, mas isso não significa que a arquitetura está adequada. A skill deve identificar tanto problemas de código (segurança, performance, qualidade) quanto oportunidades de melhoria arquitetural. Se houver mudanças estruturais necessárias, a skill deve propô-las e executá-las.

#### Validação

Para cada projeto refatorado, valide o seguinte checklist:

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente
```

> **Dica:** Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Entregável

Repositório público no GitHub (fork do repositório base) contendo:

- Skill completa em `.claude/skills/refactor-arch/` (dentro dos 3 projetos)
- Código refatorado dos 3 projetos (resultado da execução da Fase 3, commitado no repositório)
- Relatórios de auditoria em `reports/` (3 arquivos)
- `README.md` atualizado

### Estrutura do repositório

Faça um fork do repositório base contendo os três projetos com code smells.

> **Nota:** A estrutura abaixo usa Claude Code como exemplo (`.claude/skills/`). Se estiver usando outra ferramenta, adapte os caminhos conforme a convenção dela.

```
desafio-skills/
├── README.md                              # Sua documentação
│
├── code-smells-project/                   # Projeto 1 — Python/Flask (API de E-commerce)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← SUA SKILL AQUI
│   │           ├── SKILL.md
│   │           └── (arquivos de referência)
│   ├── app.py
│   ├── controllers.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
│
├── ecommerce-api-legacy/                  # Projeto 2 — Node.js/Express (LMS API com checkout)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── src/
│   │   ├── app.js
│   │   ├── AppManager.js
│   │   └── utils.js
│   ├── api.http
│   └── package.json
│
├── task-manager-api/                      # Projeto 3 — Python/Flask (API de Task Manager)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
└── reports/                               # Relatórios gerados
    ├── audit-project-1.md                 # Saída da Fase 2 no projeto 1
    ├── audit-project-2.md                 # Saída da Fase 2 no projeto 2
    └── audit-project-3.md                 # Saída da Fase 2 no projeto 3
```

**O que você vai criar:**

- `.claude/skills/refactor-arch/` — A skill completa (SKILL.md + arquivos de referência)
- Código refatorado dos 3 projetos — resultado da execução da Fase 3, commitado no repositório
- `reports/audit-project-{1,2,3}.md` — Relatório de auditoria de cada projeto
- `README.md` — Documentação do seu processo

**O que já vem pronto:**

- `code-smells-project/` — API de E-commerce Python/Flask com code smells intencionais
- `ecommerce-api-legacy/` — LMS API Node.js/Express (com fluxo de checkout) e problemas de implementação
- `task-manager-api/` — API de Task Manager Python/Flask com organização parcial e problemas de segurança/qualidade

> **Dica:** Cada projeto contém problemas intencionais de diferentes severidades (CRITICAL, HIGH, MEDIUM, LOW), incluindo falhas de segurança, violações arquiteturais e problemas de qualidade de código. Parte do desafio é identificá-los por conta própria através da análise manual do código.

### README.md deve conter

**A) Seção "Análise Manual":**

- Lista dos problemas identificados manualmente em cada projeto
- Classificação por severidade
- Justificativa de por que cada problema é relevante

**B) Seção "Construção da Skill":**

- Decisões de design: como estruturou o SKILL.md e os arquivos de referência
- Quais anti-patterns incluiu no catálogo e por quê
- Como garantiu que a skill é agnóstica de tecnologia
- Desafios encontrados e como resolveu

**C) Seção "Resultados":**

- Resumo dos relatórios de auditoria dos 3 projetos (quantos findings por severidade em cada)
- Comparação antes/depois da estrutura de cada projeto
- Checklist de validação preenchido para cada projeto
- Screenshots ou logs mostrando as aplicações rodando após refatoração
- Observações sobre como a skill se comportou em stacks diferentes

**D) Seção "Como Executar":**

- Pré-requisitos (a ferramenta escolhida — Claude Code, Gemini CLI ou Codex — instalada e configurada)
- Comandos para executar a skill em cada projeto
- Como validar que a refatoração funcionou

### Ordem de execução sugerida

**1. Analisar os projetos manualmente**

Leia o código dos três projetos e documente os problemas encontrados.

**2. Criar a skill**

Escreva o SKILL.md e os arquivos de referência.

**3. Executar nos 3 projetos**

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.

**4. Iterar**

Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Critérios de Aceite

A skill deve atingir os seguintes mínimos em **todos os 3 projetos**:

| Critério | Requisito |
|---|---|
| Fase 1 detecta stack corretamente | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 encontra >= 5 findings | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 inclui pelo menos 1 CRITICAL ou HIGH | OBRIGATÓRIO (3/3 projetos) |
| Fase 3 aplicação funciona após refatoração | OBRIGATÓRIO (3/3 projetos) |

**IMPORTANTE:** Todos os critérios devem ser atingidos nos 3 projetos, não apenas em um!

> **Sobre o projeto 3 (task-manager-api):** Este projeto já possui alguma organização. "aplicação funciona" significa que a API inicia sem erros e todos os endpoints continuam respondendo corretamente.

## Referências

- [Claude Code: Skills](https://docs.anthropic.com/en/docs/claude-code/skills) — Documentação oficial sobre como criar e estruturar Skills
- [Claude Code: Overview](https://docs.anthropic.com/en/docs/claude-code/overview) — Visão geral do Claude Code e suas capacidades
- [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Guia completo da Anthropic sobre construção de Skills
- [Equipping Agents for the Real World with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills) — Blog oficial da Anthropic sobre Agent Skills

---

## Dicas Finais

- **Comece pela análise manual** — entender os problemas profundamente é essencial para criar uma skill que os detecte.
- **O SKILL.md é um prompt** — ele instrui o agente sobre o que fazer, enquanto os arquivos de referência fornecem o conhecimento de domínio.
- **Seja específico nos sinais de detecção** — "código ruim" não ajuda; "query SQL dentro de loop for" é acionável.
- **Teste incrementalmente** — não tente criar a skill perfeita de primeira.
- **A skill deve ser copiável** — se ela só funciona em um projeto específico, está acoplada demais. Teste nos 3 projetos para validar.
- **Projetos diferentes exigem adaptação** — a Fase 3 de um projeto já parcialmente organizado não vai ter as mesmas transformações de um monolito. Sua skill deve se adaptar ao contexto.
- **Pedir confirmação na Fase 2 é obrigatório** — o humano deve revisar o relatório antes de qualquer modificação.
- **Consulte as referências do curso** — revise a documentação oficial da ferramenta escolhida e os materiais das aulas para relembrar a estrutura e anatomia de uma skill.

---

# Solução — Skill `refactor-arch`

As seções a seguir documentam a solução deste repositório: a análise manual dos três projetos, a construção da Skill, os resultados da execução e como executar.

## Análise Manual

Levantamento feito sobre o commit `6d1ce62`, com leitura integral de todos os arquivos-fonte dos três projetos.

**Como os achados foram verificados**

- **Linhas:** cada citação `arquivo:linha` deste documento foi conferida por script contra o conteúdo real da linha (487 âncoras, todas válidas).
- **Existência:** os achados marcados com **Evidência** foram reproduzidos executando a aplicação em uma cópia isolada, com as versões fixadas nos manifestos:
  - Projeto 1: Flask 3.1.1
  - Projeto 2: Express 4.22.1 e sqlite3 5.1.7
  - Projeto 3: Flask 3.0.0, Flask-SQLAlchemy 3.1.1 e SQLAlchemy 2.1.9
  - Runtimes: Python 3.14 e Node 26
- **Uso de código:** afirmações sobre código não utilizado foram confirmadas por busca no projeto inteiro.

### Escala de severidade

| Severidade | Critério aplicado |
|---|---|
| **CRITICAL** | Falha grave de segurança: injeção, credenciais hardcoded, dados sensíveis expostos. Ou violação total da separação de responsabilidades: banco, regra de negócio e roteamento no mesmo arquivo. |
| **HIGH** | Violação forte de MVC/SOLID: regra de negócio pesada em controller ou rota, acoplamento sem injeção de dependência, estado global mutável, ausência de unidade de trabalho. |
| **MEDIUM** | Padronização, duplicação, performance moderada (N+1), validação ausente, tratamento de erro inadequado, uso de API deprecated. |
| **LOW** | Legibilidade, nomenclatura, magic numbers, código morto. |

### Resumo

| Projeto | Stack | Arquivos-fonte | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|---|
| code-smells-project | Python 3 + Flask 3.1.1 + SQLite (SQL manual) | 4 (780 linhas) | 5 | 3 | 5 | 3 | **16** |
| ecommerce-api-legacy | Node.js + Express 4 + SQLite em memória | 3 (180 linhas) | 5 | 3 | 3 | 3 | **14** |
| task-manager-api | Python 3 + Flask 3.0 + Flask-SQLAlchemy + SQLite | 15 (1.158 linhas) | 4 | 1 | 6 | 3 | **14** |

---

### Projeto 1 — code-smells-project

| Item | Valor |
|---|---|
| Linguagem | Python |
| Framework | Flask 3.1.1 + flask-cors 5.0.1 |
| Banco de dados | SQLite (`loja.db`) via `sqlite3` da biblioteca padrão, com SQL escrito à mão. Tabelas: `produtos`, `usuarios`, `pedidos`, `itens_pedido` |
| Domínio | API de e-commerce: produtos, usuários e login, pedidos, relatório de vendas |
| Arquivos analisados | `app.py`, `controllers.py`, `models.py`, `database.py` (780 linhas), mais `requirements.txt` |

**Arquitetura atual**

```
code-smells-project/
├── app.py          # entry point + config + registro de rotas + 2 rotas admin com SQL direto
├── controllers.py  # handlers HTTP + validação + regras + "notificações" + SQL direto no /health
├── models.py       # SQL + mapeamento linha→dict + regras de negócio de 4 domínios
└── database.py     # conexão global + criação de tabelas + seed
```

**Separação de responsabilidades:** a cadeia `app → controllers → models → database` existe só no nome, porque todas as camadas vazam:

- `app.py` e `controllers.py` executam SQL diretamente.
- `models.py` contém regras de negócio.
- `database.py` mistura conexão, schema e dados iniciais.

Não há camada de serviço, módulo de configuração nem tratamento de erros centralizado.

| ID | Severidade | Problema | Local principal |
|---|---|---|---|
| P1-01 | CRITICAL | SQL Injection por concatenação de strings | `models.py:110` |
| P1-02 | CRITICAL | Endpoints administrativos sem autenticação (SQL arbitrário e reset) | `app.py:47-78` |
| P1-03 | CRITICAL | Configuração sensível hardcoded e debug exposto | `app.py:7-9, 88` |
| P1-04 | CRITICAL | Segredo e metadados expostos no `/health` | `controllers.py:285-289` |
| P1-05 | CRITICAL | Senhas em texto plano e devolvidas pela API | `models.py:83, 99` |
| P1-06 | HIGH | Estado global mutável: uma conexão compartilhada entre requisições | `database.py:4-11` |
| P1-07 | HIGH | `models.py` como God Module | `models.py:1-314` |
| P1-08 | HIGH | Regras de negócio e efeitos colaterais nos controllers | `controllers.py:43-54, 208-210, 242-250` |
| P1-09 | MEDIUM | Queries N+1 na listagem de pedidos | `models.py:187-199, 219-231` |
| P1-10 | MEDIUM | Duplicação de código com divergência de regras | `controllers.py:28-46` / `72-90` |
| P1-11 | MEDIUM | Validações de entrada ausentes (estoque manipulável) | `controllers.py:195-201` |
| P1-12 | MEDIUM | Tratamento de erro genérico que expõe detalhes internos | `controllers.py` (16 blocos) |
| P1-13 | MEDIUM | `print()` como log, com dados pessoais | `controllers.py:179, 182` |
| P1-14 | LOW | Magic numbers e literais de domínio | `models.py:257-262` |
| P1-15 | LOW | Nomenclatura inadequada | `controllers.py:14` |
| P1-16 | LOW | Imports não utilizados | `models.py:2`, `database.py:2` |

#### P1-01 · SQL Injection por concatenação de strings — CRITICAL
- **Arquivo/linhas:**
  - Login: `models.py:110`
  - Busca: `models.py:291`, `293`
  - Cadastros: `models.py:48-49`, `58-60`, `127-128`
  - Pedido: `models.py:140`, `150`
  - O mesmo padrão aparece em `models.py:28, 68, 92, 155-165, 174, 188, 192, 220, 224, 280`.
- **Descrição:** todas as queries são montadas por concatenação de strings. Chegam ao SQL sem parametrização:
  - valores do corpo JSON: `nome`, `descricao`, `categoria`, `email`, `senha`, `produto_id`, `usuario_id`;
  - valores da query string: `q` e `categoria`, lidos em `controllers.py:113-114`.

  Os IDs de rota (`<int:id>`) e o `status`, filtrado por whitelist em `controllers.py:242`, estão protegidos apenas por efeito colateral, não por design.
- **Impacto:** permite contornar a autenticação e ler qualquer tabela a partir de endpoints públicos.
- **Justificativa da severidade:** SQL Injection é o exemplo explícito de CRITICAL, e aqui ela é explorável sem autenticação.
- **Evidência:**
  - `POST /login` com email `admin@loja.com' --` e senha errada retorna 200 com o usuário Admin.
  - `GET /produtos/busca?q=zzz%') UNION SELECT id, email, senha, 0, 0, tipo, 1, criado_em FROM usuarios --` retorna 200 com emails e senhas dos 3 usuários.
- **Recomendação:** usar placeholders em todas as queries, como em `cursor.execute("... WHERE email = ? AND senha = ?", (email, senha))`, e concentrar o acesso a dados em repositórios.

#### P1-02 · Endpoints administrativos sem autenticação (SQL arbitrário e reset do banco) — CRITICAL
- **Arquivo/linhas:**
  - `POST /admin/query`: `app.py:59-78`
  - `POST /admin/reset-db`: `app.py:47-57`
  - Login: `controllers.py:176-180`
- **Descrição:** `/admin/query` executa qualquer SQL recebido no corpo da requisição, e `/admin/reset-db` apaga as quatro tabelas. A API não tem nenhuma autenticação: o login só devolve os dados do usuário, sem token nem sessão, então nenhuma rota pode ser protegida.
- **Impacto:** qualquer cliente da rede pode ler, alterar ou destruir a base inteira.
- **Justificativa da severidade:** expõe dados sensíveis e permite destruir dados sem nenhuma barreira.
- **Evidência:** `POST /admin/query {"sql": "SELECT email, senha, tipo FROM usuarios"}` retorna 200 com as três senhas em texto plano.
- **Recomendação:**
  - remover `/admin/query`;
  - transformar o reset em comando de desenvolvimento (Flask CLI);
  - implementar autenticação com token assinado e autorização por `tipo`.

#### P1-03 · Configuração sensível hardcoded e debug exposto — CRITICAL
- **Arquivo/linhas:** `app.py:7`, `app.py:8`, `app.py:9`, `app.py:88`, `database.py:5`
- **Descrição:**
  - `SECRET_KEY` literal e versionada.
  - `DEBUG=True` junto com `app.run(host="0.0.0.0", debug=True)` ativa o debugger interativo do Werkzeug em todas as interfaces de rede.
  - `CORS(app)` libera qualquer origem em todas as rotas, inclusive `/admin/*`.
  - O caminho do banco está fixo no código.
- **Impacto:**
  - o segredo fica acessível a qualquer pessoa com acesso ao repositório;
  - tracebacks e o console de debug (protegido apenas por PIN) ficam alcançáveis pela rede;
  - qualquer site pode disparar chamadas à API a partir do navegador de quem o visita.
- **Justificativa da severidade:** credenciais hardcoded são o exemplo literal de CRITICAL na escala.
- **Recomendação:** criar `config/settings.py` lendo variáveis de ambiente, com `DEBUG` desligado por padrão e CORS restrito a uma lista de origens.

#### P1-04 · Segredo e metadados expostos no `/health` — CRITICAL
- **Arquivo/linhas:** `controllers.py:285-289`
- **Descrição:** o health check é público e devolve `secret_key`, `db_path`, `debug` e `"ambiente": "producao"`.
- **Impacto:** a chave de assinatura do Flask fica pública via HTTP. Qualquer recurso que dependa dela (sessão, tokens assinados, CSRF) já nasce comprometido, e o endpoint ainda revela detalhes da infraestrutura.
- **Justificativa da severidade:** é exposição de dado sensível por um endpoint sem autenticação. É um achado separado do P1-03 porque não exige acesso ao código-fonte.
- **Evidência:** `GET /health` retorna 200 com `"secret_key": "minha-chave-super-secreta-123"`.
- **Recomendação:** o health check deve retornar só status e conectividade, nunca valores de configuração.

#### P1-05 · Senhas em texto plano e devolvidas pela API — CRITICAL
- **Arquivo/linhas:** `database.py:31`, `database.py:76-78`, `models.py:110`, `models.py:127-128`, `models.py:83`, `models.py:99`. Os dados são servidos por `controllers.py:128-144`.
- **Descrição:** a senha é armazenada e comparada em claro, e o dicionário de usuário inclui o campo `senha`, devolvido por `GET /usuarios` e `GET /usuarios/<id>`.
- **Impacto:** qualquer cliente obtém as senhas de todos os usuários, inclusive a do administrador.
- **Justificativa da severidade:** exposição direta de credenciais.
- **Evidência:** `GET /usuarios` retorna os campos `criado_em, email, id, nome, senha, tipo`, com as senhas `admin123`, `123456` e `senha123`.
- **Recomendação:** usar `generate_password_hash`/`check_password_hash` do Werkzeug (já instalado com o Flask) e serializar a saída sem o campo de senha.

#### P1-06 · Estado global mutável: uma conexão compartilhada entre requisições — HIGH
- **Arquivo/linhas:**
  - Conexão global: `database.py:4-11`
  - DDL e seed dentro de `get_db()`: `database.py:14-84`
  - Verificação e baixa de estoque: `models.py:144`, `models.py:163-166`
- **Descrição:** `global db_connection` com `check_same_thread=False` faz todas as requisições compartilharem a mesma conexão e a mesma transação, já que o servidor do Flask é multi-thread por padrão. Nenhum caminho de erro faz rollback. A mesma função também cria o schema e insere os dados iniciais.
- **Impacto:**
  - statements pendentes de uma requisição que falhou são efetivados pelo commit de outra requisição;
  - a verificação de estoque e a baixa não são atômicas, o que permite vender acima do estoque sob concorrência;
  - não há como injetar outro banco em testes.
- **Justificativa da severidade:** "estado global mutável em toda a aplicação" é o exemplo de HIGH na escala.
- **Evidência:** `POST /pedidos` com `produto_id: "4 --"` retorna 500 (`incomplete input`) depois do INSERT do pedido. Em seguida, um `POST /produtos` qualquer faz commit, e o pedido sem itens (total 1899.9) fica gravado.
- **Recomendação:**
  - usar uma conexão por requisição (`flask.g` + `teardown_appcontext`) ou um ORM com sessão por request;
  - mover schema e seed para scripts próprios;
  - injetar a dependência em vez de usar a variável global.

#### P1-07 · `models.py` como God Module — HIGH
- **Arquivo/linhas:**
  - `models.py:1-314`, com quatro domínios: produtos (`4-70`, `285-314`), usuários (`72-131`), pedidos (`133-233`, `275-283`) e relatório (`235-273`);
  - regras de negócio em `models.py:139-146`, `163-166`, `256-262`;
  - tratamento do retorno em `controllers.py:205`.
- **Descrição:** um único módulo reúne SQL, mapeamento linha→dicionário e regras de negócio (validação de estoque, cálculo do total, faixas de desconto) de quatro domínios. Erros de negócio voltam como dicionário `{"erro": ...}` (`models.py:143, 145`), o que obriga o controller a inspecionar o retorno.
- **Impacto:** qualquer alteração em um domínio mexe no mesmo arquivo, e as regras não podem ser testadas sem banco.
- **Justificativa da severidade:** classifiquei como HIGH, e não CRITICAL, porque o arquivo não contém roteamento, e a escala reserva CRITICAL para a God Class que junta banco, regra e roteamento. Observação: o exemplo de relatório do enunciado classifica este mesmo caso como CRITICAL. Mantive HIGH pela definição literal da escala.
- **Recomendação:** um model e um repositório por entidade (Produto, Usuario, Pedido, ItemPedido), regras em services e exceções de domínio no lugar de dicionários de erro.

#### P1-08 · Regras de negócio e efeitos colaterais nos controllers — HIGH
- **Arquivo/linhas:** `controllers.py:43-54`, `controllers.py:208-210`, `controllers.py:242-250`, `controllers.py:264-274`, `app.py:47-78`
- **Descrição:**
  - os controllers decidem regras de negócio: categorias válidas, limites do nome, transições de status;
  - notificações por email, SMS e push são simuladas com `print`;
  - o cancelamento imprime "Devolver estoque", mas nunca devolve, e qualquer transição de status é aceita;
  - `health_check` e as rotas admin acessam o banco direto, pulando a camada de models.
- **Impacto:** há um bug real de estoque no cancelamento, e a lógica não pode ser reutilizada nem testada sem HTTP.
- **Justificativa da severidade:** "lógica de negócio pesada presa dentro de controllers" é o exemplo de HIGH na escala.
- **Evidência:** um pedido de 2 unidades passa de `entregue` para `cancelado` (transição aceita), e o estoque continua em 28.
- **Recomendação:** um `PedidoService` com máquina de estados e controle de estoque, recebendo um `NotificationService` injetado. Os controllers ficam só com a tradução de request/response.

#### P1-09 · Queries N+1 na listagem de pedidos — MEDIUM
- **Arquivo/linhas:** `models.py:187-199` (em `get_pedidos_usuario`), `models.py:219-231` (em `get_todos_pedidos`), `models.py:239-254`
- **Descrição:** a listagem faz uma query de itens por pedido e uma query de produto por item, somando 1 + P + I queries. O relatório executa 5 queries separadas onde um `GROUP BY status` bastaria.
- **Impacto:** a latência cresce linearmente com o volume de pedidos.
- **Justificativa da severidade:** N+1 é o exemplo de MEDIUM na escala.
- **Evidência:** com 3 pedidos e 2 itens, `GET /pedidos` executou 6 queries (1 + 3 + 2).
- **Recomendação:** um JOIN entre pedidos, itens e produtos, com agrupamento em memória, e `SELECT status, COUNT(*), SUM(total) ... GROUP BY status` no relatório.

#### P1-10 · Duplicação de código com divergência de regras — MEDIUM
- **Arquivo/linhas:**
  - Dicionário de produto (×3): `models.py:12-21`, `31-40`, `304-313`
  - Dicionário de usuário (×2): `models.py:79-86`, `95-102`
  - Listagens de pedidos: `models.py:171-201` ≈ `203-233`
  - Validação de produto: `controllers.py:28-46` ≈ `72-90`
- **Descrição:** além do mapeamento repetido, a validação do PUT é uma cópia incompleta da validação do POST: não confere o tamanho do nome nem a categoria (`controllers.py:47-54`).
- **Impacto:** as regras divergem entre endpoints do mesmo recurso.
- **Justificativa da severidade:** duplicação de código, MEDIUM.
- **Evidência:** `POST /produtos` com `nome: "A"` e categoria inexistente retorna 400. O mesmo corpo em `PUT /produtos/2` retorna 200.
- **Recomendação:** uma função `_row_to_produto()`, uma única consulta de pedidos com filtro opcional e um schema de validação compartilhado.

#### P1-11 · Validações de entrada ausentes (estoque manipulável) — MEDIUM
- **Arquivo/linhas:** `controllers.py:195-201`, `controllers.py:43-46`, `controllers.py:153-158`, `controllers.py:169-170`, `controllers.py:239-240`, `controllers.py:245`, `database.py:30`
- **Descrição:**
  - a `quantidade` dos itens não é validada;
  - os tipos de `preco` e `estoque` não são verificados;
  - o email não tem validação de formato nem coluna `UNIQUE`;
  - um corpo `null` causa `AttributeError`;
  - atualizar o status de um pedido inexistente responde com sucesso.
- **Impacto:**
  - uma quantidade negativa passa pela checagem de estoque (`models.py:144`), gera total negativo e **aumenta** o estoque (`models.py:164`: `estoque - -5`);
  - entradas malformadas viram 500 em vez de 400.
- **Justificativa da severidade:** "validações ausentes nas rotas" é o exemplo de MEDIUM na escala.
- **Evidência:**
  - um pedido com `quantidade: -5` retorna 201, com total de −29999.95, e o estoque do produto 1 sobe de 10 para 15;
  - `POST /login` com corpo `null` retorna 500;
  - `PUT /pedidos/99999/status` retorna 200.
- **Recomendação:** schemas de validação (marshmallow/pydantic) na entrada, checagem de existência do recurso e `UNIQUE` em email.

#### P1-12 · Tratamento de erro genérico que expõe detalhes internos — MEDIUM
- **Arquivo/linhas:** 16 blocos `except Exception as e: return jsonify({"erro": str(e)}), 500` em `controllers.py` (linhas 10, 21, 60, 95, 108, 125, 133, 143, 164, 185, 218, 226, 234, 254, 261, 291), além de `app.py:77-78`.
- **Descrição:**
  - a mensagem bruta da exceção, inclusive a do SQLite, volta para o cliente;
  - o mesmo bloco está copiado em cada handler, e não existe `@app.errorhandler`;
  - o formato de erro é inconsistente: `controllers.py:20` inclui `"sucesso": False` e `controllers.py:70` não.
- **Impacto:** as mensagens do banco ajudam a explorar o P1-01, e os clientes não conseguem tratar erros de forma uniforme.
- **Justificativa da severidade:** padronização e ausência de um middleware de erro, MEDIUM.
- **Evidência:** um payload malformado na busca devolve `{"erro": "incomplete input"}`, que é a mensagem do SQLite.
- **Recomendação:** um error handler central com exceções de domínio, log interno e mensagem genérica para o cliente.

#### P1-13 · `print()` como log, com dados pessoais — MEDIUM
- **Arquivo/linhas:** `controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250`, `app.py:56, 83-86`
- **Descrição:** os logs não têm nível nem destino configurável, e emails são gravados no login, com sucesso ou falha (`controllers.py:179, 182`), e no cadastro (`controllers.py:161`).
- **Impacto:** não há como filtrar ou rotear logs em produção, e dados pessoais vão parar no stdout.
- **Justificativa da severidade:** é um problema de padronização, agravado pelo registro de dados pessoais. Por isso classifiquei como MEDIUM e não como LOW.
- **Recomendação:** usar o módulo `logging` com níveis e não registrar dados pessoais.

#### P1-14 · Magic numbers e literais de domínio — LOW
- **Arquivo/linhas:**
  - Faixas de desconto: `models.py:257-262` (10000/0.1, 5000/0.05, 1000/0.02)
  - Limites do nome: `controllers.py:47-50` (2, 200)
  - Listas de categorias e status: `controllers.py:52`, `controllers.py:242`, `models.py:150, 247-253`
  - Versão `"1.0.0"` duplicada: `app.py:36` e `controllers.py:285`
  - Porta 5000: `app.py:88`
- **Descrição:** faixas de desconto, limites e listas de status e categorias aparecem como literais soltos pelo código.
- **Impacto:** mudar uma regra exige caçar literais espalhados.
- **Justificativa da severidade:** magic numbers, LOW.
- **Recomendação:** constantes e enums (`StatusPedido`, `CATEGORIAS_VALIDAS`, `FAIXAS_DESCONTO`) em um módulo de domínio ou de configuração.

#### P1-15 · Nomenclatura inadequada — LOW
- **Arquivo/linhas:**
  - `id` sombreando o builtin: `controllers.py:14, 56, 64, 98, 160` e `models.py:24, 54, 65, 89`
  - `cursor2`/`cursor3`: `models.py:187, 191, 219, 223`
  - `prod`: `models.py:193, 225`
- **Descrição:** nomes genéricos ou que sombreiam builtins, e identificadores que misturam inglês e português (`get_todos_produtos`).
- **Impacto:** a leitura fica mais difícil, e sombrear `id` abre espaço para bugs sutis.
- **Justificativa da severidade:** nomenclatura, LOW.
- **Recomendação:** nomes como `produto_id` e `itens_cursor`, e um único idioma para identificadores.

#### P1-16 · Imports não utilizados — LOW
- **Arquivo/linhas:** `models.py:2` (`sqlite3`), `database.py:2` (`os`)
- **Descrição:** os módulos são importados e nunca usados no arquivo.
- **Impacto:** ruído na leitura e dependências aparentes que não existem.
- **Justificativa da severidade:** legibilidade, LOW.
- **Recomendação:** remover os imports e adotar um linter (ruff, regra F401).

---

### Projeto 2 — ecommerce-api-legacy

| Item | Valor |
|---|---|
| Linguagem | JavaScript (Node.js, CommonJS) |
| Framework | Express `^4.18.2` (4.22.1 no lock) |
| Banco de dados | SQLite **em memória** (`:memory:`) via `sqlite3` `^5.1.6` (5.1.7 no lock). Tabelas: `users`, `courses`, `enrollments`, `payments`, `audit_logs` |
| Domínio | LMS (venda de cursos) com fluxo de checkout: matrícula + pagamento, relatório financeiro, exclusão de usuário |
| Arquivos analisados | `src/app.js`, `src/AppManager.js`, `src/utils.js` (180 linhas), mais `package.json` e `api.http` |

**Arquitetura atual**

```
ecommerce-api-legacy/
├── package.json        # express, sqlite3; start: node src/app.js
├── api.http            # 4 requisições de exemplo
└── src/
    ├── app.js          # entry: express.json() + new AppManager() + listen
    ├── AppManager.js   # God Class: conexão, DDL, seed, 3 rotas e toda a lógica
    └── utils.js        # config com segredos + cache global + "hash" de senha
```

**Separação de responsabilidades:** praticamente inexistente. A única divisão é entre o entry point, uma classe que faz tudo e um arquivo de utilitários diversos.

| ID | Severidade | Problema | Local principal |
|---|---|---|---|
| P2-01 | CRITICAL | God Class `AppManager` | `src/AppManager.js:4-139` |
| P2-02 | CRITICAL | Credenciais de produção hardcoded | `src/utils.js:2-5` |
| P2-03 | CRITICAL | Número do cartão e chave do gateway gravados em log | `src/AppManager.js:45` |
| P2-04 | CRITICAL | "Hash" de senha quebrado e senha padrão | `src/utils.js:17-23` |
| P2-05 | CRITICAL | Rotas administrativas e destrutivas sem autenticação | `src/AppManager.js:80, 131` |
| P2-06 | HIGH | Lógica de negócio e de pagamento dentro do handler HTTP | `src/AppManager.js:28-78` |
| P2-07 | HIGH | Checkout sem transação e exclusão que deixa órfãos | `src/AppManager.js:50-61, 133-135` |
| P2-08 | HIGH | Acoplamento direto à infraestrutura e estado global mutável | `src/AppManager.js:7`, `src/utils.js:9-15` |
| P2-09 | MEDIUM | Queries N+1 no relatório financeiro | `src/AppManager.js:83-106` |
| P2-10 | MEDIUM | Callback hell com erros ignorados que derrubam o processo | `src/AppManager.js:92-93` |
| P2-11 | MEDIUM | Validação insuficiente e contrato de resposta inconsistente | `src/AppManager.js:35, 131-137` |
| P2-12 | LOW | Nomes crípticos e contexto `this`/`self` confuso | `src/AppManager.js:26-33` |
| P2-13 | LOW | Magic numbers e strings | `src/utils.js:6, 19-22` |
| P2-14 | LOW | Código morto e `let` desnecessário | `src/AppManager.js:2` |

#### P2-01 · God Class `AppManager` — CRITICAL
- **Arquivo/linhas:** `src/AppManager.js:4-139`, que contém:
  - conexão: linha 7
  - DDL e seed: linhas 10-23
  - roteamento: linhas 28, 80 e 131
  - checkout: linhas 28-78
  - relatório: linhas 80-129
  - exclusão: linhas 131-137
- **Descrição:** uma única classe concentra a infraestrutura de banco, o schema, os dados iniciais, a definição das rotas e todas as regras de negócio.
- **Impacto:** nenhuma parte é testável isoladamente, e qualquer mudança mexe no mesmo arquivo.
- **Justificativa da severidade:** corresponde literalmente ao exemplo de CRITICAL da escala: uma God Class com banco, lógica complexa e roteamento no mesmo arquivo.
- **Recomendação:** separar em:
  - config e database;
  - models/repositórios (User, Course, Enrollment, Payment, AuditLog);
  - services (CheckoutService, ReportService);
  - controllers e routes;
  - `app.js` como composition root.

#### P2-02 · Credenciais de produção hardcoded — CRITICAL
- **Arquivo/linhas:** `src/utils.js:2-5`, `src/AppManager.js:18`
- **Descrição:** o código contém a senha do banco (`senha_super_secreta_prod_123`), a chave do gateway de pagamento (`pk_live_…`) e o usuário SMTP. O seed grava a senha `'123'` em texto plano.
- **Impacto:** as credenciais ficam comprometidas para qualquer pessoa com acesso ao repositório.
- **Justificativa da severidade:** credenciais hardcoded, CRITICAL.
- **Recomendação:** `process.env` com dotenv e um `.env.example` no repositório, além de rotacionar as chaves expostas.

#### P2-03 · Número do cartão e chave do gateway gravados em log — CRITICAL
- **Arquivo/linhas:** `src/AppManager.js:45`
- **Descrição:** a cada checkout, um `console.log` imprime o número completo do cartão e a chave do gateway.
- **Impacto:** viola o PCI-DSS. Logs costumam ser agregados e retidos em sistemas com acesso amplo.
- **Justificativa da severidade:** exposição de dados sensíveis (dado de cartão e um segredo).
- **Evidência:** o checkout de `api.http` gerou o log `Processando cartão 4111222233334444 na chave pk_live_1234567890abcdef`.
- **Recomendação:** nunca registrar o número do cartão (no máximo os 4 últimos dígitos) nem segredos, e usar a tokenização do gateway.

#### P2-04 · "Hash" de senha quebrado e senha padrão — CRITICAL
- **Arquivo/linhas:** `src/utils.js:17-23`, `src/AppManager.js:35`, `src/AppManager.js:68`
- **Descrição:**
  - `badCrypto` repete cinco vezes os 2 primeiros caracteres do Base64 da senha, então o resultado depende só do primeiro caractere e de metade do segundo;
  - a senha é opcional na validação (linha 35) e, quando ausente, vira `"123456"` (linha 68);
  - o laço de 10.000 iterações só consome CPU do event loop.
- **Impacto:** o valor armazenado não identifica a senha (colisões em massa), não serve para autenticação e é parcialmente reversível. Contas criadas sem senha compartilham uma credencial conhecida.
- **Justificativa da severidade:** armazenamento inseguro de credenciais, CRITICAL.
- **Evidência:**
  - `"senhaforte"`, `"senha123"` e `"sa"` geram `c2c2c2c2c2`;
  - `"123456"` e `"12xyz-totally-different"` geram `MTMTMTMTMT`;
  - um checkout sem `pwd` gravou `MTMTMTMTMT`, o mesmo valor do usuário cuja senha era `"123"`.
- **Recomendação:** bcrypt, argon2 ou `crypto.scrypt` com salt, e senha obrigatória com política mínima.

#### P2-05 · Rotas administrativas e destrutivas sem autenticação — CRITICAL
- **Arquivo/linhas:** `src/AppManager.js:80-129`, `src/AppManager.js:131-137`, `src/app.js:5-10`
- **Descrição:** o relatório financeiro expõe nomes de alunos e valores pagos, e o DELETE remove qualquer usuário pelo id. Não existe middleware de autenticação.
- **Impacto:** vazamento de dados pessoais e financeiros, e exclusão de contas por qualquer cliente.
- **Justificativa da severidade:** exposição de dados sensíveis sem nenhuma barreira, CRITICAL.
- **Evidência:** `GET /api/admin/financial-report` retorna 200 com nomes e valores, e `DELETE /api/users/1` retorna 200 sem nenhuma credencial.
- **Recomendação:** middleware de autenticação e checagem de papel admin.

#### P2-06 · Lógica de negócio e de pagamento dentro do handler HTTP — HIGH
- **Arquivo/linhas:** `src/AppManager.js:28-78`. O closure `processPaymentAndEnroll` fica em 43-64, e a regra de aprovação na linha 46.
- **Descrição:** um único handler faz parsing, validação, busca ou criação do usuário, decisão de pagamento (`cc.startsWith("4")`), matrícula, pagamento, auditoria e cache.
- **Impacto:** a regra de checkout não pode ser testada sem HTTP e banco, e trocar o gateway exige editar a rota.
- **Justificativa da severidade:** lógica de negócio pesada no controller, HIGH.
- **Recomendação:** um `CheckoutService` com `PaymentGateway` e repositórios injetados, deixando o controller só com o mapeamento de request/response.

#### P2-07 · Checkout sem transação e exclusão que deixa órfãos — HIGH
- **Arquivo/linhas:** `src/AppManager.js:48`, `50-61`, `57`, `69-71`, `133-135`. O DDL em `src/AppManager.js:12-15` não declara `FOREIGN KEY`.
- **Descrição:**
  - matrícula, pagamento e auditoria são três INSERTs independentes, sem transação;
  - se o pagamento falhar (linha 55), a matrícula fica sem pagamento;
  - um erro na auditoria é ignorado (linha 57);
  - o usuário é criado (linha 69) antes da decisão de pagamento e continua no banco quando o pagamento é recusado (linha 48);
  - o DELETE de usuário não trata matrículas nem pagamentos, e a própria resposta admite isso (linha 135).
- **Impacto:** inconsistência financeira e registros órfãos que distorcem o relatório, que passa a exibir alunos `'Unknown'` (linha 113).
- **Justificativa da severidade:** falta uma unidade de trabalho na camada de negócio, com efeito direto em dados financeiros. HIGH.
- **Evidência:**
  - um checkout recusado retorna 400 "Pagamento recusado", mas `joao@teste.com` fica em `users` sem matrícula;
  - depois de `DELETE /api/users/1`, a matrícula 1 fica órfã e o relatório passa a conter `Unknown`.
- **Recomendação:** transação BEGIN/COMMIT/ROLLBACK no serviço de checkout, e FKs com `ON DELETE` ou soft delete.

#### P2-08 · Acoplamento direto à infraestrutura e estado global mutável — HIGH
- **Arquivo/linhas:** `src/AppManager.js:1`, `7`, `src/utils.js:9-10`, `12-15`, `25`
- **Descrição:**
  - a classe cria `new sqlite3.Database(':memory:')` no próprio construtor, sem injeção de dependência;
  - `globalCache` é um objeto de módulo que recebe uma chave por usuário a cada checkout e nunca é lido;
  - `totalRevenue` é exportado e nunca usado.
- **Impacto:** não há como trocar o banco em testes, os dados se perdem a cada restart e o cache cresce sem limite (vazamento de memória).
- **Justificativa da severidade:** acoplamento forte sem DI e estado global mutável são os exemplos de HIGH da escala.
- **Evidência:** depois de dois checkouts aprovados, `globalCache` continha `last_checkout_2` e `last_checkout_4`, e nenhum código lê essas chaves.
- **Recomendação:** injetar a conexão e os repositórios pelo construtor, e remover o cache ou substituí-lo por uma abstração com TTL.

#### P2-09 · Queries N+1 no relatório financeiro — MEDIUM
- **Arquivo/linhas:** `src/AppManager.js:83`, `92`, `104`, `106`
- **Descrição:** o relatório faz 1 query de cursos, mais 1 por curso, mais 2 por matrícula, somando 1 + C + 2E queries.
- **Impacto:** a latência cresce linearmente com o número de matrículas.
- **Justificativa da severidade:** N+1, MEDIUM.
- **Evidência:** com o seed (2 cursos, 1 matrícula), o relatório executou exatamente 5 queries, medidas pelo evento `trace` do sqlite3.
- **Recomendação:** uma única query com JOIN entre courses, enrollments, users e payments, e `SUM ... GROUP BY`.

#### P2-10 · Callback hell com erros ignorados que derrubam o processo — MEDIUM
- **Arquivo/linhas:**
  - Checkout, com 6 níveis de aninhamento: `src/AppManager.js:37-77`
  - Relatório, com 7 níveis: `src/AppManager.js:83-128`
  - Erros ignorados: `57`, `92`, `104`, `106`, `133`
- **Descrição:** os callbacks se aninham sem tratamento de erro. Na linha 92, o `err` é ignorado. Se a query falhar, `enrollments` fica `undefined` e `enrollments.length` (linha 93) lança `TypeError` dentro do callback, fora do alcance do Express.
- **Impacto:** uma única falha de banco encerra o processo Node inteiro, derrubando todas as requisições em andamento.
- **Justificativa da severidade:** tratamento de erro inadequado e falta de padronização, MEDIUM. Não classifiquei como HIGH porque o gatilho é uma falha de infraestrutura, não uma entrada controlada pelo cliente.
- **Evidência:** simulando a falha (tabela `enrollments` removida), `GET /api/admin/financial-report` encerrou o processo com exit code 1 e `TypeError: Cannot read properties of undefined (reading 'length')`.
- **Recomendação:** promisificar o acesso ao banco e usar async/await com try/catch e o middleware de erro do Express.

#### P2-11 · Validação insuficiente e contrato de resposta inconsistente — MEDIUM
- **Arquivo/linhas:** `src/AppManager.js:35`, `60`, `131-137`. As respostas são texto puro nas linhas 35, 38, 41, 48, 51, 55, 70, 84 e 135, e JSON nas linhas 60, 87, 98 e 121.
- **Descrição:**
  - a validação só confere a presença dos campos, sem formato de email, de cartão ou tipo de `c_id`;
  - o DELETE responde com sucesso mesmo para um id inexistente;
  - erros saem em `text/html` e sucessos em JSON;
  - a criação responde 200 em vez de 201.
- **Impacto:** falhas silenciosas, e os clientes não conseguem tratar erros de forma uniforme.
- **Justificativa da severidade:** validação ausente e falta de padronização, MEDIUM.
- **Evidência:** `DELETE /api/users/999` retorna 200 "Usuário deletado…", e `POST /api/checkout {}` retorna 400 em `text/html` com "Bad Request".
- **Recomendação:** middleware de validação (zod/joi/express-validator), um formato único de erro em JSON e checagem de `this.changes` no DELETE.

#### P2-12 · Nomes crípticos e contexto `this`/`self` confuso — LOW
- **Arquivo/linhas:** `src/AppManager.js:26`, `29-33`, `52`, `54`, `71`, `89`, `102`, `api.http:8-12`
- **Descrição:** `u`, `e`, `p`, `cid` e `cc` espelham campos abreviados da API (`usr`, `eml`, `pwd`, `c_id`), e `c` e `enr` seguem o mesmo padrão. `self = this` convive com `this` em arrow functions e com `this.lastID` em callbacks `function` (linhas 52 e 71), então `this` muda de significado dentro do mesmo bloco.
- **Impacto:** a leitura exige rastrear qual `this` está em vigor, o que facilita erros na manutenção.
- **Justificativa da severidade:** nomenclatura e legibilidade, LOW.
- **Recomendação:** nomes descritivos (`courseId`, `cardNumber`) e async/await, que elimina a necessidade de `self`.

#### P2-13 · Magic numbers e strings — LOW
- **Arquivo/linhas:**
  - `src/utils.js:6` (3000), `19` (10000), `20` (substring 0, 2), `22` (10)
  - `src/AppManager.js:46` (`"4"`, `'PAID'`, `'DENIED'`), `68` (`"123456"`), `108` (`'PAID'`)
- **Descrição:** a porta, os parâmetros do "hash", a regra de aprovação e os status de pagamento aparecem como literais soltos.
- **Impacto:** mudar uma regra exige localizar literais espalhados.
- **Justificativa da severidade:** magic numbers, LOW.
- **Recomendação:** `PORT` via variável de ambiente, um enum `PaymentStatus` e constantes nomeadas.

#### P2-14 · Código morto e `let` desnecessário — LOW
- **Arquivo/linhas:** `src/AppManager.js:2` (`totalRevenue` importado e nunca usado), `src/utils.js:25` (exports sem consumidores), e `let` nunca reatribuído em `src/AppManager.js:29-33, 43, 46, 52, 68, 81, 90`
- **Descrição:** há importações e exportações sem uso, e variáveis declaradas como mutáveis sem necessidade.
- **Impacto:** ruído na leitura, e o `let` dá a falsa impressão de que o valor muda.
- **Justificativa da severidade:** legibilidade, LOW.
- **Recomendação:** ESLint com as regras `no-unused-vars` e `prefer-const`.

---

### Projeto 3 — task-manager-api

| Item | Valor |
|---|---|
| Linguagem | Python |
| Framework | Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x) + flask-cors 4.0.0. `marshmallow`, `requests` e `python-dotenv` estão declarados, mas **não são usados** |
| Banco de dados | SQLite (`instance/tasks.db`) via ORM. Tabelas: `users`, `tasks`, `categories` |
| Domínio | Task Manager: tarefas com status, prioridade, prazo e tags; usuários com papéis; categorias; relatórios |
| Arquivos analisados | 15 arquivos `.py` (1.158 linhas, sendo 3 `__init__.py` vazios), mais `requirements.txt` |

**Arquitetura atual**

```
task-manager-api/
├── app.py        # config hardcoded + CORS + blueprints + create_all executado no import
├── database.py   # db = SQLAlchemy() global
├── seed.py       # apaga e repopula o banco
├── models/       # Task, User, Category (ORM + to_dict + métodos de domínio nunca usados)
├── routes/       # task_, user_, report_routes: na prática, controllers gordos
├── services/     # NotificationService: nunca importado
└── utils/        # helpers.py: nenhuma função ou constante usada
```

**Separação de responsabilidades:** a divisão em camadas existe só no papel. O fluxo real é rota → model ORM, e cada rota faz ao mesmo tempo o papel de controller, service e serializer. `services/` e `utils/` são código morto, e o CRUD de categorias está dentro do blueprint de relatórios.

| ID | Severidade | Problema | Local principal |
|---|---|---|---|
| P3-01 | CRITICAL | Segredos e configuração hardcoded | `app.py:13`, `services/notification_service.py:10` |
| P3-02 | CRITICAL | Senhas com MD5 sem salt e política fraca | `models/user.py:29, 32` |
| P3-03 | CRITICAL | Hash de senha exposto nas respostas | `models/user.py:21` |
| P3-04 | CRITICAL | Sem autenticação nem autorização, token falso e escalonamento de privilégio | `routes/user_routes.py:52, 71, 210` |
| P3-05 | HIGH | Rotas acumulam os papéis de controller, service e serializer | `routes/task_routes.py:85-223` |
| P3-06 | MEDIUM | Regras de domínio duplicadas e métodos do model ignorados | `models/task.py:38-60` + 6 cópias |
| P3-07 | MEDIUM | Queries N+1, agregações ineficientes e ausência de paginação | `routes/task_routes.py:41-57` |
| P3-08 | MEDIUM | APIs deprecated e legadas (`Query.get`, `datetime.utcnow`) | 16 + 22 ocorrências |
| P3-09 | MEDIUM | `except:` sem tipo e nenhum tratamento centralizado | 12 ocorrências |
| P3-10 | MEDIUM | Validação de tipos ausente: 500 onde deveria ser 400 | `routes/task_routes.py:113` |
| P3-11 | MEDIUM | Responsabilidade mal alocada e política de exclusão implícita | `routes/report_routes.py:157-223` |
| P3-12 | LOW | Magic numbers e literais repetidos, mesmo com constantes definidas | `utils/helpers.py:110-116` |
| P3-13 | LOW | Código morto, imports e dependências sem uso | `services/`, `utils/` |
| P3-14 | LOW | Código verboso, pouco idiomático e com nomes vagos | `models/task.py:40-60` |

#### P3-01 · Segredos e configuração hardcoded — CRITICAL
- **Arquivo/linhas:** `app.py:11`, `13`, `15`, `30-31`, `34`, `services/notification_service.py:7-10`, `requirements.txt:6`
- **Descrição:**
  - `SECRET_KEY = 'super-secret-key-123'` e a URI do banco estão fixas no código;
  - `debug=True` roda com `host='0.0.0.0'`, e `CORS(app)` libera todas as origens;
  - usuário e senha SMTP do Gmail (`'senha123'`) estão no código;
  - `python-dotenv` está declarado, mas nunca é carregado;
  - não há application factory: a configuração e o `db.create_all()` rodam no momento do import do módulo.
- **Impacto:** as credenciais vazam pelo VCS, o debugger fica exposto na rede e não há como apontar a aplicação para um banco de teste.
- **Justificativa da severidade:** credenciais hardcoded, CRITICAL.
- **Recomendação:** um `config.py` por ambiente com `os.environ` + `load_dotenv()`, e uma factory `create_app(config)`.

#### P3-02 · Senhas com MD5 sem salt e política fraca — CRITICAL
- **Arquivo/linhas:** `models/user.py:29`, `32`, `routes/user_routes.py:64`, `115`, `seed.py:19`, `26`, `33`
- **Descrição:** o hash é MD5, rápido e sem salt. O mínimo de senha é 4 caracteres, e o seed usa `'1234'`, `'abcd'` e `'pass'`.
- **Impacto:** MD5 de senhas curtas é revertido por tabelas pré-computadas, e senhas iguais geram hashes iguais.
- **Justificativa da severidade:** armazenamento inseguro de credenciais, CRITICAL.
- **Evidência:** o hash armazenado para `'1234'` é `81dc9bdb52d04dc20036dbd8313ed055`, idêntico a `md5('1234')`.
- **Recomendação:** `werkzeug.security.generate_password_hash`/`check_password_hash` e senha mínima de 8 caracteres ou mais.

#### P3-03 · Hash de senha exposto nas respostas — CRITICAL
- **Arquivo/linhas:** `models/user.py:21`, usado em `routes/user_routes.py:33`, `85-86`, `129`, `209`
- **Descrição:** `to_dict()` inclui o campo `password`, e esse dicionário é devolvido em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`.
- **Impacto:** somado ao MD5 do P3-02, expor o hash equivale a expor a senha.
- **Justificativa da severidade:** exposição de dados sensíveis, CRITICAL.
- **Evidência:** `POST /login` retorna `user.password = "81dc9bdb52d04dc20036dbd8313ed055"`.
- **Recomendação:** um schema de saída sem o campo de senha.

#### P3-04 · Sem autenticação nem autorização, token falso e escalonamento de privilégio — CRITICAL
- **Arquivo/linhas:** `routes/user_routes.py:210`, `52`, `71-72`, `119-122`, `models/user.py:34-38`
- **Descrição:**
  - o login devolve `'fake-jwt-token-' + id`, que é previsível e nunca é validado;
  - nenhuma rota verifica a identidade de quem chama;
  - `POST /users` e `PUT /users` aceitam `role: "admin"` vindo do corpo da requisição;
  - `is_admin()` nunca é chamado.
- **Impacto:** qualquer cliente pode criar um administrador e alterar ou excluir dados de terceiros.
- **Justificativa da severidade:** falha grave de segurança, explorável sem nenhuma pré-condição. CRITICAL.
- **Evidência:**
  - `POST /users` com `role: "admin"` retorna 201;
  - o login retorna o token `fake-jwt-token-1`;
  - `DELETE /users/2` com um token inventado retorna 200.
- **Recomendação:** tokens assinados (Flask-JWT-Extended), decorators `@login_required` e `@role_required`, e papel atribuído apenas por um admin.

#### P3-05 · Rotas acumulam os papéis de controller, service e serializer — HIGH
- **Arquivo/linhas:** `routes/task_routes.py:85-154`, `156-223`, `routes/user_routes.py:42-90`, `134-151`, `routes/report_routes.py:12-101`
- **Descrição:** cada handler valida a entrada, confere chaves estrangeiras, converte datas e tags, aplica regras, persiste e serializa. A exclusão em cascata das tarefas de um usuário é feita na própria rota (`routes/user_routes.py:140-142`). A pasta `services/` existe, mas nenhuma rota a usa.
- **Impacto:** as regras não podem ser reaproveitadas nem testadas sem um cliente HTTP, e a separação em pastas é só aparente.
- **Justificativa da severidade:** lógica de negócio pesada no controller, HIGH.
- **Recomendação:** `TaskService`, `UserService` e `ReportService` (ou controllers por domínio), com rotas finas.

#### P3-06 · Regras de domínio duplicadas e métodos do model ignorados — MEDIUM
- **Arquivo/linhas:**
  - Regra de tarefa "atrasada": definida em `models/task.py:50-60` (nunca chamada) e reimplementada em `routes/task_routes.py:30-39`, `71-80`, `283-287`, `routes/user_routes.py:171-180` e `routes/report_routes.py:33-37`, `132-135`.
  - Validadores: `models/task.py:38-48` (nunca usados) e reimplementados em `routes/task_routes.py:110-114`, `177-183`.
  - Serialização: `routes/task_routes.py:17-28` copia `models/task.py:23-36`, e `routes/user_routes.py:162-169` é uma cópia parcial.
- **Descrição:** a mesma regra existe em 7 lugares, e o model tem métodos que nenhuma rota chama.
- **Impacto:** mudar a regra exige 7 edições, e os contratos já divergem: `/users/<id>/tasks` devolve campos diferentes de `/tasks/<id>`.
- **Justificativa da severidade:** duplicação de código, MEDIUM.
- **Recomendação:** usar `task.is_overdue()` e os validadores do model ou de um schema, com uma única serialização.

#### P3-07 · Queries N+1, agregações ineficientes e ausência de paginação — MEDIUM
- **Arquivo/linhas:** `routes/task_routes.py:41-57`, `275-281`, `routes/user_routes.py:22`, `routes/report_routes.py:15-30`, `46-51`, `53-68`, `161-164`
- **Descrição:**
  - `GET /tasks` chama `User.query.get` e `Category.query.get` para cada tarefa, embora os relacionamentos já existam (`models/task.py:20-21`);
  - `len(u.tasks)` dispara um lazy-load por usuário;
  - o relatório faz 14 `COUNT` separados, carrega todas as tarefas e faz uma query por usuário;
  - nenhuma listagem é paginada.
- **Impacto:** o número de queries cresce com o volume de dados.
- **Justificativa da severidade:** N+1, MEDIUM.
- **Evidência:** com o seed (10 tarefas e 3 usuários), `GET /tasks` executou 17 queries (1 + 9 de usuário + 7 de categoria), e `GET /reports/summary` executou 19 (14 COUNT + 5 SELECT).
- **Recomendação:** `joinedload`/`selectinload`, `func.count` com `GROUP BY` e paginação.

#### P3-08 · APIs deprecated e legadas — MEDIUM
- **Arquivo/linhas:**
  - `Model.query.get()`, 16 ocorrências: `routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227`, `routes/user_routes.py:29, 94, 136, 155`, `routes/report_routes.py:105, 192, 213`.
  - `datetime.utcnow()`, em 22 linhas: `models/task.py:15, 16, 52`, `models/user.py:14`, `models/category.py:11`, `routes/task_routes.py:31, 72, 215, 285`, `routes/user_routes.py:172`, `routes/report_routes.py:35, 42, 45, 71, 133`, `utils/helpers.py:38`, `services/notification_service.py:35`, `seed.py:66, 67, 69, 70, 74`.
- **Descrição:** `Query.get()` é API legada no SQLAlchemy 2.x, instalado pelo Flask-SQLAlchemy 3.1.1. `datetime.utcnow()` é deprecated desde o Python 3.12 e retorna datas sem timezone.
- **Impacto:** warnings em runtime, quebra prevista em versões futuras e datas ambíguas.
- **Justificativa da severidade:** problema de manutenção e padronização, sem quebra imediata. MEDIUM.
- **Evidência:** com SQLAlchemy 2.1.9 e Python 3.14, as requisições emitiram `LegacyAPIWarning: The Query.get() method is considered legacy…` e `DeprecationWarning: datetime.datetime.utcnow() is deprecated and scheduled for removal…`.
- **Recomendação:** `db.session.get(Model, id)` ou `db.get_or_404(Model, id)`, e `datetime.now(timezone.utc)`, inclusive em `default=` e `onupdate=` das colunas.

#### P3-09 · `except:` sem tipo e nenhum tratamento centralizado — MEDIUM
- **Arquivo/linhas:** `routes/task_routes.py:62, 137, 204, 236`, `routes/user_routes.py:130, 149`, `routes/report_routes.py:186, 207, 221`, `utils/helpers.py:46, 49, 88`. `app.py` não registra nenhum `errorhandler`.
- **Descrição:** os blocos `except:` capturam tudo, inclusive `KeyboardInterrupt` e `SystemExit`, sem gerar log. `GET /tasks` (linhas 62-63) esconde qualquer falha atrás de "Erro interno". Os erros que não são capturados caem na página HTML padrão do Flask (ver P3-10).
- **Impacto:** falhas ficam invisíveis em produção, e as respostas de erro saem em formatos diferentes.
- **Justificativa da severidade:** tratamento de erro inadequado, MEDIUM.
- **Recomendação:** capturar exceções específicas (`SQLAlchemyError`, `ValueError`) e usar um handler central com log e resposta JSON.

#### P3-10 · Validação de tipos ausente: 500 onde deveria ser 400 — MEDIUM
- **Arquivo/linhas:** `routes/task_routes.py:96-99`, `113`, `167-169`, `182`, `261`, `264`, `routes/report_routes.py:180`, `196-197`, `routes/user_routes.py:102-103`, `124-125`
- **Descrição:**
  - comparações e conversões são feitas sem checagem de tipo;
  - a cor aceita qualquer string, embora `is_valid_color` exista (`utils/helpers.py:52-55`);
  - `active` aceita qualquer tipo;
  - `name` pode ficar vazio no PUT.
- **Impacto:** entradas inválidas comuns derrubam a requisição com um 500 em HTML, em vez de um 400 com mensagem útil.
- **Justificativa da severidade:** validação ausente nas rotas, MEDIUM.
- **Evidência:**
  - `POST /tasks` com `priority: "alta"` retorna 500 (`TypeError` na linha 113);
  - `POST /tasks` com `title: 123` retorna 500 (linha 96);
  - `GET /tasks/search?priority=x` retorna 500 (`ValueError` na linha 261);
  - `PUT /categories/1` com corpo `null` retorna 500 (linha 197);
  - `POST /categories` com `color: "azul"` retorna 201.
- **Recomendação:** schemas marshmallow aplicados na entrada. A biblioteca já está em `requirements.txt:4` e nunca é usada.

#### P3-11 · Responsabilidade mal alocada e política de exclusão implícita — MEDIUM
- **Arquivo/linhas:** `routes/report_routes.py:157-223`, `routes/user_routes.py:140-142`, `models/task.py:13-14`, `20-21`
- **Descrição:** o CRUD de categorias fica no blueprint de relatórios. Ao excluir um usuário, a rota apaga as tarefas dele manualmente. Ao excluir uma categoria, o resultado depende do comportamento padrão do ORM (desassociar as tarefas, com `category_id = NULL`), porque nada é declarado no model.
- **Impacto:** a organização do código engana quem procura as rotas de categoria, e a regra de exclusão fica inconsistente e implícita.
- **Justificativa da severidade:** padronização e organização de camadas, MEDIUM.
- **Evidência:** `DELETE /categories/3` fez as tarefas 3 e 9 passarem de `category_id=3` para `None`.
- **Recomendação:** um módulo próprio para categorias, e `cascade`/`ondelete` declarados nos relacionamentos.

#### P3-12 · Magic numbers e literais repetidos, mesmo com constantes definidas — LOW
- **Arquivo/linhas:**
  - Constantes nunca usadas: `utils/helpers.py:110-116`
  - Lista de status: `models/task.py:39`, `routes/task_routes.py:110, 177`
  - Papéis: `routes/user_routes.py:71, 120`
  - Prioridade 1–5: `models/task.py:46`, `routes/task_routes.py:113, 182`
  - Limites de título 3/200: `routes/task_routes.py:96, 99, 167, 169`
  - Senha mínima 4: `routes/user_routes.py:64, 115`
  - 7 dias: `routes/report_routes.py:45`
  - `<= 2`: `routes/report_routes.py:129`
  - `'#000000'`: `models/category.py:10`, `routes/report_routes.py:180`
  - Regex de email: `routes/user_routes.py:61, 106`
- **Descrição:** os limites e listas do domínio se repetem como literais, embora já existam constantes com os mesmos valores que nenhum arquivo importa.
- **Impacto:** mudar um limite exige editar vários arquivos, e as constantes existentes dão a falsa impressão de que o valor está centralizado.
- **Justificativa da severidade:** magic numbers, LOW.
- **Recomendação:** enums (`TaskStatus`, `UserRole`, `Priority`) e constantes importadas de um único módulo.

#### P3-13 · Código morto, imports e dependências sem uso — LOW
- **Arquivo/linhas:**
  - `services/notification_service.py:1-48` nunca é importado.
  - Nenhuma função de `utils/helpers.py:9-108` é usada, e `routes/report_routes.py:7` importa duas delas sem chamá-las.
  - Imports sem uso: `app.py:7` (os, sys, json), `routes/task_routes.py:7` (json, os, sys, time), `routes/user_routes.py:6` (hashlib, json), `routes/report_routes.py:8` (json), `models/task.py:3` (json), `utils/helpers.py:3-7` (os, json, sys, math, hashlib).
  - Dependências sem uso: `requirements.txt:4-6`.
- **Descrição:** camadas inteiras, imports e dependências que nenhum código utiliza.
- **Impacto:** as camadas fantasmas passam uma falsa impressão de arquitetura, e a superfície de dependências fica maior sem necessidade.
- **Justificativa da severidade:** legibilidade e código morto, LOW.
- **Recomendação:** remover ou integrar esse código (por exemplo, injetar o `NotificationService` no `TaskService`), e adotar ruff (regra F401).

#### P3-14 · Código verboso, pouco idiomático e com nomes vagos — LOW
- **Arquivo/linhas:**
  - `if …: return True else: return False`: `models/task.py:40-43`, `46-48`, `models/user.py:35-38`, `utils/helpers.py:21-23`, `53-55`
  - Ifs aninhados: `models/task.py:51-60`, `routes/task_routes.py:30-39`
  - `type(x) == list`: `routes/task_routes.py:141`, `210`
  - Nomes vagos: `t`, `u`, `cat`, `p1`–`p5` (`routes/report_routes.py:24-28`) e `d` (`models/category.py:14`)
  - `updated_at` atribuído à mão (`routes/task_routes.py:215`), apesar do `onupdate` no model (`models/task.py:16`)
  - `print()` como log: `routes/task_routes.py:149, 153, 219, 234`, `routes/user_routes.py:83, 89, 147`
- **Descrição:** construções verbosas ou pouco idiomáticas, nomes de uma letra e uma atribuição que duplica o comportamento do ORM.
- **Impacto:** a leitura fica mais lenta e a manutenção mais propensa a erro.
- **Justificativa da severidade:** legibilidade, LOW.
- **Recomendação:** `return self.role == 'admin'`, `isinstance`, guard clauses, nomes descritivos e o módulo `logging`.

---

### Natureza dos problemas em cada projeto

Os três projetos compartilham algumas categorias de problema: segredos hardcoded, ausência de autenticação, N+1, magic numbers e código morto. Mas a natureza dominante dos problemas é diferente em cada um, e até as categorias em comum aparecem por mecanismos distintos. Por isso a skill não pode depender de um único padrão sintático para detectá-las.

| | Projeto 1 — code-smells-project | Projeto 2 — ecommerce-api-legacy | Projeto 3 — task-manager-api |
|---|---|---|---|
| **Estado da arquitetura** | Monolito em 4 arquivos, com camadas nominais que vazam | Uma God Class, sem camadas | Pastas por camada, mas services e utils mortos e rotas gordas |
| **Natureza dominante** | Acesso a dados inseguro e corrupção de estado | Integridade transacional, dados de pagamento e assincronismo | Autorização e manutenibilidade (duplicação, APIs deprecated, camadas fantasmas) |
| **Problemas exclusivos** | SQL Injection; endpoint que executa SQL arbitrário; conexão global sem rollback; segredo exposto no `/health`; estoque manipulável por quantidade negativa | Cartão em log (PCI); hash caseiro com colisões; queda do processo por erro ignorado; checkout sem transação; cache global com vazamento de memória; banco em memória | Escalonamento de privilégio via `role`; token falso; MD5; APIs deprecated; models com regras que ninguém chama |
| **N+1** | Loops de cursores SQL aninhados | Callbacks aninhados do sqlite3 | Lazy-load e `Query.get` do ORM |
| **Segredos** | `SECRET_KEY` hardcoded e servida por endpoint público | Senha do banco e chave `pk_live_` em módulo de config | `SECRET_KEY` e senha SMTP em um service morto |
| **Credenciais de usuário** | Texto plano | Codificação Base64 truncada | MD5 sem salt |
| **Tratamento de erro** | `except Exception` que devolve a mensagem do banco | `err` ignorado em callbacks (derruba o processo) | `except:` mudo e erros 500 em HTML |

---

## Construção da Skill

A Skill foi especificada com OpenSpec antes de ser escrita. A proposta, as especificações (5 capacidades, 37 requisitos) e o design estão em `openspec/changes/add-refactor-arch-skill/`.

### Estrutura

```
code-smells-project/.claude/skills/refactor-arch/   (copiada para os outros dois projetos)
├── SKILL.md                         # orquestra as 3 fases (139 linhas)
└── references/
    ├── analise-de-projeto.md        # Fase 1: heurísticas de stack, banco, domínio, arquitetura e endpoints
    ├── catalogo-anti-patterns.md    # Fase 2: 21 anti-patterns com sinais, severidade e padrão de correção
    ├── apis-deprecated.md           # Fase 2: APIs obsoletas e equivalentes modernos
    ├── template-relatorio.md        # formato das saídas das 3 fases
    ├── guidelines-mvc.md            # Fase 3: responsabilidades das camadas, config, erros, entry point, contrato HTTP
    └── playbook-refatoracao.md      # Fase 3: 19 padrões de transformação com código antes/depois
```

| Área de conhecimento exigida | Arquivo |
|---|---|
| Análise de projeto | `analise-de-projeto.md` |
| Catálogo de anti-patterns (com detecção de APIs deprecated) | `catalogo-anti-patterns.md` + `apis-deprecated.md` |
| Template de relatório | `template-relatorio.md` |
| Guidelines de arquitetura | `guidelines-mvc.md` |
| Playbook de refatoração | `playbook-refatoracao.md` |

### Decisões de design

- **`SKILL.md` só orquestra:** ele traz as regras gerais, os passos de cada fase e o momento exato de ler cada referência. O conhecimento de domínio fica nas referências, carregadas só na fase que precisa delas. Isso mantém o `SKILL.md` curto (a documentação recomenda menos de 500 linhas) e facilita ajustar uma área sem mexer nas outras.
- **Invocação só manual:** `disable-model-invocation: true` faz a Skill rodar só com `/refactor-arch`, nunca por iniciativa do modelo, porque ela reescreve código.
- **Fases 1 e 2 só leem:** não criam arquivos, não instalam dependências e não iniciam a aplicação. Iniciar a aplicação também conta como escrita, porque dois projetos criam o banco SQLite no boot. A Fase 2 termina a resposta com a pergunta `Prosseguir com a refatoração (Fase 3)? [s/n]`, e só `s`/`sim`/`y`/`yes` inicia a Fase 3.
- **Validação medida, não declarada:** depois da confirmação e **antes** de alterar o código, a Fase 3:
  1. sobe a aplicação original;
  2. gera um script de verificação na linguagem do próprio projeto;
  3. registra status e chaves JSON de cada endpoint do inventário da Fase 1.

  Depois da refatoração, repete as mesmas requisições e compara. Só passam as diferenças declaradas como mudança de segurança.
- **Contrato HTTP preservado:** métodos, caminhos, status e nomes de campos não mudam. As exceções são correções de segurança, todas declaradas no resumo da Fase 3:
  - remover senhas, hashes e segredos das respostas;
  - bloquear com 403 operações sem uso legítimo;
  - recusar entrada insegura;
  - exigir credencial nas operações que um achado CRITICAL aponta;
  - trocar um token previsível por um assinado, com o mesmo nome de campo.
- **Todo CRITICAL é corrigido:** nenhum achado CRITICAL fica como "não corrigido" ou "fora do escopo". Quando a correção depende de identidade, a Skill aplica autenticação mínima só nas rotas apontadas, e só com o que o stack já traz (tabela do PT-08 e PT-19):
  - confere a senha que o cliente já envia;
  - emite um token assinado com a `SECRET_KEY` (`itsdangerous` no Flask, HMAC do `crypto` no Node);
  - em projeto sem login, exige uma `ADMIN_API_KEY` lida do ambiente.

  Cadastro novo, sessão por cookie, OAuth e dependências externas continuam proibidos. Achados HIGH, MEDIUM e LOW podem ficar sem correção, sempre com o motivo.
- **Severidade fixada pelo catálogo:** cada anti-pattern traz a severidade e a justificativa pela escala do enunciado, para que o relatório não varie de execução para execução. A única regra variável é a de God Class: CRITICAL com dados, regras e rotas na mesma unidade; HIGH com duas dessas três.
- **Saída em pt-BR:** os rótulos de severidade continuam em inglês, porque são os nomes da escala.

### Anti-patterns do catálogo

Os anti-patterns foram tirados dos 44 problemas da Análise Manual e generalizados para não depender de nenhum dos três projetos.

| Severidade | Anti-patterns | Por que estão no catálogo |
|---|---|---|
| CRITICAL | AP-01 Configuração sensível fixa no código · AP-02 SQL Injection · AP-03 God Class · AP-04 Dados sensíveis em respostas ou logs · AP-05 Operação perigosa sem proteção · AP-06 Senha em texto puro ou hash fraco | Aparecem nos três projetos com mecanismos diferentes: `SECRET_KEY` servida por endpoint, chave `pk_live_` em módulo de config, hash MD5, Base64 truncado e execução de SQL arbitrário. |
| HIGH | AP-07 Regra de negócio na rota · AP-08 Estado global mutável · AP-09 Acoplamento sem DI · AP-10 Operação sem transação | São as violações de MVC e SOLID que impedem testar e que a Fase 3 precisa desfazer para chegar às camadas. |
| MEDIUM | AP-11 N+1 · AP-12 Validação ausente · AP-13 Erro genérico · AP-14 Duplicação · AP-15 API deprecated · AP-16 Callbacks aninhados · AP-17 `print` como log · AP-18 Responsabilidade no módulo errado | Cobrem performance, padronização e robustez. AP-15 atende ao requisito de APIs deprecated, e AP-16 existe porque o mesmo N+1 aparece como laço SQL, como callback aninhado e como lazy-load do ORM. |
| LOW | AP-19 Magic numbers · AP-20 Nomes ruins e código verboso · AP-21 Código morto | Legibilidade. O AP-20 lembra que campos JSON são contrato e não podem ser renomeados. |

Cada entrada traz sinais concretos com o `grep` correspondente (por exemplo, "query SQL dentro de laço sobre o resultado de outra query"), os casos que **não** são achado, e o padrão PT-xx do playbook que corrige o problema. Os 21 anti-patterns têm pelo menos um padrão de correção, e os 19 padrões têm exemplo antes/depois.

### Como a Skill se mantém independente de tecnologia

- **Detecção por evidência:** as heurísticas são organizadas por tipo de sinal (manifesto, extensões, imports, declaração de rotas, acesso ao banco), com exemplos para Python e JavaScript e uma regra de fallback ("não identificado") para o que não reconhecem.
- **Nenhuma regra cita os projetos-alvo:** uma busca pelos nomes próprios dos três projetos (classes, tabelas, rotas, arquivos e segredos) na pasta da Skill não encontra nada. Os exemplos do playbook usam um domínio neutro (biblioteca), e todos os blocos de código foram conferidos com `ast.parse` e `node --check`.
- **Adaptação à organização existente:** as guidelines mandam aproveitar as camadas que o projeto já tem, manter o ponto de entrada no mesmo caminho e criar só as camadas que faltam. Assim, o mesmo texto trata um monolito plano, uma God Class e um projeto com camadas parciais.
- **Validação na linguagem do projeto:** o script de verificação é escrito na linguagem do projeto, cujo runtime já está instalado, e usa o processo real da aplicação. Ele não depende do cliente de teste de nenhum framework.

### Desafios encontrados

- **Permissões na Fase 3:** a documentação de Skills mostra que `allowed-tools` só vale no turno da invocação. Como a Fase 3 começa no turno da confirmação, as permissões dela vêm da sessão (aprovação interativa ou `--permission-mode`), e o campo não é usado.
- **Porta 5000 ocupada:** no macOS, a porta 5000 é usada pelo AirPlay Receiver, e os dois projetos Flask fixam essa porta no código. A linha de base usa o CLI do framework com outra porta, sem tocar no código original, e a versão refatorada lê a porta do ambiente.
- **Boot cria arquivos:** iniciar a aplicação cria o banco SQLite, o que violaria a regra de não modificar nada antes da confirmação. Por isso a linha de base foi movida para o início da Fase 3.
- **Trocar `datetime.utcnow`:** o equivalente moderno devolve um datetime com fuso, e compará-lo com valores sem fuso lidos do banco gera `TypeError`. O playbook usa uma função `utc_now()` que mantém o mesmo tipo de valor.
- **Exemplos neutros:** as primeiras versões do catálogo copiavam nomes reais dos projetos (`globalCache`, `db_connection`). Eles foram trocados por exemplos neutros, para a Skill não "conhecer as respostas".

**O que as iterações mostraram.** Rodei a Skill em cópias descartáveis dos três projetos, cada uma numa sessão nova do Claude Code em modo não interativo. A mesma versão passou nos três logo na primeira iteração, sem ajustes nas referências. Um script independente da Skill confirmou o resultado: 19/19, 3/3 e 22/22 endpoints coerentes com a linha de base dos originais. Observações:

- **Ordem não determinística no relatório financeiro do projeto 2:** o original devolve os cursos na ordem em que os callbacks terminam. O script de verificação da própria Skill passou a comparar a união das chaves dos itens. A versão refatorada ordena pelo id do curso.
- **Defeito no script gerado pela própria Skill:** no projeto 3, o primeiro script de verificação acusou três divergências falsas (tupla comparada com lista). A regra de até três rodadas de validação permitiu corrigir o script e medir de novo (22/22) sem declarar sucesso antes da hora.
- **Ambiente isolado fora do projeto:** no projeto 3, `git check-ignore -q .venv` não reconhece como ignorado um diretório que ainda não existe, porque o padrão `.venv/` só vale para diretórios. Seguindo a regra do `SKILL.md`, a Skill criou o ambiente no diretório temporário e o apagou no fim. O resultado é correto, só que menos prático para o usuário.
- **Citações dentro da descrição:** algumas citações no texto das descrições do projeto 2 usaram `utils.js:25` sem o prefixo `src/`. Os campos `Arquivo:`, que o template exige, vieram com o caminho completo.
- **Divergências achadas só pelo roteiro independente (execução final):** ao comparar de novo os três refatorados com os originais, dois desvios não declarados apareceram, e os dois foram corrigidos à mão:
  1. No projeto 1, `PUT /produtos/<id>` passou a validar tamanho do nome e categoria, porque a Skill unificou a validação de criação e atualização. O original não checava isso na atualização, então um `PUT` com categoria fora da lista deixou de dar 200. A função de validação ganhou um parâmetro para preservar a diferença.
  2. No projeto 2, as respostas de erro do checkout viraram JSON (`{"error": ...}`), enquanto o original devolvia texto puro. O handler central voltou a enviar texto.

  A causa estava nas referências (as guidelines mandavam trocar texto por JSON, e o playbook não dizia que unificar validação não pode endurecer regras). As duas regras foram corrigidas em `guidelines-mvc.md` e `playbook-refatoracao.md`, e as três cópias da Skill continuam idênticas.
- **Custo:** cerca de US$ 4,60 nas três execuções das Fases 1 e 2 e US$ 14,50 nas três Fases 3, com 4 a 13 minutos por fase.
- **Revisão: CRITICAL que ficavam sem correção.** Na primeira versão, o `SKILL.md` e o playbook proibiam criar autenticação, então dois CRITICAL apontados na Fase 2 continuavam no código refatorado:
  - o token previsível `fake-jwt-token-<id>` do projeto 3;
  - o checkout do projeto 2, que cobrava numa conta existente sem conferir o `pwd`.

  Também ficaram públicas as rotas administrativas e de exclusão do projeto 2 e o `PUT` de papel e status do projeto 3. O que mudou na Skill:
  - **Regra nova:** todo CRITICAL sai da Fase 3 como "Corrigido".
  - **PT-08:** virou uma tabela de decisão (bloquear, conferir a credencial enviada, token assinado ou chave de administração).
  - **PT-19 (novo):** token assinado com `itsdangerous` ou HMAC.
  - **Validação:** chama cada rota protegida sem credencial (espera 401 ou 403) e com credencial (espera a resposta da linha de base).

  A Skill rodou de novo nos três projetos, a partir do código original, com 18/18 CRITICAL corrigidos. Custo: US$ 2,95 nas Fases 1 e 2 e US$ 8,22 nas Fases 3, com 2 a 6 minutos por fase.

## Resultados

Os números abaixo vêm de dois conjuntos de arquivos, ambos da execução mais recente da Skill sobre o código original:
- `reports/audit-project-{1,2,3}.md`: relatórios da Fase 2;
- `reports/refatoracao-project-{1,2,3}.md`: resumos da Fase 3, com a situação de cada achado.

A validação funcional usa um roteiro independente da Skill (`reports/verificacao/roteiro-projeto-N.py`):
- faz uma requisição por endpoint e registra status e nomes de campo;
- roda primeiro nos originais (`baseline-projeto-N.txt`) e depois nos refatorados (`refatorado-projeto-N.txt`), sempre em cópias fora do repositório e com banco recriado;
- chama cada rota protegida duas vezes: sem credencial e com credencial.

### Achados por severidade

| Projeto | Stack detectada | Arquivos | CRITICAL | HIGH | MEDIUM | LOW | Total | APIs deprecated | CRITICAL corrigidos |
|---|---|---|---|---|---|---|---|---|---|
| 1 — code-smells-project | Python + Flask 3.1.1 + SQLite (sqlite3) | 4 | 6 | 5 | 6 | 3 | 20 | nenhuma | 6/6 |
| 2 — ecommerce-api-legacy | JavaScript (Node.js) + Express 4 + SQLite (`:memory:`) | 3 | 6 | 5 | 6 | 3 | 20 | nenhuma | 6/6 |
| 3 — task-manager-api | Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 | 15 | 6 | 3 | 9 | 3 | 21 | 2 (`Query.get`, `datetime.utcnow`) | 6/6 |

### Como cada CRITICAL que dependia de identidade foi resolvido

| Projeto | Achado | Correção (tabela do PT-08) |
|---|---|---|
| 1 | F-05: `POST /admin/query` (SQL livre) e `POST /admin/reset-db` | Sem uso legítimo por HTTP: as rotas respondem 403 sem executar nada. |
| 2 | F-04: `GET /api/admin/financial-report` e `DELETE /api/users/:id` públicos | O projeto não tem login, então as rotas exigem `Authorization: Bearer <ADMIN_API_KEY>`, com comparação em tempo constante. Sem a chave → 401; sem a variável configurada → 403. |
| 2 | F-05: checkout cobra numa conta existente sem conferir o `pwd` | Quando o e-mail já existe, o `pwd` é verificado contra o hash scrypt. Senha ausente ou errada → 401. |
| 3 | F-04: token `fake-jwt-token-<id>` | O token agora é assinado com a `SECRET_KEY` via `itsdangerous.URLSafeTimedSerializer` (que vem com o Flask) e expira em 8 h. O campo `token` mantém o nome, e o token forjado recebe 401. |
| 3 | F-05: papel `admin` no cadastro; `PUT` e `DELETE /users/<id>` de qualquer conta | O cadastro aceita só `role: user` (403 para outro valor). `PUT` e `DELETE` exigem o Bearer token do próprio usuário ou de um admin, e só admin troca `role` ou `active`. |

Os três passam dos mínimos (5 achados, 1 CRITICAL ou HIGH). O projeto 3 é o único com APIs deprecated, e a Skill declarou "nenhuma encontrada" nos outros dois, como a regra manda.

### Estrutura antes e depois

**Projeto 1 — code-smells-project** (4 arquivos de código → 5 pacotes)

```
Antes                       Depois
app.py                      app.py              # create_app + blueprints
controllers.py              config/settings.py  # variáveis de ambiente
database.py                 models/             # database, produto, usuario, pedido (SQL parametrizado)
models.py                   views/              # *_routes.py (blueprints)
                            controllers/        # produto, usuario, pedido, relatorio, sistema
                            errors/handlers.py  # erros centralizados
```

**Projeto 2 — ecommerce-api-legacy** (3 arquivos → camadas)

```
Antes                       Depois
src/AppManager.js (God)     src/app.js          # composição e entry point
src/app.js                  src/config/index.js
src/utils.js                src/models/         # database, user, course, enrollment, payment, auditLog
                            src/views/          # checkout, report, user (rotas)
                            src/controllers/    # auth (ADMIN_API_KEY), checkout, report, user
                            src/errors/index.js # erros e asyncHandler
```

**Projeto 3 — task-manager-api** (já tinha camadas parciais, que foram aproveitadas)

```
Antes                       Depois
app.py (rotas + app)        app.py              # create_app, blueprints, handlers
database.py                 config/settings.py
models/                     models/             # mantido; hash de senha com salt
routes/ (regra de negócio)  routes/             # só roteamento; + category_routes
services/ (morto)          controllers/        # auth (token assinado), task, user, category, report
utils/ (morto)             errors/handlers.py
```

### Mudanças de contrato declaradas (somente segurança)

| Projeto | Mudança |
|---|---|
| 1 | `senha` sai de `GET /usuarios` e `GET /usuarios/<id>`; `secret_key` sai de `GET /health`; `POST /admin/query` e `POST /admin/reset-db` respondem 403 |
| 2 | `GET /api/admin/financial-report` e `DELETE /api/users/:id` exigem `Authorization: Bearer <ADMIN_API_KEY>` (401 sem chave; 403 sem a variável); checkout de e-mail existente com `pwd` ausente ou errado → 401; usuário novo sem `pwd` → 400, em vez de receber a senha padrão; `card` que não é texto → 400; cartão e chave do gateway saem dos logs |
| 3 | `password` sai de `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`; o valor de `token` passa a ser assinado; `POST /users` com `role` diferente de `user` → 403; `PUT` e `DELETE /users/<id>` exigem Bearer token (401 sem token; 403 sem permissão); erros do framework saem em JSON |

### Validação de endpoints

Execução final, feita em cópias novas do original e do refatorado, com banco recriado (`ADMIN_API_KEY` definida no ambiente do projeto 2):

| Projeto | Endpoints | Requisições | Status igual ao original | Diferenças |
|---|---|---|---|---|
| 1 | 19 | 21 | 19/21 | Só as declaradas: `senha` e `secret_key` fora das respostas; `/admin/*` → 403. |
| 2 | 3 | 9 | 6/9 | Só as declaradas: sem `ADMIN_API_KEY` → 401 no relatório e no DELETE; senha errada em conta existente → 401. Com credencial ou com a senha certa, a resposta é igual à do original. |
| 3 | 22 | 29 | 25/29 | Só as declaradas: `password` fora das respostas; `role: admin` no cadastro → 403; `PUT` e `DELETE /users/<id>` sem token → 401 (com o token forjado `fake-jwt-token-1` também → 401). Com o token de admin do seed, a resposta é igual à do original. |

### Checklist de validação

Os itens da Fase 1 e 2 se referem ao relatório de cada projeto. Os da Fase 3 foram conferidos no código e pelo roteiro.

| Item | Projeto 1 | Projeto 2 | Projeto 3 |
|---|---|---|---|
| Linguagem, framework e domínio corretos | ✅ `audit-project-1.md` (cabeçalho) | ✅ `audit-project-2.md` | ✅ `audit-project-3.md` |
| Nº de arquivos condiz (4 / 3 / 15) | ✅ | ✅ | ✅ |
| Relatório segue o template, com arquivo e linhas | ✅ | ✅ | ✅ |
| Ordenado de CRITICAL a LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 achados | ✅ 20 | ✅ 20 | ✅ 21 |
| APIs deprecated | ✅ "nenhuma" declarado | ✅ "nenhuma" declarado | ✅ 2 achados |
| Pausa antes da Fase 3 | ✅ termina com `[s/n]` | ✅ | ✅ |
| Estrutura MVC | ✅ | ✅ | ✅ |
| Configuração fora do código | ✅ `config/settings.py` | ✅ `src/config/index.js` | ✅ `config/settings.py` |
| Models, views/rotas e controllers | ✅ | ✅ | ✅ |
| Erros centralizados | ✅ `errors/handlers.py` | ✅ `src/errors/index.js` | ✅ `errors/handlers.py` |
| Entry point claro | ✅ `app.py` | ✅ `src/app.js` | ✅ `app.py` |
| Aplicação inicia sem erros | ✅ `log-boot-projeto-1.txt` | ✅ `log-boot-projeto-2.txt` | ✅ `log-boot-projeto-3.txt` |
| Endpoints originais respondem | ✅ 19/19 | ✅ 3/3 (com credencial) | ✅ 22/22 (com credencial) |
| Todos os CRITICAL corrigidos | ✅ 6/6 (`refatoracao-project-1.md`) | ✅ 6/6 (`refatoracao-project-2.md`) | ✅ 6/6 (`refatoracao-project-3.md`) |

### Logs das aplicações rodando

Os logs completos estão em `reports/verificacao/log-boot-projeto-N.txt`. Trechos:

```
# Projeto 1 (PORT=5311)
INFO:__main__:Servidor iniciado em http://0.0.0.0:5311
 * Running on http://127.0.0.1:5311
WARNING:controllers.sistema_controller:Operação administrativa bloqueada: query

# Projeto 2 (PORT=3311)
Frankenstein LMS rodando na porta 3311...
Processando pagamento com cartão ****4444       # número mascarado

# Projeto 3 (PORT=5313, depois de python seed.py)
 * Running on http://127.0.0.1:5313
INFO:werkzeug:127.0.0.1 - - "POST /login HTTP/1.1" 200 -
INFO:werkzeug:127.0.0.1 - - "POST /users HTTP/1.1" 403 -     # role admin recusado
INFO:werkzeug:127.0.0.1 - - "PUT /users/1 HTTP/1.1" 401 -    # sem token
```

### Observações sobre o comportamento da Skill em cada stack

- **Projeto 1 (monolito plano em Flask):** é onde a Skill mais construiu: criou todas as camadas, trocou a concatenação de SQL por consultas parametrizadas e migra para hash, no boot, as senhas em texto puro de um `loja.db` antigo. As duas rotas `/admin` caíram na primeira linha do PT-08, porque SQL livre e reset em massa não têm uso legítimo por HTTP: elas respondem 403. O relatório tinha sugerido chave de administração, e a Fase 3 corrigiu a escolha seguindo a ordem da tabela.
- **Projeto 2 (Node.js, God Class com callbacks):** a Skill converteu os callbacks aninhados em `async/await` com transação e mascarou o cartão no log. Como o projeto não tem login:
  - as rotas administrativas usam a `ADMIN_API_KEY`;
  - o checkout passou a conferir o `pwd` contra o hash scrypt quando o e-mail já existe.
- **Projeto 3 (camadas parciais, ORM):** a Skill reconheceu `models/` e `routes/`, aproveitou os dois e removeu `services/` e `utils/` por serem código morto. Também:
  - reportou e corrigiu as duas APIs deprecated;
  - trocou o MD5 por `werkzeug.security`;
  - aproveitou o login que já existia para emitir um token assinado com `itsdangerous`, que agora protege `PUT` e `DELETE /users/<id>`.

  Um banco criado antes da refatoração precisa ser recriado com `python seed.py`, porque os hashes MD5 antigos não são migrados. A Skill marcou como "Não corrigido" um achado MEDIUM (F-11, transformar 500 em 400), porque isso mudaria o contrato. É o tipo de exceção que a regra ainda permite fora dos CRITICAL.
- **Independência de tecnologia:** a mesma pasta da Skill foi usada nos três projetos, e `diff -r` entre as três cópias não mostra diferença.

## Como Executar

### Pré-requisitos

- [Claude Code](https://claude.com/claude-code) instalado e autenticado (`claude --version`).
- Python 3.10 ou superior para os projetos 1 e 3, Node.js 18 ou superior para o projeto 2.
- Uma cópia limpa de cada projeto, de preferência num repositório Git, para poder comparar a refatoração com `git diff`.

### Executar a Skill

A Skill fica em `<projeto>/.claude/skills/refactor-arch/` (a mesma pasta nos três projetos). Dentro de cada projeto, abra o Claude Code e digite o comando:

```bash
# Projeto 1
cd code-smells-project && claude
> /refactor-arch

# Projeto 2
cd ecommerce-api-legacy && claude
> /refactor-arch

# Projeto 3
cd task-manager-api && claude
> /refactor-arch
```

Para salvar a saída da Fase 2, copie o relatório de cada execução para `reports/audit-project-{1,2,3}.md`. As Fases 1 e 2 só leem o código. Ao final da Fase 2, a Skill pergunta `Prosseguir com a refatoração (Fase 3)? [s/n]`: responda `s` para refatorar.

### Variáveis de ambiente das aplicações refatoradas

| Variável | Projetos | Padrão | Uso |
|---|---|---|---|
| `PORT` | 1, 2, 3 | 5000 (Flask), 3000 (Node) | porta do servidor |
| `HOST` | 1, 3 | `0.0.0.0` | endereço de bind |
| `DEBUG` | 1, 3 | `false` | modo debug do Flask |
| `SECRET_KEY` | 1, 3 | gerada a cada boot | Chave da aplicação. No projeto 3 assina os tokens de login, que deixam de valer quando o processo reinicia sem a variável. |
| `TOKEN_MAX_AGE_SECONDS` | 3 | `28800` (8 h) | validade do token de login |
| `ADMIN_API_KEY` | 2 | nenhum | chave exigida em `Authorization: Bearer` no relatório financeiro e na exclusão de usuário; sem ela, essas rotas respondem 403 |
| `DATABASE_PATH` | 1 | `loja.db` | arquivo SQLite |
| `DATABASE_URL` | 3 | `sqlite:///tasks.db` | URI do banco |
| `DB_FILE` | 2 | `:memory:` | arquivo SQLite |
| `LOG_LEVEL` | 1 | `INFO` | nível de log |

### Subir as aplicações

```bash
# Projeto 1
cd code-smells-project && pip install -r requirements.txt && PORT=5000 python app.py

# Projeto 2
cd ecommerce-api-legacy && npm install && ADMIN_API_KEY=<chave> PORT=3000 npm start

# Projeto 3
cd task-manager-api && pip install -r requirements.txt && python seed.py && PORT=5000 python app.py

# Projeto 3: token para PUT/DELETE /users/<id> (admin do seed)
curl -s -X POST localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email":"joao@email.com","password":"1234"}'     # devolve {"token": ...}
curl -X DELETE localhost:5000/users/2 -H "Authorization: Bearer <token>"
```

No macOS, a porta 5000 costuma estar ocupada pelo AirPlay Receiver: use `PORT=5001` ou outra porta livre.

### Validar que a refatoração funcionou

1. **Boot:** `curl http://localhost:<porta>/health` (projetos 1 e 3) ou `curl -X POST http://localhost:3000/api/checkout -H 'Content-Type: application/json' -d '{}'` (projeto 2, deve responder 400).
2. **Endpoints:** rode o roteiro independente contra o original e contra o refatorado e compare:

   ```bash
   python reports/verificacao/roteiro-projeto-1.py http://127.0.0.1:<porta> > refatorado.txt
   diff reports/verificacao/baseline-projeto-1.txt refatorado.txt
   ```

   As únicas diferenças aceitáveis são as da tabela "Mudanças de contrato declaradas". O roteiro precisa do pacote `requests` e de banco recriado a cada execução. No projeto 2, rode o roteiro e a aplicação com a mesma `ADMIN_API_KEY` no ambiente. No projeto 3, o roteiro faz login com o admin do seed e usa o token nas rotas protegidas.
3. **Skill idêntica nos três projetos:** `diff -r code-smells-project/.claude/skills/refactor-arch ecommerce-api-legacy/.claude/skills/refactor-arch` (sem saída).
