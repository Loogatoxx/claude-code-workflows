# 🪙 token-economy

Spend fewer tokens without doing worse work.

## The problem

Every tool call re-sends the whole conversation. So a session costs roughly **context size × number of calls** — and the two habits that blow it up are a bloated context (huge files read in full, long dead-end debugging) and many small calls (micro-edits, polling, retry loops). On a limited plan, that's your week gone in a day.

I learned this the hard way on a Roblox project, where building a scene one MCP call at a time cost tens of millions of tokens — when one generator script would have cost a single call.

## What it does

A skill Claude applies when a task is long, the context grows, or a fix fails twice. It covers:

1. **When to start a new session** — one session per milestone; around 60–70k tokens; after a dead end. State goes to a file first (`docs/handoff.md` or the journal), never only into the conversation.
2. **Breaking loops** — two failures on the same point → stop, write down what was tried, new hypothesis or ask. No unchanged retries, no polling.
3. **Delegating** — searches across many files go to an `Explore` subagent with a word limit; bulk generation goes to another model ([multi-ai-bridge](../multi-ai-bridge)); mechanical work to a cheaper model or effort.
4. **Keeping the context short** — grep then targeted reads, targeted edits, one script instead of 100 calls, parallel tool calls, a lean `CLAUDE.md`, unused MCP servers disconnected.

It ends with a quick decision table.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install token-economy@loogatoxx
```

Pairs well with **[read-guard](../read-guard)**, which enforces the "no huge full reads" rule with a hook.

## Example

After a milestone:

> Milestone done: CSV export merged, tests green.
> **Left:** the import side. **Next:** `T05_import_csv.md`.
> I've written this to `docs/handoff.md`. The context is at ~65k tokens — a fresh session (or `/clear`) for T05 will be cheaper and sharper.
