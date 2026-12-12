---
name: task-board
description: Board de tarefas em Markdown + página HTML (só leitura) com colunas, refinamento, métricas e fluxo de git por tarefa. Use para instalar o board num projeto, criar/mover/refinar/testar tarefas ou mexer no template do board.
---

# Board de tarefas

Sistema de tarefas usado no gstvWorld, sem as categorias do jogo. Cada tarefa é
um `.md` em `Board/tasks/`; o `build.py` gera o `data.js` e o `index.html` mostra
o board (colunas, filtros, detalhe da tarefa, guia de refinamento e métricas).
Tudo pronto em `template/Board/` — **não reescreva nem releia o template para
entender o formato: este arquivo já explica tudo.**

## Instalar num projeto

```bash
bash <skill>/scripts/install.sh <pasta-do-projeto> "Nome do Projeto"
```

Cria `<projeto>/Board/` (nunca sobrescreve um existente) com:

| Arquivo | Papel |
|---|---|
| `build.py` | gera `data.js` e tem os comandos `new`, `move`, `fix`, `list`, `snapshot` |
| `index.html` | a página do board (lê `data.js`; nada de servidor) |
| `Abrir board.command` | dois cliques no Mac: build + abre a página |
| `board.json` | nome do projeto, fuso (`America/Sao_Paulo`) e colunas (`label`, `color`) |
| `README.md` | explicação curta para quem abre o repositório |
| `REFINAMENTO.md` | guia de refinamento (aparece no botão "📘 Guia") — documento vivo |
| `tasks/_TEMPLATE.md` | modelo de tarefa |
| `images/<ID>/` | imagens das tarefas |

Depois de instalar, proponha ao usuário um bloco no `CLAUDE.md` do projeto
resumindo as regras abaixo (perguntando antes, se o projeto pede isso).

## Colunas (padrão)

`ideias` → `backlog` → `refinamento` → `pronta` → `fila` → `testar` → `concluida`
(e `descartada`, recolhida). Colunas a mais entram no `board.json` (chave em
minúsculas sem acento, `label`, `color`), na ordem de exibição. Nunca crie
colunas só no HTML: o `build.py` valida o `status` pelas colunas do `board.json`.

## Formato da tarefa

Cabeçalho: `id`, `title`, `status`, `priority` (alta | media | baixa), `type`
(feature | correcao | melhoria | estudo | ferramenta — **obrigatório**, usado nas
métricas), `refinement` (nao-iniciado | em-andamento | pronto), `tags` (livres,
minúsculas, `-` no lugar de espaço), `order` (opcional), `created`, `updated`.

Seções, sempre nesta ordem: **Objetivo** e **Ideia** (obrigatórias) →
**Decisões e regras** (UI · Comportamento · Regras pode/não pode ·
Compatibilidade com o projeto) → **Perguntas em aberto** (some quando tudo
está decidido) → **Técnica** → **Critérios de aceite** → **Histórico**
(`- AAAA-MM-DD HH:MM: o que mudou`).

## Operações (pedido do usuário → o que fazer)

| Pedido | Ação |
|---|---|
| "cria tarefa …" | `python3 Board/build.py new "Título" --type <tipo> --tags a,b [--priority alta] [--status ideias]`, depois preencher Objetivo e Ideia no `.md` |
| "move T-003 para …" | `python3 Board/build.py move T-003 <status>` — **sempre** pelo comando (grava "A → B" com data e hora no Histórico; as métricas dependem disso) |
| correção pedida no teste de uma tarefa em `testar` | `python3 Board/build.py fix T-003 "o que"` — uma chamada por rodada de ajuste |
| "adiciona esta imagem na T-004" | salvar em `Board/images/T-004/`, referenciar `![…](images/T-004/x.png)` no texto |
| editar texto de uma tarefa | editar o `.md` direto, atualizar `updated:` e uma linha no Histórico |
| qualquer mudança em `.md` | rodar `python3 Board/build.py` e conferir os avisos (⚠) |
| "publica o board" / mandar para alguém | `python3 Board/build.py snapshot` → `snapshot.html` (uma página só, imagens embutidas) |

Nunca edite `data.js` à mão. Datas sempre no fuso do `board.json` (a máquina
do Claude roda em UTC; o `build.py` já converte).

