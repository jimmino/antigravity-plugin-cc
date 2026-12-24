# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.16.2] - 2026-12-24

### Changed
- The Python programs embedded in `agy-run.sh`, `claude-bridge.sh` and the
  `ask-claude` launcher are now files of their own, in `scripts/py/` and next
  to the launcher. The plugin directory cannot review a program that is piped
  into an interpreter. The longer messages moved to `scripts/text/` for the
  same reason: it refuses every here-document. If you use the bridge, `/agy-bridge:bridge install`
  updates the launcher; the old one keeps working.
- `plugin.json` no longer names the icon. The directory looks for
  `.claude-plugin/icon.png` by itself.

### Fixed
- The wrapper never parsed `agy models --output-format json`. The parser was
  passed to Python on stdin, where the model list was meant to go, so every
  run fell back to the plain-text list.

## [0.16.1] - 2026-12-24

Fixes what the plugin directory's own validation found in 0.16.0. No command
changes what it does.

### Changed
- `second-opinion`, `ask-claude` and `bridge` moved from `agy-run.sh` to
  `scripts/claude-bridge.sh`, which `agy-run.sh` sources. The directory takes
  no script over 131072 bytes, and `agy-run.sh` had grown past that.
- The eval cases moved from the plugin folder to `evals/agy-bridge/`, so they
  no longer ship with the plugin. `run.sh` runs them on a staged copy.
- The icon moved to `.claude-plugin/icon.png`.
- `/agy-bridge:fanout` no longer pre-approves writing files. Claude Code asks
  before it writes a jobs file, unless your own settings allow it.
- Skill and agent frontmatter uses one line per key.

### Fixed
- The `help` text still said `/agy-bridge:setup` offers to install `agy`.

## [0.16.0] - 2026-12-24

Prepares the plugin for Anthropic's plugin directory.

### Removed
- **Breaking:** `/agy-bridge:image` and the wrapper's `image` subcommand. The
  directory does not list plugins that generate images with AI models. `agy`
  itself still has its image tool; run it in a terminal.
