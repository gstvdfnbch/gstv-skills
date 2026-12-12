#!/usr/bin/env python3
"""Board de tarefas (skill task-board).

Cada tarefa é um arquivo Markdown em Board/tasks/<ID>.md com um cabeçalho
(front matter) e as seções na ordem: Objetivo → Ideia → Decisões e regras →
Técnica → Critérios de aceite → Histórico.

Uso:
  python3 Board/build.py                 # gera Board/data.js (a página lê ele)
  python3 Board/build.py new "Título" --type feature [--tags a,b] [--priority media] [--status backlog]
  python3 Board/build.py move T-001 fila # muda o status (e a data de atualização)
  python3 Board/build.py fix T-001 "o que foi ajustado"  # registra um ajuste pedido no teste (retrabalho)
  python3 Board/build.py list            # lista as tarefas no terminal
  python3 Board/build.py snapshot        # gera snapshot.html (uma página só, com dados e imagens)
"""
from __future__ import annotations

import datetime as _dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = ROOT / "tasks"
OUT = ROOT / "data.js"
TEMPLATE = TASKS / "_TEMPLATE.md"
CONFIG = ROOT / "board.json"  # nome do projeto, fuso e colunas (opcional)

# Colunas padrão. Para mudar (renomear, adicionar, cores), edite board.json, não aqui.
DEFAULT_STATUSES = {
    "ideias": "Ideias",
    "backlog": "Backlog",
    "refinamento": "Em refinamento",
    "pronta": "Pronta para desenvolver",
    "fila": "Fila de desenvolvimento",
    "testar": "Pronta para testar",
    "concluida": "Concluída",
    "descartada": "Descartada",
}


def load_config() -> dict:
    if CONFIG.exists():
        try:
            return json.loads(CONFIG.read_text(encoding="utf-8"))
        except ValueError as e:  # pragma: no cover
            print(f"  ⚠ board.json inválido: {e}")
    return {}


CFG = load_config()
PROJECT = CFG.get("project") or ROOT.parent.name
STATUSES = {k: (v["label"] if isinstance(v, dict) else v) for k, v in (CFG.get("statuses") or DEFAULT_STATUSES).items()}
COLORS = {k: v["color"] for k, v in (CFG.get("statuses") or {}).items() if isinstance(v, dict) and v.get("color")}
PRIORITIES = ["alta", "media", "baixa"]
# Tipo da tarefa (métricas: o que está sendo implementado × corrigido).
TYPES = {
    "feature": "Feature (nova)",
    "correcao": "Correção (bug)",
    "melhoria": "Melhoria",
    "estudo": "Estudo",
    "ferramenta": "Ferramenta",
}
FIX_MARK = "ajuste do teste"  # linha do Histórico gravada por `fix` (retrabalho depois de ir para testar)
REFINEMENTS = ["nao-iniciado", "em-andamento", "pronto"]
REQUIRED_SECTIONS = ["Objetivo", "Ideia"]


try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo(CFG.get("timezone", "America/Sao_Paulo"))  # datas no horário do usuário (a VM do Claude roda em UTC)
except Exception:  # pragma: no cover
    _TZ = None


def _now() -> _dt.datetime:
    return _dt.datetime.now(_TZ) if _TZ else _dt.datetime.now()


def today() -> str:
    return _now().date().isoformat()


def stamp() -> str:
    """Data e hora para o Histórico: 2026-12-01 14:32."""
    return _now().strftime("%Y-%m-%d %H:%M")


def history_lines(body: str):
    m = re.search(r"^##\s+Histórico\s*$(.*?)(?=^##\s|\Z)", body, re.M | re.S)
    if not m:
        return []
    out = []
    for line in m.group(1).splitlines():
        h = re.match(r"^-\s*(\d{4}-\d{2}-\d{2})(?:\s+(\d{2}:\d{2}))?:\s*(.+)$", line.strip())
        if h:
            out.append((h.group(1), h.group(2) or "", h.group(3)))
    return out


def parse_history(body: str):
    """Movimentos entre colunas e ajustes do teste, tirados do Histórico (para as métricas)."""
    labels = {v.lower(): k for k, v in STATUSES.items()}
    moves, fixes = [], []
    for date, time, text in history_lines(body):
        t = re.match(r"^(.+?)\s*→\s*(.+?)(?:\s*\(.*\))?\.?$", text)
        if t and t.group(1).lower() in labels and t.group(2).lower() in labels:
            moves.append({"date": date, "time": time, "from": labels[t.group(1).lower()], "to": labels[t.group(2).lower()]})
        elif text.lower().startswith(FIX_MARK):
            fixes.append({"date": date, "time": time, "text": text[len(FIX_MARK):].lstrip(" —-:")})
    return moves, fixes


