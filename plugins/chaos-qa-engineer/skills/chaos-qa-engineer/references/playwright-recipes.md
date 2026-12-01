# Playwright recipes

Copy the pieces you need; adapt selectors, URLs and API routes to the project.

## Setup (only after the user said yes)

```bash
npm i -D @playwright/test
npx playwright install chromium
```

Minimal `playwright.config.ts` that starts the dev server:

```ts
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: 'tests/chaos',
  use: { baseURL: 'http://localhost:5173' },
  webServer: { command: 'npm run dev', url: 'http://localhost:5173', reuseExistingServer: true },
});
```

Run: `npx playwright test tests/chaos --reporter=line`.

## Fixture: every console error fails the test

```ts
// tests/chaos/fixtures.ts
import { test as base, expect } from '@playwright/test';

export const test = base.extend<{ errors: string[] }>({
  errors: [
    async ({ page }, use) => {
      const errors: string[] = [];
      page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
      page.on('pageerror', (e) => errors.push(e.message));
      await use(errors);
      expect(errors, 'console errors / uncaught exceptions').toEqual([]);
    },
    { auto: true },
  ],
});
export { expect };
```

When a test causes an error on purpose (a mocked 500 logs "Failed to load resource"), remove
that exact entry from `errors` before the test ends — never disable the check.

## Rage-click: the action fires once

```ts
import { test, expect } from './fixtures';

test('rage-click on Save creates one item', async ({ page }) => {
  let posts = 0;
  await page.route('**/api/items', async (route) => {
    if (route.request().method() === 'POST') {
      posts++;
      await new Promise((r) => setTimeout(r, 500)); // slow server widens the race window
    }
    await route.continue();
  });
  await page.goto('/');
  const done = page.waitForResponse(
    (r) => r.request().method() === 'POST' && r.url().includes('/api/items'),
  );
  await page.getByRole('button', { name: 'Save' }).click({ clickCount: 5 });
  await done;                                     // count only after the slow response landed
  expect(posts).toBe(1);
  await expect(page.getByRole('button', { name: 'Save' })).toBeEnabled();
});
```

No network (data in `localStorage` or in memory)? Count the rendered items instead of requests.

## Error path: the button never stays dead

```ts
test('failed save re-enables the button', async ({ page, errors }) => {
  await page.route('**/api/items', (route) =>
    route.request().method() === 'POST'           // only the save fails, not the initial load
      ? route.fulfill({ status: 500, body: 'boom' })
      : route.fallback(),
  );
  await page.goto('/');
  const save = page.getByRole('button', { name: 'Save' });
  await save.click();
  await expect(page.getByRole('alert')).toBeVisible();
  await expect(save).toBeEnabled();
  const expected = /Failed to load resource.*status of 500/;   // the mocked 500, nothing else
  errors.splice(0, errors.length, ...errors.filter((e) => !expected.test(e)));
});
```

## Mid-flight cancel: no update after unmount

```ts
test('closing the modal during a save does not crash', async ({ page }) => {
  await page.route('**/api/items', async (route) => {
    if (route.request().method() === 'POST') await new Promise((r) => setTimeout(r, 1000));
    await route.continue();
  });
  await page.goto('/');
  await page.getByRole('button', { name: 'New item' }).click();
  await page.getByRole('button', { name: 'Save' }).click();
  await page.keyboard.press('Escape');            // or page.goBack()
  await page.waitForTimeout(1500);                // let the slow request land — the one wait
                                                  // that is legitimate: it is the scenario
  await expect(page.getByRole('button', { name: 'New item' })).toBeEnabled();
});
```

## Open → cancel loop: no stale data, no dead button

```ts
test('open/edit/cancel four times', async ({ page }) => {
  await page.goto('/');
  for (let i = 0; i < 4; i++) {
    await page.getByRole('button', { name: 'Edit' }).first().click();
    const name = page.getByLabel('Name');
    await expect(name).not.toHaveValue(`dirty-${i - 1}`);
    await name.fill(`dirty-${i}`);
    await page.getByRole('button', { name: 'Cancel' }).click();
    await expect(page.getByRole('dialog')).toBeHidden();
  }
});
```

## Poison inputs: nothing crashes, nothing overflows

```ts
// Text field. For an <input type="number">, fill() throws on 'NaN' or 'abc': test those
// values through the keyboard (page.keyboard.type) or skip them.
const poison = ['', '   ', '😀👍🏽', `"'<b>x</b>`, 'a\nb', 'x'.repeat(500), '-1', '0', 'NaN'];

test.describe('poison inputs', () => {
  test.use({ viewport: { width: 360, height: 640 } });   // overflow shows on small screens

  for (const value of poison) {
    test(`input survives ${JSON.stringify(value).slice(0, 20)}`, async ({ page }) => {
      await page.goto('/');
      await page.getByLabel('Name').fill(value);
      await page.getByRole('button', { name: 'Save' }).click();
      const noHorizontalOverflow = await page.evaluate(
        () => document.documentElement.scrollWidth <= document.documentElement.clientWidth,
      );
      expect(noHorizontalOverflow).toBe(true);
    });
  }
});
```

## Corrupt storage and hard refresh: the app recovers

```ts
test('corrupt localStorage does not crash the app', async ({ page }) => {
  // Seed once: addInitScript reruns on every navigation, so guard it, or a reload would
  // re-corrupt the value the app just repaired.
  await page.addInitScript(() => {
    try {
      if (!sessionStorage.getItem('seeded')) {
        localStorage.setItem('app-state', '{broken');
        sessionStorage.setItem('seeded', '1');
      }
    } catch {}                                    // frames without storage access
  });
  await page.goto('/');
  await expect(page.getByRole('main')).toBeVisible();
  await page.reload();                            // the repaired state must survive a reload
  await expect(page.getByRole('main')).toBeVisible();
});

test('refresh in the middle of the wizard', async ({ page }) => {
  await page.goto('/wizard');
  await page.getByRole('button', { name: 'Next' }).click();
  await page.reload();
  await expect(page.getByRole('main')).toBeVisible();
  await page.goto('/wizard?step=99');            // junk URL param
  await expect(page.getByRole('main')).toBeVisible();
});
```

## 500+ items: the list stays usable

```ts
test('500 items render in under 3 s', async ({ page }) => {
  const items = Array.from({ length: 500 }, (_, i) => ({ id: i, name: `Item ${i}` }));
  await page.route('**/api/items', (route) => route.fulfill({ json: items }));
  const start = Date.now();
  await page.goto('/');
  await expect(page.getByText('Item 0')).toBeVisible();
  expect(Date.now() - start).toBeLessThan(3000);
  await page.mouse.move(400, 300);                // wheel scrolls what is under the pointer
  await page.mouse.wheel(0, 20000);               // scroll must not freeze
  await expect(page.getByRole('button', { name: 'New item' })).toBeEnabled();
});
```
