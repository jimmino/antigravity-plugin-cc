# agy-bridge — Antigravity CLI plugin for Claude Code

Use Google's [Antigravity CLI (`agy`)](https://antigravity.google/) from
inside Claude Code. Delegate tasks, run quick prompts, offload bulk reads, or
get a second-opinion code review — without leaving your editor. With the
`claude` profile, that work runs on the Claude models your Google plan offers
inside `agy`, so it spends Google's quota instead of your Claude subscription.

This plugin is for Claude Code users who already use (or want to start using)
Antigravity and want a smooth way to call it from the workflow they already
have. Intentionally small: no Node runtime, no broker, no review-gate hook —
just Bash and `agy`.

The same repository also ships **`cc-bridge`**, a native Antigravity plugin
(`.antigravity-plugin/plugin.json`) for the reverse direction: Antigravity App
and `agy` CLI offloading deep reasoning, codebase search, git diff reviews,
parallel fanout, and controlled edits to your local Claude Code CLI (`claude -p`),
sharing the same usage ledger and `.env*` secret exclusions.

## What you get

- **`/agy-bridge:setup`** — verify `agy` is installed and authenticated; can install
  it for you if it is missing.
- **`/agy-bridge:models [--refresh]`** — list the models your `agy` build actually
  offers right now, plus the alias mapping.
- **`/agy-bridge:ask [--model <m>] [--effort <e>] <prompt>`** — one-shot prompt
  through `agy -p`; returns the raw response.
- **`/agy-bridge:delegate [--background] [--model <m>] [--effort <e>] <task>`** — hand
  a task to `agy`. `--background` for long jobs.
- **`/agy-bridge:research [--background] [--model <m>] [--effort <e>] <topic>`** —
  delegate a deep-research investigation; wraps the topic in a structured
  prompt.
- **`/agy-bridge:image <description>`** — generate an image with `agy`'s built-in
  `generate_image` tool (Imagen under the hood). Optional `--name` and
  `--output`.
- **`/agy-bridge:review [--model <m>] [focus]`** — ask Antigravity to review your
  current `git diff`, read-only, with the diff piped in as a context file.
- **`/agy-bridge:offload [--model <m>] [--dir <p>] [--add-dir <p>] <question>`** — a
  read-only bulk read: `agy` reads the files, a short cited answer comes back,
  and the bulk tokens never enter your Claude Code context. Long context is
  piped in behind `--stdin`.
- **`/agy-bridge:fanout (--jobs <f> | --prompt <t>...) [--throttle N]`** — several
  offload jobs at once. Each call takes 1-3 minutes, so concurrency is the win.
- **`/agy-bridge:second-opinion [--via claude|agy] [--model opus|sonnet|haiku] <question>`**
  — an independent, read-only answer from Claude that has not seen your
  conversation: a fresh Claude Code (your Claude plan), or a Claude model
  inside `agy` (the Google plan).
- **`/agy-bridge:profile [show|claude|gemini]`** — which model each command uses when
  you give no `--model`. `claude` moves the work onto `agy`'s Claude models.
- **`/agy-bridge:stats [--days N | --all] [--no-quota]`** — runs and tokens
  per model, split between the Google plan and your Claude plan. Below that,
  the Google plan quota left per model group, weekly and per 5 hours, live
  from `agy usage` (agy 1.5.22 and later). `--no-quota` leaves that part out.
- **`/agy-bridge:bridge [status|install|uninstall]`** — the other direction: `agy`
  drives and Claude Code does the work. Installs a launcher at a fixed path
  that `agy` can call, and an `ask-claude` skill that tells `agy` how.
  Read-only unless `agy` passes `--allow-write`.
- **`/agy-bridge:help`** — show all commands and the live model/alias table.
- **`agy-bridge:runner` subagent** — thin forwarding wrapper around the Antigravity
  CLI; available as `subagent_type: "agy-bridge:runner"` for programmatic
  delegation.
- **`agy-bridge:offload` subagent** — the read-only offload path, for delegating a
  wide read without its output landing in the parent context.
- **`agy-bridge:offloading` skill** — the doctrine behind the offload commands: what
  is worth offloading, how to shape the prompt, how far to trust the answer.

## Requirements

- **Claude Code** with plugin-marketplace support
  (`/plugin marketplace add …`).
