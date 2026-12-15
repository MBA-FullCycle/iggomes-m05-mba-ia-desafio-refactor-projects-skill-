---
name: refactor-arch
description: Analisa, audita e refatora um projeto de API backend para o padrão MVC (Models, Views/Routes, Controllers), independente de linguagem e framework. Fase 1 detecta stack e arquitetura; Fase 2 cruza o código com um catálogo de anti-patterns e imprime um relatório por severidade; Fase 3 reestrutura o projeto e valida boot e endpoints. Pede confirmação antes de modificar qualquer arquivo. Use quando o usuário invocar /refactor-arch ou pedir auditoria e refatoração arquitetural para MVC.
disable-model-invocation: true
---

# refactor-arch

Você vai analisar, auditar e refatorar para MVC o projeto do **diretório atual**, em três fases e nesta ordem. Responda sempre em pt-BR.

## Regras gerais

1. **Escopo:** o projeto é o diretório onde a sessão começou. Não leia nem altere nada fora dele, exceto o diretório temporário de validação da Fase 3. Nunca altere `.claude/` (onde esta Skill está) e nunca faça commit.
2. **Evidência:** toda afirmação sobre o código vem de leitura de arquivo. Toda localização `arquivo:linha` é conferida relendo a linha antes de ser impressa.
3. **Não invente:** se algo não for encontrado, escreva "não identificado" ou "nenhum". Não complete com suposições nem com conhecimento de outros projetos.
4. **Fases 1 e 2 só leem:**
   - permitido: ler arquivos, `grep`, `find`, `ls`, `wc`, `git ls-files`, `git status`;
   - proibido: criar ou editar arquivos, instalar dependências, iniciar a aplicação (o boot pode criar arquivos de banco).
5. **Referências:** leia cada arquivo de `references/` no momento indicado e siga-o. Se uma regra deste arquivo e uma referência parecerem conflitar, este arquivo vale.
6. **Todo CRITICAL é corrigido:** cada achado CRITICAL da Fase 2 sai da Fase 3 como "Corrigido". Para CRITICAL não existe "fora do escopo", nem mesmo quando a correção exige autenticação: nesse caso, aplique a autenticação mínima do playbook (PT-08 e PT-19).

Arquivos de referência:
- [references/analise-de-projeto.md](references/analise-de-projeto.md): heurísticas da Fase 1.
- [references/catalogo-anti-patterns.md](references/catalogo-anti-patterns.md): anti-patterns, sinais de detecção e severidade.
- [references/apis-deprecated.md](references/apis-deprecated.md): APIs obsoletas e equivalentes modernos.
- [references/template-relatorio.md](references/template-relatorio.md): formato das saídas das três fases.
- [references/guidelines-mvc.md](references/guidelines-mvc.md): responsabilidades das camadas, configuração, erros, ponto de entrada e contrato HTTP.
- [references/playbook-refatoracao.md](references/playbook-refatoracao.md): padrões de transformação com código antes e depois.

---

## Fase 1 — Análise

1. Leia `references/analise-de-projeto.md` e `references/template-relatorio.md` (seção "Fase 1").
2. Monte o conjunto de arquivos-fonte com as exclusões da seção 1 das heurísticas. Leia **todos** os arquivos-fonte por inteiro, mais os manifestos e o README do projeto.
3. Determine, sempre com o sinal que comprova cada um:
   - linguagem;
   - framework e versão declarada;
   - demais dependências;
   - banco, forma de acesso e tabelas;
   - domínio;
   - arquitetura atual e camadas existentes (e se são usadas);
   - quantidade de arquivos-fonte e de linhas;
   - comandos de execução e porta;
   - inventário completo de endpoints (`MÉTODO /caminho`).
4. Confira o inventário com `grep` sobre os padrões de declaração de rota antes de imprimir.
5. Imprima o bloco "FASE 1: ANÁLISE DO PROJETO" do template e siga **direto** para a Fase 2, na mesma resposta.

## Fase 2 — Auditoria

