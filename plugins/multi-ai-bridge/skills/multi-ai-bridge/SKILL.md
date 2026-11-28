---
name: multi-ai-bridge
description: Set up and run a multi-AI workflow where Claude Code is the project lead and delegates work to Codex (through a bridge script around `codex exec`) and to Gemini (through the agy-bridge MCP server), with one-page task briefs and cross-reviews. Use when the user wants to "bridge Claude to Codex/Gemini", "delegate to Codex", "set up agy-bridge", "get a second opinion from another model", or save Claude quota on heavy code generation. Also use when writing a task brief or deciding who reviews whose code in a project that already has the bridge.
---

# Multi-AI bridge — Claude leads, Codex and Gemini produce

Claude Code keeps the architecture, the contracts between systems, the integration and the
verification. Heavy, well-specified production goes to other models, each on its own
subscription and quota. Every delegated task is a one-page **brief** with an explicit list of
files the other model may touch, so the result is a small `git diff` that Claude can review.

Templates live in this skill's `templates/` folder.

## Part 1 — Set up a project

Do the steps in order. Show the user what you found before writing anything.

### 1. Detect what is installed

```bash
command -v codex || ls /Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex
command -v agy
command -v npx
git rev-parse --show-toplevel
```

- **Codex bridge** needs the Codex CLI (standalone, or the one shipped inside the ChatGPT app).
- **Gemini bridge** needs the Antigravity CLI (`agy`) and Node.js (`npx`) for the
  [`agy-bridge`](https://www.npmjs.com/package/agy-bridge) MCP server.
- The project must be a git repository: git is the safety net for delegated writes.

Then ask the user **one** question: which bridges to set up (Codex, Gemini, or both), offering
only the ones that are installed.

### 2. Codex bridge

1. Copy `templates/codex_bridge.sh` to `scripts/codex_bridge.sh` and `chmod +x` it.
2. Copy `templates/tasks-README.md` to `tasks/README.md` and `templates/T00_ping.md` to
   `tasks/T00_ping.md`.
3. List the models really available on this machine — **never guess a model name**:
   ```bash
   codex debug models | grep -o '"slug": *"[^"]*"'
   ```
   Write them in the "Available models" section of `tasks/README.md`, with today's date and one
   line each on when to use it (strongest for complex tasks, standard, cheapest for light reviews).
4. Add `.codex-log/` to `.gitignore`.

Why a script instead of an MCP server for Codex: `codex exec` already runs non-interactively in a
sandbox, and the script adds what matters — a mandatory model and effort, a model-name check, a
timeout, a clean-tree guard before writing, a log per run, and a check that Codex only touched
the allowed files.

### 3. Gemini bridge

1. Merge the `agy-bridge` entry of `templates/mcp.json` into the project's `.mcp.json`
   (create it if needed). Set `AGY_PATH` to the output of `command -v agy`, and ask the user
   which Gemini model to use as `AGY_DEFAULT_MODEL`.
2. Keep the safety settings as they are: `AGY_SANDBOX=true`, `AGY_SKIP_PERMISSIONS=false`,
   `AGY_ON_FAILURE=strict`. Keep the version pinned (`agy-bridge@x.y.z`): an MCP server runs code
   on the machine, so it should not change silently.
3. `AGY_PATH` is an absolute path on this machine. If the repository is public or shared, tell
   the user and offer to keep `.mcp.json` out of git.
4. Tell the user to restart Claude Code and approve the project MCP server.

### 4. Shared instructions

1. Copy `templates/AGENTS.md` to the project root and fill in the placeholders with the user
   (domains, language and style rules, test command). Codex reads `AGENTS.md` automatically.
2. Append `templates/CLAUDE-delegation.md` to the project's `CLAUDE.md`.

### 5. Smoke test

- Codex: `./scripts/codex_bridge.sh review <cheapest model> low tasks/T00_ping.md`, then read
  `tasks/reviews/T00_ping.md`. Expect "PONG" and the folder list.
- Gemini (after the restart): call an `agy-bridge` tool with a trivial prompt and an explicit
  `model`.

Report what works and what does not. Never commit the setup without the user's go-ahead.

## Part 2 — Run the workflow

### Who does what

| Work | Who | How |
|---|---|---|
| Architecture, contracts, small wiring, integration, tests, commits (with the user's OK) | Claude | directly |
| Well-specified code: logic, data, new modules | Codex | `codex_bridge.sh write <model> <effort> tasks/Txx.md` |
| Content, UI, art direction, assets | Gemini | `agy-bridge` `delegate` (then `follow_up` with the `session_id`) |
| Review of Codex code | Gemini | `agy-bridge` `adversarial_review` |
| Review of Claude or Gemini code | Codex | `codex_bridge.sh review <model> <effort> tasks/Txx.md` |
| Reading or summarising big files | Gemini or Codex, cheapest model | `analyze_files` / `review` mode, with a word limit |

**The reviewer is never the producer.** A model reviewing its own output misses its own blind spots.

### Writing a brief

Follow `tasks/README.md`. A good brief:

- fits on one page — if it does not, split the task;
- lists **every** file the agent may create or modify, nothing else;
- gives the exact contract (signatures, events, data format), so the agent does not invent an API;
- says what is out of scope;
- ends with a checkable "Done when" (a test command, not "it works").

Pick the model and effort from the table in `tasks/README.md`, and write them in the brief:
the strongest model only for complex, multi-file logic; the standard one for ordinary code; the
cheapest for pings and light reviews.

### The loop

1. Stage (`git add`) everything already reviewed, so the working tree is clean.
2. Run the bridge **in the background** (a Codex run can take many minutes): Bash with
   `run_in_background`.
3. When it ends, read the last message, then `git diff` + `git status` — not the whole repository.
4. Exit code 3 means Codex touched files outside the brief: review those changes first, and
   revert what should not be there.
5. Run the project's tests. Fix small issues yourself; send bigger ones back with a short
   follow-up brief.
6. Cross-review with the other model, check each finding in the code, fix what is real.
7. Stage what you validated. Commit only with the user's go-ahead.

### Guard rails

- **Anti-loop:** two failures in a row on the same point → stop, summarise what was tried, and
  ask the user. Do not resend the same brief unchanged.
- Always pass the model explicitly, to Codex and to `agy-bridge`. An implicit default can be a
  weaker or a more expensive model than you think.
- Delegated agents never commit, push, publish or spend paid credits. Anything that costs money
  or is visible to others waits for the user.
- Keep MCP servers for 3D, audio or other heavy tools on the agent that uses them, not in
  Claude's context: every connected tool definition costs Claude tokens on every turn.
