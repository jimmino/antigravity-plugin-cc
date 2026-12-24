"""Read `agy models --output-format json` on stdin, print <id><TAB><label> lines."""
import json, sys
# Windows Python defaults to CRLF; a trailing CR makes every value the shell
# reads back compare unequal to what it plainly is.
sys.stdout.reconfigure(newline="\n")

def walk(node):
    if isinstance(node, dict):
        mid = node.get("id") or node.get("slug") or node.get("name") or node.get("model")
        label = node.get("label") or node.get("displayName") or node.get("display_name") or node.get("title")
        if isinstance(mid, str) and mid.strip():
            yield mid.strip(), (label if isinstance(label, str) and label.strip() else mid).strip()
            return
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(1)

seen = set()
for mid, label in walk(data):
    if "\t" in mid or "\n" in mid or mid in seen:
        continue
    seen.add(mid)
    print(f"{mid}\t{label}")
