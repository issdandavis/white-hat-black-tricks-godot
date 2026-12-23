"""Markdown + JSON run reports (schema dive_worlds/report/1)."""
import json

REPORT_SCHEMA = "dive_worlds/report/1"


def build_report(world, issues, files, wb=None, flavor=None, command="generate"):
    errs = [i for i in issues if i["level"] == "error"]
    return {
        "schema": REPORT_SCHEMA, "command": command, "ok": not errs and not (wb or {}).get("errors"),
        "world": {"id": world["id"], "name": world["name"], "seed": world["seed"], "rank": world["rank"],
                  "theme": world["theme"], "floors": world["floors_count"], "stats": world["stats"],
                  "gate_code": (world.get("keywords") or {}).get("gate_code"),
                  "red_gate": world.get("red_gate"), "overflow": world.get("overflow")},
        "validation": {"errors": len(errs), "warnings": len(issues) - len(errs), "issues": issues},
        "world_build": ({k: v for k, v in wb.items() if k != "issues"} if wb else None),
        "flavor": flavor, "files": files,
    }


def to_markdown(rep, world):
    w = rep["world"]
    L = [f"# Dive world report: {w['name']}", "",
         f"- **Verdict:** {'PASS' if rep['ok'] else 'FAIL'}",
         f"- **Id:** `{w['id']}`  |  **Seed:** {w['seed']}  |  **Rank:** {w['rank']}  |  **Theme:** {world['theme_label']} ({world['tone']})",
         f"- **Floors:** {w['floors']}  |  **Rooms:** {w['stats']['rooms']}  |  **Sigils:** {w['stats']['sigils']}  |  "
         f"**Code locks:** {w['stats']['code_locks']}  |  **Hidden rooms:** {w['stats']['hidden_rooms']}"]
    if w.get("gate_code"):
        L.append(f"- **Gate code (keyword mode):** {w['gate_code']}")
    if w.get("red_gate"):
        L.append(f"- **Red gate:** floor {w['red_gate']['floor']} (exits sealed until the guardian falls; log-out still works)")
    if w.get("overflow"):
        L.append(f"- **Overflow:** after {w['overflow']['after_days']} in-game days, harmless glitch mobs leak into {w['overflow']['leak_site']}")
    L += ["", f"> {world['blurb']}", ""]
    if (world.get("flavor") or {}).get("world_blurb"):
        L += [f"> Flavour ({world['flavor']['provider']}): {world['flavor']['world_blurb']}", ""]
    v = rep["validation"]
    L += ["## Validation", f"{v['errors']} errors, {v['warnings']} warnings."]
    for i in v["issues"][:30]:
        L.append(f"- {i['level']} `{i['code']}`: {i['message']}")
    for fl in world["floors"]:
        L += ["", f"## {fl['name']}" + ("  (RED GATE)" if fl.get("red_gate") else ""),
              f"Critical path: {' -> '.join(fl['critical_path'])}. Gate needs: {', '.join(fl['sigils']) or 'nothing'}.", "",
              "| room | type | title | objective | music |", "|---|---|---|---|---|"]
        for r in fl["rooms"]:
            t = r["title"] + (f" / *{r['flavor']['title']}*" if r.get("flavor", {}).get("title") else "")
            obj = r["objective"]["text"]
            if r.get("boss"):
                obj += f" Boss: {r['boss']['name']} (Lv {r['boss']['level']}, {len(r['boss']['phases'])} phases)."
            if r.get("lock"):
                obj += f" Code: `{r['lock']['puzzle']['signature']}` ({r['lock']['puzzle']['kind']})."
            L.append(f"| {r['id']} | {r['label']} | {t} | {obj} | `{r['music']['cue']}` |")
    if rep.get("world_build"):
        wb = rep["world_build"]
        L += ["", "## world_build", f"- world: `{wb.get('world_dir')}`, regions used {wb.get('regions_used')}, ops {wb.get('ops')}",
              f"- validate: {len(wb.get('errors', []))} errors, {len(wb.get('warnings', []))} warnings"]
        if wb.get("preview_png"):
            L.append(f"- preview: `{wb['preview_png']}`")
        if wb.get("godot_export"):
            L.append(f"- Godot export: `{wb['godot_export']}`")
    if rep.get("flavor"):
        f = rep["flavor"]
        L += ["", "## Flavour pass", f"- provider {f.get('provider')} / {f.get('model')}: {f.get('accepted')} rooms accepted, "
              f"{len(f.get('rejected', []))} suggestions rejected, {len(f.get('batch_errors', []))} unusable replies"]
        for r in f.get("rejected", [])[:10]:
            L.append(f"  - rejected {r['id']} {r['field']}: {r['why']}")
    L += ["", "## Files"] + [f"- `{p}`" for p in rep["files"]]
    return "\n".join(L) + "\n"


def write(rep, world, md_path, json_path):
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(to_markdown(rep, world))
