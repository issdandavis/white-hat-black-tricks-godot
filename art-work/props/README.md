# Props handoff for Gamer Grok: cafe, dorm, quiet objects, hobby props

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

| file | size mm (x × y × z, Blender axes) | tris | glb | where it goes | size source |
|---|---|---|---|---|---|
| `cafe/cafe_bar_towel.glb` | 309 × 225 × 17 | 3,600 | 363 KB |  | folded cotton bar towel, 300 x 210 x ~16 mm |
| `cafe/cafe_cup_saucer.glb` | 146 × 146 × 68 | 2,888 | 69 KB |  | ceramic cup 84 mm across the rim, 62 mm tall above its foot; saucer 145 mm |
| `cafe/cafe_menu_card.glb` | 107 × 40 × 162 | 176 | 421 KB |  | A6 menu card (105 x 148 mm) on a small wooden stand; plain words only, no logos |
| `cafe/cafe_milk_pitcher.glb` | 115 × 109 × 98 | 1,324 | 33 KB |  | stainless 12 oz milk pitcher, 94 mm across the body, ~98 mm tall |
| `cafe/cafe_napkin_holder.glb` | 130 × 112 × 138 | 1,016 | 41 KB |  | steel upright napkin holder 130 x 112 x 138 mm with a stack of napkins |
| `cafe/cafe_serving_tray.glb` | 450 × 340 × 24 | 2,000 | 528 KB |  | 450 x 340 x 24 mm wooden cafe tray with a cork liner |
| `cafe/cafe_stir_sticks.glb` | 70 × 70 × 145 | 1,400 | 95 KB |  | steel cup 70 mm across, 82 mm tall, with 22 wooden stir sticks (140 mm) |
| `cafe/cafe_sugar_jar.glb` | 96 × 96 × 120 | 1,964 | 48 KB |  | glass sugar pourer, 96 mm across, 119 mm tall |
| `cafe/cafe_tip_jar.glb` | 122 × 122 × 182 | 3,788 | 131 KB |  | glass tip jar 122 mm across, 182 mm tall with slot lid, a few coins and bills inside (invented plain bills, no real design) |
| `cafe/cafe_togo_cup.glb` | 96 × 96 × 122 | 2,412 | 58 KB |  | 12 oz paper cup with lid and kraft sleeve, 122 mm tall incl. lid, lid 96 mm across |
| `cafe/cafe_wipe_cloths.glb` | 290 × 290 × 11 | 3,600 | 78 KB |  | three folded microfibre wipe cloths, 250 x 250 mm each folded once, ~10 mm stack |

In-game suggestion: tray with `cafe_cup_saucer` and `cafe_togo_cup` on it at the counter; towel and cloths by the sink; jar, napkins, pitcher, sticks and tip jar along the counter edge; `cafe_menu_card` on the window table. `cafe_scale.gd` in `src/props/` shows one layout.

## 2. The 13 dorm purchase props (`props/dorm/`)
Slot names are Peyton's (`dorm_purchase_props_spec.md`), unchanged: `desk`, `pc_case/{board,cpu,ram_1,ram_2,m2_1,m2_2,gpu,psu}`, `shelf`, `wall`, `floor`, `toolbox`. One `.glb` per item id in `items.json`, plus extras the spec needs.

