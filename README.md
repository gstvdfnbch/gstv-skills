# gstv-skills

Skills do Claude do Gustavo. Cada pasta é uma skill: um `SKILL.md` (instruções
que o Claude lê) e, quando precisa, scripts e templates prontos, para o Claude
não gastar tokens refazendo o que já existe.

## Skills

| Skill | O que faz |
|---|---|
| [`task-board`](task-board/SKILL.md) | Board de tarefas em Markdown + página HTML (só leitura): colunas, refinamento com perguntas e recomendações, métricas de retrabalho e fluxo de git com um worktree por tarefa. Vem com o template completo e um script que instala o board em qualquer projeto. Nasceu no projeto gstvWorld. |

## Como usar

- **Claude Code**: copie a pasta da skill para `~/.claude/skills/` (todas os
  projetos) ou `<projeto>/.claude/skills/` (só um projeto).
- **claude.ai**: compacte a pasta da skill (com o `SKILL.md` dentro) em `.zip`
  e envie na página de skills.

Depois é só pedir em linguagem natural ("instala o board neste projeto",
"cria uma tarefa…", "move a T-003 para testar", "refina a T-002").

## Estrutura de uma skill

```
<nome-da-skill>/
  SKILL.md        # frontmatter (name, description) + instruções
  scripts/        # scripts que o Claude roda (opcional)
  template/       # arquivos copiados para o projeto (opcional)
```
