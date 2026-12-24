# Plugin layout

How `plugins/agy/` is put together, for contributors. Paths are relative to
that folder. For install and usage,
see the [README](README.md); for what the listing shows, see
[plugins/agy/README.md](plugins/agy/README.md).

## Layout

- `commands/` — slash commands: `/agy-bridge:setup`, `/agy-bridge:models`, `/agy-bridge:ask`,
  `/agy-bridge:offload`, `/agy-bridge:fanout`, `/agy-bridge:second-opinion`, `/agy-bridge:bridge`,
  `/agy-bridge:delegate`, `/agy-bridge:research`, `/agy-bridge:review`, `/agy-bridge:profile`,
  `/agy-bridge:stats`, `/agy-bridge:help`.
- `agents/runner.md` — the `agy-bridge:runner` subagent (thin forwarder around the
  Antigravity CLI). It and `agy-bridge:offload` run on Haiku.
- `agents/offload.md` — the `agy-bridge:offload` subagent (read-only bulk read, returns
  a short cited answer).
- `skills/antigravity-cli/` — internal runtime skill, used only inside the
  `agy-bridge:runner` subagent.
- `skills/offloading/` — the offload doctrine: what is worth offloading, how to
  shape the prompt, how far to trust the answer. User-invocable.
- `scripts/agy-run.sh` — bash wrapper that locates `agy`, checks auth,
  resolves model aliases against the live catalogue, and runs `agy`. Its
  subcommands are `check`, `models`, `ask`, `offload`, `fanout`, `review`,
  `second-opinion`, `ask-claude`, `bridge`, `profile`, `stats` and
  `help`.
- `scripts/bridge/` — what `/agy-bridge:bridge install` copies into `agy`'s
  customization folder: the `ask-claude` launcher that `agy` calls, its
  PowerShell front end for Windows, and the `SKILL.md` template that tells
  `agy` how to call it. The launcher runs `agy-run.sh ask-claude` from the
  installed plugin version, so its own path never changes.
- `scripts/claude-bridge.sh` — the part of the wrapper that runs Claude Code:
  `second-opinion`, `ask-claude` and `bridge`. `agy-run.sh` sources it. It is
  a separate file because the plugin directory takes no script over 131072
  bytes.

- `scripts/py/` — the wrapper's Python helpers, one small program per file, so
  that every line the plugin runs can be reviewed.
- `scripts/text/` — the longer messages, usage texts and prompt guards the
  wrapper prints. `@NAME@` placeholders are filled in when they are printed.

The evals are outside the plugin, in [`evals/agy-bridge/`](evals/agy-bridge):

- Cases for `claude plugin eval` that check how Claude follows
  the `agy-bridge:offloading` doctrine. Each case is a folder with a
  `case.yaml` and a `scaffold.sh`, named by what it checks: `route-*` (offload
  or not), `shape-*` (how the prompt is written), `result-*` (what Claude does
  with the answer), `safety-*` (what must never reach agy) and `positive-*`
  (offloads that should happen).

Tests for the wrapper live in [`tests/`](tests) at the repo root:

```bash
bash tests/run-tests.sh
```

They are hermetic: a throwaway `HOME`, a fake `agy` and a fake `claude` in
`tests/fixtures/`, no network and no quota spend.

The evals test Claude's behaviour, not the wrapper. They use the same fake
`agy`, so they spend no Antigravity quota, but every agent turn runs on your
Claude login:

```bash
bash evals/agy-bridge/run.sh
```

`claude plugin eval` needs its sandbox, so run them from Linux, macOS or WSL,
not from Windows. [`evals/agy-bridge/README.md`](evals/agy-bridge/README.md)
covers the setup, the cases and the grader conventions.

## Model selection

No model name is hardcoded anywhere in this directory. `agy models` is the
source of truth; the wrapper caches it and resolves aliases against it, so a
new Gemini or Claude generation needs no change here. If you are editing a
command or the subagent, do not add a model list — point at `/agy-bridge:models`
instead. That includes the offload fallback chain, which is expressed as
aliases and resolved at runtime.

## Two paths through the wrapper

`ask`, `delegate` and `research` are pass-throughs: whatever `agy` would do
normally, it does.

`offload`, `fanout` and `review` are not. They run `agy --mode plan` and pass
session-only deny rules with `--settings` (`write_file`, `command`, `mcp`,
`read_url`, `execute_url`, `download_url`), so the model cannot write or shell
out. Plan mode alone only asks the model to plan first; the deny rules are what
agy enforces, and they beat the user's own allow rules. The commands also
prepend a guard that bans `.env` reads and demands `path:line` citations, take
long context on stdin as a workspace file rather than on the command line, and
parse `--output-format json` for telemetry and for the detection that tells a
real answer from the narration of a turn cut short. A headless run has no tool
that lists or searches a folder, so they also write a map of the workspace for
the model to read. On a build with no `--mode` or no `--settings` flag they
refuse to run rather than silently drop the read-only guarantee.

Without `--model`, every path takes its model from the profile
(`agy-run.sh profile`): `gemini` keeps the original defaults, `claude` uses
the Claude models inside `agy`. Each `agy` and `claude` run adds one line to
the usage ledger that `agy-run.sh stats` sums.

`second-opinion --via claude` and `ask-claude` do not run `agy` at all: they start a
headless Claude Code through one shared runner, which loads only the user's
settings and no MCP servers. `ask-claude` is the side `agy` calls. It stays
read-only unless `--allow-write`, and a write run fails closed on a Claude
Code build without `--restricted`.

## Native Antigravity plugin (`cc-bridge`, repo root)

The same repository also ships a native Antigravity plugin for the reverse
direction (Antigravity App / `agy` CLI driving Claude Code CLI) without
requiring Claude Code's plugin cache:

- `.antigravity-plugin/plugin.json` & `.antigravity-plugin/README.md` —
  Antigravity manifest (`name: cc-bridge`) and plugin card documentation.
- `assets/logo.svg` — bundled square SVG icon for the plugin card.
- `scripts/cc-run.sh` — self-contained Bash 3.2 wrapper around `claude -p`
  (`check`, `offload`, `fanout`, `review`, `second-opinion`, `delegate`,
  `stats`, `help`) with a strict `--read-only` / `--allow-write` first-argument
  contract for prefix permission matching, `--context-file` for pipe-free
  context transfer, `.env*` stripping, `--restricted` + config deny list on
  write runs, optional WSL fallback (`CC_RUNTIME=auto|windows|wsl`), and the
  same shared usage ledger (`~/.local/state/agy-plugin/usage.tsv`).
- `scripts/cc-run` & `scripts/cc-run.ps1` — fixed POSIX and Windows PowerShell
  entry points (base64 NUL-delimited `CC_BRIDGE_ARGV` transport on Windows).
- `skills/cc-*/SKILL.md` — slash-invocable Antigravity skills (`/cc-setup`,
  `/cc-offload`, `/cc-fanout`, `/cc-review`, `/cc-second-opinion`,
  `/cc-delegate`, `/cc-stats`, plus `cc-offloading` doctrine).
- `agents/cc-offload.md` & `agents/cc-coder.md` — `flash`-tier Antigravity
  background subagents.

## Why this layout

Mirrors the conventions used by
[`openai/codex-plugin-cc`](https://github.com/openai/codex-plugin-cc), trimmed
down: no Node runtime, no broker, no review-gate hook. Plain Bash plus two
subagents.
