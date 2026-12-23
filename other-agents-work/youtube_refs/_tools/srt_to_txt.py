import re, sys
v = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else f"{v}/embedded_subs_partial.srt"
dst = sys.argv[3] if len(sys.argv) > 3 else f"{v}/embedded_subs_partial.txt"
txt = open(src, encoding="utf-8", errors="ignore").read()
blocks = re.split(r"\n\s*\n", txt.strip())
out = []; buf = []; start = None; prev = None
def secs(t):
    h, m, s = map(int, t.split(":")); return h*3600 + m*60 + s
for b in blocks:
    L = [l for l in b.splitlines() if l.strip()]
    if len(L) < 3: continue
    m = re.match(r"(\d\d:\d\d:\d\d)", L[1])
    if not m: continue
    t = m.group(1)
    lines = [re.sub(r"<[^>]+>", "", l).strip() for l in L[2:]]
    lines = [l for l in lines if l]
    if not lines: continue
    body = lines[-1]   # rolling captions: the newest line is the last one
    if body == prev: continue
    prev = body
    if start is None: start = t
    if secs(t) - secs(start) >= 30 and buf:
        out.append(f"[{start}] " + " ".join(buf)); buf = []; start = t
    buf.append(body)
if buf: out.append(f"[{start}] " + " ".join(buf))
open(dst, "w").write("\n".join(out) + "\n")
print(v, len(out), "lines ->", dst)
