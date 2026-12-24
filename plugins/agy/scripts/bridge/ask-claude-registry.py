"""Print where Claude Code has the agy-bridge plugin installed, best match first.

Used by the ask-claude launcher next to it. Written by agy-run.sh bridge install,
removed by bridge uninstall. Do not edit it: the next install overwrites it.
"""
import json, sys
sys.stdout.reconfigure(newline="\n")
try:
    with open(sys.argv[1], encoding="utf-8") as fh:
        plugins = json.load(fh).get("plugins", {})
except Exception:
    sys.exit(0)
rows = []
for key, entries in plugins.items() if isinstance(plugins, dict) else []:
    if key.startswith("agy-bridge@"):
        rank = 0
    elif key.startswith("agy@"):
        rank = 2
    else:
        continue
    for entry in entries if isinstance(entries, list) else [entries]:
        if isinstance(entry, dict) and isinstance(entry.get("installPath"), str):
            rows.append((rank + (0 if entry.get("scope") == "user" else 1), entry["installPath"]))
for _, path in sorted(rows):
    print(path)
