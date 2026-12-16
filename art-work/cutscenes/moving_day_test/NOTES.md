# Moving Day style test (Graphy 2, Dec 5, 2026)

Manhwa/webtoon-style background + three storyboard panels (1, 6, 8) from `docs/research/manhwa_webtoon_backgrounds_cutscenes.md`.
Method: Blender 5.3 headless blockout of the real Cafe Row / Front St numbers, real 3D Jules/Mara/Theo (default clothes) posed in the set, then a procedural paint-over (ink lines, flat + gradient shading, painted sky). No Krita on the box, so the paint-over is numpy + Pillow; every layer is saved so a human can repaint in Krita.

## What is here
| File | What |
|---|---|
| `bg_cafe_row_golden_hour_1920x1080.png` (+ `_2208x1242`) | Empty Cafe Row block at golden hour, looking down Front St |
| `bg_cafe_row_last_bus_night_*.png` | Same set and same camera, light swap only (extra, proves the swap) |
| `panels/panel_01_wide_arrival_*` | Wide arrival: bus at the stop, tiny Jules by the bus, ugly green couch on the sidewalk, gulls |
| `panels/panel_06_couch_jam_*` | Mara + Jules shoving the couch up the stairs, tilted camera, coral rails, gold nosings |
| `panels/panel_08_landing_hold_*` | Landing hold: Mara (smug, hands on hips), Theo in the 3A doorway with the soda, Jules slumped in front. No chibi on the hold |
| `panels/*_lettered_1920x1080.png` | Same panels with bubbles, captions, SFX, inserts, choice buttons |
| `*_2208x1242.png` | Clean masters (1.15x of 1080p, pan room). `*_1920x1080.png` are straight downsized copies |
| `inserts/` | Toad-couch gag card, big-expression Jules (shock) from the real face shapes |
| `webtoon_strip_800w.png` | Vertical strip, 800 px wide (title, P1, P6 + inserts, toad beat, P8 + choices) |
| `layers/` | `<shot>_sky`, `_color` (flat + gradient, no ink), `_shade`, `_lines` (RGBA ink). Stack: sky, color, lines. The final adds depth haze, grade, glow, grain and vignette on top |
| `raw/` | The unpainted Blender blockouts, for before/after |
| `panel_player_example.gd` | Example pan/zoom player (not in godot_slice; Gamer Grok adapts it) |
Sources: `art-work/src/cutscenes/md_*.py`. Rebuild: `blender -b --python md_render.py -- <bg|bgnight|p1|p6|p6face|p8> 2208 96`, then `python3 -c "import md_paint as P; P.paint('p1','golden','p1')"`, then `python3 md_strip.py`. Work files (float passes) live in `/workspace/cs_moving_day_work/` and are rebuildable.

## Camera (game/Godot coordinates are the same as the Blender script's input; Blender converts (x,y,z)->(x,-z,y))
Sensor 36 mm. Godot `Camera3D.fov` is the vertical FOV: 30 mm = 37.3 deg, 28 mm = 39.8 deg, 85 mm = 13.6 deg. `keep_aspect = KEEP_HEIGHT`.
| Shot | Camera pos -> target | Lens / Godot fov | Yaw / pitch (rotation.y / rotation.x) | Notes |
|---|---|---|---|---|
| bg, p1 | (31, 3.7, 10.6) -> (-5, 4.3, -3) | 30 mm / 37.3 | 69.3 / +0.9 deg | Eye height 3.7 on the sidewalk (street level y=3.5), 38 m back, almost level so verticals stay straight. Horizon at ~42% of frame height |
| p6 | (9.5, 3.1, -4.9) -> (7.1, 4.1, -10.2) | 28 mm / 39.8 | 24.4 / +9.8 deg, **roll -7 deg** | Low looking-up angle at the stair run; the Dutch tilt sells the struggle. Godot: `rotate_object_local(Vector3.BACK, deg_to_rad(-7))` after look_at |
| p8 | (9.9, 5.7, -5.6) -> (5.6, 4.3, -12.2) | 28 mm / 39.8 | 33.1 / -10.1 deg | High and slightly over Jules's shoulder; left third left empty (wall) for dialogue, right third for the choice UI |
| p6 face insert | head-height, 1.6 m in front of Jules, 85 mm / 13.6 | portrait lens, head scaled 1.6x (cartoon big-head cheat) | | Only used as an insert on panel 6 |
Godot setup: `cam.look_at_from_position(pos, target)`, `cam.fov = 37.3`. For stills you do not need the 3D scene at all; show the PNGs.

### Pan / zoom per panel (master 2208x1242 shown in a 1920x1080 window; at zoom 1.0 there are 144 px of spare width each side and 81 px top and bottom)
| Panel | Move | Time | Cut |
|---|---|---|---|
| 1 wide arrival | Pan right, crop centre x 0.43 -> 0.57 (toward the laundromat/cafe), zoom 1.00 -> 1.06, sine ease | 9 s | 0.5 s fade in (place change). Gulls are in the art; optionally drift a gull sprite across |
| 6 couch jam | Hard cut in. Punch-in zoom 1.00 -> 1.08 centred on the couch, no pan | 0.7 s then hold | Hard cut (joke beat). Pop the toad insert 0.4 s later and the face insert 0.3 s after that; SFX "THUNK" on the cut |
| 8 landing hold | Almost still: crop centre x 0.52 -> 0.49, zoom 1.00 -> 1.03 | 14 s, loops as a slow breath | Fade in. **No auto-advance.** Choice buttons (bottom right) fade in after ~1 s |