**Commit do board**: no gstvWorld, mudanças só em `Board/` eram commitadas na
hora, na branch de integração, sem perguntar. Pergunte ao usuário se o projeto
novo segue a mesma regra e registre no `CLAUDE.md`.

## Refinamento

1. Usuário escolhe a tarefa → `move … refinamento`, `refinement: em-andamento`.
2. Claude lê a tarefa, as regras do projeto (`CLAUDE.md`) e o código; escreve o
   que já dá para afirmar e monta **Perguntas em aberto**: cada uma com 2–4
   opções, prós e contras e **uma recomendação**.
3. Usuário decide no chat → cada decisão vira linha em "Decisões e regras" e
   sai das perguntas. Decisão que muda regra do projeto vira proposta de
   mudança no `CLAUDE.md`.
4. Técnica por último (arquivos, tipos, lógica pura + testes, como testar).
5. Checklist do `REFINAMENTO.md` completo e nenhuma pergunta → `refinement:
   pronto` → `move … pronta`. A tarefa entra na `fila` quando o usuário decidir.
6. O que a tarefa ensinou sobre o processo vira linha em "Aprendizados" do
   `REFINAMENTO.md`. Tipo de pergunta novo vira item de checklist lá.

### Como o usuário gosta de refinar (aprendido no gstvWorld)

- Perguntar pelo **efeito que ele vê**, não pelo detalhe de implementação.
- Mostrar **rascunho / tela atual** em perguntas de UI; sem isso vem "não entendi".
- Quando a recomendação parece complicada, ele escolhe o simples: ofereça.
- Uma decisão que abre outra frente → **tarefa nova** (registrar "→ T-NNN") em
  vez de decidir dentro da atual.
- Ele pode responder em texto livre e mudar a pergunta: seguir o que escreveu.
- Pedidos às vezes chegam por voz com nomes trocados: achar a coisa no código e
  confirmar na primeira pergunta, mostrando o que existe.
- Bug: primeiro reproduzir na build atual. Bug intermitente: ele prefere um
  **detector** (só observa e avisa) antes de corrigir no escuro.
- Nunca perguntar em qual versão/build uma correção entra.
- Tirar algo que o usuário final vê para uma área de debug: sempre confirmar.
- Antes de propor refazer arte/asset, medir o que existe (às vezes basta trocar uma cor).

## Execução (git por tarefa)

1. Tarefa na `fila` → worktree próprio a partir da branch-base do projeto
   (ex.: `dev`): `git worktree add build/T-NNN-<slug> -b feature/T-NNN-<slug> <base>`
   (a pasta `build/` no `.gitignore`). Nunca trabalhar no checkout de quem roda
   o projeto nem trocar a branch dele.
2. Implementar no worktree e anotar no Histórico.
3. Pronta para teste → commit na branch (perguntar antes) → `move … testar`.
4. **"OK para testar"** do usuário → juntar a branch na base
   (`git merge --no-ff`, no checkout da base) e anotar o commit do merge no
   Histórico; o usuário testa já na base.
5. Problema no teste → `build.py fix`, corrigir no worktree, commit, juntar de novo.
6. "Está ok" → `move … concluida` e `git worktree remove build/T-NNN-<slug>`
   (a branch fica).

## Personalizar

- Nome, fuso, colunas e cores: `board.json`.
- Tipos e prioridades: `TYPES` e `PRIORITIES` no `build.py` (e os filtros no
  `index.html`, se mudar prioridades).
- Seções da tarefa: `tasks/_TEMPLATE.md` e `SECTIONS` no `index.html` (navegação
  do detalhe). As obrigatórias: `REQUIRED_SECTIONS` no `build.py`.
- Checklists de refinamento do projeto: `REFINAMENTO.md` (é aqui que entram as
  regras específicas, como entraram as do jogo no gstvWorld).

## Página (o que ela faz)

Colunas com contagem e recolher (salvo no navegador), cards com tags,
prioridade, tipo, refinamento e miniatura; busca, filtros por tag, prioridade e
refinamento (tags e tarefa aberta no hash da URL); detalhe da tarefa com
navegação pelas seções e lightbox de imagens; botão "📘 Guia" (REFINAMENTO.md);
"📊 Métricas" (M): por tag × tipo, concluídas por dia, retrabalho no teste,
dias até concluir. Teclas: R recarrega, M métricas, Esc fecha. Tema claro/escuro
automático.
