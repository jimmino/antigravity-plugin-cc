---
name: cc-second-opinion
description: >-
  Ask a clean-room, read-only Claude Code (Opus) instance for an independent
  diagnosis, architectural judgement, or root-cause analysis with confidence,
  path:line evidence, and falsification criteria.
---

# Clean-Room Second Opinion via Claude Code (`/cc-second-opinion`)

Resolve `<plugin-root>` as the grandparent directory of this `SKILL.md`
(typically `~/.gemini/config/plugins/cc-bridge`).

## Invocation

Run one command (on Windows in Antigravity App, pass `BypassSandbox: true`):

- **Windows**:
  `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only second-opinion --dir <abs-project-dir> [--model opus|sonnet|haiku] [--effort high|xhigh|max] [--context-file <abs-file>] '<question>'`
- **macOS / Linux**:
  `<plugin-root>/scripts/cc-run --read-only second-opinion --dir <abs-project-dir> [flags] '<question>'`

## Rules

- Claude starts with zero memory of this conversation. Put the concrete symptom,
  constraints, and candidate files into `<question>` (or `--context-file`).
- Do not bias the question toward your preferred answer.
- Relay Claude's answer, confidence, `path:line` evidence, and falsification
  criteria faithfully, and open cited lines before acting.
