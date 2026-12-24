---
description: Verify the Antigravity CLI (`agy`) is installed and authenticated; offer to install it if missing
allowed-tools: ['Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" check)', 'Bash("${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" check)', AskUserQuestion]
---

Run:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" check
```

Then interpret the JSON output:

- If `installed: false`, use `AskUserQuestion` once to offer installation.
  Options:
  - `Install agy now (Recommended)` — run the official installer:
    ```bash
    curl -fsSL https://antigravity.google/cli/install.sh | bash
    ```
    This command is deliberately not pre-approved, so the user also sees
    Claude Code's own permission prompt before a remote script runs.
    Then re-run the check.
  - `Skip for now` — explain that `/agy-bridge:ask`, `/agy-bridge:offload`, `/agy-bridge:fanout`,
    `/agy-bridge:delegate`, `/agy-bridge:research`, `/agy-bridge:review`, `/agy-bridge:image` and
    `/agy-bridge:models` will all fail until `agy` is installed.

- If `installed: true` but `auth: missing`, tell the user to either:
  - run `!agy login` to sign in (`!agy login --no-browser` over SSH, which
    prints a URL and asks for the code instead of opening a browser); on
    builds older than 1.5.28, which have no `login`, run `!agy` once
    interactively instead, **or**
  - export `ANTIGRAVITY_API_KEY` in their shell rc and reload it.

  On agy 1.5.28 and later, `auth` comes from `agy login --status`, so it also
  reads `missing` after an `agy logout`. On older builds, or when that command
  errors or hangs, it only checks that agy's settings folder exists.

- If `installed: true` and `auth` is `api-key` or `oauth`, report that
  everything is ready — one short status line is enough.

## Capability fields

The check also reports what the installed `agy` build supports:

- `nativeModelFlag: true` — `agy` has its own `--model` flag, so `/agy-bridge:*`
  model selection is a plain flag pass-through and never touches the user's
  `settings.json`. This is the normal, preferred path.
- `nativeModelFlag: false` — an older build. Model selection still works, but
  the wrapper falls back to temporarily patching `settings.json` under a lock.
  Mention that updating `agy` (`agy update`) removes that fallback.
- `modelsSubcommand: false` — the build predates `agy models`, so the live
  catalogue and the intent aliases (`fast`, `balanced`, `deep`, …) are
  unavailable; only exact model names will work. Suggest `agy update`.
- `planMode: false` — the build has no `--mode` flag, so a run cannot be held
  read-only. `/agy-bridge:offload`, `/agy-bridge:fanout` and `/agy-bridge:review` refuse to run
  rather than send an unrestricted agent into the user's repository. `agy
  update` fixes it.
- `jsonOutput: false` — no `--output-format json`, or no `python3` on PATH.
  Offloading still works, but without token telemetry or the detection that
  tells a real answer from the narration of a turn cut short.
- `denyRules: false` — the build has no `--settings` flag, so an offload
  cannot carry the deny rules that block writes, commands, MCP tools and URL
  fetches. `--mode plan` alone does not hold a run read-only on agy 1.5, so
  `/agy-bridge:offload`, `/agy-bridge:fanout` and `/agy-bridge:review` refuse
  to run. `agy update` fixes it.
- `offload: true` — the read-only offload path is available (`planMode` and
  `denyRules` are both true).
