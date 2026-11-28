# 🎓 coach-dev

A daily 30–45 minute coding lesson, run by Claude, on your own projects.

## The problem

When AI writes most of your code, your portfolio can get ahead of your skills. You can ship an app you can't fully explain — and an interview, an internship or a bug at 2 a.m. will find that gap.

## What it does

`coach-dev` turns Claude into a strict tutor that works on **real code from your projects**, never toy examples:

1. you read a block and explain it in your own words;
2. Claude proposes a change — "what happens if…?" — and **you predict first**;
3. you check for real (run it, or read it through);
4. you work on the gap between your prediction and the result.

One new concept per session, a hard stop at 45 minutes, and Claude never writes the code you're supposed to understand.

Everything lives in a learning folder (default `~/learning/`) as plain Markdown, so nothing is lost between sessions:

| File | Role |
|---|---|
| `RULES.md` | How sessions run, tone, what's forbidden |
| `GOALS.md` | Your target, a skills table with proof of validation, checkpoint dates |
| `PROGRESS.md` | One entry per session, appended as you go: covered, ✅ acquired, ⚠️ fragile, next |
| `INSTRUCTIONS.md` | Notes from a supervisor (a mentor, a teacher, or another Claude session) that override the plan |

The session entry is opened *before* the first explanation and filled in as you go, so a closed window or a context compaction loses nothing.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install coach-dev@loogatoxx
```

On first use, Claude offers to create `~/learning/` from the [templates](skills/coach-dev/templates) and fill `GOALS.md` with you. To use another folder, name it in your `CLAUDE.md`.

## Example

```
let's do the session
```

> Last time: Kotlin `data class` ✅, `copy()` ⚠️ fragile. Today: null safety in `UserRepository.kt`.
> Quick check first — what does `user.copy(name = "x")` return, and is `user` changed?
