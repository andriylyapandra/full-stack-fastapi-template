# AI conversation archive — incomplete

`available-raw-messages.jsonl` preserves the retrievable user/assistant messages and parent-child agent activity items from six task-related Codex threads and ten linked delegated-agent threads, with source IDs.

**This archive is incomplete and does not satisfy README_uk.md 5.1.3 or 5.2–5.3.** All ten delegated-agent threads return a final response but zero original user prompts; parent history exposes IDs/paths and wait events, not initial prompt payloads. No missing prompt was paraphrased or invented. See `manifest.json` for coverage.

The available items were scanned for common JWT, API-key, PEM, and credential-assignment patterns. No matches were found; no redactions were made. Missing prompts could not be scanned.