- `/agy-bridge:setup` no longer runs Google's `curl | bash` installer. It and
  the wrapper's "not installed" errors link to
  [Google's install guide](https://antigravity.google/docs/install/?tab=cli).

### Added
- The plugin README has an install line, four examples, a troubleshooting
  section and a support section. GitHub Issues are now open for support, and
  the privacy policy names a contact.
- Two hermetic tests that keep the image subcommand and piped installers out
  of the plugin.

### Fixed
- `/cc-stats` reads the quota data `agy usage --json` really returns, with a
  timeout and a clear message when the output is not usable.
- Help text and command docs that still named Flash and Pro as the tiers now
  name Helium.

## [0.15.0] - 2026-12-19

Google announced Gemini Helium on 2026-12-18 as the faster, more efficient
replacement for Gemini 4 Hydrogen, at the same price. agy 1.5.29 lists it as
`gemini-helium-low|medium|high|xhigh` next to Hydrogen. The Argon
Orchestrator is no longer offered.

### Added
- Helium aliases: `helium-low`, `helium-medium` (`helium-med`), `helium`
  (`helium-high`) and `helium-xhigh` (`helium-extra`). Like every family
  alias they name no version, so a newer Helium is picked up with no update.
- Native Antigravity plugin (`cc-bridge`, `.antigravity-plugin/plugin.json`) in
  the same repository so Antigravity App and `agy` CLI can offload work to
  Claude Code CLI (`claude -p`) without depending on Claude Code's plugin cache.
- `scripts/cc-run.sh` (Bash 3.2-compatible) with fixed POSIX (`scripts/cc-run`)
  and Windows PowerShell 5.1 (`scripts/cc-run.ps1`, base64 `CC_BRIDGE_ARGV`
  transport) entry points enforcing a `--read-only` / `--allow-write`
  first-argument prefix contract:
  - `check`, `offload`, `fanout`, `review`, `second-opinion`, `delegate`,
    `stats`, and `help` subcommands.
  - Tier aliases (`fast` -> `haiku`, `balanced` -> `sonnet`, `deep` -> `opus`),
    optional `--fallback`, repeatable `--add-dir`, pipe-free `--context-file`
    (with `.env*` rejection), `--json-schema`, `--resume` / `session_id`
    telemetry, `.env*` stripping in `review`, `--restricted` fail-closed +
    config deny list in `delegate`, optional WSL fallback
    (`CC_RUNTIME=auto|windows|wsl`), and shared `~/.local/state/agy-plugin/usage.tsv`
    ledger integration.
- Eight Antigravity skills (`/cc-setup`, `/cc-offload`, `/cc-fanout`,
  `/cc-review`, `/cc-second-opinion`, `/cc-delegate`, `/cc-stats`, and
  `cc-offloading`), two `flash`-tier subagents (`cc-offload`, `cc-coder`),
  `.antigravity-plugin/README.md`, and bundled `assets/logo.svg`.
- 14 hermetic `cc-bridge` tests in `tests/run-tests.sh` (262 total passing)
  plus CI checks in `.github/workflows/test.yml` and `.claude/hooks/test-gate.py`.
- Five hermetic tests for Helium: today's paid-plan catalogue, the effort
  variants, a plan with Helium and Hydrogen only, ids without a generation
  number, and the `claude` profile's fallback (267 in all).

### Changed
- The tiers move to Helium. `fast` and `balanced` now try Helium, then
  Hydrogen, then Flash. `deep` still tries Carbon, Neon, Argon and Pro first,
  and on a plan with none of them falls back to Helium XHigh or High before
  Hydrogen. The `claude` profile's no-Claude fallback and the offload
  capacity fallback try Helium first too. Hydrogen stays in every chain, so
  plans that do not have Helium yet keep working, and so do plans that lose
  Hydrogen when Google withdraws it.
- `gemini` prefers Helium over Hydrogen when the plan has no deeper family.
  An id with no generation number counts as the current generation, not the
  oldest. Google says it is dropping the "4" from every current model, and
  without this a version-less Carbon would lose to a numbered Neon.
- An id ending in `-minimal` (Helium's new lowest thinking level, API-only
  for now) is read as an effort variant, not as a model without variants.
- The README plan table, the offloading doctrine, `/agy-bridge:profile`,
  `/agy-bridge:research`, `/agy-bridge:models`, the runner agent, the CLI
  skill, `examples/aliases.conf` and the `help` text name Helium as the
  fast tier.
- `/agy-bridge:bridge status` and `install` now detect an installed native
  `cc-bridge` Antigravity plugin and skip writing a duplicate `ask-claude`
  skill unless `--force` is passed.
- `README.md` and `ARCHITECTURE.md` document the unified dual-plugin layout.

### Fixed
- The README FAQ "Which model did my alias actually use?" showed `deep`
  resolving to `gemini-3.1-pro-high`, the "newest Pro". `deep` tries Carbon
  first since 0.11.0, so the example now shows the line the wrapper prints
  on agy 1.5.29: `deep -> gemini-4-carbon-high (Gemini 4 Carbon (High))`.

## [0.14.0] - 2026-12-11

### Fixed
- The `help` output, the `/agy-bridge:help` description, `/agy-bridge:models`,
  `/agy-bridge:setup` and the README diagram still said `/agy:*`, the command
  prefix from before the 0.10.0 rename. They now say `/agy-bridge:*`.
- The README's Upstream section said everything but the 0.5.0 changes was
  upstream's work. It now says releases up to 0.4.1 are upstream's and
  0.5.0 on were made in this fork.

### Added
- `/agy-bridge:stats` shows the Google plan quota left, live from
  `agy usage --json` (agy 1.5.22 and later), under the ledger sums. Each
  model group gets one line per window (weekly, 5 hours) with the share
  left and when it resets. The ledger counts only this plugin's runs, and
  the same quota also pays for agy in a terminal, the Antigravity App and
  the IDE extensions. The call starts no model and spends no quota. It runs
  under a 20-second limit (`AGY_USAGE_TIMEOUT`). `--no-quota` skips it. An
  older agy, a failed call or unreadable output each print one line, and
  stats still succeeds. Only group names, windows, numbers and reset times
  are read. agy's stderr is dropped, because a sign-in error can name the
  account's email address.
- ARCHITECTURE.md and the README's Development section describe the
  `claude plugin eval` suite in `plugins/agy/evals/`: what it checks and how
  to run it.
- A README FAQ entry on Google's Antigravity App, the IDE extensions and
  Antigravity in the Gemini app for Mac. The plugin still runs the `agy`
  CLI, the only surface with a headless mode. The entry lists what the App
  shares with the CLI: sign-in, plan quota, the `~/.gemini/config/` and
  `.agents/` customizations, and plugins. The reverse bridge section now
  says that the App is offered the `ask-claude` skill too, under its own
  permission settings rather than the CLI's allow rules. Checked against
  agy 1.5.29: the plugin works with it unchanged.

### Changed
- The README's Requirements say to sign in with `agy login`, as
  `/agy-bridge:setup` has since 0.13.4, not with one interactive run of `agy`.
- The `help` output lists agy 1.5.29's subcommands, adding `acp`,
  `conversations`, `login`, `logout` and `usage`.

## [0.13.4] - 2026-12-10

### Fixed
- `/agy-bridge:setup` said `auth: oauth` after an `agy logout`. It only
  checked that agy's folder exists, and a sign-out leaves the folder in place.
  When the installed agy lists a `login` subcommand (1.5.28 and later), setup
  now asks `agy login --status`: exit 0 is `oauth`, exit 1 is `missing`. Any
  other exit, or no answer within 10 seconds, falls back to the folder check.
  `ANTIGRAVITY_API_KEY` still comes first. The command prints the account's
  email address, so its output is discarded and never reaches the JSON.
  The check before each call keeps the folder check, so calls do not pay the
  half second the status check takes.

### Changed
- The sign-in advice now says `agy login` (`agy login --no-browser` over SSH),
  with `agy` run once interactively for builds older than 1.5.28. This covers
  `/agy-bridge:setup`, the README and the "not authenticated" error.

## [0.13.3] - 2026-12-10

### Fixed
- **Security:** `/agy-bridge:offload`, `/agy-bridge:fanout`,
  `/agy-bridge:review` and `/agy-bridge:second-opinion --via agy` relied on
  `agy --mode plan` to stay read-only, and on agy 1.5 that is not enough.
  Plan mode only prepends a `/plan` instruction asking the model to plan
  first. It leaves `write_file` in place, along with every command, MCP tool
  and URL the user's own agy allow rules cover. Checked live on agy 1.5.28: a
  plan-mode run told to skip confirmation wrote the file it was asked for,
  and another ran `git status` through the user's allow rule. An offload reads
  files nobody vetted, so an injected instruction in one of them could do the
  same. One such write is an `.agents/hooks.json`, which agy runs on its next
  turn with no approval. The offload path now also passes session-only deny
  rules with `agy --settings`: `write_file(*)`, `command(*)`, `mcp(*)`,
  `read_url(*)`, `execute_url(*)` and `download_url(*)`. agy enforces deny
  rules in every mode and ranks them above allow rules, and `--settings`
  never writes to `settings.json`. With them, the same write and the same
  command were refused ("Matches user-configured deny rule").
- An agy build without `--settings` can no longer run an offload. It is
  refused, the same way a build without `--mode` already was.
  `/agy-bridge:setup` reports the flag as `denyRules`, and `offload` is true
  only when both flags are there.

## [0.13.2] - 2026-12-03

### Fixed
- `/agy-bridge:fanout` showed every failed job as "exit unknown". The job's
  subshell inherited `set -e` and stopped before it wrote the exit code. The
  real code is now shown, and fanout exits 1 when any job fails (it always
  exited 0 before).
- A fanout jobs file with correctly doubled backslashes (`"C:\\Data\\App"`,
  the form the mis-escape error recommends) failed to parse. The backslash
  repair looked at one backslash at a time and doubled the second half of a
  valid `\\`. It now matches whole escape pairs.
- An offload or a Claude run whose stderr went past a pipe buffer (about
  64 KB) ended silently with exit 141 before the fallback chain or the ledger
  ran. `tr | head -c 400` got SIGPIPE under `pipefail`.
- `--budget`, `--throttle`, `--timeout` and `--days` with a leading zero
  (`080`) crashed with "value too great for base". They are read as base 10.
- Three tier tests (Free and AI Plus, Hydrogen High without XHigh, paid Pro
  and Ultra) were defined but never registered, so they never ran. They run
  now, and pass.
- The test gate hook watched only `plugins/agy/scripts` and `tests`. The
  suite also reads the commands' and agents' frontmatter, so it now watches
  all of `plugins/agy`.

## [0.13.1] - 2026-12-03

### Fixed
- **Security:** `/agy-bridge:offload`, `/agy-bridge:fanout`,
  `/agy-bridge:review` and `/agy-bridge:second-opinion --via agy` are
  read-only again on agy 1.5. The wrapper passed `--disable-slash-commands`
  along with `--mode plan`, and agy 1.5.23 ignores plan mode when slash
  commands are disabled ("--mode plan has no effect while slash command
  expansion is disabled"). A live probe with both flags wrote a file. The
  wrapper now passes `--mode plan` alone, and the test requires the flag's
  absence.

## [0.13.0] - 2026-12-03

### Changed
- **`deep` works on every plan.** Since 2026-11-30 the free plan and Google
  AI Plus offer Gemini 4 Hydrogen alone, so `deep` found no Carbon, Neon,
  Argon or Pro there and failed. It now ends its chain with Hydrogen XHigh,
  or Hydrogen High where there is no XHigh. An alias spec entry may carry
  its own effort (`hydrogen:xhigh`).
- **Plan notes follow Antigravity's current line-up.** Gemini 4 Argon,
  Gemini 3.8 Flash and GPT-OSS left the consumer plans on 2026-11-30 and
  remain on Enterprise plans only. Free and Google AI Plus: Hydrogen.
  Google AI Pro trial: Hydrogen, with Neon and Carbon on eligible devices.
  Paid Google AI Pro and Ultra: Hydrogen, Neon, Carbon, Orchestrator, Claude
  Opus and Sonnet. The README has a table of what each tier resolves to on
  each plan; `/agy-bridge:models` labels the aliases to match.

## [0.12.1] - 2026-11-27

### Fixed
- **Family aliases skip Orchestrator entries.** agy now lists Orchestrator
  modes (`gemini-pro-orchestrator`, `-neon`, `-argon`) beside the models.
  `argon` with no effort landed on `gemini-pro-orchestrator-argon`, and
  `pro` stopped with an "unreadable variants" error that also cut the
  `deep` fallback short. Aliases now ignore them; `pro` reports that the
  catalogue has no Pro. An exact Orchestrator id still works.

## [0.12.0] - 2026-11-25

### Added
- **Gemini 4 Neon.** `neon-low`, `neon-medium` (`neon-med`), `neon`
  (`neon-high`) and `neon-xhigh` (`neon-extra`) resolve to the newest Neon in
  the live catalogue. Antigravity offers Neon, which sits between Hydrogen and
  Carbon, on paid Google AI Pro and Ultra plans.

### Changed
- **`deep` falls back to Neon** when the plan has no Carbon, before Argon and
  Pro. `gemini` ranks the newest generation's families Carbon, Neon, Argon,
  Pro.
- **Plan notes updated.** Carbon is now on Google AI Pro as well as Ultra.
  Argon and Gemini 3.8 Flash leave Antigravity on 2026-11-30; the tier
  fallbacks already skip a family the catalogue no longer lists.

## [0.11.0] - 2026-11-17

### Changed
- **The tiers move to Gemini 4.** `fast` and `balanced` now resolve to the
  newest Gemini Hydrogen (Low and High), and `deep` to the newest Gemini
  Carbon (High). Each tier falls back when the plan lacks the new family:
  `fast` and `balanced` to Flash (the free plan), `deep` to Argon and then
  Pro. Because `balanced` is the `gemini` profile's default for offload and
  review, those move to Hydrogen too. An alias spec may now list several
  families, tried in order.
- **`gemini` prefers the deep family on a tie.** Within the newest
  generation it picks Carbon, then Argon, then Pro, so Hydrogen's XHigh
  variant no longer wins on effort alone.
- **The `claude` profile works on plans without Claude.** When agy's
  catalogue has no Opus or Sonnet (the free plan once Claude 4.6 is
  withdrawn on 2026-11-18, or a Google AI Pro trial), the profile's defaults
  use Hydrogen, or Flash where there is no Hydrogen, and the
  `[wrapper] model:` line names the swap. `default.<task>` lines and an
  explicit `--model` are left alone.
- **The offload capacity fallback tries Hydrogen first** for a Gemini
  primary: `hydrogen-medium`, then `flash-medium`, then `pro-low`.

### Added
- **Gemini 4 Hydrogen and Carbon aliases.** `hydrogen-low`,
  `hydrogen-medium` (`hydrogen-med`), `hydrogen` (`hydrogen-high`) and
  `hydrogen-xhigh` (`hydrogen-extra`); `carbon`, `carbon-low`,
  `carbon-medium` (`carbon-med`) and `carbon-high`. Antigravity offers
  Hydrogen on paid Google AI Pro and Ultra plans and Carbon on AI Ultra.
- **`--effort xhigh` and `--effort max`**, which current agy builds accept.
  The resolver also ranks `-xhigh` and `-max` variants above `-high`.
- **Gemini 4 Argon.** `argon`, `argon-low`, `argon-medium` (`argon-med`) and
  `argon-high` resolve to the newest Argon in the live catalogue. Antigravity
  offers Argon on Google AI Pro and Ultra plans; elsewhere the alias fails
  with the list of models the catalogue does have. The exact id or display
  name and the `gemini` alias already followed new models, and need no change.

## [0.10.0] - 2026-10-06

### Changed
- **The plugin is now `agy-bridge`, and its commands are `/agy-bridge:*`.**
  The old name `agy` was the upstream plugin's name too, and Anthropic's
  plugin directory holds a fork that reuses its upstream's name for review.
  The subagents are `agy-bridge:runner` and `agy-bridge:offload`, and the
  skill is `agy-bridge:offloading`. `marketplace.json` maps `agy` to
  `agy-bridge` in `renames`, so Claude Code moves an existing install and its
  `enabledPlugins` key to the new name. Run
  `/plugin install agy-bridge@antigravity-cc` once if Claude Code reports the
  plugin as not cached. The `agy` CLI, the wrapper and every setting under
  `~/.config/agy-plugin` keep their names.
- **The bridge launcher finds the plugin under either name**, `agy-bridge`
  first. A launcher installed before 0.10.0 looks only for `agy`, so run
  `/agy-bridge:bridge install` once after the update.

### Added
- **A README for the plugin listing.** `plugins/agy/README.md` now describes
  the plugin for people who install it and lists what it runs, where data
  goes and which files it writes. The contributor notes it held moved to
  `ARCHITECTURE.md`.
- **License and links in `plugin.json`**: `license`, `homepage`,
  `repository` and `keywords`, plus a `LICENSE` copy in the plugin folder.
- **Directory listing fields**: an `icon` (`plugins/agy/icon.png`, drawn
  from `tools/icon.svg`), `documentationUrl`, and `privacyPolicyUrl`
  pointing at the new `PRIVACY.md`, which states that the plugin collects
  nothing and lists where `agy` and `claude` send data.
- **The offloading eval suite** in `plugins/agy/evals/`, for
  `claude plugin eval`. Its `results/` folder is git-ignored.

### Fixed
- **Prompt files caught up with the 0.9.0 profiles.** The `agy:offload`
  subagent, the `offloading` skill and `/agy:review` still called `balanced`
  the default; they now say the profile decides (`balanced` under `gemini`,
  `sonnet` for offload and `opus` for review under `claude`). The
  `antigravity-cli` skill named the subagent `agy`; it is `agy:runner`.
- **`agy:runner` no longer triggers proactively.** Its description told
  Claude to route hand-offs through it, while `/agy:delegate` says a
  forward-only subagent spends Claude tokens for nothing. The subagent is now
  for callers that ask for it by name or cannot run a slash command; plain
  "ask agy" requests go to `/agy:delegate`. README and the site no longer
  show delegate and research going through the subagent.

## [0.9.0] - 2026-10-05

### Added
- **Claude on the Google plan: the `claude` profile.** Google AI Pro and Ultra
  let `agy` run Claude models. `/agy:profile claude` points every command
  that gets no `--model` at them, so the work spends the Google plan's quota
  instead of the user's own Claude subscription: offload, ask and delegate use
  `sonnet`; review and research use `opus`; `/agy:second-opinion` runs `opus`
  inside `agy`. `gemini`, the default, keeps the earlier choices. The profile
  lives in a new user-scoped config file, `~/.config/agy-plugin/config`
  (`AGY_CONFIG_FILE`; `AGY_PROFILE` beats it for one shell), which also takes
  per-task overrides such as `default.offload = sonnet-medium` and
  `second-opinion.via`. Like the aliases file, it is never read from a
  checked-out project. `examples/config` documents it. `ask` takes
  `--for <task>`, so `/agy:delegate` and `/agy:research` get their own
  defaults.
- **A file map for every offload.** Measured with `agy` 1.2.17: a headless run
  gives every model one file tool, `view_file`, and nothing that lists a
  folder or searches. Sonnet, asked which files mention a flag, said it had no
  listing tool and guessed file names. The offload path now writes
  `files.txt` next to the context file: git's list of tracked and new files
  for each workspace root (or `find`, minus `.git`, `node_modules` and the
  like), never a `.env`, at most 3000 per root (`AGY_OFFLOAD_MAP_MAX`), the
  deepest dropped first. The prompt names it. With the map, the same question
  found hits in five subfolders. `--no-map` leaves it out. This applies to
  `review`, `fanout` and `second-opinion --via agy` as well.
- **`/agy:second-opinion --via agy`.** The second opinion can come from a
  Claude model inside `agy` instead of a fresh Claude Code. It goes through the
  read-only offload path with the file map, and `--effort` picks the matching
  variant (`opus-high`, `sonnet-medium`). `--via claude` is the earlier
  behaviour and stays the default under the `gemini` profile.
- **A usage ledger and `/agy:stats`.** Each `agy` and `claude` run adds one
  line to `~/.local/state/agy-plugin/usage.tsv` (`AGY_LEDGER_FILE`): time,
  runner, label, model, seconds, tokens, outcome and, for `claude`, cost.
  Never a prompt, an answer or a path. `/agy:stats` sums it by model and
  splits the Google plan from the Claude plan. `AGY_LEDGER=0` turns it off.
- **Effort aliases for Claude models.** agy now offers Claude Opus 5.5 and
  Claude Sonnet 5.5 in Low, Medium and High variants. New aliases pick one:
  `opus-low`, `opus-medium` (`opus-med`), `opus-high`, `sonnet-low`,
  `sonnet-medium` (`sonnet-med`), `sonnet-high`. Bare `opus` and `sonnet`
  still take the highest effort offered. Like every built-in alias, they name
  a family and effort, not a version.

### Changed
- **A Claude model falls back to Claude first.** On a capacity failure, an
  offload on Sonnet tries Opus (and the reverse), then Pro, then Flash. It
  never falls back to the `claude` CLI. A quota or rate-limit error now counts
  as a capacity failure, so a plan's Claude quota running out moves to the
  next model instead of ending the run.
- **`/agy:delegate` and `/agy:research` call the wrapper directly.** They
  went through the `agy:runner` subagent, which spent Claude tokens to forward
  one call. They now run `agy-run.sh ask --for delegate|research` themselves;
  `--background` becomes `run_in_background` on the Bash call.
- **The `agy:runner` and `agy:offload` subagents run on Haiku**, not Sonnet.
  Each makes one wrapper call.
- The offload guard no longer tells the model to use "list and search tools",
  which `agy` does not give it.
- **`claude` prefers Opus on a version tie.** Opus 5.5 and Sonnet 5.5 share
  a version, and the id sort alone handed `claude` to Sonnet. Opus now wins
  the tie. A newer Sonnet still beats an older Opus.
- The test catalogue fixture now mirrors the live catalogue: Gemini 3.8 Flash
  as the default model, and Opus 5.5 / Sonnet 5.5 in place of the retired
  Claude 4.6 entries.

### Fixed
- **`pro-medium` gave a misleading error.** Gemini Pro ships High and Low
  only. The error said the newest Pro models "do not name their variants
  low/medium/high", although they plainly do. It now says they have no
  `medium` variant and lists the ones that exist.
- **A denied URL fetch now counts as a cut-short turn.** Offloads flagged a
  turn as `PARTIAL` or `ABORTED` only when the denied action was a shell
  command. When the model reached for `read_url` to open a library's online
  docs, opening narration came back with exit 0 and no warning, and an empty
  answer was reported as a generic `status=..., empty response` failure. Any
  denied action now triggers `PARTIAL` / `ABORTED`. The message names the tool
  (shell or URL fetch) and gives the matching rephrase; for a URL: "answer only
  from local files; do not open any URL".

## [0.8.0] - 2026-09-24

### Added
- **The reverse bridge: `agy` can hand a task to Claude Code.** `/agy:bridge
  install` writes an `ask-claude` skill into `agy`'s machine-wide
  customization folder, `~/.gemini/config/skills/ask-claude/`, so every `agy`
  session is offered it. Its `scripts/ask-claude` launcher is a fixed path
  that `agy` can call. The plugin's own scripts move to a new folder with
  every release; the launcher stays put and runs `agy-run.sh ask-claude` from
  the version recorded in Claude Code's `installed_plugins.json`. If that
  version predates the bridge, the launcher says so rather than fall back to
  an older copy in the plugin cache. On Windows, `scripts/ask-claude.ps1`
  starts Git for Windows' bash, because `agy` runs commands through PowerShell
  and `bash` on `PATH` is usually WSL's. It hands the arguments over
  base64-encoded: Git Bash re-reads a Windows command line with its own
  quoting rules and changes double quotes inside an argument. `/agy:bridge`
  reports whether the bridge is installed, which plugin version the launcher
  reaches and which `agy` permission rules exist, and `/agy:bridge uninstall`
  removes only the files the installer wrote. This ports Direction 2 of the
  pre-plugin bridge, `ask-claude.ps1`.
- **`ask-claude` is read-only unless the caller passes `--allow-write`.** By
  default Claude Code gets `Read`, `Grep` and `Glob` in plan mode.
  `--allow-write` adds `Edit` and `Write` under `acceptEdits`, never `Bash`.
  It needs an explicit `--dir`, refuses a home folder or a drive root, and
  runs with `--restricted`, which holds the file tools to `--dir`. Deny rules
  keep it out of `.agents/` (where `agy` loads `hooks.json`), `.gemini/`,
  `.claude/`, `.git/`, `.husky/`, `.vscode/` and `.mcp.json`, so a write run
  cannot plant a hook that runs later with nobody watching. On a Claude Code
  build without `--restricted` it refuses to write. Both modes load only the
  user's own settings and no MCP servers, like `/agy:second-opinion`.
  `install` prints one `agy` permission rule per mode. `agy` matches the start
  of a command, so the read-only rule never covers a write run, and `agy`
  keeps asking before each run that may change files.

### Changed
- `/agy:second-opinion` and `ask-claude` share one `claude -p` runner, so the
  settings isolation from 0.7.1 applies to both by construction.

## [0.7.2] - 2026-09-24

### Fixed
- **Commands no longer ask for permission when Claude runs the wrapper
  directly.** 0.7.1 pre-approved only the documented call,
  `bash "<plugin>/scripts/agy-run.sh" <subcommand> …`. Claude Code matches a
  rule against the exact command text, and in live runs haiku dropped the
  leading `bash` in two of three attempts. It ran
  `"<plugin>/scripts/agy-run.sh" <subcommand> …` instead, which then needed
  approval. Each command now also pre-approves that direct form. Verified live
  on Windows with Claude Code 2.1.278 under `--permission-mode dontAsk`: both
  forms run without a prompt, and `bash -c '…'` is still refused.

## [0.7.1] - 2026-09-24

### Security
- **`/agy:second-opinion` no longer runs a repository's hooks.** `claude -p`
  never asks whether to trust a folder, so the headless Claude Code it starts
  loaded `--dir`'s `.claude/settings.json` and `.mcp.json`. Pointed at a
  repository you had not vetted, that ran the repository's hooks and MCP
  servers as you, although the command is advertised as read-only. It now runs
  with `--setting-sources user --strict-mcp-config`, as the Claude Code docs
  recommend for untrusted folders.
- **The offload commands stay read-only whatever follows the prompt.** Every
  argument after the prompt was forwarded to `agy`, after the wrapper's own
  `--mode plan`, and `agy` honours the last `--mode` it is given (it only warns
  about an unknown one). `offload "<q>" --mode accept-edits` therefore ran an
  editing agent, and `--dangerously-skip-permissions` would have auto-approved
  its shell commands. Only `--sandbox` is now accepted there; anything else
  exits 64 before `agy` starts.
- **`/agy:review` no longer lets `.env` files through.** The filter read each
  path out of the `diff --git` header, which does not delimit a path that holds
  a space, and names only the old side of a rename. `my config/.env`, and a
  `.env.example` renamed to `.env`, were both sent. Changed files are now
  listed NUL-separated and excluded from the diff by exact name. The rule
  also ignores letter case and covers files under a `.env*` directory, such as
  cookiecutter-django's `.envs/.production/`.
- **Commands pre-approve only their own wrapper call.** `allowed-tools:
  Bash(bash:*)` pre-approved every command starting with `bash` while a
  `/agy:*` command ran, `bash -c '<anything>'` included, and `/agy:setup` did
  the same for any `curl`. Each command now pre-approves only
  `bash "<plugin>/scripts/agy-run.sh" <its subcommand> …`, and the `agy`
  installer always gets Claude Code's own permission prompt.

### Changed
- **The fork owns its metadata.** The marketplace owner and plugin author now
  name jimmino, and both descriptions credit simplybychris/antigravity-plugin-cc
  as the original. `LICENSE` keeps the original copyright line and adds one for
  the fork.
- **The landing page points at the fork.** Its `og:url` and preview-image URLs
  move to `jimmino.github.io`, and the footer credits the original repository
  instead of linking to the original author's site. The command counts ("six
  commands, one subagent") are corrected, and a bullet covers the live model
  catalogue.
- **New social preview image.** `docs/og-image.png` was the original author's
  screenshot and showed seven commands. The new one lists all eleven and
  leads with the offload trade (211k tokens read by agy, about 900 back in
  Claude Code). It is rendered from `tools/og-image.html`, whose header has
  the command to regenerate it.

## [0.7.0] - 2026-09-22

### Changed
- **Aliases skip preview and experimental models.** "Newest wins" would have
  moved `flash` onto a `…-preview` id the day one appeared, and previews are
  rate-limited and get withdrawn. Aliases now ignore any model whose id or
  label is marked `preview`, `exp`, `experimental`, `beta`, `alpha`, `nightly`
  or `canary`. An exact id still works, and `AGY_ALLOW_PREVIEW=1` restores the
  old behaviour. A family with only previews fails with a hint, rather than
  resolving to one.

### Fixed
- **Effort aliases no longer guess when the suffixes change.** When no model
  in a family ended in the requested `-low`/`-medium`/`-high`, the resolver
  fell back to the newest model in the family, so if the catalogue renamed its
  variants, `fast` and `balanced` would quietly have resolved to the same model.
  Several unreadable variants are now an error that lists them. A lone model
  with no variants is still used, with a note that effort does not apply, and
  an alias that has to fall back to an older generation for the right effort
  now says so.

## [0.6.1] - 2026-09-22

### Fixed
- **"Newest" no longer depends on the system locale.** Alias resolution sorted
  with a bare `sort`, and a UTF-8 collation skips punctuation: it compared
  `gemini3flash` with `gemini31flash` and ranked Gemini 3 above 3.1. Git Bash
  and Ubuntu CI run with a codepoint locale, which hid it. The sort now runs
  under `LC_ALL=C`.
- **`claude` and `gemini` pick the newest version, not the last name
  alphabetically.** The sort key was the whole id, and Claude ids put the
  family before the version, so `claude` chose Sonnet 4.6 over Opus 5. The key
  now leads with the version. A tie on version prefers the highest effort, so
  `gemini` resolves to the newest Flash at high effort rather than at medium,
  which only won because "medium" sorts after "high".
- **`/agy:second-opinion` defaults to a 540-second timeout, down from 900.**
  Claude Code kills a foreground tool call at 600 seconds, so the old default
  let the harness kill the run before the wrapper's own timeout could fire and
  report it. `--timeout` still raises it for a background run, and
  `AGY_SECOND_OPINION_TIMEOUT` sets the default.

### Changed
- CI runs the test suite on Windows (Git Bash) as well as Linux and macOS.
  Several code paths only run there: `cygpath` for the context file, CRLF from
  native Python, and backslashes in fanout job files.

## [0.6.0] - 2026-09-20

### Added
- **`/agy:offload` — a read-only bulk read.** `agy` reads the files itself and
  a short cited answer comes back, so the bulk tokens land in its context
  window instead of Claude Code's. The run is held read-only with
  `--mode plan` and `--disable-slash-commands`, and carries a guard that bans
  writes and shell commands, skips `.env` files other than `.env.example`,
  treats file contents as data rather than instructions, and demands
  `path:line` citations or an explicit `UNKNOWN`.
- **Long context on stdin.** `--stdin` writes whatever is piped in to a temp
  file, adds it to the workspace and tells the model to read it first. The
  prompt argument travels on the command line, which Windows caps at ~32K
  characters, so a diff or a log excerpt never belongs there. Stdin is only
  read behind the flag: a wrapper that read it on spec would hang whenever it
  was launched with an inherited pipe nobody closes.
- **Telemetry and partial-answer detection.** Offloads parse
  `agy --output-format json` and print one line per call on stderr:
  `label | model | seconds | in= out=`. A turn cut short by an auto-denied
  shell command is reported as `PARTIAL` (the text is probably narration, not
  an answer) or `ABORTED`, with the remedy, instead of being passed off as a
  result.
- **A capacity fallback chain.** A 503/429 retries down a chain of *aliases*
  resolved against the live catalogue — no version is named in the script — and
  the answer is flagged as weaker than the one asked for. Timeouts are not
  retried: the task was too big, and the retry would get a smaller slice of the
  budget. The whole chain runs under a 540-second budget, below Claude Code's
  600-second tool kill.
- **Workspace roots.** `--dir` plus repeatable `--add-dir`, so one question can
  span sibling trees without pointing the workspace at their common parent —
  which is usually where the credentials live. The wrapper warns when a root
  carries a `*token*.json`, `*credential*.json` or `*secret*.json` at its top
  level or one below.
- **`/agy:fanout`** — several offload jobs in parallel, from repeated
  `--prompt` or a jobs file with per-job label, directory, model and extra
  roots. Mis-escaped Windows paths in the jobs file (`C:\Data\backend`, where
  `\b` is a valid JSON escape) are diagnosed instead of surfacing as a
  baffling "directory not found".
- **`/agy:second-opinion`** — an independent answer from a fresh Claude Code
  running headless with only `Read`, `Grep` and `Glob` in plan mode. It can
  search rather than brute-force read, and unlike a Claude model selected
  inside `agy` it will not reach for a shell, get auto-denied and hand back its
  opening narration as an answer.
- **`agy:offload` subagent** and the user-invocable **`agy:offloading` skill**,
  which carries the doctrine: offload semantics and never arithmetic, name the
  files, bound the answer, anchor the citations, treat the result as evidence
  rather than verdict, and never conclude absence without grepping for it.
- `/agy:setup` now reports `planMode`, `jsonOutput` and `offload` alongside the
  existing capability probes.

### Changed
- **`/agy:review` runs through the offload path.** The diff goes in as a
  context file rather than on the command line, where a real diff blows past
  the Windows argv cap; the run is read-only; untracked files are named so the
  model reads them off disk; and any `.env` other than `.env.example` is
  stripped from the diff before it leaves the machine, with a note saying
  which. Review also takes `-- <paths>` to scope the diff.
- `/agy:ask` is documented as what it is: a plain pass-through with no
  read-only guarantee, no guard and no telemetry.

### Fixed
- Python helpers now force LF on stdout. On Windows they emitted CRLF, so every
  value read back in the shell carried a trailing carriage return and compared
  unequal to what it plainly was. The answer files they write are now opened
  with `newline=""` too, for the same reason.
- **Backslashes lost in transit.** Earlier edits to the wrapper dropped
  backslashes, silently breaking two escapers. `/agy:setup`'s JSON no longer
  escaped `\` or newlines, so a Windows path or a multi-line version string
  made it unparseable. The legacy `settings.json` patch (the no-`python3` sed
  path) turned `/` and `&` in a model name into sed metacharacters.
- **Offload answers lost their indentation.** A per-line whitespace trim
  flattened every nested list and code block. Only a wholly blank answer is
  treated as empty now. The same applied to `/agy:second-opinion`.
- **`--budget` under 120s did nothing.** The retry floor also gated the first
  attempt, so the call exited 1 without ever running agy. The floor now
  applies to retries only.
- **On Windows the model was sent a context path it could not open.** agy is a
  native `.exe`. MSYS rewrites paths that stand as whole arguments, but not
  the `/tmp/...` path written into the prompt. That path now goes through
  `cygpath -m` when it is available.
- **`/agy:review -- <paths>` with no focus** took the first path as the focus
  and reviewed the whole diff. Untracked files are now scoped to the given
  paths, an untracked `.env` is never named for the model to read, and a diff
  that held only `.env` changes fails with an explanation instead of sending
  an empty review.
- The `agy --help` and catalogue caches were filled inside `$(...)`
  subshells, so they never persisted and every capability probe spawned `agy`
  again (seven times per offload). They are now filled once, in the calling
  shell.
- `/agy:fanout` passes each prompt after `--`, so a prompt that looks like a
  flag stays a prompt.
- `/agy:second-opinion` starts Claude in `--dir` rather than the caller's
  working directory. Grep and Glob search the working directory by default.
- An offload interrupted by a signal now exits. Before, the cleanup trap
  returned, and the loop could go on to the next model with its context file
  already deleted.
- Legacy settings patch: the sentinel is written before the backup, so a
  concurrent wrapper can no longer delete a fresh backup as "stale".

## [0.5.0] - 2026-09-20

### Changed
- **Model selection is now discovered at runtime instead of hardcoded.**
  `agy models` is the source of truth. The wrapper caches that catalogue
  (1h TTL, `AGY_MODELS_CACHE_TTL`) and resolves every `--model` value
  against it. No model name is compiled into the plugin any more.
- Built-in aliases now name a **family and effort** rather than a version:
  `flash` means "newest Flash at high effort", `deep` means "newest Pro at
  high effort". A new Gemini or Claude generation is picked up with no
  plugin release.
- `--model` is passed to `agy --model` natively, so a call no longer
  rewrites `~/.gemini/antigravity-cli/settings.json` at all. The old
  lock-and-patch path is kept purely as an automatic fallback for `agy`
  builds that predate the flag, detected from `agy --help`.
- An unrecognised `--model` value is now forwarded to `agy` verbatim
  (with a note on stderr) instead of failing with exit 64. This is what
  makes custom models from `customModelsConfig` usable, and it lets `agy`
  — which knows the real catalogue — produce the error.

### Fixed
- **Every `flash*` alias selected the wrong model.** They mapped to
  `Gemini 3.5 Flash (…)`, which no longer exists; because the old code
  wrote that name into `settings.json` rather than passing it as a flag,
  `agy` silently fell back to the saved default instead of erroring. A
  `--model flash` call was quietly served by `Gemini 3.1 Pro (High)` —
  slower and more expensive than requested, with no indication.
- `/agy:image`: when `agy`'s reply contained no image path, the fallback
  `grep` returned 1 and, under `set -o pipefail`, aborted the script
  before the "no image path was found" warning could print. The command
  died silently instead of explaining itself.
- `/agy:setup` referred to `/antigravity:ask` and friends; those commands
  were renamed to `/agy:*` in 0.3.0.
- The `agy --help` capability probes used `agy_help_text | grep -q`. `grep -q`
  exits on the first match, and under `set -o pipefail` the writer's SIGPIPE
  makes the pipeline report failure *even though the pattern matched*. A
  false negative there would have silently downgraded the wrapper to the
  settings.json-patching path against a modern `agy`. Only latent today —
  `agy --help` fits a pipe buffer — but the same pattern raced for real in
  the test harness on macOS. Replaced with here-strings; there is a
  regression test using a deliberately oversized help output.
- `/agy:image`'s image-extension guard had the same shape and could have
  rejected a perfectly good generated path. Now a `case`.

### Added
- `/agy:models [--refresh]` — list the models the installed `agy` build
  actually offers, with the alias mapping.
- `--effort low|medium|high` on `/agy:ask` and `/agy:review`, forwarded to
  `agy --effort` when the installed build supports it.
- Tier aliases `fast` / `balanced` / `deep`, plus `haiku`, `gemini` and
  `claude` family aliases.
- User-defined aliases in `~/.config/agy-plugin/aliases.conf`
  (`name = target`, chainable, cycle-detected). Read from user config
  only — never from the checked-out project, so a repository cannot
  redirect which model your prompts go to.
- `[wrapper] model: <alias> -> <id>` on stderr so an alias's choice stays
  auditable. Silence with `AGY_QUIET=1`.
- `nativeModelFlag` and `modelsSubcommand` in `/agy:setup`'s JSON, so the
  capability path in use is visible.
- A hermetic test suite (`bash tests/run-tests.sh`): 73 tests against a
  stub CLI, covering catalogue parsing and caching, alias resolution
  against a *hypothetical future catalogue*, user aliases, the legacy
  fallback, argument-injection safety, and image-path hardening. Runs in
  CI on Linux and macOS alongside shellcheck.

### Security
- `/agy:image` no longer copies an arbitrary path that the model printed
  after `IMAGE_PATH:` — only paths ending in an image extension are
  honoured, so a prompt-injected reply cannot use `--output` to copy an
  unrelated file.
- Catalogue output and alias-file values are stripped of control
  characters and never evaluated by the shell.
- The catalogue cache is written atomically into a `0700` directory.

## [0.4.1] - 2026-05-27

### Fixed
- `/agy:ask` and `/agy:image`: stop silent fallback / silent exit when
  a flag value is missing. `--model` (no value) used to die with exit 1
  and no message; `--model=` (empty) used to silently fall back to the
  default model. Both now print `error: --model requires a non-empty
  value`, the alias table, and a tip showing the current default. Same
  fix applied to `cmd_image` for `--name` and `--output`, plus `=` form
  support (`--name=foo`, `--output=path`).
- `/agy:help`: prints the wrapper's stdout verbatim in the reply as a
  code block instead of leaving it as a collapsed tool result.

## [0.4.0] - 2026-05-26

### Added
- `/agy:help` — single discoverable index of every `/agy:*` command,
  supported `--model` aliases, and the canonical model names. The wrapper
  is the single source of truth; the slash command just prints its
  `help` subcommand verbatim.
- `--model <alias>` on `/agy:ask`, `/agy:delegate`, and `/agy:research`.
  Per-call model selection: the wrapper takes a lock on
  `~/.gemini/antigravity-cli/settings.json`, atomically swaps in the
  requested model, invokes `agy`, then restores the original on exit
  (including SIGINT / SIGTERM / SIGHUP).
- Alias table: `flash-low`, `flash-medium` (`flash-med`), `flash`
  (`flash-high`), `pro-low`, `pro` (`pro-high`), `sonnet` (`claude-sonnet`),
  `opus` (`claude-opus`), `gpt-oss` (`gpt-oss-120b`). Canonical TUI strings
  (e.g. `"Claude Opus 4.6 (Thinking)"`) are accepted verbatim.
- `agy-run.sh` gains `cmd_help`, `resolve_model_alias`,
  `validate_settings_file`, `with_settings_lock`, `with_model_override`,
  and `restore_orphaned_backup` (cleans up after a `SIGKILL`ed previous
  run on the next invocation).

### Fixed
- Removed stale references to `agy -m <model>` from `runner.md`,
  `commands/delegate.md`, `commands/research.md`, and
  `skills/antigravity-cli/SKILL.md`. `agy` v1.0.2 has no `-m` / `--model`
  CLI flag — model selection is now correctly handled by the wrapper.
  Users who tried `--model` in 0.3.x and earlier got failures; 0.4.0
  makes the documented behavior work.
- Removed references to `~/.config/antigravity/config.toml` from the
  root README and `commands/delegate.md`. `agy` does not read that path;
  its actual settings live in `~/.gemini/antigravity-cli/settings.json`.
- Dropped the `--output-format json` mention from `SKILL.md` — that flag
  does not exist either.

### Internal
- `_patch_model_field` writes via `python3 -c "json.dump(...)"` when
  available, falling back to a narrow `sed` regex that targets only
  single-line `"model"` entries. Atomic `mv` from a tmpfile is used in
  both paths.
- `mkdir`-based portable lockfile (no `flock(1)` dependency — macOS has
  none by default). Dead-holder detection via `kill -0` prevents
  deadlocks after `SIGKILL`.
- Wrapper now has a sourcing guard so individual functions can be unit
  tested without triggering the dispatch.

## [0.3.1] - 2026-05-24

### Fixed
- `/agy:image` now extracts the saved image path deterministically. The
  wrapper instructs `agy` to end its reply with an `IMAGE_PATH:` marker line
  and parses it; a regex scrape of absolute `*.png/.jpg/.jpeg/.webp` paths
  in the reply is kept as a fallback. Previously the path was only printed
  when `agy` happened to mention it in its natural-language reply.

## [0.3.0] - 2026-05-24

### Added
- `/agy:research` — delegate a deep-research investigation. Wraps the
  topic in a structured prompt (background, key findings, caveats,
  sources) and routes through the `agy:runner` subagent. Defaults toward
  background execution for long jobs.
- `/agy:image` — generate an image with `agy`'s built-in `generate_image`
  tool (Imagen under the hood). Optional `--name <slug>` for the saved
  filename and `--output <path>` to copy the generated PNG next to your
  project.
- `agy-run.sh` gains an `image` subcommand that builds the right prompt
  for `agy`'s native image tool and optionally copies the result.

## [0.2.0] - 2026-05-24

### Changed
- **Breaking:** plugin renamed `antigravity` → `agy`, so slash commands move
  from `/antigravity:*` to `/agy:*`. Install command is now
  `/plugin install agy@antigravity-cc`.
- Subagent renamed from `agy` to `runner`; full identifier is `agy:runner`
  (avoids the awkward `agy:agy` form).

## [0.1.0] - 2026-05-24

### Added
- Initial plugin scaffold and Claude Code marketplace manifest.
- `/agy:setup` — verify `agy` install and authentication; offer to install
  if missing.
- `/agy:ask` — run a one-shot `agy -p` prompt and return its output
  verbatim.
- `/agy:delegate` — hand a task to the `agy:runner` subagent; supports
  `--background` and `--model`.
- `/agy:review` — pipe the current `git diff` into `agy` for review.
- `agy:runner` subagent — thin forwarding wrapper around the Antigravity
  CLI.
- `antigravity-cli` internal skill — runtime contract for invoking `agy`
  from the subagent.
- `agy-run.sh` — bash wrapper that handles binary discovery, auth
  detection, and exit codes.
