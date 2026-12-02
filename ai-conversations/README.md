# AI conversation archive — incomplete

`available-raw-messages.jsonl` preserves every retrievable user/assistant message and parent-child agent activity item from six task-related Codex threads and ten linked delegated-agent threads. Source thread and turn identifiers are retained.

**This archive is incomplete and does not satisfy README_uk.md 5.1.3 or 5.2–5.3.** Delegated-agent threads expose their agent responses but omit original prompts. The parent history exposes agent IDs/paths and wait events, not prompt payloads. Missing prompts were not invented or paraphrased. See `manifest.json` for coverage and source IDs.

The available items were scanned for common JWT, API-key, PEM, and credential-assignment patterns. No matches were found; no redactions were made. Missing prompts could not be scanned.
