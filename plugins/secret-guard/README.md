# 🔐 secret-guard

A hook that blocks a `git commit` when the changes contain a secret.

## The problem

AI agents commit fast. One `git add -A && git commit` and your `.env`, your Android signing key or a hard-coded API key is in the history — and on GitHub at the next push. A rule in `CLAUDE.md` helps, but a rule can be forgotten. A hook can't: the Claude Code harness runs it before every matching tool call.

## What it does

A `PreToolUse` hook on Bash. When a command runs `git commit`, it inspects what is about to be committed — the index, or the working tree too for `commit -a` and `git add … && git commit` — and blocks the call if it finds:

- **forbidden files**: `.env` / `.env.*` (but not `.env.example`), `*.jks`, `*.keystore`, `*.p12`, `*.pem`, `*.key`, SSH private keys, `local.properties`, `credentials.json`, `service-account*.json`, `.netrc`, `*.apk`, `*.aab`, `*.ipa`;
- **secrets in added lines**: private keys, AWS, GitHub, Anthropic, OpenAI, Google, Slack and Stripe live keys, and `api_key = "…"`-style hard-coded values (obvious placeholders like `<your_key>` are ignored).

Claude gets the list of findings — with values **masked** (`AKIA…`), so the secret doesn't end up in the conversation either — and instructions to unstage, `.gitignore`, and tell you.

It understands `git -C <dir>`, `cd <dir> && git commit`, `-am`, and first commits. If the hook itself crashes, it lets the commit through with a warning rather than blocking your work.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install secret-guard@loogatoxx
```

Restart Claude Code. Requires `python3` and `git`.

**False positive?** Add a glob to `.secret-guard-ignore` at the repository root (one per line), or put `secret-guard: allow` in a comment on that line.

## Example

```
secret-guard blocked this commit — the changes contain what looks like secrets:
  .env: forbidden file type (.env)
  src/config.ts:12: possible OpenAI API key (sk-p…)
Unstage those files (git restore --staged <file>), add them to .gitignore, and move secrets to an
untracked .env or a secret manager. Tell the user what you found. …
```

## Limits

It's a safety net, not a scanner: it only sees commits made **through Claude Code's Bash tool**, and pattern matching can't catch every secret. For full coverage, add a git `pre-commit` hook or a tool like gitleaks too.

Tests: `python3 tests/test_hooks.py` from the repository root.
