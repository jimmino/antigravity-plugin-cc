"""Print the quota left from `agy usage --json`, passed in AGY_USAGE_JSON."""
import json, os, sys
from datetime import datetime, timezone
sys.stdout.reconfigure(newline="\n")

def clean(v, limit=40):
    s = "".join(c for c in str(v) if c.isprintable()).strip()
    return s[:limit] or "?"

def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

try:
    doc = json.loads(os.environ.get("AGY_USAGE_JSON", ""))
except ValueError:
    sys.exit(1)
if not isinstance(doc, dict) or doc.get("status", "SUCCESS") != "SUCCESS":
    sys.exit(1)
data = (doc.get("command") or {}).get("data") or {}
groups = data.get("groups") if isinstance(data, dict) else None
if not isinstance(groups, list):
    sys.exit(1)

now = datetime.now(timezone.utc)
rows = []
for group in groups:
    if not isinstance(group, dict):
        continue
    name = clean(group.get("name") or "?")
    for bucket in group.get("buckets") or []:
        if not isinstance(bucket, dict):
            continue
        window = clean(bucket.get("window") or bucket.get("name") or bucket.get("id") or "?", 24)
        frac, amount = bucket.get("remaining_fraction"), bucket.get("remaining_amount")
        if number(frac):
            left = "%.1f%%" % (max(0.0, min(1.0, float(frac))) * 100)
        elif number(amount):
            left = "%d left" % amount
        else:
            left = "unknown"
        reset = ""
        stamp = bucket.get("reset_time")
        if isinstance(stamp, str) and stamp:
            try:
                when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                if when.tzinfo is None:
                    when = when.replace(tzinfo=timezone.utc)
                secs = int((when - now).total_seconds())
                at = when.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
                if secs <= 0:
                    reset = "reset due " + at
                else:
                    days, rest = divmod(secs, 86400)
                    hours, rest = divmod(rest, 3600)
                    mins = rest // 60
                    span = "%dd %dh" % (days, hours) if days else ("%dh %dm" % (hours, mins) if hours else "%dm" % mins)
                    reset = "resets in %s (%s)" % (span, at)
            except ValueError:
                reset = "resets " + clean(stamp)
        rows.append((name, window, left, reset))
if not rows:
    sys.exit(1)

w = [max(len(r[i]) for r in rows) for i in range(3)]
for r in rows:
    print(("  %-*s  %-*s  %*s  %s" % (w[0], r[0], w[1], r[1], w[2], r[2], r[3])).rstrip())
