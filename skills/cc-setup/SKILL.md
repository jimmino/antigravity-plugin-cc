---
name: cc-setup
description: >-
  Verify Claude Code CLI readiness for Antigravity offloading: checks claude
  binary/WSL runtime, version, --restricted, --json-schema, --resume, python3,
  git, and agy permissions.allow rules. Use when setting up or troubleshooting
  cc-bridge.
---

# Claude Code Bridge Setup (`/cc-setup`)

Resolve `<plugin-root>` as the grandparent directory of this `SKILL.md`
(typically `~/.gemini/config/plugins/cc-bridge`).

Run one command (on Windows in Antigravity App, pass `BypassSandbox: true`):

- **Windows**:
  `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only check`
- **macOS / Linux**:
  `<plugin-root>/scripts/cc-run --read-only check`

## Reporting the result

1. Summarize the JSON fields: `installed`, `runtime` (`native` or `wsl`),
   `path`, `version`, and `supports` (`restricted`, `json_schema`, `resume`,
   `python3`, `git`).
2. If `installed` is `false`, instruct the user to install Claude Code CLI and
   sign in once interactively with `claude`.
3. If `supports.restricted` is `false`, note that read-only offloads still
   work, while `/cc-delegate` (`--allow-write`) requires `claude update`.
4. If `agy_permissions.read_only_rule` is `absent`, show the exact rule the
   user can add to `permissions.allow` in `~/.gemini/antigravity-cli/settings.json`
   for headless `agy -p`:
   - Windows: `"command(pwsh -NoProfile -File <plugin-root>\\scripts\\cc-run.ps1 --read-only)"`
   - macOS/Linux: `"command(<plugin-root>/scripts/cc-run --read-only)"`
   Recommend keeping `--allow-write` out of `permissions.allow` so write
   delegations still prompt for approval.
