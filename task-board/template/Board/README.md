# Board de tarefas

Controle de tarefas e ideias do projeto. Cada tarefa é um arquivo Markdown;
um script gera o `data.js` e uma página HTML mostra o board (só leitura).

- **Abrir**: dois cliques em `Board/Abrir board.command` (gera o `data.js` e
  abre o `index.html`). Na página, **R** recarrega e **M** abre as métricas.
- **Sem servidor, só leitura**: para mudar uma tarefa, peça ao Claude ou use o
  `build.py`. Depois de mexer em qualquer `.md`, rode `python3 Board/build.py`.
- Nome do projeto, fuso e colunas ficam no `board.json`.

## Colunas (`status`)

| status | coluna | para quê |
|---|---|---|
| `ideias` | Ideias | ideias ainda sem compromisso (descrição simples) |
| `backlog` | Backlog | registradas, sem prioridade |
| `refinamento` | Em refinamento | decisões, regras e técnica sendo fechadas |
| `pronta` | Pronta para desenvolver | refinamento pronto, aguardando a fila |
| `fila` | Fila de desenvolvimento | em desenvolvimento / próximas |
| `testar` | Pronta para testar | implementada, aguardando o teste do usuário |
| `concluida` | Concluída | testada e aprovada |
| `descartada` | Descartada | recolhida por padrão |

Colunas a mais (ex.: "Conteúdo", "Notificações") entram no `board.json`, com
`label` e `color`, na ordem em que devem aparecer.

## Tarefa

Um arquivo `tasks/T-NNN.md` (modelo: `tasks/_TEMPLATE.md`):

```
---
id: T-001
title: Título curto
status: backlog            # uma das colunas do board.json
priority: media            # alta | media | baixa
type: feature              # feature | correcao | melhoria | estudo | ferramenta (obrigatório)
refinement: nao-iniciado   # nao-iniciado | em-andamento | pronto
tags: [ui, mac]            # livres, minúsculas, sem espaço (use -)
order: 1                   # opcional: posição na coluna (menor primeiro)
created: 2026-01-01
updated: 2026-01-01
---
```

Seções, sempre nesta ordem: **Objetivo** (obrigatória) → **Ideia**
(obrigatória) → **Decisões e regras** → **Perguntas em aberto** → **Técnica**
→ **Critérios de aceite** → **Histórico**.

Imagens em `images/<ID>/`, no texto com `![descrição](images/T-001/arquivo.png)`;
a primeira vira a miniatura do card.

## Comandos

```
python3 Board/build.py                                    # gera data.js e avisa problemas
python3 Board/build.py new "Título" --type feature --tags ui,mac --priority alta
python3 Board/build.py move T-001 fila                    # muda a coluna e grava no Histórico (data e hora)
python3 Board/build.py fix T-001 "o que foi ajustado"     # registra um ajuste pedido no teste (retrabalho)
python3 Board/build.py list                               # resumo no terminal
python3 Board/build.py snapshot                           # snapshot.html (página única, com imagens embutidas)
```

## Métricas (botão "📊 Métricas" ou tecla M)

Saem dos `.md`: tarefas por tag (empilhadas por tipo), concluídas por dia,
retrabalho no teste, dias de criada até concluída. Para os números ficarem
certos: toda tarefa tem `type:`; mudança de coluna **sempre** pelo
`build.py move`; cada rodada de correção no teste com `build.py fix`.
