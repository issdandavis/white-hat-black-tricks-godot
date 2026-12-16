"""Fetch OSM reference extracts via the OSM editing API /map (design study only, NOT shipped with the game).
Data (c) OpenStreetMap contributors, ODbL. Cached in osm_cache/ (git-ignore it; do not ship)."""
import os, time, subprocess
PANELS = {  # name: (west, south, east, north)
 "pa_downtown":      (-123.4440, 48.1105, -123.4215, 48.1215),
 "pa_101_lauridsen": (-123.4460, 48.0990, -123.4190, 48.1110),
 "sea_queen_anne":   (-122.3640, 47.6265, -122.3460, 47.6375),
 "sea_capitol_howe": (-122.3305, 47.6330, -122.3125, 47.6440),
 "sea_beacon_hill":  (-122.3220, 47.5755, -122.3040, 47.5865),
}
os.makedirs("osm_cache", exist_ok=True)
for n, (w, s, e, no) in PANELS.items():
    out = f"osm_cache/{n}.osm"
    if os.path.exists(out) and os.path.getsize(out) > 1000: print("cached", n); continue
    url = f"https://api.openstreetmap.org/api/0.6/map?bbox={w},{s},{e},{no}"
    r = subprocess.run(["curl", "-sS", "-m", "120", "-A", "graphy2-design-study/1.0", "-o", out, "-w", "%{http_code} %{size_download}", url], capture_output=True, text=True)
    print(n, r.stdout, r.stderr.strip()); time.sleep(2)
