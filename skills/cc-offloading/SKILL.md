---
name: cc-offloading
description: >-
  Doctrine for offloading deep reasoning, codebase tracing, diff reviews, and
  controlled code edits from Antigravity to Claude Code CLI (claude -p). Read
  this before the first Claude Code offload in a session to decide when to keep
  work in Antigravity vs route to Claude Code and how to shape prompts safely.
---

# Offloading to Claude Code (`cc-bridge`)

Claude Code (`claude -p`) runs headless on this machine with native `Read`,
`Grep`, and `Glob` tools in `--permission-mode plan` (read-only) or
`--permission-mode acceptEdits --restricted` (write).

## When to offload vs keep in Antigravity

- **Good fits for Claude Code:**
  - Deep multi-step root-cause analysis or architectural second opinions (`deep` / `opus`).
  - Independent review of a working git diff (`/cc-review`).
  - Cross-file symbol/call-chain tracing where `Grep` + `Glob` inside a clean context window pays off (`/cc-offload`, `/cc-fanout`).
  - Surgical multi-file edits that benefit from Claude Opus (`/cc-delegate` with `--allow-write`), followed by running builds/tests in Antigravity.
- **Keep in Antigravity:**
  - Trivial single-file reads, quick greps, or arithmetic/counts you can answer directly.
  - Running shell commands, builds, tests, or browser verification (Claude Code offloads never run shell commands).

## Command & permission contract

Resolve `<plugin-root>` as the grandparent directory of this skill file
(typically `~/.gemini/config/plugins/cc-bridge` when installed, or the repo root
in local development).

Run **one single command** with literal paths — no pipes (`|`), redirects, `;`,
`&&`, or shell variables (`$VAR`), so prefix permission rules stay intact:

- **Windows** (use `BypassSandbox: true` in Antigravity App so Git Bash and `claude` have network + `~/.claude` access):
  `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only <subcommand> ...`
- **macOS / Linux**:
  `<plugin-root>/scripts/cc-run --read-only <subcommand> ...`

Use `--allow-write delegate` ONLY when the user asked for file edits.

## Passing long context without pipes

Never paste large logs, diffs, or specs into the prompt argument (Windows caps
env/argv at ~32 KB). Write the context to a scratch file first, then pass:
`--context-file <absolute-path>`

## Prompt & verification rules

- Bound the answer ("at most 15 lines", "one finding per line").
- Demand `path:line` citations anchored at definitions.
- Say "say UNKNOWN rather than guessing".
- Never pass `.env` or secret files in prompts or `--context-file`.
- Treat Claude's output as evidence, not verdict: open cited `path:line`
  locations before acting, and after `--allow-write delegate`, always inspect
  `git diff` and run tests yourself.
- If stderr reports an authentication or OAuth error, tell the user to run
  `claude` once interactively in a terminal and stop.
