"""Split a `claude -p` JSON result: answer text to DST, KEY=value metadata to stdout."""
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
if not isinstance(data, dict):
    sys.exit(1)

result = data.get("result")
if not isinstance(result, str):
    result = ""
# newline="": text mode on Windows would turn every \n of the answer into \r\n.
with open(dst, "w", encoding="utf-8", newline="") as fh:
    fh.write(result)

cost = data.get("total_cost_usd")
usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
def tokens(*names):
    return sum(v for v in (usage.get(n) for n in names) if isinstance(v, int))
print("IS_ERROR=" + ("1" if data.get("is_error") else "0"))
print("TURNS=" + str(data.get("num_turns", "?")))
print("COST=" + (("%.4f" % cost) if isinstance(cost, (int, float)) else "n/a"))
print("IN=" + str(tokens("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")))
print("OUT=" + str(tokens("output_tokens")))
