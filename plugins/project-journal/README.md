# 📓 project-journal

A prompt log in every code project: what was asked, what the AI answered, what changed, and why.

## The problem

AI-built projects lose their history. The code is there, but not the reasoning: which prompt produced this module, why that approach was dropped, what the AI was told. And every new session starts by re-exploring the codebase.

## What it does

At the start of a code project (new or resumed), Claude:

1. **asks once** whether the project already has a GitHub repository or needs one — after checking `git remote -v` itself — and never asks again (the answer goes into `CLAUDE.md`);
2. **keeps a prompt log** up to date after every request. It reuses an existing log (`historique_prompts.md`, `prompt-log.md`, `PROMPTS.md`, `changelog.md`) or creates `prompt-log.md`.

Each entry:

```markdown
## 2026-11-20 — Add CSV export

**Prompt:** "add a button to export the history as CSV"
**Answer:** added an export action in the toolbar; dates in ISO 8601 so spreadsheets sort them.
**Changes:** `ui/Toolbar.tsx` (button), `lib/export.ts` (new, `toCsv()`), `tests/export.test.ts`
**Why:** users wanted to analyse their data in a spreadsheet; ISO dates avoid locale bugs.
```

All my public projects keep one — you can read exactly how each was built.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install project-journal@loogatoxx
```

The skill triggers on its own when a code project starts.
