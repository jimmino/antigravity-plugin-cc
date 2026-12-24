# agy-bridge — Antigravity CLI for Claude Code

Use Google's [Antigravity CLI (`agy`)](https://antigravity.google/) from
inside Claude Code. Hand a wide read to `agy` and get a short answer with
`path:line` citations back, so the bulk tokens never enter your Claude Code
context. Delegate a task, review the current diff, or ask for an independent
second opinion. With the `claude` profile, that work runs on the Claude
models your Google plan offers inside `agy`, so it spends Google's quota
instead of your Claude subscription.

This plugin works in **Claude Code only**. It runs a Bash wrapper and the
`agy` CLI on your machine, so it does nothing in claude.ai chat or Cowork.

## Install

```text
/plugin install agy-bridge --marketplace jimmino/antigravity-plugin-cc
```

That one line needs Claude Code 2.1.275 or later. On older versions, run
`/plugin marketplace add jimmino/antigravity-plugin-cc` and then
`/plugin install agy-bridge@antigravity-cc`. Run `/reload-plugins`, then
`/agy-bridge:setup` to check that everything is ready.

## Requirements

- The Antigravity CLI (`agy`), installed and signed in. `/agy-bridge:setup` checks
  both. The plugin does not install `agy`; follow
  [Google's install guide](https://antigravity.google/docs/install/?tab=cli).
- A Google account that `agy` accepts (free, Google AI Plus, Pro or Ultra,
  Code Assist, or an enterprise GCP project). Free and AI Plus offer
  Gemini 4 Hydrogen and, as Google rolls it out, Gemini Helium, its
  replacement; every tier alias falls back to them.
- Bash and git on `PATH`: macOS, Linux, WSL, or Windows with Git Bash.

## Commands

- `/agy-bridge:setup` — check that `agy` is installed and signed in.
- `/agy-bridge:models` — list the models your `agy` build offers, and the aliases.
- `/agy-bridge:ask <prompt>` — one prompt through `agy`, answer returned as is.
- `/agy-bridge:delegate <task>` and `/agy-bridge:research <topic>` — hand a task or an
  investigation to `agy`, optionally in the background.
- `/agy-bridge:offload <question>` and `/agy-bridge:fanout` — read-only bulk reads, one or
  several in parallel, each returning a short cited answer.
- `/agy-bridge:review [focus]` — a read-only review of your current `git diff`.
- `/agy-bridge:second-opinion <question>` — an answer from a Claude that has not seen
  your conversation, through a fresh `claude -p` or through `agy`.
- `/agy-bridge:profile`, `/agy-bridge:stats`, `/agy-bridge:help` — choose the default models, see
  runs and tokens per plan and the Google plan quota left, list every command.
- `/agy-bridge:bridge` — let `agy` hand tasks back to Claude Code.

The plugin also has two subagents, `agy-bridge:runner` and `agy-bridge:offload`, and the
`agy-bridge:offloading` skill that tells Claude when an offload is worth it.

## Examples

**Map a large codebase without reading it into your context.** `agy` reads the
files and returns a short answer with `path:line` citations.

```text
/agy-bridge:offload --dir ./src Where is authentication handled? List each entry point.
```

**Review your uncommitted changes.** `agy` reviews the current `git diff`
read-only, then Claude checks each finding against the code.

```text
/agy-bridge:review look for missing error handling and race conditions
```

**Get an independent second opinion.** A Claude that has not seen your
conversation answers, read-only.

```text
/agy-bridge:second-opinion Is the cache invalidation in this repository safe under concurrent writes?
```

**See what the runs cost.** Runs and tokens per plan for the last week, and
the Google plan quota left.

```text
/agy-bridge:stats --days 7
```

## What the plugin runs, sends and writes

The plugin is plain Bash with a few short Python helpers. It has no hooks, no MCP servers and no network code
of its own.

**Programs it runs.** `scripts/agy-run.sh` runs your local `agy`. For
`/agy-bridge:second-opinion --via claude` and for the bridge, it runs your local
`claude` headless with only your user settings and no MCP servers.

**Where your data goes.** Prompts, the files `agy` reads, and the diff for
`/agy-bridge:review` go to Google through `agy`, under your Google account and
Google's terms. Prompts for a headless `claude` run go to Anthropic under your
Claude account. The plugin sends nothing anywhere else.

**No downloads.** The plugin downloads and installs nothing. If `agy` is
missing, `/agy-bridge:setup` links to Google's install guide.

**Read-only by default.** `/agy-bridge:offload`, `/agy-bridge:fanout` and `/agy-bridge:review` run
`agy --mode plan` with deny rules for that run only (passed with
`agy --settings`, never saved), so `agy` refuses every file write, shell
command, MCP tool call and URL fetch, including ones your own agy allow rules
would permit. The prompt also tells it not to read `.env` files. `/agy-bridge:ask`, `/agy-bridge:delegate` and
`/agy-bridge:research` run `agy` with its normal permissions, so `agy` can edit files
and run commands there, as it does in your terminal.

**Credentials.** The plugin reads no credentials. It only checks whether
`ANTIGRAVITY_API_KEY` is set or an `agy` sign-in folder exists, to tell you
whether `agy` is signed in. `agy` itself reads the key.

**Files it writes on your machine.**

- `~/.gemini/antigravity-cli/settings.json` — when a run uses a model other
  than agy's default (from `--model` or the profile), the wrapper sets agy's
  `model` field for that run, keeps a backup, and puts the old value back
  when the run ends.
- `~/.cache/agy-plugin/` — the model list from `agy models`, kept for an hour.
- `~/.config/agy-plugin/` — your profile and model aliases, if you set them.
- `~/.local/state/agy-plugin/usage.tsv` — one line per run: time, command,
  model, duration, outcome and token counts. Never the prompt, the answer or a file path.
  `AGY_LEDGER=0` turns it off.
- `~/.gemini/config/skills/ask-claude/` — only after `/agy-bridge:bridge install`:
  the launcher `agy` calls to reach Claude Code. `/agy-bridge:bridge uninstall`
  removes it. Claude Code started this way is read-only unless `agy` asks for
  writes, and a write run refuses to start on a Claude Code build without
  `--restricted`.
- Temporary folders under `$TMPDIR` for offload context, removed when the run
  ends.

## Troubleshooting

Start with `/agy-bridge:setup`. It reports what is missing.

- **`agy is not installed`** — install it with
  [Google's guide](https://antigravity.google/docs/install/?tab=cli),
  then open a new terminal so `agy` is on `PATH`.
- **`agy is not authenticated`** — run `agy login` in your terminal, or
  `agy login --no-browser` over SSH.
- **Offload, fanout or review refuses to run** — your `agy` is too old to be
  held read-only. Run `agy update`.
- **A model is not found** — run `/agy-bridge:models --refresh` to see what
  your Google plan offers now.
- **A run fails on quota** — `/agy-bridge:stats` shows what is left and when
  it resets.

## Support

Report bugs and ask questions in
[GitHub Issues](https://github.com/jimmino/antigravity-plugin-cc/issues).
Leave out prompts, keys and private code. Report a security problem
[privately](https://github.com/jimmino/antigravity-plugin-cc/security/advisories/new).

## More

Full usage, configuration and environment variables are in the
[repository README](https://github.com/jimmino/antigravity-plugin-cc#readme).
Changes are in the
[changelog](https://github.com/jimmino/antigravity-plugin-cc/blob/main/CHANGELOG.md),
and the
[privacy policy](https://github.com/jimmino/antigravity-plugin-cc/blob/main/PRIVACY.md)
says what data goes where.

This plugin is a fork of
[simplybychris/antigravity-plugin-cc](https://github.com/simplybychris/antigravity-plugin-cc).
It is not made or endorsed by Google or Anthropic.

## License

MIT. See [LICENSE](LICENSE).
