# 📏 read-guard

A hook that stops Claude from reading a huge file in one go.

## The problem

Whatever Claude reads stays in the context and is re-sent on **every** later call. Reading a 5,000-line log to find one stack trace costs those 5,000 lines dozens of times over. Claude usually knows better — but not always.

## What it does

A `PreToolUse` hook on the Read tool. If Claude tries to read a whole file larger than **1,000 lines or 120 KB**, the call is blocked and Claude is told to:

- `grep -n` for what it needs, then read only that range with `offset`/`limit`;
- use `tail` for logs and `jq` for JSON;
- or delegate the question to a subagent that returns a short summary.

**Escape hatch:** if Claude really needs the whole file, it calls Read again with `offset` and `limit` set explicitly, and the hook lets it through. Images, PDFs and notebooks are never blocked.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install read-guard@loogatoxx
```

Restart Claude Code. Requires `python3`.

Thresholds can be changed with the `READ_GUARD_MAX_LINES` and `READ_GUARD_MAX_KB` environment variables.

## Example

```
read-guard: server.log is large (48211 lines, 6120 KB). Reading it whole would sit in the context
for the rest of the session.
Instead: grep -n for what you need and Read only that range with offset/limit, use tail for logs, …
```

Claude then runs `grep -n "ERROR" server.log | tail -5` and reads 40 lines around the match.

Pairs with the **[token-economy](../token-economy)** skill.
