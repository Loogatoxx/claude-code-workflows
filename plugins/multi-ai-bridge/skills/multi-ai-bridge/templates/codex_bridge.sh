#!/usr/bin/env bash
# Pont Claude -> Codex, via `codex exec` en mode non interactif.
#
# Usage :
#   ./scripts/codex_bridge.sh write  <modèle> <effort> tasks/T01_xxx.md
#   ./scripts/codex_bridge.sh review <modèle> <effort> tasks/T01_xxx.md [sortie.md]
#   (alias français acceptés : ecrire / relire)
#
# - write  : Codex travaille directement dans le dépôt (sandbox workspace-write, sans réseau), mais
#            UNIQUEMENT sur les fichiers listés dans la section « ## Allowed files » de la fiche.
#            Claude relit ensuite le `git diff` et lance les tests. Git sert de filet de sécurité.
# - review : Codex lit le dépôt sans rien modifier (sandbox read-only) ; sa revue est écrite dans
#            tasks/reviews/<fiche>.md.
#
# Garde-fou : en mode write, l'arbre de travail doit être propre (rien de non indexé), pour que le
# diff relu par Claude contienne exactement le travail de Codex. Astuce : ce que Claude a relu et
# validé, il l'indexe (`git add`) ; le travail suivant de Codex = `git diff` + fichiers non suivis.
# Après coup, le script vérifie que Codex n'a touché que les fichiers autorisés (code 3 sinon).
#
# Variables : CODEX_BIN (binaire), CODEX_TIMEOUT (secondes, défaut 1500), CODEX_FORCE=1 (ignorer
# le garde-fou), TASKS_DIR (dossier des fiches, défaut tasks).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TASKS_DIR="${TASKS_DIR:-tasks}"
DELAI="${CODEX_TIMEOUT:-1500}"

# Le binaire : variable explicite, sinon celui du PATH, sinon celui livré avec l'app ChatGPT (macOS).
CODEX_APP="/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
CODEX_BIN="${CODEX_BIN:-$(command -v codex 2>/dev/null || echo "$CODEX_APP")}"

MODE="${1:-}"
MODELE="${2:-}"
EFFORT="${3:-}"
FICHE="${4:-}"
SORTIE="${5:-}"

erreur() {
  echo "codex_bridge: $*" >&2
  exit 2
}

case "$MODE" in
  write | ecrire) MODE="write" ;;
  review | relire) MODE="review" ;;
  *) erreur "mode expected: write | review" ;;
esac
[ -x "$CODEX_BIN" ] || erreur "Codex binary not found: $CODEX_BIN (install the Codex CLI or set CODEX_BIN)"
# Jamais de modèle implicite : on veut savoir exactement qui a produit quoi, et à quel coût.
[ -n "$MODELE" ] || erreur "model is required — never rely on an implicit default"
case "$EFFORT" in low | medium | high | xhigh | max | ultra) ;; *) erreur "effort expected: low|medium|high|xhigh|max|ultra" ;; esac
[ -f "$FICHE" ] || erreur "task brief not found: $FICHE"
grep -qE "^## (Allowed files|Fichiers autorisés)" "$FICHE" || erreur "the brief needs an « ## Allowed files » section"

# Le modèle doit exister dans le catalogue Codex de la machine (évite une faute de frappe silencieuse).
# Si le catalogue est illisible (ancienne version du CLI), on prévient sans bloquer.
CATALOGUE="$("$CODEX_BIN" debug models 2>/dev/null || true)"
if [ -n "$CATALOGUE" ]; then
  case "$CATALOGUE" in
    *"\"slug\":\"$MODELE\""* | *"\"slug\": \"$MODELE\""*) ;;
    *) erreur "unknown model: $MODELE (list them with: \"$CODEX_BIN\" debug models)" ;;
  esac
else
  echo "codex_bridge: warning — could not read the model catalogue, model name not checked" >&2
fi

# Chemins modifiés et non relus : non indexés, ou non suivis. On ignore les journaux et les fiches.
chemins_non_relus() {
  git -C "$ROOT" status --porcelain --untracked-files=all 2>/dev/null |
    grep -vE '^[MADRC] ' |
    cut -c4- |
    sed 's/^"//; s/"$//; s/.* -> //' |
    grep -vE "^(\.codex-log/|$TASKS_DIR/)" || true
}

