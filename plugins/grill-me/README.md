# 🔥 grill-me

A slash command that interviews you before anything gets built.

## The problem

You ask an AI for "a login page" and get one — built on assumptions you never stated. The expensive mistakes are the ones made before the first line of code: the wrong goal, a missing constraint, an edge case nobody thought of.

## What it does

`/grill-me` puts Claude in interviewer mode. It does not plan, write or code anything. It:

- reads the relevant files first, so its questions are about *your* case, never generic;
- asks **one question at a time**, and only questions whose answer changes the outcome;
- offers concrete options ("A or B?") instead of open questions;
- pushes back on vague or contradictory answers and names blind spots;
- stops after 5–8 questions (or when you say "go") and writes a recap: goal, scope in/out, decisions, assumptions, success criterion — then waits for your validation.

It works for anything, not only code: a decision, a text to write, something to organise.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install grill-me@loogatoxx
```

## Example

```
/grill-me add offline mode to my music player
```

> **Q1.** Your player already caches the last 50 tracks in `cache/`. Is offline mode about *playing* those, or about letting the user choose what to download ahead of time?
>
> *(…five questions later…)*
>
> **Goal:** play any album the user pinned, with no network.
> **Out:** syncing play counts while offline.
> **Success:** airplane mode, open app, pinned album plays end to end.
> Shall I start?
