# Templates

| File | Copy to | What it is |
|---|---|---|
| [`global-CLAUDE.md`](global-CLAUDE.md) | `~/.claude/CLAUDE.md` | Personal preferences loaded in every session: language, "explain the why", never commit without asking, never track secrets. |
| [`project-CLAUDE.md`](project-CLAUDE.md) | `<project>/CLAUDE.md` | A project file for a multi-agent project where Claude is the lead: role, anti-drift, strict tool list, working rules (one roadmap step at a time, delegate by brief, anti-loop, reviewer ≠ producer). |

Both are loaded on every call, so every line costs tokens for the whole session. Keep them short and move details into docs that are read on demand — see [token-economy](../plugins/token-economy).