| file | size mm (x × y × z, Blender axes) | tris | glb | where it goes | size source |
|---|---|---|---|---|---|
| `dorm/box_ifixit_M00IL8P50.glb` | 250 × 190 × 95 | 170 | 28 KB | floor (ordered: toolkit + strap share it) | typical mailer-box size, our estimate |
| `dorm/box_sonnet_GNZEZ75PF.glb` | 180 × 125 × 55 | 170 | 32 KB | floor (ordered: Kingston NV3) | typical mailer-box size, our estimate |
| `dorm/case-fractal-north-xl.glb` | 240 × 504 × 509 | 3,352 | 681 KB | floor (gpu_build tower) | Fractal 503 x 240 x 509 mm (L x W x H). Chalk White + walnut front, as on the maker's page (colour NOT a confirmed purchase). Left side open. Blender x=240 width, y=503 depth. |
| `dorm/case-fractal-north-xl_side_panel.glb` | 4 × 470 × 470 | 120 | 6 KB |  | optional mesh left side panel, 4 mm thick; hang it at x = -118 mm on the case, or leave it off for the open-side look |
| `dorm/cpu-ryzen9-9950x.glb` | 40 × 40 × 5 | 1,154 | 324 KB | pc_case/cpu (gpu_build) | estimate: AM5 package 40 x 40 mm, ~5.2 mm tall (not on AMD's page). Bare CPU, no logo. |
| `dorm/cpu-ryzen9-9950x_aio240.glb` | 343 × 121 × 71 | 5,476 | 146 KB | pc_case/cpu (gpu_build), optional | estimate only: the item says 'with bundled 240mm AIO' but AMD's page gives no AIO size. 275 x 120 x 27 mm radiator is typical, not a measurement. |
| `dorm/crucial-ddr4-16gb.glb` | 68 × 30 × 3 | 474 | 52 KB | desk -> pc_case/ram_1 (hp_pavilion) | estimate: JEDEC DDR4 SODIMM 67.6 x 30 mm, thickness ~3 mm (not a Crucial measurement) |
| `dorm/gpu-msi-rtx5080.glb` | 302 × 122 × 49 | 8,384 | 238 KB | pc_case/gpu (gpu_build) | MSI spec 303 x 121 x 49 mm. White 3-fan card, generic design, no logo. |
| `dorm/ifixit-antistatic-strap.glb` | 234 × 74 × 16 | 3,464 | 113 KB | floor box -> toolbox | NOT PUBLISHED. ~234 x 74 x 16 mm laid out (band + coiled cord + clip) is our estimate. |
| `dorm/ifixit-essential-toolkit.glb` | 175 × 175 × 37 | 1,900 | 82 KB | floor box -> toolbox | NOT PUBLISHED on the product page. 175 x 175 mm tray, 22 mm deep (tools stand to 37 mm) is our estimate. Tools modelled generic, no logo. |
| `dorm/kingston-nv3-2tb.glb` | 80 × 22 × 3 | 172 | 24 KB | floor box -> pc_case/m2_1 (hp_pavilion) | Kingston: M.2 2280, 80 x 22 x 2.3 mm |
| `dorm/mobo-asus-proart-x870e.glb` | 305 × 244 × 38 | 2,492 | 179 KB | pc_case/board (gpu_build) | ASUS ATX 305 x 244 mm. Height is NOT published: ~38 mm with heatsinks is our estimate. Generic dark board, no logo. |
| `dorm/planned_price_tag.glb` | 60 × 140 × 4 | 228 | 9 KB | hangs from the planned outline | blank coral tag, 60 x 90 mm; Gamer Grok draws price_usd + the word 'planned' (Label3D or a texture) on the front |
| `dorm/psu-corsair-rm1000x-shift.glb` | 180 × 150 × 86 | 2,538 | 125 KB | pc_case/psu (gpu_build) | Corsair 180 x 150 x 86 mm. Generic black ATX PSU with a side connector panel, no logo. |
| `dorm/ram-klevv-64gb-ddr5.glb` | 138 × 74 × 8 | 712 | 40 KB | pc_case/ram_1 + pc_case/ram_2 (gpu_build) | KLEVV 137.8 x 34 x 8 mm per module. Kit = 2 modules (nodes ram_1, ram_2 are 40 mm apart); the single-stick file is ram-klevv-64gb-ddr5_module.glb, which the case slots use. Charcoal heat spreaders, no logo. |
| `dorm/ram-klevv-64gb-ddr5_module.glb` | 138 × 34 × 8 | 356 | 24 KB | pc_case/ram_1 or ram_2: one stick | KLEVV 137.8 x 34 x 8 mm |
| `dorm/ruggard-case.glb` | 138 × 78 × 41 | 1,698 | 49 KB | shelf (next to the SanDisk) | NOT PUBLISHED. Generic rugged zip case: body 120 x 78 x 40 mm is our estimate (138 mm long with the carry loop). Model TBD (HCY-SSD1/SSD2/PVB), no candidate picked. |
| `dorm/sandisk-portable-ssd-2tb.glb` | 100 × 47 × 10 | 1,088 | 29 KB | shelf | SanDisk 96.9 x 46.9 x 9.91 mm for the body; the lanyard loop adds 2.7 mm, so the whole glb is 99.6 mm long |
| `dorm/ssd-samsung-990pro-2tb.glb` | 80 × 22 × 3 | 172 | 24 KB | pc_case/m2_1 (gpu_build) | Samsung: 80 x 22 x 2.3 mm |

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

## 3. Quiet objects (punch list #10), `props/quiet/`
Carved bird (with optional `Dust_*` meshes) and the Name Log notebook, closed and open. Sheet: `props/renders/QUIET_PROPS_SHEET.png`.

### 3a. Inspect-view versions (Dec 5), `props/quiet/*_inspect.glb`
`carved_bird_inspect.glb`, `notebook_name_log_closed_inspect.glb`, `notebook_name_log_open_inspect.glb`. Sheet: `props/renders/INSPECT_VIEW_SHEET.png`. Godot check: `src/props/inspect_check.gd`.
- **Pivot.** Each file keeps the usual origin (bottom centre) on the root node and adds an empty child **`InspectPivot` at the bounding-box centre**, with all meshes under it. In the inspect view, parent or place the *root* and rotate **only `InspectPivot`** (yaw to turn it, a little pitch if you like): the object spins in place, never swings about its feet. `pivot_height_above_base_mm` in each `.json` says how high the pivot is (bird 42 mm, closed book 7 mm, open book 4 mm).
- **Close-up textures.** Bird wood is 2048² albedo + 1024² normal + 1024² roughness (own procedural grain, pores, chisel facets) on a smoother 1.5 k-tri mesh. Notebook cover is 2048² woven cloth + 1024² normal, label 1024×512 (the word "names"), blank page 1448×2048 (ruled), Name Log page 1024×1408 (the poster art). Files are 3.4 to 5.5 MB each, so only load them for the inspect view; the plain versions stay for the shelf and desk.
- **Notebook is now portrait.** v1 drew the A5 book landscape with the page art turned sideways. All three notebook glbs are now **A5 portrait, 148 × 210 mm** (closed body 148 × 210 × 14 mm; the glb bounding box is 234 mm tall because the ribbon hangs out of the bottom, spine left, elastic band down the right, label on the upper cover, ribbon out of the bottom; open 300 × 214 mm, two upright pages). If you placed the old landscape footprint (210 × 148), swap the two numbers.
- **Suggested camera framing** (vertical FOV 30°, subject at the centre of `InspectPivot`, key light warm from upper left at about 1.4, a weak cool fill from behind right at about 0.35, soft ambient about 0.45, plain dark-grey backdrop):

| Object | Distance from pivot | Pitch | Start yaw | Notes |
|---|---|---|---|---|
| Carved bird | **0.25 m** (fills about 65% of the frame height) | −18° | 55° (three-quarter, beak right) | allow the player to zoom to 0.15 m to see the grain; the eye is a flat black disc, fine from here |
| Notebook, closed | **0.40 m** | −40° | 35° | label and band both visible; spin shows the ribbon |
| Notebook, open (Name Log) | **0.60 m** | −55° (near top-down) | 0° | the page text is readable at 1080p from here; go to 0.45 m to read the small lines |
General rule used: distance = (bounding radius ÷ sin(FOV/2)) × 0.9, so any new inspect object can be framed the same way.

## 4. Painted mountain backdrop (punch list #16), `art-work/backdrops/`
Three seamless layers (`mountains_{far,mid,near}_4096x512.png`) plus matching rim masks. Preview `backdrops/MOUNTAINS_PREVIEW.png`, Godot check `backdrops/MOUNTAINS_GODOT_CHECK.png` (day + golden hour).
**Banding fix (Dec 4, evening):** the far layer had sharp vertical bands in the snow, a few brightness units apart. Cause: `abs(sin)` ridge cusps made `np.gradient` slope shading jump per column. `src/mountains.py` now wrap-blurs the ridge and the slope before shading. The layer is still seamless (left/right edge diff ≈ typical neighbour diff).

## 5. Hobby props for Jules's room (punch list #15), `props/hobby/`
Nine glbs, checked in Godot, sheet `props/renders/HOBBY_PROPS_SHEET.png`:
- `guitar_case_acoustic.glb` — black tolex hard case, 1074 × 410 × 142 mm, lying flat, three chrome latches, handle on the front edge.
- `guitar_case_electric.glb` — cream tweed hard case, 994 × 354 × 116 mm, brown trim.
- `practice_amp.glb` — generic 15 W combo, our own brand **STORMFRONT** on the plate, 416 × 221 × 385 mm, five knobs as separate nodes, emissive red pilot.
- `work_caps_stack.glb` — five nested work caps (~214 × 276 × 209 mm for the staggered stack). The top (mustard) cap has our original **Night Owl Diner** owl badge.
- `knight_figurine.glb` — painted-metal knight on a round base, ~80 × 104 × 126 mm, red shield with a gold bolt, planted sword.
- `model_kit_{starhawk,moonhop,iron_kestrel}.glb` — 280 × 190 × 65 mm boxes, original lid art (STARHAWK / MOONHOP / IRON KESTREL).
- `model_ship_built_starhawk.glb` — the one finished kit, on a stand, ~124 × 149 × 79 mm.

Plus a 2D room poster: `posters/poster_zeus_chief_lightning_officer_1024x1408.png` (same Zeus as the laundromat mural, portrait format). Hang in Jules's room.

## 6. Shop-window interior cards (punch list #5), `art-work/city/interiors/`
Four painted 1024×512 cards, original, lit-from-inside night look: `interior_{laundromat,cafe,arcade,noodle}_1024x512.png`. Sheet `INTERIORS_SHEET.png`. Godot night checks (straight and 35°) in `INTERIORS_GODOT_CHECK_{straight,angled}.png`.
Shader: `interior_card.gdshader` — unshaded, edge light-falloff, optional parallax, optional flicker (arcade / fluorescents). Hang each card 0.6–1 m behind the pane. The scratch check (`src/props/interiors_check.gd`) uses a 3.1 × 1.55 m quad 0.8 m behind a 2.4 × 1.65 m pane.

## 7. Gull (punch list #18), `props/gull/` (Dec 5)
A simple rigged seagull, real size: **0.62 m beak to tail, 1.5 m wingspan, 0.45 m standing height** (checked beside Jules in Godot Forward+; `GULL_SHEET.png`). 1,412 tris, 138 KB, flat-colour materials (white body, grey mantle, black wing tips, yellow beak with red spot, pink legs). Origin at the feet, front = +Z in Godot.
- **Rig (17 bones):** `root`, `body`, `neck`, `head`, `tail`, per side `wing1/2/3_L|R`, `leg_L|R`, `foot_L|R`.
- **Clips, 30 fps (in the glb):** `gull_idle` (1–121, loop: folded wings, breathing, head looks around, tail twitch), `gull_flap` (1–25, loop: powered flight, wing wave, legs tucked, body bobs), `gull_glide` (1–91, loop: wings open, slow bank, tip flex), `gull_hop` (1–24, one shot: crouch, jump with a short wing beat, land; the root moves 0.16 m forward in the clip, so turn off root motion if your hop script moves it).
- **Engine side:** `gull_flap` and `gull_glide` raise the body to 0.35 m / 0.55 m inside the clip; move the node, not the clip, for real height. Gull gag (stare, steal a fry) is Gamer Grok's script; idle is meant as the "stare" loop.
- **Rebuild:** `blender -b --python src/gull.py`. Check: `src/char3d/_outfit_check/gull_check.gd` (env ANIM, T, DIST, H, YAW, OUT).
- **Honest gaps:** no feather detail (plates, not feathers); the folded wings read as flat boards over the back; legs tuck forward-ish in flight rather than trailing; no beak open/close, no head-down peck clip yet (the neck and head bones are there); one white-grey gull only (no juvenile mottled variant); wing plates are single-sided thin slabs, so the sky-facing edge looks thin from the front in glide.

## Cast note
**Theo* v1, the landing bard, is built.** Handoff: `proposed_for_gamer_grok/characters_3d/README.md` §8. Look is a Graphy 2 proposal, **PEYTON TO REVIEW**. Same rig and 38 face shapes as Jules/Mara. Long-hair card generator in `src/char3d/s8t_hair_theo.py`.

## Still open
#18 harbour gulls, #19 3D event outfits, and whatever Peyton flags on Theo*. (Dec 5 additions in progress: route-colour materials, window glow, six Mill Square shop cards, Theo face differentiation.)

