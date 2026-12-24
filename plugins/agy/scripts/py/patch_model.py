"""Copy a settings.json with its "model" field replaced: patch_model.py SRC MODEL DST."""
import json, sys
# Windows Python defaults to CRLF; a trailing CR makes every value the shell
# reads back compare unequal to what it plainly is.
sys.stdout.reconfigure(newline="\n")
src, model, dst = sys.argv[1], sys.argv[2], sys.argv[3]
with open(src) as f:
    data = json.load(f)
data["model"] = model
with open(dst, "w") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