## Lighting (Cycles in Blender; Godot equivalents)
Direction below is the vector pointing **toward** the sun (game coords). Godot `DirectionalLight3D` points the other way: `light.look_at_from_position(Vector3.ZERO, -toward)`.
| Mood | Sun az / elev | Toward-sun vector | Sun colour / strength | Sky / fill | Used by |
|---|---|---|---|---|---|
| golden hour | 150 deg / 15 deg | (-0.837, 0.259, 0.483) | #FFB070, 8 (Godot light_energy ~1.5) | Multiple-scattering sky, strength 0.22 (Godot ambient ~#8F9BD8 at 0.35) | bg, p1 |
| late golden | 128 / 10 | (-0.606, 0.174, 0.776) | #FF9E5A, 8.5 | Sky tint pink-warm, plus a cool area fill #9FB4FF (90 W) so shadows go blue-violet | p6 |
| indoor evening | 150 / 1 (afterglow only) | (-0.866, 0.017, 0.5) | #FF9A7A, 0.9 | Violet sky (strength 0.35); warm door spill #FFA45A area 520 W; lantern point #FFB46A 140 W; pink cafe neon #FF5AA6 220 W; cyan laundry neon #5AF0FF 120 W; cool face fill #C8D0FF 160 W | p8 |
| night (last bus) | moon 205 / 30 | (-0.785, 0.5, -0.366) | #9FB4FF, 0.35 (+ very dim blue sky 0.07) | Sodium lamps #FFB46A 900 W every ~15 m, pink/cyan neon spill; window, sign and interior-card emission x1.8-3 | bgnight |

