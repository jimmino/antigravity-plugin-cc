"""Split an agy JSON envelope: answer text to DST, KEY=value metadata to stdout."""
import json, sys
# Windows Python defaults to CRLF; a trailing CR makes every value the shell
# reads back compare unequal to what it plainly is.
sys.stdout.reconfigure(newline="\n")

src, dst = sys.argv[1], sys.argv[2]
try:
    with open(src, "r", encoding="utf-8", errors="replace") as fh:
        data = json.load(fh)
except Exception:
    sys.exit(1)

def pick(node, *names):
    if not isinstance(node, dict):
        return None
    for n in names:
        if n in node:
            return node[n]
    return None

resp = pick(data, "response", "result", "text", "output")
if not isinstance(resp, str):
    resp = ""
# newline="": text mode on Windows would turn every \n of the answer into \r\n.
with open(dst, "w", encoding="utf-8", newline="") as fh:
    fh.write(resp)

# Headless mode cannot prompt, so any denied action ends the turn, whatever the
# tool. The kind only picks the wording of the remedy: shell, url, or other.
# Judged by the action alone: a display name is free text (a command line, a path).
def kind_of(action):
    a = action.lower()
    if "command" in a:
        return "shell"
    if "url" in a or "fetch" in a:
        return "url"
    return "other"

usage = pick(data, "usage") or {}
denied = pick(data, "denied_actions", "deniedActions") or []
names, kinds = [], []
if isinstance(denied, list):
    for d in denied:
        if isinstance(d, dict):
            action = str(d.get("action", ""))
            shown = str(d.get("display_name", d.get("displayName", d.get("name", ""))))
            names.append(action + "/" + shown if shown else action)
            k = kind_of(action or shown)
        elif d:
            names.append(str(d))
            k = kind_of(str(d))
        else:
            continue
        if k not in kinds:
            kinds.append(k)

def flat(v):
    return str(v).replace("\n", " ").replace("\r", " ")

print("STATUS=" + flat(pick(data, "status") or ""))
print("IN=" + flat(pick(usage, "input_tokens", "inputTokens", "prompt_tokens") or "?"))
print("OUT=" + flat(pick(usage, "output_tokens", "outputTokens", "completion_tokens") or "?"))
print("DENIED_KINDS=" + ",".join(kinds))
print("DENIED=" + flat(", ".join(names))[:300])