# ---------- front matter ----------
def parse_value(raw: str):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        return [v.strip().strip("'\"") for v in inner.split(",") if v.strip()] if inner else []
    if re.fullmatch(r"-?\d+(\.\d+)?", raw):
        return float(raw) if "." in raw else int(raw)
    return raw.strip("'\"")


def parse_task(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: falta o cabeçalho entre '---'")
    meta: dict = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        key, _, val = line.partition(":")
        meta[key.strip()] = parse_value(val)
    return meta, m.group(2)


def dump_meta(meta: dict) -> str:
    order = ["id", "title", "status", "priority", "type", "refinement", "tags", "order", "created", "updated"]
    keys = order + [k for k in meta if k not in order]
    lines = []
    for k in keys:
        if k not in meta:
            continue
        v = meta[k]
        if isinstance(v, list):
            v = "[" + ", ".join(v) + "]"
        lines.append(f"{k}: {v}")
    return "---\n" + "\n".join(lines) + "\n---\n"


def task_files():
    return sorted(p for p in TASKS.glob("*.md") if not p.name.startswith("_"))


# ---------- build ----------
def build() -> int:
    tasks, problems = [], []
    seen = set()
    for path in task_files():
        try:
            meta, body = parse_task(path)
        except ValueError as e:
            problems.append(str(e))
            continue
        tid = str(meta.get("id") or path.stem)
        if tid in seen:
            problems.append(f"{path.name}: id repetido {tid}")
        seen.add(tid)
        status = meta.get("status", "backlog")
        if status not in STATUSES:
            problems.append(f"{tid}: status inválido '{status}' (use {', '.join(STATUSES)})")
        prio = meta.get("priority", "media")
        if prio not in PRIORITIES:
            problems.append(f"{tid}: prioridade inválida '{prio}'")
        ttype = meta.get("type", "")
        if ttype not in TYPES:
            problems.append(f"{tid}: tipo {'ausente' if not ttype else 'inválido ' + repr(ttype)} (use type: {' | '.join(TYPES)})")
        ref = meta.get("refinement", "nao-iniciado")
        if ref not in REFINEMENTS:
            problems.append(f"{tid}: refinamento inválido '{ref}'")
        headings = re.findall(r"^##\s+(.+?)\s*$", body, re.M)
        for sec in REQUIRED_SECTIONS:
            if sec not in headings:
                problems.append(f"{tid}: falta a seção '## {sec}'")
        tags = meta.get("tags", [])
        if isinstance(tags, str):
            tags = [tags] if tags else []
        images = re.findall(r"!\[[^\]]*\]\(([^)\s]+)", body)
        for img in images:
            if not img.startswith("http") and not (ROOT / img).exists():
                problems.append(f"{tid}: imagem não encontrada '{img}'")
        moves, fixes = parse_history(body)
        done = ""
        if status == "concluida":
            done = next((mv["date"] for mv in reversed(moves) if mv["to"] == "concluida"), str(meta.get("updated", "")))
        tasks.append({
            "id": tid,
            "title": str(meta.get("title", tid)),
            "status": status,
            "priority": prio,
            "type": ttype if ttype in TYPES else "",
            "refinement": ref,
            "tags": [str(t).lower() for t in tags],
            "order": meta.get("order"),
            "created": str(meta.get("created", "")),
            "updated": str(meta.get("updated", "")),
            "done": done,
            "moves": moves,
            "fixes": fixes,
            "file": f"tasks/{path.name}",
            "images": images,
            "body": body.strip(),
        })
    data = {
        "generated": _now().strftime("%Y-%m-%d %H:%M"),
        "project": PROJECT,
        "statuses": STATUSES,
        "colors": COLORS,
        "types": TYPES,
        "guide": (ROOT / "REFINAMENTO.md").read_text(encoding="utf-8") if (ROOT / "REFINAMENTO.md").exists() else "",
        "tasks": tasks,
    }
    OUT.write_text(
        "// Gerado por Board/build.py — não editar à mão.\n"
        "window.BOARD = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    counts = {s: sum(t["status"] == s for t in tasks) for s in STATUSES}
    print(f"data.js gerado: {len(tasks)} tarefas · " + " · ".join(f"{STATUSES[s]} {n}" for s, n in counts.items()))
    for p in problems:
        print("  ⚠ " + p)
    return 1 if problems else 0


# ---------- comandos ----------
def next_id() -> str:
    nums = [int(m.group(1)) for p in TASKS.glob("T-*.md") if (m := re.match(r"T-(\d+)", p.stem))]
    return f"T-{(max(nums) + 1 if nums else 1):03d}"


def cmd_new(args: list[str]) -> int:
    if not args:
        print('uso: build.py new "Título" --type <' + "|".join(TYPES) + '> [--tags a,b] [--priority media] [--status backlog]')
        return 2
    title, opts = args[0], {}
    it = iter(args[1:])
    for a in it:
        if a.startswith("--"):
            opts[a[2:]] = next(it, "")
    ttype = opts.get("type", "")
    if ttype not in TYPES:
        print(f"falta --type ({' | '.join(TYPES)})")
        return 2
    tid = next_id()
    meta = {
        "id": tid,
        "title": title,
        "status": opts.get("status", "backlog"),
        "priority": opts.get("priority", "media"),
        "type": ttype,
        "refinement": "nao-iniciado",
        "tags": [t.strip().lower() for t in opts.get("tags", "").split(",") if t.strip()],
        "created": today(),
        "updated": today(),
    }
    _, body = parse_task(TEMPLATE)
    body = body.replace("2026-01-01", today())
    (TASKS / f"{tid}.md").write_text(dump_meta(meta) + body, encoding="utf-8")
    print(f"criada {tid}: {title}")
    return build()


def cmd_move(args: list[str]) -> int:
    if len(args) != 2 or args[1] not in STATUSES:
        print(f"uso: build.py move T-001 <{'|'.join(STATUSES)}>")
        return 2
    old = move_task(args[0], args[1])
    print(f"{args[0]}: {old} → {args[1]}")
    return build()


def move_task(tid: str, status: str, order: int | None = None) -> str:
    """Muda o status (registrando no Histórico) e/ou a ordem na coluna. Devolve o status antigo."""
    if status not in STATUSES:
        raise ValueError(f"status inválido: {status}")
    path = TASKS / f"{tid}.md"
    meta, body = parse_task(path)
    old = meta.get("status")
    changed = False
    if old != status:
        meta["status"] = status
        log = f"- {stamp()}: {STATUSES.get(old, old)} → {STATUSES[status]}"
        if "## Histórico" in body:
            body = body.rstrip() + "\n" + log + "\n"
        else:
            body = body.rstrip() + "\n\n## Histórico\n\n" + log + "\n"
        changed = True
    if order is not None and meta.get("order") != order:
        meta["order"] = order
        changed = True
    if changed:
        if old != status:
            meta["updated"] = today()
        path.write_text(dump_meta(meta) + body, encoding="utf-8")
    return old


def cmd_fix(args: list[str]) -> int:
    """Registra um ajuste pedido no teste (uma rodada de retrabalho)."""
    if len(args) != 2:
        print('uso: build.py fix T-001 "o que foi ajustado"')
        return 2
    tid, text = args
    path = TASKS / f"{tid}.md"
    meta, body = parse_task(path)
    log = f"- {stamp()}: {FIX_MARK} — {text.strip()}"
    if "## Histórico" in body:
        body = body.rstrip() + "\n" + log + "\n"
    else:
        body = body.rstrip() + "\n\n## Histórico\n\n" + log + "\n"
    meta["updated"] = today()
    path.write_text(dump_meta(meta) + body, encoding="utf-8")
    n = len(parse_history(body)[1])
    print(f"{tid}: ajuste do teste registrado ({n}º)")
    return build()


def cmd_list() -> int:
    for s, label in STATUSES.items():
        items = [(parse_task(p)[0], p) for p in task_files()]
        items = [m for m, _ in items if m.get("status") == s]
        print(f"\n{label} ({len(items)})")
        for m in items:
            print(f"  {m.get('id')}  [{m.get('priority')}] {m.get('title')}  {m.get('tags')}")
    return 0


def cmd_snapshot() -> int:
    import base64, mimetypes
    build()
    data = OUT.read_text(encoding="utf-8")

    def inline(m):
        p = ROOT / m.group(1)
        if not p.exists():
            return m.group(1)
        mime = mimetypes.guess_type(p.name)[0] or "image/png"
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

    data = re.sub(r"(images/[^\"\)\s]+\.(?:png|jpe?g|gif|webp))", inline, data)
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    html = html.replace('<script src="data.js"></script>', "<script>window.BOARD_READONLY = true;\n" + data + "</script>")
    (ROOT / "snapshot.html").write_text(html, encoding="utf-8")
    print("snapshot.html gerado")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(build())
    cmd = {"new": lambda: cmd_new(a[1:]), "move": lambda: cmd_move(a[1:]), "fix": lambda: cmd_fix(a[1:]), "list": cmd_list, "build": build, "snapshot": cmd_snapshot}
    if a[0] not in cmd:
        print(__doc__)
        sys.exit(2)
    sys.exit(cmd[a[0]]())
