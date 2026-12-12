---
name: cc-fanout
description: >-
  Run multiple independent read-only Claude Code offload jobs in parallel with
  throttling, either from a JSON jobs file or repeated --prompt arguments.
---

# Parallel Claude Code Offload (`/cc-fanout`)

Resolve `<plugin-root>` as the grandparent directory of this `SKILL.md`
(typically `~/.gemini/config/plugins/cc-bridge`).

## Invocation

For 2-3 short questions, use repeated `--prompt`:

- **Windows** (`BypassSandbox: true` in Antigravity App):
  `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only fanout --dir <abs-project-dir> --throttle 3 --prompt '<q1>' --prompt '<q2>'`
- **macOS / Linux**:
  `<plugin-root>/scripts/cc-run --read-only fanout --dir <abs-project-dir> --throttle 3 --prompt '<q1>' --prompt '<q2>'`

For heterogeneous jobs (different folders, models, or context files), write a
JSON array file to your scratch directory first (use forward slashes in Windows
paths, e.g. `C:/Data/App`):

```json
[
  {"label": "auth", "dir": "C:/Data/App/auth", "model": "balanced", "prompt": "Trace token validation; cite path:line"},
  {"label": "billing", "dir": "C:/Data/App/billing", "model": "deep", "prompt": "List retry edge cases; cite path:line"}
]
```

Then run:
`pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only fanout --jobs <abs-jobs.json> --throttle 3`

## Rules

- Always read-only (`--read-only` first).
- Report any failed jobs (`exit != 0`) explicitly alongside the successful
  sections.
- Verify cited `path:line` locations before acting.
