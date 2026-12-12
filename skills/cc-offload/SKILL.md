---
name: cc-offload
description: >-
  Offload a read-only codebase search, symbol trace, or deep analysis question
  to Claude Code CLI (claude -p in plan mode with Read, Grep, Glob) and return
  a short, path:line-cited answer.
---

# Read-Only Offload to Claude Code (`/cc-offload`)

Read the `cc-offloading` skill first if you have not already this session.

Resolve `<plugin-root>` as the grandparent directory of this `SKILL.md`
(typically `~/.gemini/config/plugins/cc-bridge`).

## Invocation

Run one single command (no pipes, redirects, `;`, or `&&`). On Windows in
Antigravity App, pass `BypassSandbox: true`:

- **Windows**:
  `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only offload --dir <abs-project-dir> [--model fast|balanced|deep|opus|sonnet|haiku] [--effort low|medium|high|xhigh|max] [--add-dir <abs-dir>] [--context-file <abs-file>] [--json-schema <file-or-json>] [--resume <session-id>] [--fallback] '<question>'`
- **macOS / Linux**:
  `<plugin-root>/scripts/cc-run --read-only offload --dir <abs-project-dir> [flags] '<question>'`

## Tier guidance

- `fast` (`haiku`): cheap triage, quick symbol lookups.
- `balanced` (`sonnet`, default): everyday codebase analysis and tracing.
- `deep` (`opus`): complex reasoning, subtle bugs, architecture trade-offs.

## Rules

- Put every flag before `<question>`. Inside single quotes in PowerShell, write
  a literal single quote as `''`.
- For large logs or background context, write a scratch file first and pass
  `--context-file <abs-path>`.
- Ask for a bounded answer with `path:line` citations.
- Relay the telemetry line (`model/effort`, seconds, turns, cost, and `session`
  ID if present for `--resume` follow-ups).
- Verify cited `path:line` references before acting on them.