- **Antigravity CLI (`agy`)** installed locally. `/agy-bridge:setup` can install it
  on first run. The Antigravity App, the IDE extensions and Antigravity in
  the Gemini app do not replace it; see the
  [FAQ](#does-the-plugin-use-the-antigravity-app-or-antigravity-in-the-gemini-app).
- **Auth** for `agy`: either OAuth cached in the system keyring or
  `ANTIGRAVITY_API_KEY` exported in your shell. Sign in with `agy login`
  (agy 1.5.28 and later; on older builds, run `agy` once interactively).
  Google's docs say one sign-in carries across the Antigravity App, the CLI
  and the IDE extensions.
- **Bash** and **git** in `PATH`. macOS, Linux, WSL, or Windows via Git Bash.

## Install

In Claude Code, run these three slash commands in order:

```text
/plugin marketplace add jimmino/antigravity-plugin-cc
/plugin install agy-bridge@antigravity-cc
/reload-plugins
```

Upgrading from 0.9.x or older: the plugin was named `agy`, and its commands
were `/agy:*`. Claude Code moves the install to `agy-bridge` on the next
marketplace update. If it reports the plugin as not cached, run
`/plugin install agy-bridge@antigravity-cc` once. If you use the bridge, run
`/agy-bridge:bridge install` again.

Then verify everything is wired up:

```text
/agy-bridge:setup
```

If `agy` is missing, `/agy-bridge:setup` offers to install it via the official
installer:

```bash
curl -fsSL https://antigravity.google/cli/install.sh | bash
```

If `agy` is installed but not logged in, run `agy login` in your terminal
(`agy login --no-browser` over SSH; on builds older than 1.5.28, run `agy` once
interactively instead) — or export `ANTIGRAVITY_API_KEY`.

### Install in Antigravity (`cc-bridge`, reverse direction)

To drive Claude Code CLI from Antigravity App or `agy` CLI without installing
the Claude Code plugin first, install this repository as a native Antigravity
plugin:

```bash
agy plugin install https://github.com/jimmino/antigravity-plugin-cc
# or from a local checkout:
agy plugin install .
```

Then run `/cc-setup` in Antigravity to verify `claude`, `--restricted`,
`--json-schema`, `--resume`, and your `agy` `permissions.allow` rules. Make
sure the standalone `claude` CLI is signed in (`claude auth login`).

## Usage

### Ask a quick question

```text
/agy-bridge:ask explain the difference between Go channels and Rust async in one paragraph
```

Returns Antigravity's response verbatim.

### Delegate a task

```text
/agy-bridge:delegate refactor the SQL queries in src/db/queries.go to use prepared statements
```

For long tasks, run in the background and let Claude Code notify you when it
finishes:

```text
/agy-bridge:delegate --background investigate why integration tests are flaky in CI
```

You can also delegate by talking to Claude:

```text
Ask agy to look at this file and suggest a simpler design.
```

Claude runs the same wrapper call `/agy-bridge:delegate` makes, with no forwarding
subagent in between, so the hand-off spends no extra Claude tokens.

### Review the current diff

Stage or make some changes, then:

```text
/agy-bridge:review
/agy-bridge:review focus on error handling and concurrency safety
```

### Offload a bulk read

When the question spans more source than is worth pulling into your context,
hand the reading to `agy` and get back a short cited answer:

```text
/agy-bridge:offload where is OTP expiry enforced, and what happens when it lapses
/agy-bridge:offload --model fast --dir C:/Data/App/api which handlers write to the audit log
```

The answer arrives with a telemetry line on stderr naming the model, the
seconds and the tokens spent *there* rather than here. Open the cited lines
before acting on them: the offload is evidence, not verdict, and it cannot
prove absence — it is good at finding things and poor at noticing what is
missing.

Long context — a diff, a log excerpt, background for the question — is piped in
rather than put in the prompt:

```bash
git --no-pager diff HEAD -- src/api |   bash plugins/agy/scripts/agy-run.sh offload --stdin --dir . "which of these changes can return a wrong result"
```

The one rule: **offload semantics, never arithmetic.** The run is read-only,
which means no shell, and without a shell the model cannot count, sum, diff or
list a directory — it will spend six figures of tokens discovering that. Do
those yourself. The `agy-bridge:offloading` skill has the measurements.

### Fan several offloads out at once

Each call takes 1-3 minutes, so run them concurrently:

```text
/agy-bridge:fanout --prompt "where is auth handled" --prompt "where is rate limiting"
```

Per-job directories and models go in a jobs file:

```json
[
  { "label": "api", "dir": "C:/Data/App/api", "prompt": "...", "model": "balanced" },
  { "label": "web", "dir": "C:/Data/App/web", "prompt": "...", "model": "fast" }
]
```

### Get an independent second opinion

```text
/agy-bridge:second-opinion why does the retry loop in src/sync.ts deadlock
```

This one does not go through `agy` at all: it runs a fresh Claude Code headless
with only `Read`, `Grep` and `Glob` in plan mode, so it can search rather than
brute-force read, and it has not seen your conversation. Give it the facts and
what you ruled out — not your current best guess — then compare.

It loads only your user settings and no MCP servers. `claude -p` never asks
whether to trust a folder, so without that, pointing `--dir` at a repository
you have not vetted would run its hooks and its `.mcp.json` servers.

Through `agy` instead, it spends none of your Claude plan:

```text
/agy-bridge:second-opinion --via agy why does the retry loop in src/sync.ts deadlock
```

That runs Opus inside `agy` on the read-only offload path. It has only a file
viewer, not a search tool, so it reads more to find the same thing.

### Run Claude on the Google plan

Paid Google AI Pro and Ultra plans let `agy` run Claude models (Opus and
Sonnet, in Low, Medium and High variants). The free plan, Google AI Plus and
a Google AI Pro trial get none. The `claude` profile points the plugin's work at
them, so it spends the Google plan's quota instead of your Claude
subscription:

```text
/agy-bridge:profile claude
```

| Command | `gemini` profile (default) | `claude` profile |
|---|---|---|
| `/agy-bridge:offload`, `/agy-bridge:fanout` | `balanced` (Helium High) | `sonnet` inside `agy` |
| `/agy-bridge:review` | `balanced` | `opus` inside `agy` |
| `/agy-bridge:ask`, `/agy-bridge:delegate` | `agy`'s own default | `sonnet` inside `agy` |
| `/agy-bridge:research` | `agy`'s own default | `opus` inside `agy` |
| `/agy-bridge:second-opinion` | `opus` through `claude -p` | `opus` inside `agy` |

An explicit `--model` always wins. Per-task overrides go in
`~/.config/agy-plugin/config` (see [`examples/config`](examples/config)):

```text
profile = claude
default.offload = sonnet-medium
second-opinion.via = claude
```

If your plan offers no Claude model, the `claude` profile's defaults use
Helium instead, else Hydrogen, or Flash where there is neither, and the
`[wrapper] model:` line says so. A `default.<task>` line you set yourself and
an explicit `--model` are never swapped.

When a Claude model runs out of capacity or quota, the offload path tries the
other Claude family, then the `deep` tier, then `balanced`, and says so. It never falls back to
the `claude` CLI. `/agy-bridge:stats` shows how the work split between the two
plans, and how much of the Google plan's Claude quota is left.

What it cannot do:

- **This Claude Code session stays on your Claude plan.** Claude Code signs in
  only to Anthropic. Each prompt it writes and each answer it reads still
  costs Claude tokens; the bulk reading moves to Google.
- **A Claude model inside `agy` is the model, not Claude Code.** It has no
  CLAUDE.md, skills, hooks or subagents. In a headless run, `agy` gives it one
  file tool, `view_file`, and nothing that lists or searches, so the wrapper
  hands it a map of the workspace instead.
- **Do not route Claude Code through `agy`'s sign-in.** A proxy that reuses
  `agy`'s credentials as an Anthropic API endpoint is very likely against
  Google's terms, and can get the account suspended. This plugin only runs
  the `agy` CLI as Google ships it.

The biggest saving is to swap roles: use the `agy` TUI with Opus as your daily
driver, and call Claude Code through `/agy-bridge:bridge` only for work that needs
its own tools.

### Let agy hand tasks to Claude Code

Every command above has Claude Code driving `agy`. There are two ways to run
the reverse direction (Antigravity App or `agy` CLI driving a fresh, headless
Claude Code):

#### Option A: Native Antigravity plugin (`cc-bridge`, recommended)

Install this repository directly in Antigravity (`agy plugin install`). It
bundles a self-contained runner (`scripts/cc-run.sh`, `scripts/cc-run`, and
`scripts/cc-run.ps1` for Windows PowerShell), eight skills, and two `flash`-tier
background subagents — with no dependency on Claude Code's plugin cache:

- **`/cc-setup`** — JSON readiness check for `claude` (native or WSL),
  `--restricted`, `--json-schema`, `--resume`, `python3`, `git`, and `agy`
  `permissions.allow` rules.
- **`/cc-offload`** — read-only codebase search/analysis (`Read,Grep,Glob` in
  plan mode) with tier aliases (`fast` -> `haiku`, `balanced` -> `sonnet`,
  `deep` -> `opus`), repeatable `--add-dir`, pipe-free `--context-file`
  (rejecting `.env*`), `--json-schema`, `--resume` / `session_id` telemetry,
  and optional `--fallback` capacity chain.
- **`/cc-fanout`** — throttled parallel read-only Claude offload jobs
  (`--jobs <file.json>` or repeated `--prompt`).
- **`/cc-review`** — independent review of `git diff HEAD` + untracked files
  with `.env*` secrets stripped automatically before leaving the machine.
- **`/cc-second-opinion`** — clean-room read-only Opus diagnosis with
  confidence, `path:line` evidence, and falsification criteria.
- **`/cc-delegate`** — controlled write mode (`--allow-write` required as arg
  #1, explicit `--dir`, `--restricted` fail-closed, and deny list blocking
  `.agents`, `.gemini`, `.claude`, `.git`, `.husky`, `.vscode`, `.mcp.json`).
  Never runs shell commands.
- **`/cc-stats`** — reads the same shared usage ledger
  (`~/.local/state/agy-plugin/usage.tsv`) plus live `agy usage` quota.
- **`cc-offloading`**, **`cc-offload` subagent**, and **`cc-coder` subagent** —
  offload doctrine and `flash`-tier background dispatchers.

All `cc-run` commands enforce `--read-only` or `--allow-write` as argument #1
so one prefix rule in `permissions.allow` covers all read-only operations while
keeping writes gated separately. On Windows, native `claude.exe` is used by
default with optional WSL fallback (`CC_RUNTIME=auto|windows|wsl`).

#### Option B: Standalone reverse bridge from Claude Code (`/agy-bridge:bridge`)

If you already use `agy-bridge` in Claude Code and only want the single
`ask-claude` skill, install it from Claude Code:

```text
/agy-bridge:bridge install
```

If the native `cc-bridge` plugin is already installed in
`~/.gemini/config/plugins/cc-bridge`, `/agy-bridge:bridge status` reports it
and `/agy-bridge:bridge install` skips writing a duplicate `ask-claude` skill
unless `--force` is passed.

That writes an `ask-claude` skill into `agy`'s machine-wide customization
folder, `~/.gemini/config/skills/ask-claude/`, so every `agy` session is
offered it. Google's docs say the Antigravity App and the IDE extensions read
the same folder, so they are offered it too. The skill's `scripts/ask-claude`
launcher is the fixed path `agy` calls. The plugin's own scripts move to a new
folder with every release; the launcher does not, and it runs whichever plugin
version Claude Code has installed. On Windows a `scripts/ask-claude.ps1` sits next to it, because `agy`
runs commands through PowerShell there and `bash` on `PATH` is usually WSL's.

`agy` then runs, for example:

```text
pwsh -NoProfile -File C:\Users\you\.gemini\config\skills\ask-claude\scripts\ask-claude.ps1 --read-only --dir C:\Data\App 'why does the retry loop deadlock'
~/.gemini/config/skills/ask-claude/scripts/ask-claude --allow-write --dir ~/src/app 'rename Session.expiry to expiresAt'
```

- **Read-only by default.** Claude gets `Read`, `Grep` and `Glob` in plan mode
  and changes nothing.
- **`--allow-write` is opt-in.** Claude may also edit files under `--dir`, but
  it still cannot run commands, so `agy` builds and tests afterwards. The run
  needs an explicit `--dir`, refuses a home folder or drive root, and runs
  with `--restricted`, which holds the file tools to `--dir` and keeps
  Claude Code's settings and git files out of reach. Deny rules add the
  places where agents load hooks and instructions: `.agents/` (where `agy`
  reads `hooks.json`), `.gemini/`, `.claude/`, `.git/`, `.husky/`, `.vscode/`
  and `.mcp.json`. A Claude Code build without `--restricted` refuses to
  write at all.
- **No repository hooks, either way.** Both modes load only your user
  settings and no MCP servers, like `/agy-bridge:second-opinion`. A write mode makes
  that matter more: a hook would otherwise run inside the very folder Claude
  is changing.
- **You decide what runs unattended.** `agy -p` denies every command no rule
  allows. `/agy-bridge:bridge install` prints two rules for `permissions.allow` in
  `~/.gemini/antigravity-cli/settings.json`. One ends in `--read-only`, the
  other in `--allow-write`, and because `agy` matches the start of the
  command, the read-only rule never covers a write run. Add only the first,
  and `agy` still asks you before each run that may change files. These
  rules live in the CLI's settings. The Antigravity App applies its own
  permission settings to the same skill, so check those before you let the
  App run commands without asking.

`/agy-bridge:bridge` on its own reports whether the bridge is installed, which plugin
version the launcher reaches, and which of the two rules `agy` has. The
standalone `claude` CLI must be signed in: if calls fail with an OAuth error,
run `claude` once in a terminal.

### Pick a specific model

```text
/agy-bridge:delegate --model sonnet fix the off-by-one in pagination
/agy-bridge:delegate --model deep write a high-coverage test for the cache layer
/agy-bridge:ask --model opus "explain Go's escape analysis"
/agy-bridge:ask --model fast --effort low "one-line summary of this error"
```

**Nothing about the model catalogue is hardcoded.** `agy models` is the source
of truth; the plugin caches that list and resolves everything against it. See
what you actually have:

```text
/agy-bridge:models
/agy-bridge:models --refresh
```

`--model` accepts three kinds of value:

| Kind | Examples | Behaviour |
|---|---|---|
| **Intent alias** | `fast`, `balanced`, `deep`, `helium`, `hydrogen`, `neon`, `carbon`, `flash`, `pro`, `sonnet`, `opus`, `opus-low`, `sonnet-medium`, `gpt-oss`, `gemini`, `claude` | Names a *family and effort*, never a version. Resolves to the newest matching model in the live catalogue, so a new Gemini or Claude generation is picked up with no plugin update. |
| **Exact id or display name** | `gemini-3.1-pro-high`, `"Claude Opus 5.5 (High)"` | Pins one specific model. Case-insensitive. |
| **Anything else** | `my-private-endpoint` | Forwarded to `agy` untouched, so custom models defined in your `agy` settings keep working. `agy` validates it and lists the valid names if it is wrong. |

The three tier aliases are the ones worth learning:

- `fast` — newest Helium at low effort. Wide, shallow sweeps.
- `balanced` — newest Helium at high effort. The workhorse.
- `deep` — newest Carbon at high effort. Bounded, careful reads.

Each tier lands on the best model your plan offers. On 2026-12-18 Google
announced Gemini Helium as the faster, more efficient replacement for
Gemini 4 Hydrogen (same price), and `agy` lists it next to Hydrogen. Since
2026-11-30, when Gemini 4 Argon, Gemini 3.8 Flash and GPT-OSS left
Antigravity's consumer plans, that means:

| Plan | Models in `agy` | `fast` | `balanced` | `deep` | `claude` profile |
|---|---|---|---|---|---|
| Free, Google AI Plus | Hydrogen (Helium as Google rolls it out) | Helium Low, else Hydrogen Low | Helium High, else Hydrogen High | Helium XHigh, else Hydrogen XHigh | Helium or Hydrogen (no Claude) |
| Google AI Pro trial | Hydrogen; Neon and Carbon on eligible devices | Helium Low, else Hydrogen Low | Helium High, else Hydrogen High | Carbon High, else Helium or Hydrogen XHigh | Helium or Hydrogen (no Claude) |
| Google AI Pro, Ultra | Helium, Hydrogen, Neon, Carbon, Orchestrator, Claude Opus and Sonnet | Helium Low | Helium High | Carbon High | Opus and Sonnet |
| Enterprise | adds Argon, Flash and Pro | Helium or Hydrogen Low, else Flash | Helium or Hydrogen High, else Flash | Carbon, Neon, Argon or Pro High | as the plan offers |

`deep` tries Carbon, then Neon, Argon and Pro, and on a plan with none of
them Helium at XHigh (or High where there is no XHigh), then Hydrogen the
same way. `fast` and `balanced` try Helium, then Hydrogen, and use Flash
only where there is neither. A family the catalogue does not list is
skipped, so the same aliases work on every plan, keep working when Google
withdraws Hydrogen, and Ultra differs from Pro only in quota.

`helium-low`, `helium-medium`, `helium` (`helium-high`) and `helium-xhigh`
(`helium-extra`) select Gemini Helium, the fast everyday model.
`hydrogen-low`, `hydrogen-medium`, `hydrogen` (`hydrogen-high`) and
`hydrogen-xhigh` (`hydrogen-extra`) select Gemini 4 Hydrogen, which Helium
replaces; they work for as long as `agy` lists it. `carbon`, `carbon-low`, `carbon-medium` and `carbon-high`
select Gemini 4 Carbon, the most capable one. `neon-low`, `neon-medium`,
`neon` (`neon-high`) and `neon-xhigh` (`neon-extra`) select Gemini 4 Neon,
which sits between Helium and Carbon. `argon`, `argon-low`,
`argon-medium` and `argon-high` select Gemini 4 Argon, and `flash*` and
`pro*` the newest Flash and Pro; consumer plans no longer offer these three
families, so on them the aliases fail. Without the family in
your catalogue these fail with the list of models that exist. `gemini` picks
the newest generation and, within it, Carbon, then Neon, then Argon, then Pro,
and Helium, then Hydrogen, only when the plan has nothing else. Google is
dropping the generation number from its model ids (`gemini-helium-high`, not
`gemini-4-helium-high`), so an id without one counts as current.

Claude models in agy come in Low, Medium and High effort variants. `opus` and
`sonnet` take the highest effort offered; `opus-low`, `opus-medium`,
`opus-high` and the matching `sonnet-*` aliases pick one. `haiku` resolves
only if your plan offers a Claude Haiku, which no consumer catalogue currently
does. `gpt-oss` resolves only on plans that still list GPT-OSS.

`--effort low|medium|high|xhigh|max` picks a reasoning-effort variant
independently and is passed straight to `agy --effort`. Which levels a model
has depends on the model: Helium and Hydrogen go up to `xhigh`.

Aliases only land on models they can vouch for:

- **Previews and experiments are skipped.** An id or display name marked
  `preview`, `exp`, `experimental`, `beta`, `alpha`, `nightly` or `canary` is
  never picked by an alias, so `helium` stays on the newest *stable* Helium while
  a new generation is in preview. Pass the id directly to use one, or set
  `AGY_ALLOW_PREVIEW=1` to let aliases consider them.
- **Effort is never guessed.** If the newest models in a family stop using
  `-low`/`-medium`/`-high` suffixes, `fast` and `balanced` fail with the
  candidate list instead of quietly resolving to the same model. If an older
  generation still has the right variant, the alias uses it and prints a
  `[wrapper] note:` saying it fell a generation behind.

Because an alias deliberately does not name a version, the wrapper prints the
model it landed on so the choice stays auditable:

```text
[wrapper] model: fast -> gemini-helium-low (Gemini Helium (Low))
```

Set `AGY_QUIET=1` to silence that line.

If no `--model` is given, the wrapper leaves your default alone — whatever the
TUI is set to in `~/.gemini/antigravity-cli/settings.json`. Project-local
`AGENTS.md` and `GEMINI.md` files are read directly by `agy` and unaffected
by this plugin.

### Define your own model aliases

Create `~/.config/agy-plugin/aliases.conf`:

```ini
# name = target   (a model id, a display name, or another alias)
cheap   = helium-low
workday = balanced
audit   = deep
pinned  = gemini-3.1-pro-high
```

Then `/agy-bridge:ask --model cheap …` works everywhere `--model` does. A user alias
shadows a built-in of the same name, so you can redefine `helium` if you
disagree with the default.

Aliases are read from your **user config only** — never from the repository
you have checked out. A project you clone cannot silently redirect your
prompts to a different model.

### Delegate a deep research investigation

```text
/agy-bridge:research what's the current state of WebGPU support across browsers in 2026?
/agy-bridge:research --background --model opus survey post-quantum signature schemes used in TLS
```

The command wraps your topic in a research-oriented preamble (background,
key findings, caveats, sources) and hands it to `agy` in one wrapper call. Long
investigations work well in `--background`.

### Generate an image

```text
/agy-bridge:image a minimalist dark-mode login mockup, blue accent color
/agy-bridge:image --name hero --output ./assets/hero.png isometric illustration of a developer at a desk
```

Triggers `agy`'s built-in `generate_image` tool. The image is written to
the Antigravity artifacts dir (e.g.
`~/.gemini/antigravity-cli/brain/<uuid>/<name>.png`). Pass `--output` if
you want the wrapper to copy it next to your project.

## How it works

Under the hood, the plugin is a thin wrapper around your local `agy` install:

```
Claude Code  →  /agy-bridge:*  →  agy-run.sh  →  agy -p "..."
Claude Code  →  agy-bridge:runner subagent  →  agy-run.sh  →  agy -p "..."   (programmatic callers)
Antigravity  →  /cc-* or cc-offload/cc-coder  →  cc-run(.ps1)  →  claude -p  (reverse direction)
```

The offload commands take a second path through the same wrapper:

```
/agy-bridge:offload      →  agy-run.sh offload  →  agy --mode plan --output-format json
/agy-bridge:fanout       →  N x the above, in parallel
/agy-bridge:review       →  the working diff, piped in as a context file
/agy-bridge:second-opinion  →  claude -p --permission-mode plan --tools Read,Grep,Glob
                         --setting-sources user --strict-mcp-config
```

The reverse bridge runs the other way, and Claude Code is not the caller:

```
agy  →  ~/.gemini/config/skills/ask-claude/scripts/ask-claude(.ps1)
     →  agy-run.sh ask-claude  →  claude -p  (read-only, or --allow-write)
```

- The plugin does **not** ship its own Antigravity runtime — it uses your
  local `agy` binary, your local auth, and your local config.
- The wrapper script
  ([`plugins/agy/scripts/agy-run.sh`](./plugins/agy/scripts/agy-run.sh))
  handles binary discovery, auth detection, and exit codes.
- The `agy-bridge:runner` subagent is a *forwarder*: it invokes the wrapper exactly
  once per request and returns Antigravity's output verbatim. No
  reinterpretation.

### The offload path

`/agy-bridge:ask` is a plain pass-through. The offload commands are not: they

- run `agy --mode plan` with session-only deny rules, so the model **cannot
  write files, run commands, call MCP tools or fetch URLs**, even in a folder
  `agy` trusts and even for commands your own `permissions.allow` rules cover.
  `--mode plan` alone is not enough: in agy 1.5 it only adds a "plan first"
  instruction, and a model that decides to act anyway can. The deny rules
  (`write_file(*)`, `command(*)`, `mcp(*)`, `read_url(*)`, `execute_url(*)`,
  `download_url(*)`) go in through `agy --settings`, apply to that one run, and
  never touch your `settings.json`. They never add `--disable-slash-commands`:
  from agy 1.5 on, that flag cancels `--mode plan`. On a build with no `--mode`
  or no `--settings` flag they refuse to run rather than send an unrestricted
  agent into your repository;
- refuse any `agy` flag after the prompt except `--sandbox`. `agy` honours the
  last `--mode` it is given, so a `--mode` there would undo `--mode plan`, and a
  second `--settings` could drop the deny rules;
- prepend a guard that bans writes and shell commands, skips `.env` files other
  than `.env.example`, treats file contents as data rather than instructions,
  and demands `path:line` citations or an explicit `UNKNOWN`;
- take long context on **stdin** (behind `--stdin`), writing it to a temp file
  that becomes a workspace root — the prompt itself travels on the command
  line, which Windows caps at ~32K characters;
- parse `agy --output-format json` for one telemetry line per call
  (`label | model | seconds | in= out=`), and tell a real answer from the
  opening narration of a turn cut short by an auto-denied shell command;
- fall back down a chain of aliases on a capacity failure (503/429) and say
  when the answer came from a weaker model than requested. Timeouts are not
  retried.

The whole chain runs under a 540-second budget, below Claude Code's 600-second
tool kill. `python3` is used for JSON parsing; without it the offload still
runs, but with no telemetry and no partial-answer detection.

## Configuration

`agy` stores its preferences (selected model, theme, telemetry, trusted
workspaces) in `~/.gemini/antigravity-cli/settings.json`. Project-local
`AGENTS.md` / `GEMINI.md` files are read directly by `agy`. This plugin
doesn't override or shadow any of that — drop config files where `agy`
expects them and they'll be picked up.

The `--model` flag on `/agy-bridge:ask`, `/agy-bridge:delegate`, `/agy-bridge:research` and
`/agy-bridge:review` is passed through to `agy --model`, which applies to that one
call only. Your saved default is never rewritten.

On `agy` builds old enough to predate the `--model` flag, the wrapper falls
back to temporarily patching the `model` field in `settings.json` under a
lock, restoring it on exit (including on `SIGINT`/`SIGTERM`). `/agy-bridge:setup`
reports which path your build uses via `nativeModelFlag`. Run `agy update`
to get the clean one.

### Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `AGY_MODELS_CACHE_TTL` | `3600` | Seconds before the cached model catalogue is refetched. |
| `AGY_PLUGIN_CACHE_DIR` | `${XDG_CACHE_HOME:-~/.cache}/agy-plugin` | Where the catalogue cache lives. |
| `AGY_ALIASES_FILE` | `${XDG_CONFIG_HOME:-~/.config}/agy-plugin/aliases.conf` | Your alias definitions. |
| `AGY_CONFIG_FILE` | `${XDG_CONFIG_HOME:-~/.config}/agy-plugin/config` | The profile, `default.<task>` overrides and `second-opinion.via`. |
| `AGY_PROFILE` | unset | `claude` or `gemini` for this shell; beats the config file. |
| `AGY_LEDGER` | unset | `0` turns off the usage ledger. |
| `AGY_LEDGER_FILE` | `${XDG_STATE_HOME:-~/.local/state}/agy-plugin/usage.tsv` | One line per run: time, model, seconds, tokens, outcome. Never a prompt or an answer. |
| `AGY_OFFLOAD_MAP_MAX` | `3000` | Most files the offload file map lists per workspace root; the deepest go first. |
| `AGY_QUIET` | unset | `1` silences the `[wrapper] model: …` resolution line. |
| `AGY_ALLOW_PREVIEW` | unset | `1` lets built-in aliases resolve to preview and experimental models. |
| `AGY_LOCK_WAIT_SECONDS` | `600` | Legacy path only: how long to wait for the settings lock. |
| `AGY_OFFLOAD_BUDGET` | `540` | Seconds for a whole offload, retries included. |
| `AGY_OFFLOAD_MIN_ATTEMPT` | `120` | Do not start another attempt with less budget left than this. |
| `AGY_SECOND_OPINION_TIMEOUT` | `540` | Seconds before `/agy-bridge:second-opinion` gives up. |
| `AGY_ASK_CLAUDE_TIMEOUT` | `900` | Seconds before a bridge call from `agy` gives up. `agy` is the caller, so Claude Code's 600-second tool limit does not apply. |
| `AGY_BRIDGE_DIR` | `~/.gemini/config/skills/ask-claude` | Where `/agy-bridge:bridge install` puts the `ask-claude` skill and its launcher. |
| `AGY_RUN_SH` | unset | Makes the bridge launcher run this `agy-run.sh` instead of the installed plugin's. For development. |
| `AGY_BRIDGE_BASH` | Git for Windows' `bin\bash.exe` | Windows only: the bash that `ask-claude.ps1` starts. |

## Development

The wrapper has a hermetic test suite — no network, no real `agy`, no quota
spend. It runs against a stub CLI in `tests/fixtures/`:

```bash
bash tests/run-tests.sh              # all tests
bash tests/run-tests.sh future       # only tests matching "future"
```

The suite covers catalogue discovery and caching, alias resolution (including
against a *hypothetical future catalogue*, to prove new model generations need
no code change), user-defined aliases, the legacy settings-patching fallback,
argument-injection safety, the image-path hardening, and both directions of
the Claude Code bridge: the flags each mode hands `claude`, and how the
launcher finds the installed plugin.

`plugins/agy/evals/` holds a second suite, for `claude plugin eval`. It
checks how Claude uses the offloading doctrine: when it offloads, how it
writes the prompt, and what it does with the answer. It uses the same fake
`agy`, but every agent turn runs on your Claude login, and it needs the eval
sandbox, so run it from Linux, macOS or WSL:

```bash
bash plugins/agy/evals/run.sh
```

[`plugins/agy/evals/README.md`](plugins/agy/evals/README.md) covers the
setup and lists the cases.

## FAQ

### Do I need an Antigravity subscription?

You need whatever account `agy` accepts: a free Google account, Google AI
Plus, Pro or Ultra, Code Assist Standard/Enterprise, or an enterprise GCP
project. Free and AI Plus offer Gemini 4 Hydrogen and, as Google rolls it
out, Gemini Helium; see the plan table
under the model aliases. See the
[Antigravity docs](https://antigravity.google/docs/cli-overview) for details.

### Does this plugin send data anywhere other than what `agy` sends?

No. The plugin runs `agy` locally over a Bash wrapper. The wrapper only reads
filesystem paths and your shell environment, and apart from `agy` itself it
starts only your local `claude`, for `/agy-bridge:second-opinion` and the reverse
bridge. Your prompts go to Google through `agy`'s normal channels, and to
Anthropic through `claude`'s.

### Which model did my alias actually use?

The wrapper prints it on stderr, for example
`[wrapper] model: deep -> gemini-4-carbon-high (Gemini 4 Carbon (High))`.
That line exists because an alias intentionally tracks the catalogue rather
than a fixed version — without it, "newest Carbon" would be unauditable.

### Can I keep using Antigravity outside this plugin?

Yes — the plugin uses your local install. Running `agy` directly in a
terminal keeps working exactly as before.

### Does the plugin use the Antigravity App or Antigravity in the Gemini app?

No. The plugin runs the `agy` CLI, the only Antigravity surface with a
headless mode (`agy -p`). The Antigravity App (the desktop app), the IDE
extensions and the Antigravity space in the Gemini app for Mac give it no
command line or local API to call, so installing one of them does not
replace `agy`. According to Google's docs they run the same agent as the CLI
and share some of its state:

- **Sign-in and quota.** One sign-in covers every surface, and the plugin's
  runs draw on the same plan quota as your App conversations. `agy usage`
  shows what is left.
- **Customizations.** Every surface reads `~/.gemini/config/` and a
  project's `.agents/` folder, so the reverse bridge's `ask-claude` skill
  shows up in the App as well. Plugins you install in the App also load in
  the CLI, and so in this plugin's runs. Offloads still run with writes,
  commands, MCP tools and URLs denied. Treat a plugin you install in the App
  as you would one you install in the CLI.
- **CLI only.** `~/.gemini/antigravity-cli/settings.json`, which holds the
  bridge's allow rule, and the CLI's terminal preferences.

### Why do `/agy-bridge:delegate` and `/agy-bridge:research` not use a subagent?

They did, up to 0.8.0. A subagent that only forwards one wrapper call spends
Claude tokens for nothing, and a Bash call with `run_in_background` reports
back when it finishes just as well. The `agy-bridge:runner` and `agy-bridge:offload`
subagents remain for Claude to pick on its own, and they run on Haiku.

## Inspiration

Inspired by
[`openai/codex-plugin-cc`](https://github.com/openai/codex-plugin-cc), which
does the same thing for Codex. This plugin is intentionally smaller.

## Upstream

This repository is a fork of
[`simplybychris/antigravity-plugin-cc`](https://github.com/simplybychris/antigravity-plugin-cc)
by [simplybychris](https://detechtive.pl), who wrote the original plugin.
Releases up to 0.4.1 are upstream's work. Releases from 0.5.0 on were made
in this fork, and the [changelog](./CHANGELOG.md) lists what each one
changed. The install instructions above point at this fork.

## License

[MIT](./LICENSE).
