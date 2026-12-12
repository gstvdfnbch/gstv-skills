#!/bin/bash
# Dois cliques: gera o data.js a partir dos .md e abre o board (só leitura) no navegador.
cd "$(dirname "$0")" || exit 1
/usr/bin/python3 build.py >/dev/null 2>&1 || true
open index.html
