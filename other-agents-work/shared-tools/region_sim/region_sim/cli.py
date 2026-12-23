"""region-sim CLI. Exit codes: 0 ok, 1 checks failed, 2 bad input, 3 environment problem."""
import argparse
import json
import os
import sys
import time

from . import __version__
from .errors import RSError, BadInput

EPILOG = """examples:
  region-sim run --seed 7 --out /tmp/region                     # rule-based agents, 160x160 cells of 32 m, 30 days
  region-sim run --seed 7 --size 96 --days 10 --no-wb --out /tmp/r  # quick look, no world_build export
  region-sim run --seed 7 --policy llm --provider mock --mock-scenario hash --out /tmp/r
  region-sim run --seed 7 --policy llm --provider grok --llm-roles site_scout,street_layout,mayor --llm-max-calls 40 --out /tmp/r
  region-sim run --seed 7 --corridor-profile olympic_101 --out /tmp/r   # real-highway side roads + street presets
  region-sim corridor build-profile                               # rebuild profiles/olympic_101.json from cached OSM
  region-sim roles        # every agent role and its goal
  region-sim providers    # which LLM presets exist and whether their key env var is set (never the value)
exit codes: 0 ok | 1 a check failed | 2 bad input | 3 environment (world_build / llm_playtest missing)"""


def build_parser():
    p = argparse.ArgumentParser(prog="region-sim", description="Seeded region + city growth simulation with terrain and "
                                "city agent roles; exports JSON, PNG maps, a growth log and a world_build world.",
                                epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=f"region-sim {__version__}")
    sub = p.add_subparsers(dest="cmd")
    r = sub.add_parser("run", help="generate terrain, found towns, simulate days, write outputs")
    r.add_argument("--seed", type=int, default=7)
    r.add_argument("--size", type=int, default=160, help="grid cells per side (48-512, default 160)")
    r.add_argument("--cell", type=float, default=32.0, help="metres per cell (8-128, default 32)")
    r.add_argument("--days", type=int, default=30, help="sim days after founding (0-365, default 30)")
    r.add_argument("--satellites", type=int, default=4, help="satellite towns besides the two cores (2-4)")
    r.add_argument("--out", required=True, help="output folder (created; existing files are overwritten)")
    r.add_argument("--policy", choices=["rule", "llm"], default="rule")
    r.add_argument("--provider", default="mock", help="llm_playtest preset: mock, grok, hf, openrouter, together, "
                   "fireworks, groq, local")
    r.add_argument("--model", help="model id (default: the preset's)")
    r.add_argument("--base-url")
    r.add_argument("--key-env", help="env var that holds the API key (default: the preset's, e.g. XAI_API_KEY)")
    r.add_argument("--api-key-file")
    r.add_argument("--mock-scenario", default="hash", help="best | contrarian | hash | malformed | bad-id | fenced")
    r.add_argument("--llm-roles", help="comma list of roles the LLM decides (others stay rule-based); default all")
    r.add_argument("--llm-max-calls", type=int, default=60, help="LLM call budget; rule-based after (default 60)")
    r.add_argument("--llm-timeout", type=float, default=60.0)
    r.add_argument("--corridor-profile", metavar="NAME_OR_PATH",
                   help="fill highway links with measured side roads and use measured street presets "
                        "(e.g. olympic_101; see `region-sim corridor list`)")
    r.add_argument("--no-wb", action="store_true", help="skip the world_build world/export")
    r.add_argument("--no-wb-export", action="store_true", help="build + validate the wb world but skip `wb export`")
    r.add_argument("--wb-region-size", type=float, default=512.0, help="wb region size in metres (multiple of --cell)")
    r.add_argument("--wb-max-trees", type=int, default=1500)
    r.add_argument("--px", type=int, help="pixels per cell in the PNG maps (default fits ~1100 px)")
    r.add_argument("--quiet", action="store_true")
    r.add_argument("--json", action="store_true", help="print the report JSON instead of the summary line")
    c = sub.add_parser("corridor", help="real road corridor (OpenStreetMap, US 101 WA): fetch, analyse, build a profile")
    cs = c.add_subparsers(dest="ccmd")
    cf = cs.add_parser("fetch", help="download the corridor from the Overpass API into the cache (polite, resumable)")
    cf.add_argument("--data-dir", help="cache folder (default: data/osm_us101)")
    cf.add_argument("--offline", action="store_true", help="never touch the network; fail if a response is not cached")
    ca = cs.add_parser("analyze", help="measure the cached corridor; writes stats JSON")
    ca.add_argument("--data-dir")
    ca.add_argument("--out", required=True, help="stats JSON path")
    cb = cs.add_parser("build-profile", help="rebuild profiles/<id>.json from the cached OSM data (offline)")
    cb.add_argument("--data-dir")
    cb.add_argument("--id", default="olympic_101")
    cb.add_argument("--out", help="profile path (default: profiles/<id>.json)")
    cb.add_argument("--stats-out", help="also write the full statistics JSON here")
    cs.add_parser("list", help="list available corridor profiles")
    sub.add_parser("roles", help="list the agent roles and their goals")
    sub.add_parser("providers", help="LLM presets and whether each key env var is set (never the value)")
    return p


