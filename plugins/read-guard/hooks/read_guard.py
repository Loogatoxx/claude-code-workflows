#!/usr/bin/env python3
"""Hook PreToolUse : empêche Claude de lire un très gros fichier d'un seul coup.

Pourquoi : tout ce que Claude lit reste dans le contexte et est relu à CHAQUE appel suivant.
Lire 3 000 lignes pour en modifier 10 coûte ces 3 000 lignes des dizaines de fois.
Le hook bloque (code 2) la lecture complète d'un gros fichier et explique comment faire
mieux : grep, puis lecture ciblée avec offset/limit, ou un sous-agent.

Échappatoire : si Claude a vraiment besoin de tout, il relance Read avec offset et limit
explicites — le hook laisse alors passer.

Réglages (variables d'environnement) : READ_GUARD_MAX_LINES (défaut 1000),
READ_GUARD_MAX_KB (défaut 120).
"""
from __future__ import annotations

import json
import os
import sys

MAX_LIGNES = int(os.environ.get("READ_GUARD_MAX_LINES", "1000"))
MAX_KO = int(os.environ.get("READ_GUARD_MAX_KB", "120"))
# Images, PDF et notebooks sont traités autrement par l'outil Read : on ne s'en mêle pas.
IGNORES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".pdf", ".ipynb"}


def main() -> int:
    try:
        donnees = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if donnees.get("tool_name") != "Read":
        return 0
    entree = donnees.get("tool_input") or {}
    if entree.get("offset") is not None or entree.get("limit") is not None:
        return 0
    chemin = entree.get("file_path") or ""
    if os.path.splitext(chemin)[1].lower() in IGNORES or not os.path.isfile(chemin):
        return 0

    taille = os.path.getsize(chemin)
    with open(chemin, "rb") as fh:
        lignes = sum(bloc.count(b"\n") for bloc in iter(lambda: fh.read(1 << 20), b""))
    if lignes <= MAX_LIGNES and taille <= MAX_KO * 1024:
        return 0

    print(
        f"read-guard: {os.path.basename(chemin)} is large ({lignes} lines, {taille // 1024} KB). "
        "Reading it whole would sit in the context for the rest of the session.\n"
        "Instead: grep -n for what you need and Read only that range with offset/limit, use tail for logs, "
        "jq for JSON, or delegate the question to a subagent that returns a short summary.\n"
        "If you really need the whole file, call Read again with offset and limit set explicitly.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # un bug du hook ne doit jamais empêcher de lire un fichier
        print(f"read-guard: internal error, read not checked: {exc}", file=sys.stderr)
        sys.exit(0)
