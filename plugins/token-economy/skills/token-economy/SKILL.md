---
name: token-economy
description: Rules for spending fewer tokens in Claude Code without doing worse work — when to start a new session, how to break a loop, when to delegate to a subagent or another model, and how to keep the context short. Use when planning a long or multi-step task, before searching or reading many files, when the context is getting large, when a fix has failed twice, when the user mentions quota, limits, cost or tokens, or at the end of a milestone.
---

# Token economy

## The one thing to understand

Every tool call re-sends the whole conversation so far. The cost of a session is roughly

> **context size × number of calls**

So two things are expensive: a **big context** (long history, huge files read in full, many
connected tools) and **many small calls** (one hundred micro-edits, polling, retry loops).
Everything below attacks one of the two.

## 1. Start a new session at the right moment

One session = one milestone. Start a fresh one (or `/clear`) when:

- a milestone is done and validated;
- the topic changes (a new feature, an unrelated bug);
- the context is large — check with `/context`; around 60–70k tokens is a good moment, well
  before automatic compaction kicks in;
- a long debugging session ended in a dead end: the failed attempts now pollute every call.

**Before leaving, write the state to a file, never only in the conversation.** Update the
project's journal or a `docs/handoff.md`: what is done, what is left, the next step, the traps
found. The next session reads that file instead of re-exploring the repository.

Tell the user, in three lines (done / left / next), and suggest `/clear` or a new session. If they
prefer to stay, suggest `/compact <what to keep>` with an explicit focus, rather than an
unguided compaction.

## 2. Break loops early

- **Two failures in a row on the same point → stop.** Do not try a third variation. Write down
  what was tried and why it failed, re-read the actual error, form a new hypothesis, or ask the
  user. A loop is the most expensive pattern there is: a growing context *and* many calls.
- Never retry a failed command or tool call unchanged.
- Never poll (re-running a status command every few seconds). Run long work in the background and
  wait to be notified.
- Do not re-read a file you just wrote or edited to "check": the tool would have failed.

## 3. Delegate what pollutes the context

- **Search across more than ~3 files, or an architecture question** → a subagent (`Explore` for
  read-only search) that returns a compact summary. Give it a word limit ("answer in 300 words
  max, with file:line references"). Its exploration stays out of your context; only the answer
  comes back.
- **Bulk generation or a second opinion** → another model on its own quota (see the
  `multi-ai-bridge` skill): Claude writes a one-page brief and reviews a small diff.
- **Mechanical work** (renames, formatting, boilerplate) → a cheaper model or a lower effort
  level; keep the strongest model for decisions.
- Do not delegate what you need to understand in detail to make the next decision, or a task that
  a couple of tool calls would settle: the brief would cost more than the work.

## 4. Keep the context short

**Reading**
- `grep` / `rg` first, then read only the relevant range with offset and limit. Never read a
  2000-line file to change 10 lines.
- Big logs: `tail`, or `grep` for the error. Big JSON: `jq` the field you need.

**Writing**
- Targeted edits, never a full rewrite of a long file for a few changed lines.
- One complete script that does a whole step beats dozens of step-by-step tool calls (for example,
  a generator script instead of placing objects one by one through an MCP tool).

**Batching**
- Independent tool calls go in the same turn, in parallel.
- Group verifications into one command.

**Answers**
- Go straight to the point: no preamble, no recap of what the user just said, no restating the
  whole plan after every step.

**Setup**
- Keep `CLAUDE.md` lean: it is loaded on every call. Move rarely needed details into skills or
  docs that are read on demand.
- Disconnect MCP servers you do not use in this project: their tool definitions sit in the context
  on every call. Heavy tool servers (3D, audio…) belong to the agent that uses them.

## 5. Quick decision table

| Situation | Do |
|---|---|
| Milestone done | Write the handoff, tell the user, suggest a new session |
| Context ~60–70k | Same, even mid-task if the next step is separable |
| Second failure on the same point | Stop, write down attempts, new hypothesis or ask |
| "Where is X used?" across the repo | `Explore` subagent with a word limit |
| Heavy, well-specified code | Brief → another model → review the diff |
| Need lines 400–450 of a big file | `grep -n`, then read with offset/limit |
| Waiting for a build or a delegated task | Background run, no polling |
| Ten small edits in one file | One edit per region, or one script, in one turn |
