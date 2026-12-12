---
name: cc-stats
description: >-
  Show unified usage statistics across both directions of the bridge (Google
  plan via agy and Claude plan via claude -p) from the shared ledger, plus live
  Google plan quota from agy usage.
---

# Shared Bridge Usage Stats (`/cc-stats`)

Resolve `<plugin-root>` as the grandparent directory of this `SKILL.md`
(typically `~/.gemini/config/plugins/cc-bridge`).

Run one command (on Windows in Antigravity App, pass `BypassSandbox: true`):

- **Windows**:
  `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only stats [--days 30 | --all] [--no-quota]`
- **macOS / Linux**:
  `<plugin-root>/scripts/cc-run --read-only stats [--days 30 | --all] [--no-quota]`

Relay the ledger summary (Google plan vs Claude plan runs, tokens, and
API-equivalent cost) and the live `agy usage` quota section verbatim.
