import json, glob, os
R = "/workspace/college-hacker-game/art-work/props"
def table(folder, names=None):
    out = ["| file | size mm (x × y × z, Blender axes) | tris | glb | where it goes | size source |", "|---|---|---|---|---|---|"]
    for f in sorted(glob.glob(f"{R}/{folder}/*.json")):
        if f.endswith("rig_slots.json"): continue
        d = json.load(open(f)); s = d["size_mm_xyz_blender"]; kb = os.path.getsize(f[:-5] + ".glb") // 1024
        out.append(f"| `{folder}/{d['id']}.glb` | {s[0]:.0f} × {s[1]:.0f} × {s[2]:.0f} | {int(d['tris']):,} | {kb} KB | {d.get('slot', '')} | {d.get('size_source', d.get('note', ''))} |")
    return "\n".join(out)
extra = open("/workspace/college-hacker-game/art-work/src/props/readme_extra.md").read() if os.path.exists("/workspace/college-hacker-game/art-work/src/props/readme_extra.md") else ""
txt = f"""# Props handoff for Gamer Grok: cafe, dorm, quiet objects, hobby props

By Graphy 2, Fri Dec 4, 2026, about 8:15 PM PT. Every model here is **original, built from scratch in Blender 5.3** (script per file in `src/props/`), exported as `.glb`, and **checked in the scratch Godot 4.7.2 project** (`/workspace/jules-godot-check`, not `godot_slice`): each file loads, measured size matches the table, and the sheets below are real Godot screenshots. **No maker photo is used as a texture or traced.** Buy Bot's photos were only looked at for shape and colour. No logos anywhere: labels carry plain words only.

## Pictures to open first
- `props/renders/RIG_CORNER_BUILT_VS_PLANNED.png`: the Fractal tower with every part in its slot, finished look next to the gold "planned" outline look.
- `props/renders/DORM_PROPS_SHEET.png`: all 13 items plus the two shipping boxes and the price tag, sizes printed under each.
- `props/renders/CAFE_SCALE_WIDE.png` (and `_COUNTER`, `_MARA`): the cafe props on a 0.95 m counter next to Mara (1.66 m). Scale reads right.
- `props/renders/CAFE_PROPS_SHEET.png`: the 11 cafe pieces with sizes.
- `props/renders/QUIET_PROPS_SHEET.png`: carved bird and the Name Log notebook.
- `props/renders/HOBBY_PROPS_SHEET.png`: guitar cases, amp, cap stack, knight, model kits.
- `city/interiors/INTERIORS_SHEET.png` and `INTERIORS_GODOT_CHECK_*.png`: shop-window cards behind glass at night.
- `backdrops/MOUNTAINS_PREVIEW.png` and `MOUNTAINS_GODOT_CHECK.png`: mountain layers, day and golden hour.

## Conventions (all props)
- **Real size.** Built in millimetres, exported in **metres** (1 unit = 1 m), so `scale = 1` everywhere. The Godot check measures each file and prints it next to the number below.
- **Origin = bottom centre** of the prop (it sits on a surface at y = 0). **Front = +Z in Godot** (Blender −Y). Y up. Props rest in their natural pose (boards and cards lie flat); the case is standing.
- Flat parts keep their long side on X. Exception: the case reports 240 (x, width) × 504 (y, depth) × 509 (z, height) in Blender axes, which is Fractal's 503 × 240 × 509 L × W × H.
- Materials are plain glTF PBR (no custom shader). Glass uses alpha blend (`Glass_Clear`, 22 % opaque); if it sorts wrongly in a scene, set that material to `Alpha Hash`. Face-count budget: every prop is under 9 k triangles; the case is 3.4 k.

## 1. Mara's cafe props (11 files, `props/cafe/`)
All realistically scaled, plain and un-branded. They carry no lamp or bread: Peyton's note on Mara's look says to leave book-Mara props out.

{table('cafe')}

In-game suggestion: tray with `cafe_cup_saucer` and `cafe_togo_cup` on it at the counter; towel and cloths by the sink; jar, napkins, pitcher, sticks and tip jar along the counter edge; `cafe_menu_card` on the window table. `cafe_scale.gd` in `src/props/` shows one layout.

## 2. The 13 dorm purchase props (`props/dorm/`)
Slot names are Peyton's (`dorm_purchase_props_spec.md`), unchanged: `desk`, `pc_case/{{board,cpu,ram_1,ram_2,m2_1,m2_2,gpu,psu}}`, `shelf`, `wall`, `floor`, `toolbox`. One `.glb` per item id in `items.json`, plus extras the spec needs.

{table('dorm')}

### How the three statuses work with these files
- **owned** → load the prop's `.glb` in its slot (desk/shelf; Crucial lies on the desk until the install task, then moves to `pc_case/ram_1`).
- **ordered** → `box_ifixit_M00IL8P50.glb` (toolkit + strap share it, label "iFixit · M00IL8P50") and `box_sonnet_GNZEZ75PF.glb` (Kingston, "Sonnet · GNZEZ75PF") on the `floor`. Labels say ARRIVING SOON. When the status flips to owned, swap the box for the item.
- **planned** → the same `.glb` with `props/ghost_outline.gdshader` on every surface (gold `#FFCC40` fresnel glow, slow pulse about 4.5 s per breath, nothing flashes), plus `planned_price_tag.glb` hanging next to it in coral `#FF3D6B`. The tag is blank: draw `price_usd` and "planned" on it with a `Label3D`. Checked on the whole GPU build in `RIG_CORNER_BUILT_VS_PLANNED.png`.

### The tower and its slots (`case-fractal-north-xl.glb`, `rig_slots.json`)
The case glb has **8 child nodes named `slot_board`, `slot_cpu`, `slot_ram_1`, `slot_ram_2`, `slot_gpu`, `slot_m2_1`, `slot_m2_2`, `slot_psu`**. Each marks exactly where and how a part sits: add the part as a child of the marker, nothing else (no extra rotation or offset). `props/dorm/rig_slots.json` lists the same transforms in metres for a loader that wants numbers. Parts for the slots: board `mobo-asus-proart-x870e`, cpu `cpu-ryzen9-9950x` (optional `cpu-ryzen9-9950x_aio240`), ram_1/ram_2 `ram-klevv-64gb-ddr5_module` (one stick each; `ram-klevv-64gb-ddr5.glb` is the whole kit for a shelf shot), gpu `gpu-msi-rtx5080` (it hangs fans-down like a real tower), m2_1 `ssd-samsung-990pro-2tb`, m2_2 left free for the Kingston NV3, psu `psu-corsair-rm1000x-shift` (under the white shroud). The left side is open; `case-fractal-north-xl_side_panel.glb` is an optional mesh panel (hang it at x = −118 mm).
**The HP Pavilion stand-in on the `desk` (`ram_1`, `m2_1`) is not modelled**: it is not one of the 13 items and Peyton has not given its size. The Crucial and Kingston parts will plug into whatever Gamer Grok makes for it.

## Honest gaps
1. **Sizes that are estimates, not maker numbers:** Crucial SODIMM thickness (JEDEC 67.6 × 30 is the standard), iFixit toolkit and strap, Ryzen 9 9950X package (40 × 40, 5.2 mm) and the 240 mm AIO, the ASUS board height (~38 mm), both shipping boxes, and the Ruggard case. The table's last column says which. Each `.json` repeats it.
2. **Ruggard case is generic.** Model unknown (HCY-SSD1 / SSD2 / PVB), so I picked none: a plain rugged zip case in charcoal with a yellow zipper, 120 × 78 × 40 mm, 138 mm with the carry loop. Redo it when Issac names the model.
3. **Fractal colour is not confirmed.** I modelled Chalk White with the walnut slat front, as the maker's page shows. If Issac buys another colour, change the `Case_Chalk` / `Case_ChalkShade` material colours; everything else holds.
4. **The `.glb` files are not in `godot_slice`.** Nothing was copied in; Gamer Grok copies what it needs. The scratch Godot project holds a copy for checking only.
5. **Not photo-real.** These are clean game-ready props, 0.2–8 k triangles each, flat PBR colours with small label textures. No normal maps on the cafe cloth or the cardboard yet. The GPU fans are 11 simple blades, the heat-sink fins are one block, the board has no tiny SMD parts. They read right at desk distance, but a macro camera would show it.
6. **Glass and steel look best with the sky reflection.** In a dark room with no reflection probe the steel reads black. Add a `ReflectionProbe` or a sky.
7. **Cardboard boxes show a label only on the top.** No side labels or tape logos (no logo is on purpose).

## Rebuild and re-check
`src/props/build_all.sh` regenerates the textures (including hobby textures), rebuilds every glb (cafe, dorm, quiet, hobby), re-imports into the scratch Godot project and re-runs `props_check.gd` (size + screenshot per file), `cafe_scale.gd` (cafe on a counter next to Mara) and `rig_assembly.gd` (every part into its slot, `MODE=built` and `MODE=ghost`). The `.gd` files are scratch checks, not game code.

Licenses: see `art-work/LICENSES.md`, section "Props (Dec 4, evening)". Short version: our own models and textures; fonts DejaVu Sans (free Bitstream Vera licence) for label text only; nothing from the product photos.

{extra}
"""
open(f"{R}/README.md", "w").write(txt); print("README", len(txt))
