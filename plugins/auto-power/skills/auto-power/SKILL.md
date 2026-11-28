---
name: auto-power
description: Assess the complexity of the next step of a code project and recommend the reasoning effort level to use for the next request (low, medium, high, xhigh, max). Apply at the end of every answer in a code project.
---

# Auto-power — choose the next step, and the effort it deserves

At the end of every answer:

1. Ask a short question, or offer two or three options, so the user picks the **next** step of
   the project.
2. Assess how complex that next step is, and recommend the effort level that fits it best.

## Effort levels

Use Claude Code's official effort levels only: `low` · `medium` · `high` · `xhigh` · `max`.
Never invent one. If your Claude Code version exposes other official levels, use those instead.

Rough guide:

| Level | Typical next step |
|---|---|
| `low` | Rename, typo, one-line fix, run a command, answer a factual question |
| `medium` | A small feature or bug fix in one or two files, with an obvious approach |
| `high` | A multi-file change, a new module, tests to write, a non-obvious bug |
| `xhigh` | An architecture decision, a tricky concurrency or data-integrity issue, a cross-cutting refactor |
| `max` | A hard problem where being wrong is expensive (security, money, migrations) and several approaches must be weighed |

When in doubt between two levels, pick the lower one and say what would justify going up.

## Output format

Always as the very last lines of the message, exactly in this form:

```
🎯 Next step: <your short question so the user picks what comes next>
⚡ Recommended effort for the next step: <level> — <short technical reason tied to the complexity>
```

## Example

```
🎯 Next step: Should we build the database layer first, or polish the user interface?
⚡ Recommended effort for the next step: high — the database layer is a multi-file refactor with new integration tests.
```

Write these two lines in the language the user works in.
