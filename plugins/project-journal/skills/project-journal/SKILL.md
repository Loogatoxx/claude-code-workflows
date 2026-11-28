---
name: project-journal
description: Apply at the START of any code project (new app, script or files, or picking up an existing project) and keep applying it for the whole session. 1) Ask ONCE whether the project already has a GitHub repository or needs one, and remember the answer; 2) keep a prompt log (prompt, summary of the answer, changes, goal) up to date after every request. Use this whenever a new code project starts or existing code is resumed.
---

# Project journal

Two habits that make an AI-built project explain itself: the repository question is settled
once, and every request leaves a trace in a prompt log.

## 1. GitHub repository — ask once

When a code project starts, or when you pick up an existing one, ask the user (once):

- does the project already have a GitHub repository (or another remote)?
- or should you prepare a new one?

Check first what you can see yourself: `git remote -v`, an existing `.git` folder. Only ask
about what you cannot find out.

**Strict rule:** once the user has answered, remember it for the whole conversation and never
ask again. If the project has a `CLAUDE.md`, write the answer there so the next session does not
ask either. Creating, pushing to or publishing a repository always waits for the user's explicit
go-ahead.

## 2. Prompt log — after every request

Right after that, create the log file and keep it up to date on your own.

- If the project already has a log, use it: `historique_prompts.md`, `prompt-log.md`,
  `PROMPTS.md` or `changelog.md`. Otherwise create `prompt-log.md` at the root.
- Append one entry per user request, newest at the bottom. Never rewrite past entries.

Entry format:

```markdown
## YYYY-MM-DD — <short title>

**Prompt:** <the user's request, word for word; trim only if it is very long>
**Answer:** <the main points of your reply, in a few lines>
**Changes:** <what was actually added, changed or deleted — files and functions>
**Why:** <the goal behind the changes and the reasoning that led to them>
```

Write the entry in the language the user works in. Keep it short: the log is read by humans
months later, and by the next AI session in a few minutes.

## Why this exists

- **Public method.** Anyone reading the repository can see how it was built, what was asked
  and why each change happened.
- **Memory across sessions.** A conversation ends; the log stays. A new session reads the last
  entries instead of re-exploring the whole codebase.
- **Learning.** The "Why" line forces an explanation for every change, which is where the
  developer actually learns.
