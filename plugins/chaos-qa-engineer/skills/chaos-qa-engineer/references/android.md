# Android (Kotlin / Jetpack Compose)

The six attacks, mapped to Android.

## Rage-click & concurrency
- A real rage-click in a Compose UI test — sequential `performClick()` calls wait for idle, so
  the UI recomposes between them and nothing races:
  ```kotlin
  composeTestRule.onNodeWithText("Save").performTouchInput { repeat(5) { click() } }
  ```
- Random input on the whole app: `adb shell monkey -p <package> -v 500`.
- Guard the action in the ViewModel (ignore while a job is active), not only with `enabled`.

## Mid-flight cancel
- Leave the screen while a coroutine runs. UI updates go through a `StateFlow` collected with
  `collectAsStateWithLifecycle()`; never touch a destroyed view.
- `viewModelScope` is cancelled when the ViewModel is cleared (the user left the screen): a save
  that must finish belongs in an application-scoped coroutine or in WorkManager.

## Lifecycle
- `remember` without a key keeps stale values when the item changes — use `remember(item.id)`.
- Dialog state reset on dismiss, not only on confirm.

## Navigation & persistence ("hard refresh")
- **Rotation / configuration change**: UI state in `rememberSaveable`, screen state in a
  `ViewModel` (+ `SavedStateHandle` for what must survive process death).
- **Activity destroyed**: Developer options → "Don't keep activities", then leave and return.
- **Real process death**: put the app in the background, run `adb shell am kill <package>`,
  then reopen it from recents — the screen must come back with its saved state.
