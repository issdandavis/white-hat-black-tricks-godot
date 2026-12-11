"""Find CC0 sounds on freesound.org (public search pages, license filter = Creative Commons 0) and download the public preview.
  python3 fs_search.py search "cardboard box drop" [max_duration_s]   -> list: id | user | title | dur | downloads
  python3 fs_search.py get <id>                                       -> downloads the hq preview mp3 into ../third_party/freesound_cc0/ and
                                                                          verifies on the sound's own page that the license is CC0; logs to fs_sources.json
Notes: previews are 128 kbps mp3 (that is what is public without a login), so these are re-encoded to ogg later. Only used as raw layers."""
import sys, re, os, json, subprocess, urllib.parse, html
A = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = os.path.join(A, "third_party", "freesound_cc0"); os.makedirs(D, exist_ok=True)
LOG = os.path.join(D, "fs_sources.json")
SEEN = os.path.join(D, "_seen.json")
UA = "Mozilla/5.0 (X11; Linux x86_64) audio-work-license-check"
def curl(u):
    return subprocess.run(["curl", "-s", "-m", "40", "-A", UA, u], capture_output=True, text=True).stdout
def search(q, maxdur=None):
    u = "https://freesound.org/search/?q=" + urllib.parse.quote_plus(q) + "&f=license%3A%22Creative+Commons+0%22&s=downloads+desc"
    h = curl(u)
    res = []
    for blk in h.split('class="bw-player"')[1:]:
        g = lambda k: (re.search(k + r'="([^"]*)"', blk) or [0, ""])[1]
        d = float(g("data-duration") or 0)
        if maxdur and d > float(maxdur): continue
        res.append((g("data-sound-id"), g("data-username"), html.unescape(g("data-title")), d, g("data-num-downloads")))
        seen = json.load(open(SEEN)) if os.path.exists(SEEN) else {}
        seen[g("data-sound-id")] = dict(user=g("data-username"), mp3=g("data-mp3"), title=html.unescape(g("data-title")))
        json.dump(seen, open(SEEN, "w"))
    return res
def get(i):
    seen = json.load(open(SEEN)) if os.path.exists(SEEN) else {}
    if i not in seen: print("run a search that lists", i, "first"); return
    e = seen[i]
    hq = e["mp3"].replace("-lq.mp3", "-hq.mp3")
    page_url = f"https://freesound.org/people/{e['user']}/sounds/{i}/"
    page = curl(page_url)
    lic = re.search(r'creativecommons\.org/(publicdomain/zero|licenses/[^"\']+)[^"\']*', page)
    cc0 = bool(lic and "zero" in lic.group(0))
    out = os.path.join(D, f"fs{i}.mp3")
    subprocess.run(["curl", "-s", "-m", "60", "-A", UA, "-o", out, hq], check=True)
    ok = os.path.getsize(out) > 3000
    log = json.load(open(LOG)) if os.path.exists(LOG) else {}
    log[str(i)] = dict(title=e["title"], user=e["user"], page=page_url, license_cc0_verified=cc0,
                       license_link=lic.group(0) if lic else "", preview=hq)
    json.dump(log, open(LOG, "w"), indent=1)
    print(i, "CC0 verified" if cc0 else "!! LICENSE NOT VERIFIED -> do not use", "downloaded" if ok else "DOWNLOAD FAILED", "|", e["title"][:60], "|", e["user"])
if __name__ == "__main__":
    if sys.argv[1] == "search":
        for r in search(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None): print(" | ".join(map(str, r)))
    else:
        for i in sys.argv[2:]: get(i)
