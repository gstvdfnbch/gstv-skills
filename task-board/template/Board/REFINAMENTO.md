# Guia de refinamento

> Documento vivo. Diz **o que precisa estar definido** para uma tarefa sair de
> "Em refinamento" e ir para "Pronta para desenvolver". Cresce a cada tarefa
> refinada: quando aparecer um tipo de pergunta novo, ele entra aqui.
> As regras do projeto ficam no `CLAUDE.md` (fonte da verdade); este guia só
> lembra quais delas conferir. Aparece no botão "📘 Guia" do board.

## Como funciona

1. **Backlog → Em refinamento**: o usuário escolhe a tarefa. `refinement: em-andamento`.
2. **O Claude prepara**: lê a tarefa, as regras do projeto ligadas a ela e o
   código atual; escreve o que já dá para afirmar e monta as **Perguntas em
   aberto**, cada uma com 2–4 opções, prós e contras e uma recomendação.
3. **O usuário decide** (no chat). Cada decisão vira linha em "Decisões e
   regras" e sai das perguntas. Decisão que muda regra do projeto vira
   proposta de mudança no `CLAUDE.md` (perguntar antes).
4. **Técnica** por último: arquivos, tipos, lógica pura + testes, como testar.
5. **Pronta** quando o checklist está completo e não há pergunta em aberto →
   `refinement: pronto` → `build.py move T-NNN pronta`.
6. **Aprendizado**: o que a tarefa ensinou sobre o processo entra em
   "Aprendizados" no fim deste guia.

## Checklist geral (toda tarefa)

- [ ] Objetivo em 1–3 frases, do ponto de vista do usuário (ou do projeto).
- [ ] Escopo: o que **entra** e o que **fica de fora** (vira outra tarefa).
- [ ] Plataformas / telas / estados onde vale e onde não vale.
- [ ] Textos novos para o usuário listados (e traduções, se o projeto tem).
- [ ] Como testar (preview, teste automatizado, passo a passo).
- [ ] Critérios de aceite verificáveis.
- [ ] Nenhuma pergunta em aberto.

## Checklists por tipo (pelas tags)

### `ui` · telas, painéis, botões
- [ ] Onde fica e **como se chega** nela.
- [ ] Componentes existentes reaproveitados ou novo.
- [ ] Tamanhos de tela e orientações; área segura.
- [ ] Animações (aparecer/sumir) e "Reduzir movimento".
- [ ] Acessibilidade: rótulos, área mínima de toque.
- [ ] Rascunho/imagem de referência na tarefa (`images/<ID>/`), quando ajudar.

### `bug` / `type: correcao`
- [ ] **Primeiro: testar de novo na build atual** (pode já ter sido corrigido).
- [ ] Como reproduzir e o que deveria acontecer.
- [ ] Desde quando (commit/feature suspeita).
- [ ] Teste automatizado que pega o bug, quando possível.

### `estudo` / `type: estudo`
- [ ] Pergunta que o estudo responde e o que ele decide.
- [ ] Entregável (documento) e limite.
- [ ] Implementação só como protótipo; no fim, gera tarefas novas no backlog.
- [ ] Restrições do usuário (ex.: só soluções grátis) e tabela comparando as opções.

### `performance`
- [ ] O que cresce e quanto; medição antes × depois; plano B.

## Aprendizados

- AAAA-MM-DD (T-NNN): o que a tarefa ensinou sobre o processo.