def cmd_run(a):
    from .export import checks, growth_log, heightmap, region_doc, report
    from .policy import make_policy
    from .render import write_maps
    from .sim import Region
    roles = [x.strip() for x in a.llm_roles.split(",") if x.strip()] if a.llm_roles else None
    policy = make_policy(a.policy, provider=a.provider, model=a.model, base_url=a.base_url, key_env=a.key_env,
                         api_key_file=a.api_key_file, mock_scenario=a.mock_scenario, roles=roles,
                         max_calls=a.llm_max_calls, timeout=a.llm_timeout)
    say = (lambda m: None) if a.quiet or a.json else (lambda m: print(f"[region-sim] {m}", file=sys.stderr))
    R = Region(seed=a.seed, size=a.size, cell=a.cell, days=a.days, satellites=a.satellites, policy=policy, progress=say,
               corridor_profile=a.corridor_profile)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    R.run()
    files = {}
    r16, meta = heightmap(R, os.path.join(out, "heightmap"))
    files.update(heightmap_r16=r16, heightmap_meta=meta)
    doc = region_doc(R)
    rp = os.path.join(out, "region.json")
    with open(rp, "w") as f:
        json.dump(doc, f, separators=(",", ":"), sort_keys=True)
    files["region_json"] = rp
    with open(os.path.join(out, "decisions.jsonl"), "w") as f:
        for d in R.decisions:
            f.write(json.dumps(d, sort_keys=True) + "\n")
    files["decisions"] = os.path.join(out, "decisions.jsonl")
    jp, mp = growth_log(R, out)
    files.update(growth_log_jsonl=jp, growth_log_md=mp)
    t = time.time()
    for k, v in write_maps(R, os.path.join(out, "maps"), px=a.px).items():
        files[f"map_{k}"] = v
    R.timing["maps_s"] = round(time.time() - t, 2)
    chk = checks(R)
    wb = None
    if not a.no_wb:
        from .export_wb import export_world
        say("building the world_build world (zones, roads, rivers, buildings, trees, NPC spawns)")
        t = time.time()
        wb = export_world(R, out, r16, meta, region_m=a.wb_region_size, max_trees=a.wb_max_trees,
                          run_export=not a.no_wb_export)
        R.timing["wb_s"] = round(time.time() - t, 2)
        files["wb_world"] = wb["world"]
        if os.path.exists(os.path.join(out, "maps", "wb_preview.png")):
            files["map_wb_preview"] = os.path.join(out, "maps", "wb_preview.png")
    else:
        wb = {"skipped": True}
    usage = R.policy.usage() if hasattr(R.policy, "usage") else None
    rep = report(R, out, doc, chk, files, wb=wb, usage=usage)
    if a.json:
        print(json.dumps(rep, indent=1, sort_keys=True))
    else:
        fails = [c["check"] for c in chk if not c["ok"]]
        print(f"REGION-SIM {rep['verdict']} seed={R.seed} pop={doc['population']} towns={len(doc['settlements'])} "
              f"rivers={len(doc['rivers'])} digest={doc['digest']} fails={','.join(fails) or 0} "
              f"report={os.path.join(out, 'report.md')}")
    return 0 if rep["verdict"] == "PASS" else 1


def cmd_corridor(a):
    from . import corridor as K
    from . import cprofile as CP
    from . import osm_fetch as O
    if a.ccmd == "list":
        for n in CP.list_profiles():
            pr = CP.CorridorProfile.load(n)
            print(f"{n:16} {pr.name}  (built from {pr.doc.get('built_from', {}).get('route_km', '?')} km of road data)")
        return 0
    if a.ccmd == "fetch":
        O.fetch_all(a.data_dir, offline=a.offline, log=lambda m: print(m, file=sys.stderr, flush=True))
        print(f"corridor fetch ok: {a.data_dir or O.DATA_DIR}")
        return 0
    if a.ccmd in ("analyze", "build-profile"):
        d = a.data_dir or O.DATA_DIR
        C = K.Corpus(d)
        stats = K.analyze(C, lambda *m: print("[corridor]", *m, file=sys.stderr, flush=True))
        if a.ccmd == "analyze":
            with open(a.out, "w") as f:
                json.dump(stats, f, indent=1, sort_keys=True)
            print(f"wrote {a.out}")
            return 0
        prof = K.build_profile(stats, a.id)
        CP.CorridorProfile(prof)                       # validates
        out = a.out or os.path.join(CP.PROFILE_DIR, a.id + ".json")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w") as f:
            json.dump(prof, f, indent=1, sort_keys=True)
        if a.stats_out:
            with open(a.stats_out, "w") as f:
                json.dump(stats, f, indent=1, sort_keys=True)
        print(f"wrote profile {out} (route {stats['route_km']} km, {stats['side_roads_open']} open side roads)")
        return 0
    print("usage: region-sim corridor {fetch|analyze|build-profile|list}", file=sys.stderr)
    return 2


def cmd_roles():
    from .policy import ROLE_GOALS
    for k, v in ROLE_GOALS.items():
        print(f"{k:14} {v}")
    print("\nTerrain roles act once on day 0; site scouts, highway_dept and street_layout on day 0; "
          "mayor (one per town) and road_engineer every day. Use --llm-roles to pick which ones an LLM decides.")
    return 0


def cmd_providers():
    from .policy import _import_llmplay
    providers, _client = _import_llmplay()
    st = providers.key_status()
    for name, pr in sorted(providers.PRESETS.items()):
        key = "offline" if pr.offline else (pr.key_env + "=" + st.get(pr.key_env, "unset") if pr.key_env else "-")
        print(f"{name:11} {pr.default_model or '(needs --model)':48} {key}")
    return 0


def main(argv=None):
    p = build_parser()
    try:
        a = p.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code not in (0, None) else 0
    try:
        if a.cmd == "run":
            return cmd_run(a)
        if a.cmd == "corridor":
            return cmd_corridor(a)
        if a.cmd == "roles":
            return cmd_roles()
        if a.cmd == "providers":
            return cmd_providers()
        p.print_help()
        return 2
    except RSError as e:
        print(f"region-sim: error: {e.message}", file=sys.stderr)
        return e.exit_code
    except KeyboardInterrupt:
        return 1