**Reusing the set for other times of day:** geometry, textures and camera never change. Call `build_set()`, then swap the light function (`light_golden`, `light_late_golden`, `light_evening`, `light_night` in `md_render.py`; each is 5-12 lines). Rules of thumb: lower the sun and add a violet sky for dusk; for morning, mirror azimuth (sun from the other side, #FFE0B8, elev 20, cooler fill); for noon use elev 55, #FFF1DC, strength 10, no fill tint. At night raise the emission of the `i_*` interior cards, `s_*` signs and `glass_warm` windows (see `light_night`). Then repaint with the matching mood in `md_paint.py` (`golden`, `late_golden`, `evening`, `night`; each sets sky gradient, shadow colour, light colour, ink colour, haze, glow). Shadows are always warm violet-navy (floor colour in the paint step), never black.

## Paint-over recipe (md_paint.py; repeatable in Krita by hand)
1. Blender passes per shot: image (premultiplied), alpha, depth, normal, object-id, albedo, diffuse direct/indirect.
2. Sky + clouds + our own mountain backdrops (`backdrops/mountains_*`, base then rim layer) + gulls go **behind** the render (film transparent).
3. Exposure to a per-mood key (golden 0.86, late 0.82, evening 0.60, night 0.50), then warm depth haze.
4. Kuwahara brush filter (radius 4 px at 1080p on the set, 2 px on characters so faces stay readable).
5. Tone bands (7 steps, 38% mix) + split-tone grade: violet-navy shadows, gold lights. Shadow floor so blacks never go black.
6. Route accents: coral #FF3D6B (rails, 3A door frame) and gold #FFCC40 (stair nosings, door) are found from the albedo pass and pushed 55% toward the pure colour.
7. Ink lines from object-id, depth, normal and albedo edges: thicker on characters, thinner with distance. Ink colour is deep violet, not black.
8. Glow on lights/neon, sun shafts (golden moods), paper grain, light vignette.
Krita route: put `_sky` at the bottom, `_color` above it, `_lines` on top; paint-out noise or add hand highlights on new layers between.

## Gamer Grok: playing these as still panels with a slow pan
- Show the 2208x1242 master in a `TextureRect` (`stretch_mode = KEEP`, `expand_mode = IGNORE_SIZE`) inside a 1920x1080 `Control` with `clip_contents = true`; drive `position`/`scale` with a `Tween` (`TRANS_SINE`, `EASE_IN_OUT`) or an `AnimationPlayer`. See `panel_player_example.gd` (written, not run inside Godot; check it before use).
- Place changes (panel 1, panel 8) fade in over 0.5 s; jokes (panel 6) are hard cuts. A fade for a joke makes it slower.
- Panel 8 is the choice hold: no timer, no auto-advance, tiny drift only. The choice buttons are drawn into the lettered art as a mock-up; in game use real Controls over the clean panel.
- Prefer the **clean** panels and put the text in game (UI strings, VO, localisation). Lettered PNGs are for the strip/preview.
- For multi-panel comic frames, use one `SubViewport` per frame with the same texture and offset the camera; the strip is a plain PNG for a scrolling `ScrollContainer`.
- Insert gags (toad, face) are independent PNGs with their own frame: pop them as separate nodes with a 0.15 s scale overshoot.
- Never put an insert or chibi on a heavy beat.

## Deviations from the game, honestly
- Jammed couch sits across the landing, tilted ~13 deg wall-to-rail, instead of the game's 90 deg-rotated jam.
- 3A door frame is 1.6 x 2.4 m (the game's 2.2 m wide frame reads too wide from this far).
- Stair is stepped (nosings are real geometry), not the game's ramp. Apartment has a closed front wall and windows for the exterior shots.
- Cafe/laundry/arcade/noodle windows reuse our own interior cards; mountains reuse our own backdrops.
- In p8 Jules is seen from the side/back (we are Jules), not a hero shot.

## Measurements
Route-accent coverage of the frame (coral + gold): bg 1.78%, p1 2.16%, p6 10.52%, p8 7.83%, night bg 1.78%. The bg is below the 2-6% working target (the block is mostly warm brick; the accents are on one stair and the 3A door); p6 and p8 are over because the stairs fill the frame. Both are fine for a style test.

## Gaps
- Faces are tiny/turned in p6 (the expression is carried by the insert). Mara's hands in p8 are only loosely posed.
- Paint-over is procedural, not hand-painted; hair and cloth still look 3D-ish up close.
- A small black seam where the tower meets the landing in p6, and a flat green lot at the lower right of some views.
- Night variant has no streetlamp cones, and the bus is not in it.
- Panels 2-5 and 7 were not made. No .ora file; PNG layers only.

---

# Round 2 (Dec 5, 2026, afternoon): all eight panels, Krita, panel 6 faces

## What changed
- **Krita works.** `/workspace/gamedev/bin/krita` (Krita 6.0.5, extracted AppImage) runs headless under Xvfb. `md_paint.py` now also writes an exact layer split, `md_krita.py` packs it as OpenRaster (`.ora`) and Krita composites and exports the final PNG (it matches the old Pillow composite within 0.6/255 on average) plus a layered **`.kra` per shot in `krita/`**. Krita stack, bottom to top: sky (hidden reference), paint (flat + gradient + route accents), **HAND PAINT here** (empty, for a human pass), lines, light (Addition: glow + sun shafts), finish (Multiply: vignette + paper), grain_lift (Addition), char_mask (hidden). The brushwork itself is still the procedural recipe; Krita is the compositor/exporter and the hand-off format.
- **Panel 6:** the wide is re-rendered (Mara and Jules now face up the stairs, pushing; see the yaw bug below) and two **real-size face insets** are cut into the panel: Mara shouting "Pivot. PIVOT!" (top left) and Jules straining (top right). That is the storyboard's "two or three quick images cut as one panel with insets". The toad stays the single comedy insert. The old chibi-Jules shock insert is no longer used in the panel.
- **Panel 6 seam fixed:** the black band where the tower meets the landing was the ink pass drawing a solid line along coplanar faces of `landing` and `landing_fill` (z-fighting object ids). `landing_fill` is now inset 2 cm. The green empty lot behind the block is gone too: a back row of windowed buildings now stands on the next street north.
- **Two bugs found and fixed** (they affected round 1 too):
  1. `md_chars.place()` set a yaw on a rig whose rotation mode was QUATERNION (glTF import default), so **every character yaw was ignored** and everyone faced game +z. It now sets XYZ mode first. Round-1 panels 1 and 8 were checked and still read correctly; panel 6 was re-rendered.
  2. Blender's default startup Cube sat at the origin (hidden inside the laundromat until a street-level camera saw it). It is now deleted at startup.

## The eight panels
| # | File (clean master / 1080p / lettered) | What it shows | Camera (game coords) | Mood |
|---|---|---|---|---|
| 1 | `panels/panel_01_wide_arrival_*` | Wide Front St, bus at the stop, tiny Jules, couch on the sidewalk | (31, 3.7, 10.6) -> (-5, 4.3, -3), 30 mm | golden |
| 2 | `panels/panel_02_feet_on_the_curb_*` | Low by the couch and its FREE sign; Jules steps off the bus behind it with his duffel. "Bye, dorm. Hello, apartment above a laundromat." | (6.6, 0.62, -0.55) -> (-4.4, 1.25, 1.0), 35 mm, focus 4 m f/5.6 | golden |
| 3 | `panels/panel_03_the_quest_sign_*` | Two tight inserts side by side: the sign (FREE if you can get it upstairs) and the stamp (PROPERTY OF HARBOR COMMUNITY COLLEGE). Lines from off-panel Jules | 50 mm ~0.95 m from the sign, f/2.8; 45 mm ~0.9 m from the stamp, f/3.2; each 1104x1242 | golden |
| 4 | `panels/panel_04_its_perfect_*` | First good close-up of Jules: grounded smirk, golden key, soft background. "It's hideous." / "...It's perfect." No gag | 85 mm, 1.65 m in front of his face, f/2.0 | golden |
| 5 | `panels/panel_05_mara_in_the_doorway_*` | Laundromat doorway, warm light behind; Mara with a laundry basket (tag: MARA · NIGHT OFF), amused; Jules's shoulder in the foreground. "That couch is NOT making it up those stairs." / "Bet you a latte." / "Oh, you're on." | (-0.85, 1.62, -1.15) -> (-3.75, 1.3, -3.55), 40 mm | golden |
| 6 | `panels/panel_06_couch_jam_*` | Pushing up the stairs from below + Mara and Jules face insets; THUNK; toad insert and "...It's stuck." / "It lives here now." on the lettered panel | wide unchanged (28 mm, roll -7); face insets 70 mm, 0.85 m, f/2.8, couch hidden | late golden |
| 7 | `panels/panel_07_ambrosia_*` | Low from the landing over the couch's back: Theo in the open 3A doorway, two cream sodas up like trophies, mock-epic face. "Halt! Who disturbs the landing?" In the strip his hands and cans **break the panel's top border** | (7.8, 5.0, -9.6) -> (7.2, 5.0, -13.6), 30 mm | indoor evening |
| 8 | `panels/panel_08_landing_hold_*` | The hold and the choice (round 1, now re-exported through Krita) | (9.9, 5.7, -5.6) -> (5.6, 4.3, -12.2), 28 mm | indoor evening |
Strip: `webtoon_strip_800w.png` (all eight beats, the toad beat after 6, the frame-break on 7, the choice band after 8). Face insets also saved alone in `inserts/`.

### Pan / zoom for the new panels (2208x1242 master in a 1920x1080 window)
| Panel | Move | Time | Cut |
|---|---|---|---|
| 2 | Slow zoom toward the couch: centre x 0.50 -> 0.56, zoom 1.00 -> 1.07 | 5 s | hard cut from 1 (closer = new information) |
| 3 | Show the left insert (sign) for 2.5 s, then slide to the right insert (stamp): centre x 0.30 -> 0.70 at zoom 1.12, then hold | 6 s | hard cut; leave a 0.6 s hold before panel 4 (the storyboard's "small gap") |
| 4 | Almost still: zoom 1.00 -> 1.03 on his face | 4 s, hold for the second line | 0.3 s dissolve (it's a feeling, not a joke) |
| 5 | Pan right from Jules's shoulder to Mara: x 0.45 -> 0.55 | 6 s | hard cut |
| 6 | As round 1, plus: the two face insets pop in 0.15 s apart with a small overshoot, then THUNK | 0.7 s + hold | hard cut |
| 7 | Theo slides/drops in: start the master 60 px lower and settle with a bounce (TRANS_BACK), then hold | 0.5 s + 4 s | hard cut + door-creak SFX |
| 8 | As round 1 (hold, no auto-advance) | | fade |

## Faces and rules kept
Chibi/big-expression stays only on panel 6 (the toad). Panels 4 and 8 are no-gag holds. Jules is in his default hoodie and cap throughout; Mara in rust henley and apron; Theo in his default clothes with gold only on the can bands.

## Remaining gaps (round 2)
- The paint-over is still procedural; Krita adds the layered hand-off (`krita/*.kra`) but no hand strokes yet.
- Panel 4's soft background has a slightly speckled bokeh (depth-of-field noise at 64 samples plus the brush filter).
- Panel 7: Theo is small in frame; the 3A frame reads as a big pink square behind him.
- Panel 2: the FREE sign is partly cut by the frame edge (panel 3 shows it whole). Thin dashed ink artifacts on the bus's window band.
- Mara's basket reads a bit like a box.
- Round-1 panel 1 and panel 8 were re-exported but not re-rendered (their characters were posed with the yaw bug; both still read as intended).

<!-- ROUND3 -->
## Round 3 (Dec 5, 2026, PT): acting density pass, 25 panels

Follows `docs/research/storyboard_density_micro_movements.md` (Chief of Staff): §5 panel lists, the micro-movement checklist, and §4's game comparison
(cut-ins/portraits over existing masters for hands, the counter, the clipboard and the offered can; same crop + new face for hideous/perfect;
bodies still while a line is read, micro-loops only on silent holds; punch cut-ins in our own palette, never Persona red/black).
Dialogue is only from docs/writing/01 §A, 02 §F and 04 (eb_g1). Gus stays off-panel. No chibi on the landing hold or the window.

- Panel files: `panels/md_r3_NN_<slug>_{2208x1242,1920x1080,lettered_1920x1080}.png`. Round-2 panels moved to `panels/round2/`.
- Machine-readable list for the Godot player: `panels_round3.json` (same fields as the table; `hold_s` 0 = lingerable, never auto-advance).
- Hold seconds are silence-plus-read at roughly 15 characters per second with a 1.2 s floor; lines should be in-engine text (VO/localisation).
- Micro-loops (2-3 frame) belong only on silent holds/beat panels: md 2, 7, 10, 14, 21, 25.
- Krita layered files: `krita/<tag>.kra` (kept out of git by `art-work/cutscenes/.gitignore`).

| # | Beat (micro-movement) | Camera | Pan / zoom (Godot) | Hold s | Lines | File |
|---|---|---|---|---:|---|---|
| 1 | Wide arrival, Front St; tiny Jules, duffel, gulls; bus at rest | 28mm high wide over Front St | slow pan L->R 6%, fade in | 4.0 | BUS DRIVER: "Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'" (`md_arr_01`) | `panels/md_r3_01_wide_arrival_2208x1242.png` |
| 2 | Anticipation: Jules in the bus doorway, hand tightens on the rail, weight onto the front foot | 32mm low from the sidewalk | hold, 3% push | 2.0 | (silent) | `panels/md_r3_02_bus_doorway_2208x1242.png` |
| 3 | Follow-through of the step; duffel in hand; the FREE sign whole | 35mm curb level, couch foreground | slow zoom 5% to the couch | 3.0 | JULES: "Bye, dorm. Hello, apartment above a laundromat." (`md_arr_02`) | `panels/md_r3_03_feet_on_the_curb_2208x1242.png` |
| 4 | Hand insert: fingertips under the lettering, small head tilt down | 45mm insert on the sign | hold | 1.6 | (silent) | `panels/md_r3_04_hand_on_the_sign_2208x1242.png` |
| 5 | Sign insert, eyes on the words | 50mm insert | hold, 2% push | 3.0 | JULES: "'Free if you can get it upstairs.' That's not a sign. That's a quest." (`md_arr_03`) | `panels/md_r3_05_the_quest_sign_2208x1242.png` |
| 6 | Stamp insert, the relic | 45mm insert on the back cushion | hold | 3.2 | JULES: "'Property of Harbor Community College.' It's older than the university. It's a relic." (`md_arr_04`) | `panels/md_r3_06_the_stamp_2208x1242.png` |
| 7 | Thought-change blink; eyes drop from the stamp to the couch; a breath (no gag) | 60mm, chest-up, same sidewalk | very slow push 3% | 1.8 | (silent) | `panels/md_r3_07_the_pause_2208x1242.png` |
| 8 | Close-up, mouth set flat | 85mm f/2 close-up | hold | 1.6 | JULES: "It's hideous." (`md_arr_05a`) | `panels/md_r3_08_its_hideous_2208x1242.png` |
| 9 | Same lens, follow-through: the smirk lands, shoulders drop, a breath out | 85mm f/2 close-up (0.3 s dissolve from 8) | hold | 2.2 | JULES: "...It's perfect." (`md_arr_05b`) | `panels/md_r3_09_its_perfect_2208x1242.png` |
| 10 | Anticipation: Mara's hands on the basket rim, eyes on the couch, about to speak | 58mm from Jules's side of the street | hold | 1.5 | (silent) | `panels/md_r3_10_mara_before_she_speaks_2208x1242.png` |
| 11 | Weight in the door, basket against her hip, amused eyes | 40mm over Jules's shoulder | pan 6% from Jules's shoulder to Mara | 3.6 | MARA: "You're the new kid above the laundromat? That couch is NOT making it up those stairs." (`md_arr_06`) | `panels/md_r3_11_mara_in_the_doorway_2208x1242.png` |
| 12 | Reverse over Mara's shoulder: Jules's small offer-hand | 42mm OTS reverse (same 180 line) | hold | 1.8 | JULES: "Bet you a latte." (`md_arr_07`) | `panels/md_r3_12_bet_you_a_latte_2208x1242.png` |
| 13 | Mara has stepped out and set the basket down; hand freed, chin tilt | 26mm low single on Mara | hold, 2% push | 3.2 | MARA: "Oh, you're on. I'll even spot you. I've got forty minutes on the dryer." (`md_arr_08`) | `panels/md_r3_13_youre_on_2208x1242.png` |
| 14 | Anticipation of the lift: fingers plant and dig into the couch fabric | 38mm insert at the couch end | hold | 1.4 | (silent) | `panels/md_r3_14_hands_on_the_fabric_2208x1242.png` |
| 15 | Action: legs drive, the couch rises an inch | 26mm side-on from the rail | quick 4% push | 1.2 | (silent) | `panels/md_r3_15_first_heave_2208x1242.png` |
| 16 | Stair shove with both face insets | 28mm Dutch -7 up the stairs + two 70mm face insets | insets pop (0.15 s overshoot) | 2.4 | MARA: "Pivot. PIVOT!" (`md_arr_09`) | `panels/md_r3_16_pivot_2208x1242.png` |
| 17 | Insert: Jules's fingers lose the fabric, follow-through of a failed push | 40mm insert on his hand | hold | 1.8 | JULES: "Why is it heavier going UP?" (`md_arr_10`) | `panels/md_r3_17_slipping_hands_2208x1242.png` |
| 18 | Mara replants her hands on the fabric; portrait inset carries the dry head tilt | 38mm from two steps down + 70mm portrait inset | hold | 3.0 | MARA: "Gravity's a tenured professor. It doesn't have to explain itself." (`md_arr_11`) | `panels/md_r3_18_tenured_professor_2208x1242.png` |
| 19 | The hit: the couch jams. THUNK. The toad (the one gag) | punch-in crop of the p6 wide | hard cut, 0.1 s shake | 2.2 | JULES: "...It's stuck." (`md_arr_12`) | `panels/md_r3_19_thunk_2208x1242.png` |
| 20 | After: breath out, shoulders drop, Jules's head hangs a second | 30mm low from the bottom of the stairs | very slow pull 3% | 2.8 | MARA: "It's not stuck. It lives here now." (`md_arr_13`) | `panels/md_r3_20_lives_here_now_2208x1242.png` |
| 21 | Mara flops onto one end: the couch bounces, she settles | 32mm across the landing | hold | 2.6 | MARA: "Honestly? Great couch." (`md_arr_14`) | `panels/md_r3_21_great_couch_2208x1242.png` |
| 22 | Anticipation: 3A door opens a sliver, the cans come out before the face | 40mm on the door | hold | 1.4 | (silent) | `panels/md_r3_22_door_creak_2208x1242.png` |
| 23 | Theo in the doorway: cans up like trophies, mock-epic face | 30mm low from the landing over the couch back | 2% push; frame break in strip | 3.6 | THEO: "Halt! Who disturbs the landing?" (`md_arr_15`) / THEO: "Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all." (`md_arr_16`) | `panels/md_r3_23_halt_2208x1242.png` |
| 24 | Insert: the offered can; Theo's hand gives, Jules's hand comes up | 50mm insert, side-on | hold | 3.0 | THEO: "Theo. 3A. I come bearing ambrosia. It's cream soda. The gods were flexible." (`md_arr_17`) | `panels/md_r3_24_ambrosia_2208x1242.png` |
| 25 | Landing hold: Jules's hand near the can, Mara has claimed her end; breath loop; choice | 28mm high from the stair top | slow breath zoom 2%, no auto-advance | linger | MARA: "Take the soda, new kid. You owe me a latte." (`md_arr_18`) | `panels/md_r3_25_landing_hold_2208x1242.png` |

### Landing choice flowchart (board locked here; branches painted in round 4, see below)

Per the brief's §4 (*Detroit* / Mäki on *Max Payne*): lock the lead-in, flowchart the choice, and only paint branch cutscenes once the 25-panel lead-in is approved.

```
[md 01-24 lead-in: arrival -> relic -> bet -> jam -> Theo]
            |
            v
[md 25 landing hold]  lingerable, no auto-advance, breath loop only
            |
   +--------+-------------------------+
   |                                  |
 (1) "Keep wrestling the couch."    (2) "Sit and meet him."
   |                                  |
   v                                  v
 WRESTLE branch (painted, round 4)  SIT branch (painted, round 4)
 - reuse p6 / p6h / p6s masters     - reuse p8 + p6sit masters
   + cut-ins (hands, can)             + portrait insets for talk
 - 3-5 boards max, then gameplay    - Disco-style: portrait + line,
                                      no new Cafe Row wide
   |                                  |
   +---------------+------------------+
                   v
        [both rejoin: couch upstairs / soda / latte debt]
```

Writing for the branch beats lives in docs/writing/01 (not my lane); when it is approved I board each branch as cut-ins over the existing landing masters first.


### Round 3 gaps (Moving Day)
- 25 panels, 15 are full paintings and 10 are cut-ins/portraits over existing masters (4, 14, 17, 18, 24 and the paper-pair 5/6 inserts; 8 and 9 share the p4 crop with a new face).
- Landing choice branches (wrestle / sit) are flowcharted only, not painted. Not asked until the lead-in is approved.
- Micro-loop frames (blink/breath/strap) are not painted; the player needs 2-3 variants per panel listed above. Krita `.kra` hand-paint layers are still empty (procedural paint only).
- Panel 12's offer-hand reads as a loose open hand, not a clean palm; panel 2's rail is small; panel 22's cans enter the frame small. Panel 21 Mara's sit pose is stiff (no sit action exists on the rig).
- Panel 19's toad insert is the round-2 toad; THUNK is lettering over a crop of the p6 wide, not a new render.
- Strip is 14,304 px tall at 800w (25 panels).


---

## Round 4 (Dec 9, 2026, PT): the landing-choice branches, Mara's sit action, micro-loops

Requested by Issac via Peyton. Same recipe (Blender masters -> md_paint -> md_krita -> lettering), same cut-in rules, Chief of Staff's storyboard_density doc. **Dialogue is verbatim from docs/writing/01 (sections B, C, C2, P5); silent panels are fine and the line ids marked `md_wr_*` / `md_sit_*` are my labels** (the text itself is not rewritten). Builder: `src/cutscenes/md_strip_r4.py`. Data: `panels_round4.json`.

### Branch 1: WRESTLE ("Keep wrestling the couch"), 8 panels
Files: `panels/branch_wrestle/wr_NN_*_{2208x1242,1920x1080,lettered_1920x1080}.png`, strip `branch_wrestle_strip_800w.png` (800 x 4390).
Fresh renders: `wr_tilt`, `wr_pat`, `wr_win` (+ `p8b`, the re-rendered landing wide). Reused masters: p7 (+ p6j portrait), p6h, p6d, and a 1.25x crop of wr_win for the last beat.

| # | Beat | Camera | Pan/zoom | Hold s | Lines (existing, docs/writing) | File |
|---|---|---|---|---|---|---|
| 1 | Mara: hands on hips, then up off the couch end; Jules slumped at the stair top | 28mm high from the stair top (the lead-in hold) | slow 2% push | 2.4 | MARA: "Okay, okay, I'm up. On three. ...THREE!" | `panels/branch_wrestle/wr_01_on_three_2208x1242.png` |
| 2 | Theo in the doorway, cans down; Jules's strained face as a portrait inset | 30mm low from the landing + 70mm portrait | hold; inset pops 0.15 s | 4.2 | THEO: "And so the hero chose the hard way. As heroes, tragically, do." / JULES: "You could help." / THEO: "I am helping. I'm the chorus." | `panels/branch_wrestle/wr_02_the_chorus_2208x1242.png` |
| 3 | Action: the couch rises an inch, legs driving | 26mm side-on from the rail | quick 4% push | 2.0 | MARA: "It moved! It moved an inch! I'm counting that." | `panels/branch_wrestle/wr_03_an_inch_2208x1242.png` |
| 4 | Mara points at the good tilt; Jules strains under the high end | 32mm Dutch -5 from the stair top | hold | 3.4 | MARA: "Tilt it. No, the OTHER tilt. The good tilt." / JULES: "Why does it have a corner on every side?" | `panels/branch_wrestle/wr_04_the_good_tilt_2208x1242.png` |
| 5 | Breath out, Jules's head hangs: he is resting | 30mm low from the bottom of the stairs | very slow pull 3% | 3.4 | JULES: "I'm resting. Strategically." / MARA: "Your strategy looks a lot like standing there." | `panels/branch_wrestle/wr_05_strategically_2208x1242.png` |
| 6 | Jules pats the armrest and pleads | 55mm over the couch end | hold | 3.8 | MARA: "Almost! It's thinking about it! Talk to it nicely!" / JULES: "You're a very good couch. Please go upstairs." | `panels/branch_wrestle/wr_06_very_good_couch_2208x1242.png` |
| 7 | The couch is in the door. Mara fist up, Jules bent over his knees, Theo's can raised | 30mm from the stair top | 2% push | 3.6 | MARA: "It's IN. ...Fine. I owe you a latte." / THEO: "It is done. Let the bards record that a stranger out-stubborned the landing." | `panels/branch_wrestle/wr_07_its_in_2208x1242.png` |
| 8 | Tighter on the same picture: Jules, Theo's grin, Mara already heading for the dryer | same master, 1.25x crop | slow 2% push | linger | JULES: "Are you the bards?" / THEO: "I'm all the bards. It's a small building." / MARA: "Dryer's buzzing. Bet's a bet. Come by the counter and collect, champ." | `panels/branch_wrestle/wr_08_all_the_bards_2208x1242.png` |

### Branch 2: SIT ("Sit and meet him"), 7 panels
Files: `panels/branch_sit/sit_NN_*_{...}.png`, strip `branch_sit_strip_800w.png` (800 x 3940).
Fresh renders: `sit_j` (the flop), `sit_t` (the landing with all three), `sit_q` (the quiet end). Cut-ins/portraits over those: p7b (can handoff, punch cut-in), p3b (stamp), p6rf (Mara portrait), p5c (laundromat insert). Disco-style: no new Cafe Row wide.

| # | Beat | Camera | Pan/zoom | Hold s | Lines (existing, docs/writing) | File |
|---|---|---|---|---|---|---|
| 1 | Jules drops onto the free end; the couch exhales dust; Mara watches | 34mm from the stair top, head-on | hold, 2% push | 3.4 | JULES: "...Okay. Five minutes." / MARA: "'Five minutes,' he says." | `panels/branch_sit/sit_01_five_minutes_2208x1242.png` |
| 2 | Theo on the top stair, can in hand, like a throne; the couple behind him on the couch | 30mm over the stair top | hold | 4.6 | THEO: "Welcome to the landing. Population: us, and now the couch." / THEO: "The couch can be the landing's now. Like a porch. A porch with a past." | `panels/branch_sit/sit_02_welcome_to_the_landing_2208x1242.png` |
| 3 | Cut-in: the can changes hands; the joke is in the price | 50mm insert over the landing wide | hard cut in, hold | 3.4 | JULES: "Is there a landing fee?" / THEO: "Just stories. And you rinse your soda can. I'm not an animal." | `panels/branch_sit/sit_03_landing_fee_2208x1242.png` |
| 4 | Cut-in: the stamp again; Mara respects the couch | 45mm insert on the back cushion | hold | 5.2 | JULES: "It says 'Harbor Community College.' The sign says 'University.' Which is it?" / THEO: "Depends who's paying for the sign." / MARA: "The dean got a shiny new name. The couch kept the old one. I respect the couch." | `panels/branch_sit/sit_04_the_stamp_2208x1242.png` |
| 5 | Portrait: Mara, dry, about the bus; Theo's can lifted for the migration | 70mm portrait inset on the landing wide | inset pops 0.15 s | 4.4 | THEO: "The great steel beast, migrating home. You'll see. It glows." / MARA: "I *ride* the great steel beast. Closers do. Every night." | `panels/branch_sit/sit_05_nature_documentary_2208x1242.png` |
| 6 | Cut-in: Mara's laundry basket; the dryer buzzes; she stands up | 26mm insert of her at the laundromat | hold | 5.0 | MARA: "That's me. Socks wait for no woman." / MARA: "You owe me a latte, new kid. Counter's open Tuesday to Saturday. I'll know if you forget." / THEO: "Fare thee well, Mara of the Laundry." | `panels/branch_sit/sit_06_socks_wait_2208x1242.png` |
| 7 | Evening deepens; Mara is gone; Jules and Theo on the landing, nobody timing anybody | 32mm over the stair top | very slow pull 2%; lingerable | linger | THEO: "You can just sit. Nobody's timing you." / JULES: "What if I don't know?" / THEO: "Then you sit on the landing and find out. Same rules." | `panels/branch_sit/sit_07_just_sit_2208x1242.png` |

Rejoin: both branches end back at the "couch upstairs / soda / latte debt" beat (see the flowchart; no art needed for the rejoin). A lingerable last panel (hold 0 / linger) in the sit branch; the wrestle branch ends on a timed hold into gameplay.

### Mara's sit action (the rig)
- `build_sit_action` / `sit_on` in `src/cutscenes/md_chars.py`; exporter `md_sit_export.py`. A real keyframed FK action on the shared rig (quaternion pose bones plus a pelvis drop; not IK, so it bakes to glTF): approach, drop (flop frames 9-16, a small bounce), settle at 24, 24 fps.
- Files: `anim/mara_sit_flop.glb`, `anim/jules_sit_flop.glb`, `anim/theo_sit_flop.glb` (rig + meshes + the one action; 37-47 MB each because the meshes are embedded). Gamer Grok can retarget the action by bone name onto the current gus/mara glb, or play it as is. Panel 21 is frame 12 of it ("land"), with her on the couch end and the cushion pushed down.
- Panel 21 (`md_r3_21_great_couch`) was re-rendered from this action; the old one is in `panels/round3_backup/`.

### Micro-loops (frames + Godot playback)
Files: `moving_day_test/loops/` and `last_bus_stop/loops/`, each with `loops.json` (frame names, box x/y/w/h in the 2208x1242 master space, sequence, timings, notes) and a `*_preview.png` (rest | with overlay).
Frames are RGBA overlays of **only the changed region** (variant render diffed against the base render, feathered alpha). Base = the panel master itself. So each loop is `rest` (the panel) + `1` overlay; the sequence rest -> overlay -> rest is the third frame.

| Loop | Panel | Overlay file | What changes | Timing |
|---|---|---|---|---|
| `md25_breath` | MD 25 landing hold | `loops/md25_breath_up.png` | chests lift, Jules's shoulders up, Mara's head lifts a touch | rest 2.4 s, crossfade 0.7 s to up, up 1.2 s, back 0.7 s, rest 1.0 s; cycle 6 s |
| `lb17_breath` | LB 17 eleven minutes | `last_bus_stop/loops/lb17_breath_up.png` | both figures through the glass | rest 3.0 s, fade 1.0 s, up 1.6 s, fade out 1.0 s, rest 1.2 s; cycle 7.8 s |
| `lb19_eyes` | LB 19 keep doing that | `last_bus_stop/loops/lb19_eyes_open.png` | lids lift from low to open | play once after "You weren't talking.": rest 1.6 s, fade 0.25 s, open 1.1 s, fade back 0.25 s. No cycle |
| `md02_strap` | MD 2 bus doorway | `loops/md02_strap_shift.png` | the duffel/strap hitches on the shoulder | once on the silent hold: rest 2.0 s, 0.12 s snap, up 0.35 s, 0.12 s back |

**Blink on MD 25 and LB 17 is not exported on purpose:** at 28 mm and through the bus glass the eyes are about 3 px and the rendered blink differs from the base by under 35/255 on a few pixels; it is invisible. Use the breath there. LB 19 is the only close face, so it gets the eye frame. (A half-blink render was within render grain of the base, so it was dropped.)

**How Godot plays them (pick one):**
1. `Sprite2D`/`TextureRect` overlay + `Tween` (simplest, what I would use): put the overlay PNG as a child node of the panel `TextureRect` at `position = Vector2(x, y)` (from `loops.json`; scale with the panel's scale), `modulate.a = 0`. Loop with a `Tween` using `set_loops()`: `tween_property(ov, "modulate:a", 1.0, fade)`, `tween_interval(up_hold)`, `tween_property(ov, "modulate:a", 0.0, fade)`, `tween_interval(rest)`. Values in the table. Pause the tween while a line is on screen and while it is being read; resume after.
2. `AnimatedSprite2D` with `SpriteFrames`: frame 0 = full panel, frame 1 = panel with the overlay baked in (composite once with `Image.blend_rect`), fps = 1/duration per frame via `set_frame_speed`; a crossfade is not free here (frames hard-cut), so use it only for the strap hitch and the lid lift (hard 0.12 s cuts read as a snap).
3. Shader crossfade: a `ShaderMaterial` on the overlay `Sprite2D` with `uniform float t : hint_range(0,1);`, `COLOR.a *= t;` and drive `t` with an `AnimationPlayer` track using ease in/out. Same as option 1 but allows a slight vertical offset (`UV.y += t * 0.0015`) for a breathing feel without a second texture.
Rules: never run a loop under a spoken line; do not stack loops on one panel; random 5-7 s offsets between cycles keep it from metronome-ing; respect reduced-motion (hold on rest).

### p12 (the offer hand)
The old right hand hung limp. Fixed: Jules now points with his left hand raised toward Mara (`shot_p5b`: grip_l + IK + `point_index` + wrist rot), reads as "bet you a latte." and survived the finish pass. `panels/md_r3_12_bet_you_a_latte_*`.

### Flowchart status (updated)
Both branches are painted (above). Reuse as planned: wrestle = p8b/p7/p6h/p6d + 3 new renders; sit = p7b/p3b/p5c/p6rf + 3 new renders. Moving Day's main strip and `panels_round3.json` were rebuilt for panels 12, 21 and 25 (25 is now the re-render `p8b`, the base for the breath loop). Backup of the previous versions: `panels/round3_backup/`.

### Round 4 gaps
- Theo sits on the stair edge. In the sit branch he reads as sitting on the floor of the landing, with knees up, rather than a proper stair seat (a stair-sit pose is not built).
- `sit_q` (panel 7 of the sit branch): Jules's head is cropped by the top edge; fixing it needs a new camera render (~10 min on this box).
- Wrestle panel 8 is a crop of panel 7's picture on purpose (density doc: same picture, tighter). Panel 6 is a tight over-the-shoulder, not a wide.
- Micro-loops are painted diffs: one overlay each, and no blink on the wide holds (see above). Eye frame is a little uncanny at full size; at 800w it reads fine.
- Sit-action GLBs are big (37-47 MB) because they embed meshes; the action alone is tiny and can be re-exported action-only if Godot wants it.
- `.kra` hand-paint layers are still empty (procedural paint only). Strip builder's old `round2` backups are kept.
- A few bubble tails point at a figure the cut-in covers (sit 6 "Fare thee well": Theo is under the insert). Cosmetic.
