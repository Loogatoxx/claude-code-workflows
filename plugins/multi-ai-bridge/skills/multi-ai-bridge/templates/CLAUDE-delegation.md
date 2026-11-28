## Delegation (Claude = project lead)

- **Delegate by brief** (`tasks/README.md`): one page max, with the allowed files, the contract and the test command.
  - Codex: `./scripts/codex_bridge.sh write <model> <effort> tasks/Txx.md` (run in the background).
  - Gemini: `agy-bridge` MCP tools — **always pass `model` explicitly**.
- **Verify without re-reading everything**: run the tests + `git diff` of the allowed files. Stage (`git add`) what you validated.
- **The reviewer is never the producer**: Codex code → reviewed by Gemini (`adversarial_review`); Claude or Gemini code → reviewed by Codex (`codex_bridge.sh review`).
- **Anti-loop**: two failures in a row on the same point → stop and ask the user.
- Delegated agents never commit; commits wait for the user's go-ahead.
