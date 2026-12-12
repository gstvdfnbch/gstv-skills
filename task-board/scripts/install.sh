#!/bin/bash
# Instala o board de tarefas num projeto.
# Uso: install.sh <pasta-do-projeto> ["Nome do projeto"]
# Cria <pasta>/Board a partir do template (nunca sobrescreve um Board existente),
# grava o nome no board.json e gera o data.js.
set -e
DEST="${1:?uso: install.sh <pasta-do-projeto> [\"Nome do projeto\"]}"
NAME="${2:-$(basename "$(cd "$DEST" && pwd)")}"
SRC="$(cd "$(dirname "$0")/../template/Board" && pwd)"
if [ -e "$DEST/Board" ]; then
  echo "Já existe $DEST/Board — nada foi copiado." >&2
  exit 1
fi
mkdir -p "$DEST/Board"
cp -R "$SRC/." "$DEST/Board/"
chmod +x "$DEST/Board/Abrir board.command" "$DEST/Board/build.py"
python3 - "$DEST/Board/board.json" "$NAME" <<'PY'
import json, sys
p, name = sys.argv[1], sys.argv[2]
cfg = json.load(open(p, encoding="utf-8"))
cfg["project"] = name
json.dump(cfg, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
python3 "$DEST/Board/build.py"
echo "Board instalado em $DEST/Board (projeto: $NAME)."
