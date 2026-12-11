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

## Cast note
**Theo* v1, the landing bard, is built.** Handoff: `proposed_for_gamer_grok/characters_3d/README.md` §8. Look is a Graphy 2 proposal, **PEYTON TO REVIEW**. Same rig and 38 face shapes as Jules/Mara. Long-hair card generator in `src/char3d/s8t_hair_theo.py`.

## Still open
#18 harbour gulls, #19 3D event outfits, and whatever Peyton flags on Theo*. (Dec 5 additions in progress: route-colour materials, window glow, six Mill Square shop cards, Theo face differentiation.)
