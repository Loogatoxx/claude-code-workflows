# Task briefs

One brief = one delegated task = **one page at most**. Name: `Txx_topic.md` (e.g. `T01_login_form.md`).
Codex reviews land in `reviews/`.

## Brief template
```markdown
# Txx — <title>
**For**: Codex | Gemini · **Roadmap step**: n · **Model/effort**: <model> <effort>

## Goal
<2–3 sentences: what it must do and why.>

## Allowed files
- src/auth/login_form.ts (create)
- tests/login_form.test.ts (create)

## Read first
- AGENTS.md
- src/auth/session.ts

## Contract
<Exact signatures of the expected classes/functions, events emitted, data format.>

## Out of scope
<What must definitely NOT be done.>

## Done when
- `<test command>` passes, including the tests: …
```

## Available models (checked on <YYYY-MM-DD>)
<Paste the slugs from `codex debug models` here, with one line on when to use each.
Never write a model name you have not seen in that list.>
