# ⚡ auto-power

Ends every answer with a choice of next step — and the effort level that step deserves.

## The problem

Claude Code lets you pick a reasoning effort (`low` → `max`), but most people leave it on one setting. Renaming a variable at `max` wastes quota; designing a data model at `low` produces shallow work.

## What it does

At the end of each answer, Claude:

1. offers you a short choice for the **next** step of the project;
2. rates how complex that step is and recommends one of the official effort levels — `low`, `medium`, `high`, `xhigh`, `max` — with a one-line technical reason.

When in doubt, it picks the lower level and says what would justify going up.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install auto-power@loogatoxx
```

## Example

The last two lines of an answer:

```
🎯 Next step: Should we build the database layer first, or polish the user interface?
⚡ Recommended effort for the next step: high — the database layer is a multi-file refactor with new integration tests.
```
