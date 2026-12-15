# Templates de saída

As três fases imprimem blocos neste formato, em pt-BR. Os rótulos de severidade (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) ficam em inglês porque são os nomes da escala. Substitua tudo que está entre `<...>`.

## Fase 1 — Resumo da análise

```
================================
FASE 1: ANÁLISE DO PROJETO
================================
Linguagem:     <linguagem> (<n> arquivos-fonte)
Framework:     <framework> <versão declarada>
Dependências:  <demais dependências de execução, separadas por vírgula>
Banco:         <banco> via <driver direto | ORM <nome>> — <arquivo ou :memory:>
Tabelas:       <tabelas, ou "não declaradas no código">
Domínio:       <domínio em uma linha> (<entidades principais>)
Arquitetura:   <classificação> — <uma frase sobre o que cada parte realmente faz>
Camadas:       <camadas existentes e se são usadas, ou "nenhuma">
Arquivos:      <n> arquivos-fonte analisados | <linhas> linhas
Execução:      <comando(s) de execução> (porta <p>, <fixa no código | via ambiente>)
Endpoints:     <total>
  <MÉTODO> <caminho>
  ...
================================
```

## Fase 2 — Relatório de auditoria

````
================================
RELATÓRIO DE AUDITORIA DE ARQUITETURA
================================
Projeto: <nome do diretório do projeto>
Stack:   <linguagem> + <framework> + <banco>
Arquivos: <n> analisados | ~<linhas> linhas de código

## Resumo
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>
APIs deprecated: <n encontradas (F-xx, ...) | nenhuma encontrada>

## Achados

### [F-01] [CRITICAL] <Nome do anti-pattern> — <foco específico>
Anti-pattern: <AP-xx> | Correção: <PT-xx>
Arquivo: <caminho/relativo.ext>:<início>-<fim>
         <caminho/outro.ext>:<linha>
Descrição: <o que o código faz de errado, citando o trecho>
Impacto: <consequência concreta: o que um atacante, usuário ou mantenedor sofre>
Recomendação: <o que fazer, em termos do padrão de correção>

### [F-02] [HIGH] ...

================================
Total: <n> achados
================================

Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]
````

### Regras do relatório

1. **Ordem:** todos os CRITICAL, depois HIGH, depois MEDIUM, depois LOW. Dentro da mesma severidade, siga a ordem do catálogo (AP-01, AP-02, ...). Numere `F-01`, `F-02`, ... já na ordem final.
2. **Localização exata:** caminho relativo à raiz do projeto, `arquivo:linha` ou `arquivo:início-fim`, com uma linha por arquivo quando houver mais de um. Antes de imprimir, releia cada intervalo (`sed -n '<início>,<fim>p' <arquivo>` ou a ferramenta de leitura) e confirme que ele contém o código descrito.
3. **Campos obrigatórios:** nome, severidade, anti-pattern, correção, arquivo(s) com linhas, descrição, impacto e recomendação. Nenhum campo vazio.
4. **Contagens coerentes:** a soma do resumo é igual ao total, e o total é igual ao número de blocos `### [F-..]`.
5. **APIs deprecated:** sempre presentes no resumo, mesmo com "nenhuma encontrada".
6. **Sem modificações:** o relatório só é impresso. Não grave arquivo nenhum.
7. **Última linha:** exatamente `Fase 2 concluída. Prosseguir com a refatoração (Fase 3)? [s/n]`. Encerre a resposta logo depois dela.

## Fase 3 — Resumo da refatoração

````
================================
FASE 3: REFATORAÇÃO CONCLUÍDA
================================
## Nova estrutura do projeto
<árvore de diretórios depois da refatoração, sem dependências nem bancos>

## Validação
  <✓ | ✗> Aplicação inicia sem erros (<comando usado>, porta <p>)
  <✓ | ✗> Endpoints originais: <aprovados>/<total> coerentes com a linha de base
  <✓ | ✗> Nenhum segredo literal no código
  <✓ | ✗> Achados CRITICAL corrigidos: <corrigidos>/<total>
  <✓ | ✗> Rotas protegidas: <n> recusam sem credencial e respondem como a linha de base com credencial
  <se houver falha: endpoint ou erro envolvido e o que foi tentado>

## Mudanças de contrato declaradas
| Endpoint | O que mudou | Achado |
|---|---|---|
| <MÉTODO /caminho> | <campo removido / passa a responder 403 / exige `Authorization: Bearer` (401 sem credencial) / ...> | F-xx |
<ou "Nenhuma">

## Situação dos achados
| Achado | Severidade | Situação | Como |
|---|---|---|---|
| F-01 <nome> | CRITICAL | Corrigido | PT-xx: <resumo da mudança> |
| F-10 <nome> | MEDIUM | Não corrigido | <motivo, ex.: paginação mudaria o contrato> |

## Configuração
| Variável de ambiente | Uso | Padrão |
|---|---|---|
| <PORT> | <porta HTTP> | <5000> |
| <SECRET_KEY> | <chave de sessão> | <gerada aleatoriamente no boot> |
================================
````

### Regras do resumo da Fase 3

1. Todos os achados do relatório aparecem em "Situação dos achados", sem exceção.
2. "Corrigido" só vale quando o código mudou e a validação passou. "Não corrigido" sempre traz o motivo e **nunca** se aplica a um achado CRITICAL.
3. A linha de endpoints mostra o número real medido pela validação. Nunca escreva ✓ sem ter executado.
4. Se a validação falhar depois das tentativas de correção, o título continua "FASE 3: REFATORAÇÃO CONCLUÍDA", mas a seção "Validação" mostra ✗ e o motivo. Não declare sucesso.
