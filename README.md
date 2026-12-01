<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="claude-code-workflows — skills, commands and hooks for Claude Code" src="assets/banner-light.svg" width="100%">
</picture>

# claude-code-workflows

The Claude Code setup I use every day, packaged as a plugin marketplace you can install in two commands.

I'm [Carlos](https://github.com/Loogatoxx), a student developer who builds with AI. Since May 2026 I've used Claude Code as the **lead agent** on my projects: I write the specs, Claude keeps the architecture and reviews, and other models (Codex, Gemini) produce code and assets from one-page briefs. These plugins are the habits that made that work: grilling myself before coding, logging every prompt, delegating without losing control, not burning tokens, and never committing a secret.

Each plugin is small, readable, and explained. Take the ones you need.

## Install

In Claude Code:

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install token-economy@loogatoxx
```

Replace `token-economy` with any plugin below. Restart Claude Code after installing a plugin that has hooks.

## What's inside

| | Plugin | Type | The problem it solves |
|---|---|---|---|
| 🔥 | **[grill-me](plugins/grill-me)** | command | You start building before you know what you want. `/grill-me` asks one sharp question at a time until goal, scope and success criteria are on the table. |
| 🌉 | **[multi-ai-bridge](plugins/multi-ai-bridge)** | skill | One model does everything and burns one quota. This sets Claude up as project lead and bridges it to **Codex** (bridge script) and **Gemini** (`agy-bridge` MCP) with one-page briefs and cross-reviews. |
| 🪙 | **[token-economy](plugins/token-economy)** | skill | Sessions get long, loops get expensive. Rules for when to open a new session, how to break a loop, when to delegate to a subagent, and how to keep the context short. |
| 🔐 | **[secret-guard](plugins/secret-guard)** | hook | An AI agent runs `git add -A && git commit` and your `.env` goes public. This hook blocks commits that contain `.env` files, signing keys or API keys. |
| 📏 | **[read-guard](plugins/read-guard)** | hook | Claude reads a 5,000-line log to find one error, and pays for it on every later call. This hook stops full reads of huge files and points to a targeted read. |
| 📓 | **[project-journal](plugins/project-journal)** | skill | Six months later, nobody knows why the code looks like this. A prompt log in every project: what was asked, what changed, and why. |
| ⚡ | **[auto-power](plugins/auto-power)** | skill | Every request runs at the same effort, easy or hard. Each answer ends with a choice of next step and the effort level it deserves. |
| 💥 | **[chaos-qa-engineer](plugins/chaos-qa-engineer)** | skill | The AI clicks through a feature once and says "it works". This stress-tests the UI — rage-clicks, open/cancel loops, poison inputs, hard refresh — and proves the fixes with real tests. |
| 🎓 | **[coach-dev](plugins/coach-dev)** | skill | AI writes code faster than you learn it. A daily 30–45 minute lesson on your own code: explain, predict, verify, with progress kept in plain files. |

Also in this repo:

- **[templates/](templates)** — a global `CLAUDE.md` and a project `CLAUDE.md` for a multi-agent project, the ones my setup is built on.
- **[tests/](tests)** — tests for both hooks: `python3 tests/test_hooks.py`.

## How these fit together

```
          you ── spec, decisions, sign-off
           │
     ┌─────▼──────┐   grill-me · project-journal · auto-power · token-economy
     │ Claude Code │   secret-guard · read-guard (hooks run on every tool call)
     │  (lead)     │
     └──┬──────┬───┘
 brief  │      │  brief                       multi-ai-bridge
  ┌─────▼──┐ ┌─▼───────┐
  │ Codex  │ │ Gemini  │   produce from one-page briefs,
  │ (code) │ │ (art/UI)│   then review each other's work
  └────────┘ └─────────┘
```

The rule that holds it together: **the reviewer is never the producer.** Codex code is reviewed by Gemini, Claude and Gemini code by Codex, and everything is checked by tests and a `git diff` before I commit.

You can see the full setup at work in **[Rouages](https://github.com/Loogatoxx/Rouages)**, a 3D tower defense built in five days by Claude Code, Codex and Gemini, with every brief and prompt in the repository.

## Repository layout

```
.claude-plugin/marketplace.json   the marketplace: one entry per plugin
plugins/<name>/
  .claude-plugin/plugin.json      plugin manifest
  commands/ · skills/ · hooks/    what the plugin adds to Claude Code
  README.md                       problem, install, example
templates/                        CLAUDE.md templates
tests/                            hook tests
assets/                           banner and its generator
```

## Conventions

- Public documentation in English. Code comments in French — it's my working language, and these files were written for my own projects first.
- Skills answer in the language you write in.
- Nothing here commits, pushes or publishes on its own: every outward action waits for your go-ahead.

## License

[MIT](LICENSE)