if [ "$MODE" = "write" ] && [ "${CODEX_FORCE:-0}" != "1" ]; then
  if [ -n "$(chemins_non_relus)" ]; then
    erreur "the working tree has unreviewed changes — stage (git add) or commit them first, or set CODEX_FORCE=1:
$(chemins_non_relus | sed 's/^/  /')"
  fi
fi

mkdir -p "$ROOT/.codex-log" "$ROOT/$TASKS_DIR/reviews"
NOM="$(basename "$FICHE" .md)"
HORO="$(date +%Y%m%d-%H%M%S)"
JOURNAL="$ROOT/.codex-log/$HORO-$MODE-$NOM.log"

if [ "$MODE" = "write" ]; then
  SANDBOX="workspace-write"
  SORTIE="${SORTIE:-$ROOT/.codex-log/$HORO-$NOM.last-message.md}"
  PREAMBULE="DELEGATED TASK (Codex, called by Claude Code through scripts/codex_bridge.sh). Read AGENTS.md, then the brief below. Create or modify ONLY the files listed under « Allowed files ». If you need another file, stop and say so. Do not call any MCP server, do not commit. End with: the list of files created or modified, what is left to wire up, and any deviation from the brief."
else
  SANDBOX="read-only"
  SORTIE="${SORTIE:-$ROOT/$TASKS_DIR/reviews/$NOM.md}"
  PREAMBULE="REVIEW MODE (Codex, called by Claude Code through scripts/codex_bridge.sh). You change NOTHING. Read AGENTS.md, then only the files the brief cites. Rank each finding by severity (Critical, High, Medium, Low) with file:line, a concrete failure scenario and a proposed fix. Report only what you verified in the code."
fi

PROMPT="$PREAMBULE

$(cat "$FICHE")"

echo "codex_bridge: $MODE | $MODELE | effort $EFFORT | sandbox $SANDBOX"
echo "codex_bridge: log $JOURNAL"

# perl sert de minuteur portable (macOS n'a pas `timeout`).
# `</dev/null` est indispensable : sans lui, `codex exec` attend indéfiniment des données sur stdin.
perl -e 'alarm shift; exec @ARGV' "$DELAI" \
  "$CODEX_BIN" exec \
  -m "$MODELE" \
  -c "model_reasoning_effort=\"$EFFORT\"" \
  -s "$SANDBOX" \
  -C "$ROOT" \
  --ephemeral \
  --color never \
  -o "$SORTIE" \
  "$PROMPT" </dev/null >"$JOURNAL" 2>&1 || {
  code=$?
  echo "codex_bridge: FAILED (exit $code, 142 = timeout). End of log:" >&2
  tail -n 15 "$JOURNAL" >&2
  exit "$code"
}

echo "codex_bridge: done. Last message: $SORTIE"
grep -E "^tokens used" -A1 "$JOURNAL" | tr '\n' ' ' && echo

# Contrôle du périmètre : tout fichier touché par Codex doit figurer dans « Allowed files ».
# On extrait les chemins de la section (puces séparées par « · » ou « , », chemin = premier mot).
if [ "$MODE" = "write" ]; then
  AUTORISES="$(awk '/^## (Allowed files|Fichiers autorisés)/{f=1;next} /^## /{f=0} f' "$FICHE" |
    grep -E '^[[:space:]]*[-*]' | sed 's/^[[:space:]]*[-*][[:space:]]*//' | tr '·,' '\n\n' |
    sed 's/^[[:space:]]*//' | awk '{print $1}' | tr -d '`' | grep -v '^$' || true)"
  HORS=""
  while IFS= read -r chemin; do
    [ -z "$chemin" ] && continue
    ok=0
    while IFS= read -r a; do
      [ -z "$a" ] && continue
      case "$a" in */) case "$chemin" in "$a"*) ok=1 ;; esac ;; *) [ "$chemin" = "$a" ] && ok=1 ;; esac
    done <<<"$AUTORISES"
    [ "$ok" = 1 ] || HORS="$HORS
  $chemin"
  done <<<"$(chemins_non_relus)"
  if [ -n "$HORS" ]; then
    echo "codex_bridge: SCOPE WARNING — files changed outside « Allowed files »:$HORS" >&2
    exit 3
  fi
  echo "codex_bridge: scope OK — only allowed files were touched"
fi