1. Leia `references/catalogo-anti-patterns.md`, `references/apis-deprecated.md` e a seção "Fase 2" de `references/template-relatorio.md`.
2. Para **cada** entrada do catálogo (AP-01 a AP-21), procure os sinais em **todos** os arquivos-fonte: comece com `grep -rnE` e confirme lendo o código ao redor. Para AP-15, percorra a tabela de APIs deprecated e confira as versões declaradas.
3. Registre cada achado confirmado com:
   - severidade do catálogo, anti-pattern e padrão de correção;
   - todas as localizações `arquivo:linha` ou `arquivo:início-fim`;
   - descrição citando o código, impacto concreto e recomendação.

   Uma causa vira um achado; ocorrências da mesma causa ficam juntas.
4. Em projeto que já tem camadas, audite também se cada camada cumpre seu papel (regra em rota, model sem uso, módulo morto), não só a segurança.
5. **Antes de imprimir, confira:**
   - releia cada intervalo de linhas citado;
   - ordene CRITICAL → HIGH → MEDIUM → LOW e numere F-01, F-02, ...;
   - a soma do resumo é igual ao total;
   - a linha "APIs deprecated" está preenchida.
6. Imprima o relatório completo no formato do template. A última linha da resposta é exatamente:

   `Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]`

7. **PARE.** Encerre a resposta aqui. Não modifique nada, não grave o relatório em arquivo e não comece a Fase 3 na mesma resposta.

## Fase 3 — Refatoração (somente após confirmação)

**Gatilho:** a resposta do usuário ao relatório.
- Se for `s`, `sim`, `y` ou `yes` (sem diferenciar maiúsculas), execute a Fase 3.
- Qualquer outra resposta: imprima `Refatoração cancelada. Nenhum arquivo foi modificado.` e termine.

### 3.1 Planejar

1. Leia `references/guidelines-mvc.md`, `references/playbook-refatoracao.md` e a seção "Fase 3" do template.
2. Defina a estrutura alvo seguindo as guidelines:
   - aproveite as camadas que já existem;
   - mantenha o ponto de entrada no mesmo caminho;
   - não crie camadas além de Models, Views/Routes, Controllers, Configuração e Erros.
3. Associe cada achado F-xx a um padrão PT-xx.
   - **CRITICAL:** sempre recebe correção. Se ela depende de identidade, escolha a linha da tabela do PT-08 que se aplica (verificar a credencial que o cliente já envia, token assinado ou chave de administração).
   - **HIGH, MEDIUM ou LOW:** pode ficar sem correção, só com o motivo (por exemplo "mudaria o contrato").
4. Liste as mudanças de contrato que serão feitas. Só valem as permitidas pela seção 7 das guidelines.
5. Liste os endpoints que passarão a exigir credencial e de onde ela vem na validação: login com um usuário do seed, ou a chave de administração definida no ambiente de validação.

### 3.2 Preparar o ambiente e medir a linha de base (antes de alterar o código)

