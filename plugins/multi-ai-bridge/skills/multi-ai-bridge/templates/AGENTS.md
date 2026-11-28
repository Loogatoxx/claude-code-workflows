# AGENTS.md — Instructions for Codex and Gemini

<One or two lines: what the project is.>
**Claude Code is the project lead**: it writes the briefs in `tasks/`, reviews and integrates. You run **one brief at a time**.

## Common rules
- Read **only** this file, your brief and the files it cites. No exploring the repository "to see".
- **Create or modify only the files listed** under "Allowed files". Need another file? Stop and say so.
- Never touch `CLAUDE.md`, `AGENTS.md`, `.mcp.json`, `scripts/` or `docs/` (reserved for Claude).
- No commit, no push, no network calls unless the brief allows them.
- Always end with: files created or modified · what is left to wire up · deviations from the brief.
- Final summary ≤ 300 words.

## If you are Codex (code)
- Domain: <e.g. src/, tests/>. <Language and style rules: typing, naming, comment language.>
- Every public class and function gets a one-line doc comment.
- Data and tuning values live in data files, never hard-coded.
- Tests: <where they live, how they are named, the command that runs them>.

## If you are Gemini (art, content, UI)
- Domain: <e.g. assets/, ui/>. Never touch logic code.
- <Asset contract: formats, sizes, folders, naming.>
- <Locked art direction: what is allowed, what is forbidden, where the references are.>
