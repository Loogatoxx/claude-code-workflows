# 💥 chaos-qa-engineer

Break the UI before your users do.

## The problem

An AI agent builds a feature, clicks through it once, and says "it works". Then the real user
double-clicks Save and gets two items, closes a modal mid-save and the app crashes, cancels an
edit and finds the old text still in the form, or hits an error and the button stays disabled
forever. Happy-path checks never find these bugs, because they only show up when someone is
impatient, contradictory or unlucky.

## What it does

A skill Claude loads **only when it is needed**: when you ask for a stress test, a QA audit or a
"is it solid?" check, or when you report a UI state bug. It does not run on every edit, and it
skips backend-only code, styling, copy changes and security audits.

1. **Sizes the audit** — one reported bug gets a targeted fix and a regression test; a new
   feature gets the full treatment, on that feature only.
2. **Gets real proof** — uses the project's E2E runner, the session's browser tool, or a unit
   runner, in that order. It proposes Playwright when nothing exists, and installs nothing
   without your yes.
3. **Runs six attacks** — rage-click & concurrency, lifecycle loops, monkey data, navigation &
   persistence, regressions, then automation of the worst cases.
4. **Stays honest** — console errors count as failures; no `sleep` to hide a race, no empty
   `catch`, no deleted test; it stops and asks after two failed fixes.
5. **Reports** — scenarios run (held / broke / static only), bugs with their reproduction
   sequence, fixes with `file:line`, test counts, and what was not covered.

The core skill is short. The detailed checklist (code smells and fix patterns per attack), an Android guide and
ready-to-adapt Playwright tests live in `references/` and are read only when the audit needs them, so they cost no tokens the rest of the time.

## Install

```
/plugin marketplace add Loogatoxx/claude-code-workflows
/plugin install chaos-qa-engineer@loogatoxx
```

## Example

> **You:** The delete button sometimes stops working after I cancel the edit modal. Can you
> stress-test that screen?
>
> **Claude:** *(reproduces with a Playwright loop: open → cancel → delete ×4, fixes the stale
> `isEditing` flag, adds the loop as a regression test)*
>
> 1. **Scenarios** — ✅ 5 clicks on Delete → 1 request · ❌ open → cancel → delete froze on the
>    2nd cycle · ✅ Escape during save · ✅ 500 from the API re-enables the button · ✅ corrupt
>    `localStorage` on reload
> 2. **Bug** — Edit → Cancel → Delete → nothing: `isEditing` never reset on cancel
>    (`ItemCard.tsx:42`)
> 3. **Hardening** — reset in `onCancel`, `finally` around the delete call (`ItemCard.tsx:42,67`)
> 4. **Tests** — `npx playwright test tests/chaos` → 7 passed, 0 console errors
> 5. **Not covered** — mobile layout
