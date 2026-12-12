# CC Bridge — Claude Code Integration for Antigravity

Offload deep reasoning, multi-file symbol tracing, git diff reviews, parallel read-only investigations, and controlled code edits from **Antigravity App** or **Antigravity CLI (`agy`)** to your local **Claude Code CLI (`claude -p`)**.

This repository ships both directions in one unit:
- **Claude Code -> Antigravity (`agy-bridge`)**: via `.claude-plugin/marketplace.json` (`./plugins/agy`).
- **Antigravity -> Claude Code (`cc-bridge`)**: via `.antigravity-plugin/plugin.json` (this plugin).

Both directions share the same usage ledger (`~/.local/state/agy-plugin/usage.tsv`), secret-stripping rules (`.env*` excluded), and hermetic test suite.

## Prerequisites

1. **Claude Code CLI (`claude`)** installed and signed in (`claude` run once interactively). On Windows, native `claude.exe` is preferred; if only installed in WSL, `cc-run.sh` can bridge via `wsl.exe` (`CC_RUNTIME=auto|windows|wsl`).
2. **Git for Windows** (on Windows, provides `bin\bash.exe`) and **Python 3** (for JSON telemetry and fanout job parsing).

## Included Skills & Subagents

| Skill | Mode | Purpose |
| :--- | :--- | :--- |
| `/cc-setup` | Read-only | Verify `claude`, `--restricted`, `--json-schema`, `--resume`, and `agy` allow rules |
| `/cc-offload` | Read-only | Codebase search/analysis with `Read,Grep,Glob` in plan mode (`fast`/`balanced`/`deep`) |
| `/cc-fanout` | Read-only | Throttled parallel read-only offload jobs (`--jobs` or repeated `--prompt`) |
| `/cc-review` | Read-only | Independent review of `git diff HEAD` with `.env*` files stripped automatically |
| `/cc-second-opinion` | Read-only | Clean-room diagnosis (answer, confidence, `path:line` evidence, falsification) |
| `/cc-delegate` | Write (`--allow-write`) | Controlled `Edit`/`Write` inside `--dir` via `--restricted` + config deny list |
| `/cc-stats` | Read-only | Shared Google-plan vs Claude-plan usage ledger + live `agy usage` quota |
| `cc-offloading` | Doctrine | When to keep work in Antigravity vs offload to Claude Code |

Bundled background subagents:
- `cc-offload` (read-only dispatcher, `flash` tier)
- `cc-coder` (controlled write dispatcher, `flash` tier)

## Permissions (Headless `agy -p` and Antigravity App)

All commands use a single fixed entry point with `--read-only` or `--allow-write` as argument #1 so one prefix rule covers all read-only operations while keeping writes gated separately:

- **Windows**: `pwsh -NoProfile -File <plugin-root>\scripts\cc-run.ps1 --read-only ...`
- **macOS / Linux**: `<plugin-root>/scripts/cc-run --read-only ...`

In the Antigravity App on Windows, commands invoking `claude` must run outside the network-isolated sandbox (`BypassSandbox: true`) so `claude` can reach Anthropic and read `~/.claude`.
