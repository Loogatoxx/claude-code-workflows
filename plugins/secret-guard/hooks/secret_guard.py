#!/usr/bin/env python3
"""Hook PreToolUse : bloque un `git commit` si les changements contiennent un secret.

Claude Code envoie sur l'entrée standard un JSON décrivant l'appel d'outil. Si c'est une
commande Bash qui lance `git commit`, on inspecte ce qui va être commité :
  - les noms de fichiers interdits (.env, clés de signature, local.properties, binaires…) ;
  - les lignes ajoutées qui ressemblent à une clé d'API ou à une clé privée.
Code de sortie 2 = l'appel est bloqué et le message d'erreur est renvoyé à Claude.

Pourquoi un hook plutôt qu'une consigne dans CLAUDE.md : une consigne peut être oubliée,
un hook est exécuté par le harnais à chaque fois, sans exception.

Exceptions : un fichier `.secret-guard-ignore` à la racine du dépôt (un motif glob par
ligne), ou un commentaire `secret-guard: allow` sur la ligne concernée.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import shlex
import subprocess
import sys

# Noms de fichiers qui ne doivent jamais être commités (comparés au nom de base).
NOMS_INTERDITS = [
    ".env", ".env.*", "*.jks", "*.keystore", "*.p12", "*.pfx", "*.pem", "*.key",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", "local.properties", ".netrc",
    "credentials.json", "service-account*.json", "*.apk", "*.aab", "*.ipa",
]
# Modèles d'exemple qu'on a le droit de commiter.
NOMS_PERMIS = [".env.example", ".env.sample", ".env.template", ".env.dist", "*.pub"]

# Motifs de secrets dans le contenu. Le nom sert au message ; la valeur n'est jamais affichée en entier.
MOTIFS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}")),
    ("OpenAI API key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{20,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    ("Stripe live key", re.compile(r"\b[sr]k_live_[0-9a-zA-Z]{20,}")),
    ("hard-coded secret", re.compile(
        r"(?i)\b(?:api[_-]?key|secret(?:[_-]?key)?|access[_-]?token|auth[_-]?token|password|passwd)\b"
        r"\s*[:=]\s*['\"]([^'\"\s]{12,})['\"]")),
]
# Valeurs factices fréquentes : on ne bloque pas pour elles.
FACTICES = re.compile(r"(?i)(x{4,}|<[^>]*>|your[_-]|example|changeme|placeholder|dummy|\$\{|\{\{)")


def git(repo: str, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, errors="replace")
    return r.returncode, r.stdout


def segments(commande: str) -> list[list[str]]:
    """Découpe une ligne de commande en sous-commandes (&&, ||, ;, |, retour à la ligne)."""
    morceaux = re.split(r"&&|\|\||;|\||\n", commande)
    res = []
    for m in morceaux:
        try:
            res.append(shlex.split(m))
        except ValueError:
            res.append(m.split())
    return [s for s in res if s]


def analyser_commande(commande: str, cwd: str):
    """Renvoie (dossier du dépôt, mode) si la commande lance un git commit, sinon None.
    mode = "staged" (index seul) ou "worktree" (commit -a, ou git add dans la même commande)."""
    dossier, vu_add = cwd, False
    for toks in segments(commande):
        if toks[0] == "cd" and len(toks) > 1:
            dossier = os.path.join(dossier, os.path.expanduser(toks[1]))
            continue
        if "git" not in toks:
            continue
        i = toks.index("git") + 1
        repo = dossier
        while i < len(toks) and toks[i].startswith("-"):
            if toks[i] in ("-C", "-c") and i + 1 < len(toks):
                if toks[i] == "-C":
                    repo = os.path.join(repo, os.path.expanduser(toks[i + 1]))
                i += 2
            else:
                i += 1
        if i >= len(toks):
            continue
        sous = toks[i]
        if sous == "add":
            vu_add = True
        elif sous == "commit":
            mode = "worktree" if vu_add else "staged"
            j = i + 1
            while j < len(toks):
                t = toks[j]
                if t in ("-m", "-F", "-C", "-c", "--message", "--file", "--author", "--date"):
                    j += 2
                    continue
                if t == "--all" or re.fullmatch(r"-[A-Za-z]*a[A-Za-z]*", t):
                    mode = "worktree"
                j += 1
            return repo, mode
    return None


def lignes_ajoutees(diff: str):
    """Parcourt un diff unifié (-U0) et produit (fichier, numéro de ligne, texte) pour chaque ajout."""
    fichier, num = None, 0
    for ligne in diff.splitlines():
        if ligne.startswith("+++ "):
            fichier = ligne[6:] if ligne.startswith("+++ b/") else None
        elif ligne.startswith("@@"):
            m = re.search(r"\+(\d+)", ligne)
            num = int(m.group(1)) if m else 0
        elif ligne.startswith("+") and fichier:
            yield fichier, num, ligne[1:]
            num += 1


def masquer(valeur: str) -> str:
    return valeur[:4] + "…" if len(valeur) > 4 else "…"


def main() -> int:
    try:
        donnees = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    if donnees.get("tool_name") != "Bash":
        return 0
    commande = (donnees.get("tool_input") or {}).get("command", "")
    if "commit" not in commande:
        return 0
    cible = analyser_commande(commande, donnees.get("cwd") or os.getcwd())
    if not cible:
        return 0
    repo, mode = cible
    code, racine = git(repo, "rev-parse", "--show-toplevel")
    if code != 0:
        return 0
    racine = racine.strip()

    # Ce qui va être commité : l'index seul, ou aussi l'arbre de travail (commit -a, git add avant).
    a_head = git(racine, "rev-parse", "--verify", "-q", "HEAD")[0] == 0
    if mode == "staged":
        noms = git(racine, "diff", "--cached", "--name-only", "--diff-filter=ACMR")[1].split("\n")
        diff = git(racine, "diff", "--cached", "-U0", "--diff-filter=ACMR")[1]
    else:
        base = ["HEAD"] if a_head else []
        noms = git(racine, "diff", *base, "--name-only", "--diff-filter=ACMR")[1].split("\n")
        diff = git(racine, "diff", *base, "-U0", "--diff-filter=ACMR")[1]
        if not a_head:
            noms += git(racine, "diff", "--cached", "--name-only")[1].split("\n")
            diff += git(racine, "diff", "--cached", "-U0")[1]
        non_suivis = git(racine, "ls-files", "--others", "--exclude-standard")[1].split("\n")
        noms += non_suivis
        for f in filter(None, non_suivis):
            chemin = os.path.join(racine, f)
            try:
                if os.path.getsize(chemin) < 1_000_000:
                    with open(chemin, encoding="utf-8", errors="ignore") as fh:
                        diff += f"\n+++ b/{f}\n@@ -0,0 +1 @@\n" + "".join("+" + l for l in fh)
            except OSError:
                pass
    noms = [n for n in dict.fromkeys(noms) if n]

    ignores = []
    try:
        with open(os.path.join(racine, ".secret-guard-ignore"), encoding="utf-8") as fh:
            ignores = [l.strip() for l in fh if l.strip() and not l.startswith("#")]
    except OSError:
        pass

    def ignore(chemin: str) -> bool:
        return any(fnmatch.fnmatch(chemin, motif) for motif in ignores)

    trouvailles = []
    for n in noms:
        base = os.path.basename(n)
        if ignore(n) or any(fnmatch.fnmatch(base, p) for p in NOMS_PERMIS):
            continue
        if any(fnmatch.fnmatch(base, p) for p in NOMS_INTERDITS):
            trouvailles.append(f"  {n}: forbidden file type ({base})")
    for fichier, num, texte in lignes_ajoutees(diff):
        if ignore(fichier) or "secret-guard: allow" in texte:
            continue
        for nom, motif in MOTIFS:
            m = motif.search(texte)
            if not m:
                continue
            valeur = m.group(1) if m.groups() else m.group(0)
            if nom == "hard-coded secret" and FACTICES.search(valeur):
                continue
            trouvailles.append(f"  {fichier}:{num}: possible {nom} ({masquer(valeur)})")
            break

    if not trouvailles:
        return 0
    print("secret-guard blocked this commit — the changes contain what looks like secrets:", file=sys.stderr)
    print("\n".join(trouvailles[:20]), file=sys.stderr)
    if len(trouvailles) > 20:
        print(f"  … and {len(trouvailles) - 20} more", file=sys.stderr)
    print(
        "Unstage those files (git restore --staged <file>), add them to .gitignore, and move secrets to an\n"
        "untracked .env or a secret manager. Tell the user what you found. For a false positive, the user can\n"
        "add a glob to .secret-guard-ignore or put `secret-guard: allow` in a comment on that line.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # un bug du hook ne doit jamais bloquer tout le travail
        print(f"secret-guard: internal error, commit not checked: {exc}", file=sys.stderr)
        sys.exit(0)
