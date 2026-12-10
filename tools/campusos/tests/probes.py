"""Resource-exhaustion probe harness.

  probes.py --one N            run probe N in THIS process (prints one JSON line)
  probes.py --all [--root DIR] run every probe in its own subprocess under
                               `ulimit -v 4000000` + `timeout 20` and print a table.
DIR is a directory that contains the `campusos` package (default: this package's parent).
"""
import json, os, subprocess, sys, time, tracemalloc, pathlib

HERE = pathlib.Path(__file__).resolve()
DEFAULT_ROOT = str(HERE.parents[2])

PROBES = [
    ("01 x=3; 40x x=x*x", "x = 3\nfor i in range(40):\n    x = x * x\n"),
    ("02 1 << 10**10", "x = 1 << 10**10\n"),
    ("03 7**5000 then x**100000", "x = 7 ** 5000\ny = x ** 100000\n"),
    ("03b 7**3000 then x**100000", "x = 7 ** 3000\ny = x ** 100000\n"),
    ("04 list x += x (40x)", "x = [0]\nfor i in range(40):\n    x += x\n"),
    ("05 list x.extend(x) (40x)", "x = [0]\nfor i in range(40):\n    x.extend(x)\n"),
    ("06 s += s (40x)", "s = 'ab'\nfor i in range(40):\n    s += s\n"),
    ("07 '-'.center(10**9)", "x = '-'.center(10**9)\n"),
    ("08 'a'.ljust(10**9)", "x = 'a'.ljust(10**9)\n"),
    ("09 'a'.zfill(10**9)", "x = 'a'.zfill(10**9)\n"),
    ("10 expandtabs(10**7)", "x = ('\\t' * 100).expandtabs(10**7)\n"),
    ("11 (1).to_bytes(10**9)", "x = (1).to_bytes(10**9, 'big')\n"),
    ("12 replace('', 'x'*10**4)", "x = ('a' * 10**5).replace('', 'x' * 10**4)\n"),
    ("13 translate({97:'b'*10**4})", "x = ('a' * 10**5).translate({97: 'b' * 10**4})\n"),
    ("14 sum(range(10**12))", "x = sum(range(10**12))\n"),
    ("15 max(range(10**12))", "x = max(range(10**12))\n"),
    ("16 all(range(1,10**12))", "x = all(range(1, 10**12))\n"),
    ("17 list(range(10**9))", "x = list(range(10**9))\n"),
    ("18 sorted(range(10**8))", "x = sorted(range(10**8))\n"),
    ("19 set(range(10**8))", "x = set(range(10**8))\n"),
    ("20 dict.fromkeys(range(10**9))", "x = dict.fromkeys(range(10**9))\n"),
    ("21 [[0]*10**4 for i in range(10**4)]", "x = [[0] * 10**4 for i in range(10**4)]\n"),
    ("22 x=[1]; x.append(x); print(x)", "x = [1]\nx.append(x)\nprint(x)\n"),
    ("23 d={}; d['k']=d; print(d)", "d = {}\nd['k'] = d\nprint(d)\n"),
]


def one(n, root):
    sys.path.insert(0, root)
    from campusos.sandbox import ASTRunner
    name, src = PROBES[n]
    tracemalloc.start()
    t0 = time.monotonic()
    try:
        r = ASTRunner().run(src)
        out = {"accepted": r.ok, "error": (r.error or {}).get("message", "") if not r.ok else ""}
        if not r.ok:
            out["kind"] = r.error["kind"]
    except BaseException as e:   # a crash is itself a finding
        out = {"accepted": None, "error": f"HOST EXCEPTION {type(e).__name__}", "kind": "crash"}
    out["elapsed"] = round(time.monotonic() - t0, 3)
    out["peak_kb"] = round(tracemalloc.get_traced_memory()[1] / 1024)
    print(json.dumps(out))


def all_(root):
    rows = []
    for i, (name, _) in enumerate(PROBES):
        t0 = time.monotonic()
        p = subprocess.run(["bash", "-c", f'ulimit -v 4000000 && timeout 20 "{sys.executable}" "{HERE}" --one {i} --root "{root}"'],
                           capture_output=True, text=True)
        if p.returncode == 124:
            res = {"accepted": None, "error": "TIMEOUT (20s)", "elapsed": round(time.monotonic() - t0, 1), "peak_kb": None}
        elif p.returncode != 0 or not p.stdout.strip():
            res = {"accepted": None, "error": f"CRASH rc={p.returncode} {p.stderr.strip()[-120:]}", "elapsed": round(time.monotonic() - t0, 1), "peak_kb": None}
        else:
            res = json.loads(p.stdout.strip().splitlines()[-1])
        verdict = "ACCEPTED" if res["accepted"] else ("rejected" if res["accepted"] is False else "HOLE")
        hole = (res["accepted"] is None or res["elapsed"] > 2 or (res["peak_kb"] or 0) > 8192)
        rows.append((name, verdict, res["error"], res["elapsed"], res["peak_kb"], hole))
    print(f'{"probe":38} {"result":9} {"elapsed_s":>9} {"peak_KB":>8}  hole  error')
    for n, v, e, t, k, h in rows:
        print(f"{n:38} {v:9} {t:>9} {str(k):>8}  {'YES ' if h else 'no  '}  {e}")
    print("HOLES:", sum(r[5] for r in rows), "of", len(rows))
    return sum(r[5] for r in rows)


if __name__ == "__main__":
    root = DEFAULT_ROOT
    if "--root" in sys.argv:
        root = sys.argv[sys.argv.index("--root") + 1]
    if "--one" in sys.argv:
        one(int(sys.argv[sys.argv.index("--one") + 1]), root)
    else:
        sys.exit(1 if all_(root) else 0)