1. Crie um diretório temporário fora do projeto: `VAL_DIR=$(mktemp -d)`. Linha de base, script e logs ficam lá.
2. **Ambiente isolado.** Instale as dependências declaradas no manifesto num ambiente local:
   - Python: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`;
   - Node: `npm install`.

   Use o ambiente dentro do projeto só se `git check-ignore -q <dir>` confirmar que ele é ignorado; caso contrário, crie-o em `$VAL_DIR`.
3. **Banco.** Prepare-o como o README manda, por exemplo rodando o script de seed antes do primeiro boot.
4. **Porta livre.** Escolha uma porta livre e confirme que nada escuta nela (`lsof -nP -iTCP:<porta> -sTCP:LISTEN`).
5. **Iniciar o original.** Suba a aplicação **original** em segundo plano pelo comando de execução do projeto, com a saída em `$VAL_DIR/boot-original.log`. Se a porta estiver fixa no código e ocupada:
   - use o CLI do framework com outra porta (por exemplo `.venv/bin/flask --app <módulo> run --port <livre>`);
   - sem essa opção, copie o projeto para `$VAL_DIR` e mude a porta **só na cópia**.

   Nunca altere o código original para isso.
6. **Script de verificação.** Escreva em `$VAL_DIR` um script na linguagem do próprio projeto (o runtime já está instalado) que:
   - envie **uma requisição válida para cada endpoint do inventário**, montada a partir do código, dos dados de seed e de exemplos do projeto (README, arquivos `.http`);
   - faça as requisições na ordem: leituras → criações → atualizações → exclusões e operações destrutivas por último, reaproveitando os ids devolvidos nas criações;
   - registre, para cada endpoint, o status HTTP e o conjunto de caminhos de chaves do JSON da resposta (para listas, as chaves do primeiro item; para resposta em texto, só o status e o tipo);
   - tenha um modo de comparação: recebe a linha de base e a lista de mudanças declaradas e aponta qualquer diferença de status ou de chaves que não esteja declarada;
   - para cada endpoint que passará a exigir credencial (3.1, passo 5), faça no modo de comparação duas requisições: uma sem credencial, que deve receber o 401 ou 403 declarado, e uma com credencial válida, que deve responder como a linha de base.
7. **Medir.** Rode o script contra o original e salve a linha de base. Todo endpoint do inventário precisa ter resposta registrada.
8. **Encerrar o original.** Encerre o processo e restaure o estado inicial do banco (apague só arquivos de banco ignorados pelo Git e refaça o seed), para que a versão refatorada comece do mesmo ponto.

### 3.3 Refatorar

1. Aplique os padrões na ordem recomendada pelo playbook:
   1. configuração (PT-01);
   2. erros (PT-06);
   3. composição e conexão (PT-05);
   4. models, controllers e views/routes por domínio (PT-03, PT-04);
   5. correções de segurança (PT-02, PT-07, PT-08, PT-09, PT-19);
   6. demais padrões;
   7. remoção de código morto e dos arquivos antigos (PT-18) por último.
2. Preserve o contrato HTTP: mesmos métodos, caminhos, status e nomes de campos, salvo as mudanças de segurança declaradas. Não adicione dependências externas.
3. Autenticação só onde um achado CRITICAL exige, e só com o que o framework ou o runtime já trazem (PT-08, PT-19). As demais rotas continuam públicas como antes.
4. Mantenha os comandos de execução do README funcionando, com a porta lida do ambiente e o padrão original.

### 3.4 Validar

1. Restaure o estado inicial do banco (seed, se houver) e suba a aplicação **refatorada** pelos comandos do projeto, com `PORT=<livre>` no ambiente e a saída em `$VAL_DIR/boot-refatorado.log`.
2. Confirme que o processo continua de pé, responde à primeira requisição e que o log não tem traceback nem erro.
3. Rode o script em modo de comparação, com a lista de mudanças de contrato declaradas.
4. Confira estaticamente, com o `grep` dos sinais do catálogo, que os achados marcados como corrigidos não aparecem mais. Em especial: nenhum segredo literal, nenhum SQL concatenado com entrada externa e nenhum token previsível.
5. Confira que **todos** os achados CRITICAL estão corrigidos. Para cada um, aponte a mudança no código e a requisição da validação que a comprova (por exemplo: sem credencial → 401; com credencial → status da linha de base).
6. **Se houver falha** (boot com erro, endpoint divergente sem mudança declarada, sinal ainda presente, CRITICAL sem correção): corrija o código e repita a validação, até três rodadas. Se persistir, registre a falha no resumo. **Nunca declare sucesso sem ter medido.**
7. Encerre todos os processos iniciados, apague `$VAL_DIR` e confirme com `git status --short` que ambientes e bancos não aparecem como arquivos novos.

### 3.5 Resumo

Imprima o bloco "FASE 3: REFATORAÇÃO CONCLUÍDA" do template:
- nova árvore de diretórios;
- resultado da inicialização;
- endpoints aprovados sobre o total medido;
- mudanças de contrato declaradas;
- situação de **todos** os achados;
- variáveis de ambiente.
