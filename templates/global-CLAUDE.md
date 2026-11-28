# Global preferences

<!-- Copy to ~/.claude/CLAUDE.md. Loaded in every session, in every project: keep it short.
     Project-specific rules go in the project's own CLAUDE.md. -->

## Language
Always answer in <your language>. Commits, code comments and documentation in <language>.
Public documentation (READMEs of public repositories) in English.

## Learning
Explain *why* a technical choice was made, not only *what* was done — I am learning.
When you use a technical term that is new to me, define it in one line.

## Git
Never `commit` or `push` without my explicit request. If you think a commit is due,
propose it and wait for my answer.

## Secrets
Never add to git tracking: signing keys (`*.jks`, `*.keystore`), `local.properties`,
`.env` files, compiled binaries (`*.apk`, `*.aab`). If you spot one already tracked, tell me.

## Machine
<OS, shell. Main languages and platforms. Where projects live.>
