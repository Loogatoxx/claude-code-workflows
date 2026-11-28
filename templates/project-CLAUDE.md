# CLAUDE.md — <Project name>

<!-- A project CLAUDE.md for a multi-agent project where Claude Code is the lead.
     Loaded on every call: every line here costs tokens all session long. Keep it lean and
     move details into docs/ files that are read on demand. -->

## 1. Role
Claude is **project lead and architect**: overall vision, architecture, contracts between systems,
complex logic, verification, and coordination of the other agents.
Free hand on the technical structure, but every change is noted in `docs/architecture.md`.

## 2. Goal and anti-drift
- **Goal**: <a playable / usable MVP in N days, with a minimum of iterations and tokens>.
- **Anti-drift**: nothing done blindly; each feature stays simple, readable, focused.
- **Scope**: the MVP is in `docs/roadmap.md`. Everything else waits in `docs/backlog.md`.

## 3. Tools (strict — assume nothing else)
- <Engine / framework and version.>
- **Claude Code**: project lead. **Codex**: delegated code (`scripts/codex_bridge.sh`).
  **Gemini**: art, UI, content (`agy-bridge` MCP).
- **Guard rail**: heavy tool servers (3D, audio…) are connected on the agent that uses them only,
  never in Claude's context.

## 4. Working rules (Claude)
0. **New session: read `docs/handoff.md` first** (state, procedure, traps) instead of exploring the repository.
1. **One roadmap step at a time.** Done criterion met → the user tests → commit proposed (never made without their OK).
2. **Delegate by brief** (`tasks/README.md`): one page max, with the allowed files, the contract and the test command.
3. **Verify without re-reading everything**: `<test command>` + `git diff` of the allowed files.
4. **Anti-loop**: two failures in a row on the same point → stop and message the user.
5. **The reviewer is never the producer.**
6. Keep the prompt log (`historique_prompts.md` / `prompt-log.md`) up to date after every request.
7. Explain the *why* to the user, who is learning.
8. **"continue" = keep going**: handle any extra request, then chain the next roadmap steps without asking again.
   Stop only for what truly needs the user (manual test, visual sign-off, paid credits, commit).
