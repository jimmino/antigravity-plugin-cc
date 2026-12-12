---
name: cc-delegate
description: >-
  Delegate a controlled code edit to Claude Code CLI (--allow-write) held to
  --dir via --restricted and agent/git/editor config deny rules, with no shell
  execution. Use only when the user explicitly asked for file changes.
---

# Controlled Write Delegation to Claude Code (`/cc-delegate`)

Resolve `<plugin-root>` as the grandparent directory of this `SKILL.md`
(typically `~/.gemini/config/plugins/cc-bridge`).

## Safety contract

- Use `/cc-delegate` ONLY when the user asked for code or file changes.
- `--allow-write` MUST be argument #1, and `--dir <abs-project-dir>` is
  mandatory (home folders and drive roots are rejected).
- Claude runs with `Read,Grep,Glob,Edit,Write`, `--permission-mode acceptEdits`,
  `--restricted`, and deny rules blocking `.agents`, `.gemini`, `.claude`,
  `.git`, `.husky`, `.vscode`, and `.mcp.json`.
- Claude cannot run shell commands, so you MUST inspect `git diff` and run
  builds/tests yourself afterwards.

## Invocation

Run one command (on Windows in Antigravity App, pass `BypassSandbox: true`):

- **Windows**:
  `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --allow-write delegate --dir <abs-project-dir> [--model opus|sonnet] [--effort high] [--add-dir <abs-dir>] [--context-file <abs-file>] [--resume <session-id>] '<task>'`
- **macOS / Linux**:
  `<plugin-root>/scripts/cc-run --allow-write delegate --dir <abs-project-dir> [flags] '<task>'`

## Post-edit verification

1. Review the changed `path:line` list returned by Claude.
2. Run `git diff` to verify every edit.
3. Run the project's build, lint, and test suite yourself.
4. If handing off multi-step state between Antigravity and Claude Code, update
   `.agents/HANDOFF.md`.
