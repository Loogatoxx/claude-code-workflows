#!/usr/bin/env python3
"""Tests des hooks secret-guard et read-guard, sans dépendance externe.

Chaque test crée un dépôt git jetable, simule l'appel d'outil que Claude Code enverrait
au hook (JSON sur l'entrée standard) et vérifie le code de sortie : 2 = bloqué, 0 = autorisé.
Les faux secrets sont assemblés par concaténation pour que ce fichier n'en contienne aucun
en clair (sinon secret-guard bloquerait le commit de ses propres tests).

Usage : python3 tests/test_hooks.py
"""
import json
import os
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
SECRET_GUARD = os.path.join(ICI, "..", "plugins", "secret-guard", "hooks", "secret_guard.py")
READ_GUARD = os.path.join(ICI, "..", "plugins", "read-guard", "hooks", "read_guard.py")

FAUSSE_CLE_AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
FAUX_TOKEN_GITHUB = "ghp" + "_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"


def hook(script, outil, entree, cwd):
    donnees = json.dumps({"tool_name": outil, "tool_input": entree, "cwd": cwd})
    r = subprocess.run([sys.executable, script], input=donnees, capture_output=True, text=True)
    return r.returncode, r.stderr


def depot():
    d = tempfile.mkdtemp(prefix="cc-hooks-")
    subprocess.run(["git", "init", "-q", d], check=True)
    subprocess.run(["git", "-C", d, "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", d, "config", "user.name", "test"], check=True)
    return d


def ecrire(d, nom, contenu):
    with open(os.path.join(d, nom), "w") as fh:
        fh.write(contenu)


def git(d, *args):
    subprocess.run(["git", "-C", d, *args], check=True, capture_output=True)


def commit(d, commande='git commit -m "test"'):
    return hook(SECRET_GUARD, "Bash", {"command": commande}, d)


CAS = []


def cas(f):
    CAS.append(f)
    return f


@cas
def bloque_un_env_indexe():
    d = depot(); ecrire(d, ".env", "X=1\n"); git(d, "add", ".env")
    return commit(d)[0] == 2


@cas
def autorise_env_example():
    d = depot(); ecrire(d, ".env.example", "API_KEY=\n"); git(d, "add", ".");
    return commit(d)[0] == 0


@cas
def bloque_une_cle_aws_dans_le_code():
    d = depot(); ecrire(d, "app.py", f'KEY = "{FAUSSE_CLE_AWS}"\n'); git(d, "add", ".")
    code, err = commit(d)
    return code == 2 and "AWS" in err and FAUSSE_CLE_AWS not in err  # jamais la valeur en entier


@cas
def bloque_un_keystore():
    d = depot(); ecrire(d, "release.jks", "binaire"); git(d, "add", ".")
    return commit(d)[0] == 2


@cas
def detecte_commit_a_sur_fichier_suivi():
    d = depot(); ecrire(d, "app.py", "x = 1\n"); git(d, "add", "."); git(d, "commit", "-qm", "init")
    ecrire(d, "app.py", f'TOKEN = "{FAUX_TOKEN_GITHUB}"\n')  # modifié mais pas indexé
    return commit(d, 'git commit -am "maj"')[0] == 2 and commit(d)[0] == 0


@cas
def detecte_git_add_puis_commit_dans_la_meme_commande():
    d = depot(); ecrire(d, ".env", "X=1\n")
    return commit(d, 'git add -A && git commit -m "tout"')[0] == 2


@cas
def suit_git_dash_C():
    d = depot(); ecrire(d, ".env", "X=1\n"); git(d, "add", ".env")
    return hook(SECRET_GUARD, "Bash", {"command": f'git -C "{d}" commit -m x'}, "/")[0] == 2


@cas
def ignore_valeur_factice():
    d = depot(); ecrire(d, "conf.py", 'api_key = "<your_api_key_here>"\n'); git(d, "add", ".")
    return commit(d)[0] == 0


@cas
def respecte_secret_guard_ignore():
    d = depot(); ecrire(d, "fixture.txt", FAUSSE_CLE_AWS + "\n")
    ecrire(d, ".secret-guard-ignore", "fixture.txt\n"); git(d, "add", ".")
    return commit(d)[0] == 0


@cas
def laisse_passer_les_autres_commandes():
    d = depot(); ecrire(d, ".env", "X=1\n"); git(d, "add", ".env")
    return hook(SECRET_GUARD, "Bash", {"command": "git status"}, d)[0] == 0


@cas
def read_guard_bloque_un_gros_fichier():
    d = tempfile.mkdtemp(); f = os.path.join(d, "gros.log"); ecrire(d, "gros.log", "ligne\n" * 5000)
    return hook(READ_GUARD, "Read", {"file_path": f}, d)[0] == 2


@cas
def read_guard_autorise_offset_limit():
    d = tempfile.mkdtemp(); f = os.path.join(d, "gros.log"); ecrire(d, "gros.log", "ligne\n" * 5000)
    return hook(READ_GUARD, "Read", {"file_path": f, "offset": 100, "limit": 50}, d)[0] == 0


@cas
def read_guard_autorise_un_petit_fichier():
    d = tempfile.mkdtemp(); f = os.path.join(d, "petit.py"); ecrire(d, "petit.py", "x = 1\n" * 50)
    return hook(READ_GUARD, "Read", {"file_path": f}, d)[0] == 0


if __name__ == "__main__":
    echecs = 0
    for f in CAS:
        ok = f()
        echecs += not ok
        print(("PASS " if ok else "FAIL ") + f.__name__)
    print(f"\n{len(CAS) - echecs}/{len(CAS)} passed")
    sys.exit(1 if echecs else 0)
