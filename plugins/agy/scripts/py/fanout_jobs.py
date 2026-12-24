"""Parse a fanout jobs file: one record per job on stdout, prompts in SPOOL."""
import json, os, re, sys
# Windows Python defaults to CRLF; a trailing CR makes every value the shell
# reads back compare unequal to what it plainly is.
sys.stdout.reconfigure(newline="\n")

src, spool = sys.argv[1], sys.argv[2]
try:
    raw = open(src, "r", encoding="utf-8").read()
except Exception as exc:
    sys.stderr.write("error: cannot read jobs file %s: %s\n" % (src, exc))
    sys.exit(2)

# Windows paths in hand-written JSON are nearly always under-escaped. Escape any
# backslash that does not already start a valid JSON escape, so "C:\Data\App"
# parses as well as "C:\\Data\\App".
# Each match is a whole backslash pair, so "C:\\Data" (already escaped) stays
# as it is: a lookahead that saw one backslash at a time doubled its second half.
raw = re.sub(r'\\(.?)',
             lambda m: m.group(0) if m.group(1) and m.group(1) in '"\\/bfnrtu'
             else '\\\\' + m.group(1),
             raw, flags=re.S)
try:
    jobs = json.loads(raw)
except Exception as exc:
    sys.stderr.write("error: %s is not valid JSON: %s\n" % (src, exc))
    # The escaping above deliberately leaves VALID JSON escapes alone, so a
    # Windows path whose next segment starts with b/f/n/r/t/u -- C:\\Data\\backend,
    # C:\\temp\\x, ...\\node_modules -- becomes a control character rather
    # than a path separator. That is almost always what this error really is.
    if re.search(r"[A-Za-z]:\\\\", raw):
        sys.stderr.write(
            "       a Windows path looks mis-escaped: write them with forward slashes\n"
            "       (C:/Data/App) or doubled backslashes (C:\\\\Data\\\\App).\n")
    sys.exit(2)
if isinstance(jobs, dict):
    jobs = [jobs]
if not isinstance(jobs, list) or not jobs:
    sys.stderr.write("error: %s must hold a non-empty array of job objects\n" % src)
    sys.exit(2)

SEP = chr(31)
rows = []
for i, job in enumerate(jobs, 1):
    if not isinstance(job, dict):
        sys.stderr.write("error: job %d is not an object\n" % i)
        sys.exit(2)
    prompt = job.get("prompt") or job.get("question") or ""
    if not isinstance(prompt, str) or not prompt.strip():
        sys.stderr.write("error: job %d has no prompt\n" % i)
        sys.exit(2)
    label = str(job.get("label") or ("job%d" % i))
    add = job.get("addDir") or job.get("add_dir") or []
    if isinstance(add, str):
        add = [add]
    fields = [str(job.get("dir") or "")] + [str(a) for a in add]
    # The lenient escaping above deliberately leaves VALID JSON escapes alone,
    # so a path whose next segment starts with b/f/n/r/t/u -- C:\Data\backend,
    # C:\temp\x, ...\node_modules -- becomes a control character instead of a
    # path. Catch it here rather than as a baffling "--dir not found".
    for value in fields:
        if value and re.search(r"[\x00-\x1f]", value):
            sys.stderr.write(
                "error: job '%s': a path contains a control character, which means a backslash\n"
                "       escape was consumed while parsing %s. Write Windows paths with forward\n"
                "       slashes (C:/Data/App) or doubled backslashes (C:\\\\Data\\\\App).\n" % (label, src))
            sys.exit(2)
    pf = os.path.join(spool, "job-%03d.prompt" % i)
    with open(pf, "w", encoding="utf-8", newline="") as fh:
        fh.write(prompt)
    rows.append(SEP.join([
        label.replace(SEP, " ").replace("\n", " "),
        fields[0],
        str(job.get("model") or job.get("tier") or ""),
        str(job.get("effort") or ""),
        ";".join(str(a) for a in add),
        pf,
    ]))
print("\n".join(rows))
