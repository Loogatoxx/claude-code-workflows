# 🌉 multi-ai-bridge

Claude Code as project lead, Codex and Gemini as producers — wired together in one project.

## The problem

A single model doing everything hits two walls: one quota runs out fast, and a model reviewing its own code misses its own blind spots. Delegating by copy-pasting between chat windows is slow, loses context, and gives no control over what the other model touches.

## What it does

The skill sets up — and then runs — the workflow I use on my projects:

- **Claude** keeps the architecture, the contracts between systems, integration, tests and commits (with your OK).
- **Codex** writes well-specified code through [`codex_bridge.sh`](skills/multi-ai-bridge/templates/codex_bridge.sh), a wrapper around `codex exec`.
- **Gemini** handles art direction, UI and content through the [`agy-bridge`](https://www.npmjs.com/package/agy-bridge) MCP server.
- Every delegated task is a **one-page brief** in `tasks/` with an explicit list of files the other model may touch.
- **The reviewer is never the producer**: Codex code → Gemini review; Claude or Gemini code → Codex review.

### What the Codex bridge script guarantees

| Guard | Why |
|---|---|
| Model and effort are mandatory, and the model is checked against `codex debug models` | No silent fallback to an unexpected (weaker or pricier) model; no typo |
| `write` refuses to run on a dirty working tree | The `git diff` Claude reviews is exactly Codex's work |
| After a run, every changed file is checked against the brief's **Allowed files** (exit 3 otherwise) | Codex can't quietly edit something else |
| `review` mode runs in a read-only sandbox, no network | A review can't change anything |
| Timeout, `</dev/null`, one log per run in `.codex-log/` | No hung runs, everything traceable |

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install multi-ai-bridge@loogatoxx
```

Requirements: a git repository, plus the [Codex CLI](https://github.com/openai/codex) for the Codex bridge, and the Antigravity CLI (`agy`) with Node.js for the Gemini bridge. Set up one or both.

Then, in your project:

```
set up the multi-AI bridge
```

Claude detects what's installed, asks which bridges you want, copies the templates (`scripts/codex_bridge.sh`, `tasks/README.md`, `AGENTS.md`, the `.mcp.json` entry), lists the Codex models really available on your machine, and runs a ping test.

## Example

A brief, `tasks/T04_export_csv.md`:

```markdown
# T04 — CSV export
**For**: Codex · **Roadmap step**: 4 · **Model/effort**: <standard model> medium

## Goal
Export the listening history as CSV, dates in ISO 8601.

## Allowed files
- src/lib/export.ts (create)
- tests/export.test.ts (create)

## Contract
`export function toCsv(rows: HistoryRow[]): string` — header line, one row per entry, RFC 4180 quoting.

## Out of scope
No UI. No new dependency.

## Done when
- `npm test` passes, including `export.test.ts`.
```

Claude runs it in the background, then reviews the diff:

```bash
./scripts/codex_bridge.sh write <model> medium tasks/T04_export_csv.md
```

```
codex_bridge: write | <model> | effort medium | sandbox workspace-write
codex_bridge: done. Last message: .codex-log/20261127-101500-T04_export_csv.last-message.md
codex_bridge: scope OK — only allowed files were touched
```

Then a cross-review by the other model, tests, and a commit proposal.

## Files

| Template | Copied to |
|---|---|
| `codex_bridge.sh` | `scripts/codex_bridge.sh` |
| `tasks-README.md` | `tasks/README.md` (brief template + available models) |
| `T00_ping.md` | `tasks/T00_ping.md` (smoke test) |
| `AGENTS.md` | `AGENTS.md` (rules Codex and Gemini read) |
| `mcp.json` | merged into `.mcp.json` |
| `CLAUDE-delegation.md` | appended to `CLAUDE.md` |
