---
description: Show how many runs and tokens went to the Google plan (agy) and to your Claude plan (claude -p), and the Google plan quota agy reports as left
argument-hint: "[--days N | --all] [--no-quota]"
allowed-tools: ['Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats)', 'Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats *)', 'Bash("${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats)', 'Bash("${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats *)']
---

Run one of these. Pass `--days N`, `--all` or `--no-quota` only if the user
gave it; the default window is 30 days.

```
bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats
bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats --days <N>
bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats --all
bash "${CLAUDE_PLUGIN_ROOT}/scripts/agy-run.sh" stats --no-quota
```

User argument:

```
$ARGUMENTS
```

Show the output as-is: the ledger table, then the "Plan quota left" lines,
which come live from `agy usage`. Then add at most two lines: the share of agy
tokens that ran on Claude models, and a reminder that the tokens this session
spent on prompts and answers are not in the ledger. If a quota bucket is
nearly used up, you may name it in place of the reminder. The quota is shared
with agy in a terminal, the Antigravity App and the IDE extensions, so do not
read it as this plugin's use alone.
