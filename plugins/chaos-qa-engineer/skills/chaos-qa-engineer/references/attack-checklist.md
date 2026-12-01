# Attack checklist

For each attack: the scenarios to run, the code smells to grep for, and the fix patterns.
Read only the sections in scope.

## 1. Rage-click & concurrency

**Scenarios**
- Click submit / delete / create 5 times in under a second → exactly one request, one new item.
- Start a save or a fetch, then immediately close the modal, switch tab, or press Back.
- Make the request fail (500, offline, thrown error) → the button comes back and an error shows.
- Fire two different actions that write the same data at once (save while delete is in flight).

**Code smells**
- `onClick={async () => { await save() }}` with no in-flight guard and no `disabled`.
- `setLoading(false)` written after an `await`, outside `finally`.
- `useEffect` that fetches without a cleanup (`AbortController`, an `ignore` flag).
- A slow, stale response that lands last and overwrites newer state; side effects
  (`navigate()`, toasts) that still run after the user left. (Since React 18, `setState` after
  unmount is a silent no-op — the danger is these, not a warning.)

**Fix patterns**
- In-flight guard with a ref (`if (busyRef.current) return; busyRef.current = true`) plus
  `disabled={isPending}` — the ref blocks clicks that arrive before the re-render.
- `try { … } catch { show error } finally { setLoading(false); busyRef.current = false }`.
- `AbortController` aborted in the effect cleanup; ignore the cancellation error on purpose
  (`AbortError` for `fetch`, `CanceledError` for axios), nothing else.
- Aborting does not undo a POST the server already received: for creates, add idempotency when
  it is cheap (client-generated id).

## 2. Lifecycle — the "dead button" syndrome

**Scenarios**
- Open → edit → cancel → reopen, four times: the form shows fresh data, every button responds.
- Delete, archive, update → the list, the counters and the detail view change without F5.
- Press Enter in a form inside a modal, Escape in a nested dialog: one action, not two.
- Click a button inside a clickable card or row: the card's own action must not fire.

**Code smells**
- `useState(props.item.name)` — initialised once, stale on reopen.
- A modal that is hidden with CSS instead of unmounted, keeping its old state.
- After a mutation, no cache invalidation (`invalidateQueries`, store update, refetch).
- `keydown` listeners on both `window` and the form; listeners added without removal.
- Nested `onClick` without `e.stopPropagation()`.

**Fix patterns**
- Reset the form on open, or give the form a ``key={`${item.id}-${openCount}`}`` to remount it.
- Update the store / invalidate the query in the mutation's success path.
- One owner per shortcut; remove listeners in cleanup; `e.stopPropagation()` on inner controls.

## 3. Monkey data

**Scenarios** — feed each input and each rendered field:
- `null`, `undefined`, `[]`, `{}`, `""`, `"   "` (whitespace only).
- A 500-character string with no spaces; a list of 500+ items.
- Emoji with modifiers (`👍🏽`), `"`, `'`, `<b>x</b>`, line breaks, `-1`, `0`, `NaN`, `1e21`.

**Code smells**
- Validation without `.trim()`; `Number(x)` or `parseInt` without `Number.isFinite`.
- `.map` on a value that can be `undefined`; `items[0].name` with no empty check.
- Flex children without `min-width: 0`; text without `overflow-wrap: anywhere`.
- Rendering hundreds of heavy rows with no pagination or virtualization.

**Fix patterns**
- Normalise at the boundary (trim, parse, clamp), then render from a clean value.
- Empty states for every list; optional chaining only where empty is legitimate.
- `min-width: 0` + `overflow-wrap: anywhere` on text containers; actions in a non-shrinking slot.
- Pagination or virtualization past a few hundred rows.

## 4. Navigation & persistence

**Scenarios**
- Browser Back / Forward in the middle of an edit or a multi-step wizard.
- Hard refresh (F5) mid-flow.
- Corrupt `localStorage` / `sessionStorage` (`{broken`, an old schema, a missing key) and junk
  URL params (`?id=abc`, `?step=99`) → the app starts, with defaults.

**Code smells**
- `JSON.parse(localStorage.getItem(k))` with no `try/catch` and no shape check.
- Wizard step taken from the URL with no bounds check.
- Unsaved edits lost with no warning.

**Fix patterns**
- `safeLoad(key, fallback)`: `try` parse → validate the shape → otherwise fallback (and rewrite).
- Clamp or reject URL params; redirect to a valid state.
- `beforeunload` warning only while the form is dirty.
