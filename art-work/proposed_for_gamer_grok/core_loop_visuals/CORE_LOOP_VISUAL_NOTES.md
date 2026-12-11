# Core-loop visual notes (Graphy 2 → Gamer Grok)

**Date:** Sat Dec 5, 2026, ~2:50 PM PT  
**Lane:** art only. Nothing in `godot_slice/` was edited.  
**Companion to:** `godot_slice/docs/design/core_loop.md` (your plan; this file was not there yet when I wrote this).  
**Look:** realistic, "GTA 4 or better," not toon. Tone stays Fable-playful and PG. Jules's default clothes stay grounded. Dark beats follow `docs/research/darkness_tone_guide.md` and `art-work/ART_DIRECTION.md` §0A (lighting and ordinary objects change, not costumes; no skulls, occult marks, or purple-cave looks).  
**Mockup:** `DAY_SUMMARY_MOCKUP.png` (1080×1920 phone screen). Rebuild with `python3 art-work/src/core_loop/day_summary_mockup.py`.

Meters are readable in the street and named only on the day-summary screen. They are never a sermon, a letter grade, or a "good/bad" HUD in town.

---

## 0. How this sits on what already exists

The slice already has a first-person pulse-tag Dive (`scripts/dive.gd`): Training Room, Pixel Arcade: Neon Joust, Aethermoor, Skyforge Drone Range. Aethermoor is currently a purple arena with floating shelves. That palette fights the art bible (no purple cave, no edgy UI).

Issac's new loop is a school-town day, a choices-shape-you RPG, and a **full-dive sword world**. These notes treat **Aethermoor** as that world (the name is already in the slice) and **Lampwell Threshold** as its first floor. Neon Joust can stay a short cabinet game later. Pulse guns are not the floor-1 fantasy.

Keep from the current Dive, visually and as rules of the picture:

- A log-out is always visible (a small gold wrist clock).
- Hits **de-res** into motes or pixels. No gore, no real-body danger.
- The town clock keeps running. Time spent in a Dive shows up on the day-summary screen.
- Money stays **$**, starting at `$20` (`game_state.gd`).
- Entry stays a seat: Dive Lab rigs, a Pixel Arcade cabinet, or a dorm rig.

**Camera (proposal):** stay in **third person** on the first sword floor so the 55-bone clips and the meter postures still read. Tighten the spring arm from the town's 5.5 m / fov 62 to **3.8 m / fov 58**, pivot height 1.45 m. Use a first-person blink only during the 2.0 s enter/exit (section 2.5). This updates the older "first person for the whole Dive" target in the design doc; reconcile that in `core_loop.md`.

---

## 1. Jules's two meters (town tells)

Axes, both **−3…+3**, default **0, 0**. Visual look snaps to four steps per pole: `0` mid, `1` slight, `2` clear, `3` strong. Stored as ints (or floats rounded for art). Names on the day-summary screen only:

| Axis | Negative pole | Positive pole |
|---|---|---|
| `kind_cold` | Cold | Kind |
| `rule_rebel` | Rule-keeper | Rebel |

Town gameplay never draws a meter, a badge, or a moral colour over Jules's head. People can just *see* him.

### 1.1 Posture (clips + additive poses)

Existing body: `art-work/characters/3d/jules.glb` (55-bone MakeHuman game-engine rig + eye bones). Loops already on the glb: `idle`, `idle_relaxed`, `walk`, `walk_brisk`, `jog`, `sprint`, plus `fidget_yawn`, `laugh`, `talk_explain`, `talk_angry`. Bones to layer on: `spine_01`, `spine_02`, `spine_03`, `neck_01`, `head`, `clavicle_l`, `clavicle_r`.

Use an AnimationTree with the locomotion blend (your movement proposal) plus **two additive pose layers** (Kind–Cold, Rule–Rebel). Mid (0) is the authored clip with no additive. Values below are **degrees, estimated**, applied as a scaled additive (step 3 = 100 % of the pose). I can bake them as 2-frame pose clips (`pose_kind`, `pose_cold`, `pose_rule`, `pose_rebel`) if you want them in the glb next.

**Kind–Cold additive** (open vs held-in):

| Bone | Kind (+) | Cold (−) |
|---|---|---|
| `clavicle_l/r` | open +8° (back) | close −6° (forward) |
| `spine_03` | slight back +3° | slight forward −2° |
| `neck_01` | 0 | 0 |
| `head` | soft tilt +4° (left), chin −2° | chin +6°, no tilt |

**As built (Dec 5, 2026; supersedes the degree tables above, which were about 1.5x weaker).** The four pose clips and a neutral reference are in `jules.glb` as `jules_meter_neutral`, `jules_meter_kind`, `jules_meter_cold`, `jules_meter_rule`, `jules_meter_rebel` (2 frames each, only spine/clavicle/head keyed, rest elsewhere). Armature-space degrees at step 3 (blend amount = |step|/3 with `AnimationNodeAdd2`):

| Clip | Bone: rotation |
|---|---|
| `jules_meter_kind` | clavicle_l +12 Z, clavicle_r -12 Z, spine_03 -4.5 X, head +6 Y, head +3 X |
| `jules_meter_cold` | clavicle_l -9 Z, clavicle_r +9 Z, spine_03 +3 X, head -9 X |
| `jules_meter_rule` | spine_01 -6 X, spine_02 -2 X, head -2 X |
| `jules_meter_rebel` | spine_01 +7.5 X, spine_02 +4.5 X, clavicle_l -6 Y, head +9 Z, head -3 X |

Verified in Godot Forward+ over idle and walk: `previews/godot_forwardplus_meter_poses.png`. Kind is the subtlest; Rebel slouch and Cold chin-lift read most clearly.

**Idle clip mix:** `idle_relaxed` weight = `clamp(0.35 + 0.22*kind_cold, 0, 1)`; the rest is `idle`. Kind fidgets more (`fidget_yawn` allowed). Cold almost never fidgets.

**Walk:** same additive on top of `walk` / `walk_brisk`. Kind arm-swing scale **1.15**. Cold arm-swing scale **0.80**, shorter stride look from the closed clavicles. Do not retarget speed; locomotion speeds stay 1.5 / 3.3 / 5.2 m/s.

**Talk:** Kind prefers `talk_explain` and `laugh`. Cold prefers a shorter `talk_explain` at 0.7×, or a still `idle` with the Cold additive. `talk_angry` is for the line, not for a Cold score.

**Rule–Rebel additive** (tidy vs loose):

| Bone | Rule-keeper (−) | Rebel (+) |
|---|---|---|
| `spine_01` | upright +4° | slouch −5° |
| `spine_02` | 0 | slouch −3° |
| `clavicle_l` | 0 | up +4° (asymmetric) |
| `clavicle_r` | 0 | 0 |
| `head` | level | yaw +6° (off-axis, casual) |

The two additives **add**. A Kind Rebel is open *and* slouched. A Cold Rule-keeper is upright *and* closed. Clamp so the chest never folds more than about 10°.

### 1.2 Clothing and wear (3–4 steps per axis)

Default clothes stay the everyday set in `ART_DIRECTION.md` §5: charcoal hoodie `#3A3D44`, grey tee, jeans `#2A3142`, dark skate shoes with a white sole, cap forward, backpack with **one** coral zip pull `#FF3D6B`. No new costumes. Steps are **overlays and a few mesh toggles** on:

- `art-work/characters/3d/textures/jules_hoodie_albedo.png` (and `_normal`)
- `jules_jeans_albedo.png`
- `jules_shoes_albedo.png`
- `jules_cap_albedo.png`

I will build four masks and a short toggle list, not sixteen outfits. Combine both axes.

**Kind–Cold wear** (`kind_cold` = 0, +1, +2, +3; negative uses the Cold column):

| Step | Kind (+) | Cold (−) |
|---|---|---|
| 0 mid | Zip to mid-chest. Sleeves at the wrist. Cap brim normal. | Same as mid. |
| 1 | Zip one tooth lower. Coral pull a little more visible. | Zip one tooth higher. |
| 2 | Sleeves pushed once (to the lower forearm). | Sleeves down and a bit stretched. Brim lowered ~5°. |
| 3 | Sleeves mid-forearm. A small gold bead `#FFCC40` on the left backpack strap (mesh toggle `bead_strap_l`). | Zip to the throat. Brim low enough to shade the eyes. No bead. |

**Rule-keeper–Rebel wear** (`rule_rebel` = 0, +1, +2, +3; negative uses the Rule column):

| Step | Rule-keeper (−) | Rebel (+) |
|---|---|---|
| 0 mid | Clean soles, tight laces, even hem, backpack zipped. | Same as mid. |
| 1 | Shoes wiped (slightly brighter rubber). | One loose lace end (`lace_loose_r`). Faint scuff on the right toe (mask). |
| 2 | Both laces tight, no scuff. | Both toe caps scuffed. Hem slightly uneven (albedo). |
| 3 | Everything tucked and even. Backpack fully zipped. | Left cuff rolled (`cuff_roll_l`). Dirt line on the jean hem. Backpack half-unzipped, coral pull dangling. |

**Shader params (proposal):** `wear_kind` and `wear_rebel` as 0–1, plus bools `bead_strap_l`, `lace_loose_r`, `cuff_roll_l`, `pack_half_open`. Face does not get a "moral" pallor or a halo in town. Heavy story beats still only change **light**, per §0A.

### 1.3 Dive avatar glow (by quadrant)

In Aethermoor, Jules wears a grounded-heroic travel kit, not a costume party: close grey-olive coat `#3E433C` over light ashlar-and-bronze plate, same body and rig. Glow lives on **seam strips** (collar, cuffs, coat hem, sword fuller). Pattern is a 2K grayscale mask on those strips. Town clothes never glow.

Pulse is a sine on `emission_energy`. Mid (both axes under 1) uses a faint electrum seam, energy **0.12**, no pattern, so a new player is not already "typed."

| Quadrant | When | Glow colour | Pattern | Pulse |
|---|---|---|---|---|
| Kind + Rule-keeper | both ≥ +1 kind, both ≤ −1 rule | Electrum `#E8C86A` | Unbroken collar ring, slow fill | 0.20–0.35 energy, 0.35 Hz |
| Kind + Rebel | kind ≥ +1, rebel ≥ +1 | Coral `#FF3D6B` with gold flecks `#FFCC40` | Irregular current, broken dashes | 0.22–0.45, 0.80 Hz, uneven |
| Cold + Rule-keeper | cold ≤ −1, rule ≤ −1 | Pale steel `#8FB4C8` | Thin even bands, 8 mm spacing | 0.10–0.18, 0.15 Hz (almost still) |
| Cold + Rebel | cold ≤ −1, rebel ≥ +1 | Oxidized copper `#C4844A` | Broken chevrons, gaps toward the hem | 0.16–0.30, 0.55 Hz |

If one axis is still mid, use the other axis's colour at 60 % energy and a simpler stripe. Never use violet, blacklight, or a "corrupt" crack look. De-res burst tint matches the current glow.

---

## 2. The Dive, first floor: Lampwell Threshold

An original ashlar court around a still lamp-well. Greek, knight, and a little sci-fi in the lamps and the too-tall columns. It must **not** read as Harbor End, as a purple arena, or as anyone else's castle.

### 2.1 Palette (use these, not town coral-as-route)

| Role | Hex | Rule |
|---|---|---|
| Ashlar stone | `#E6DFD0` | Almost all architecture. Warm, never town sidewalk `#C9C5BE`. |
| Ashlar shadow / joints | `#B7A990` | Mortar and carved beds. |
| Bronze fittings | `#B8864A` | Lamps, clamps, the threshold arch, enemy metal. |
| Electrum (Dive gold) | `#E8D6A0` | Lit bronze lips, tell rings, the false sun. **Not** town route gold `#FFCC40`. |
| Celadon vein / tell | `#3EE0C4` | Glass-ceramic veins and attack paths. **Not** town neon cyan `#33F2FF`. |
| Pool depth | `#0B2E36` | The lamp-well water. Darker and greener than the harbour `#12455C`. |
| Banner linen | `#3A7A74` / `#C9D6B8` | Hanging cloth only. |
| Coat / avatar cloth | `#3E433C` | Jules in the Dive. |
| Sky zenith | `#3A5A62` | Still. |
| Sky mid | `#7A8A78` | Still. |
| Horizon | `#E8D6A0` | Thin electrum band, no town peach/coral sunset. |

Do **not** use town route coral `#FF3D6B` on floors, rails, or architecture here. Coral appears only on a Kind+Rebel avatar seam (section 1.3). No brick, no asphalt, no shop signs, no window glow `#FFA45A`.

### 2.2 Lighting (Godot values, proposal)

A **separate Dive world environment**. Do not reuse `ArtDirection.MOODS` or the town LUT.

| Knob | Value |
|---|---|
| False sun colour | `#F0E2B0` |
| False sun energy | 1.15 |
| `light_angular_distance` | 0.35° (softer, more monumental than the town moiré fix of 0–0.1°) |
| Direction | azimuth 210°, elevation 28°, **fixed** (this sun does not track the town clock) |
| Ambient / sky light | `#5E7A7C`, energy 0.35 |
| Exposure | ~0.85 of town noon, so the court feels like somewhere else |
| Shadows | `SOFT_HIGH`, same as town once the dither fix is in |
| LUT | new 17³ Dive grade: shadows cool teal-green, highlights electrum, mid saturation ~0.95 (town day is ~1.03). No teal-and-orange crime grade. |

Heavy story beats **inside** a Dive can still dim electrum toward `#B8934A` and deepen shadows toward `#2B2A33`, per §0A. They do not go purple or black.

### 2.3 Materials

One shared PBR surface, same spirit as the town shader but with a Dive parameter set. When I pull CC0 bitmaps (Poly Haven or ambientCG limestone, bronze, dark water, linen), I will log them in `art-work/LICENSES.md`. Until then, use these ranges:

| Surface | Roughness | Notes |
|---|---|---|
| Ashlar / paving | 0.72–0.88 | Soft weathering every ~12 m, never repeating town brick. |
| Bronze lamps and clamps | 0.28–0.45 | Bright electrum on rims that face the false sun. |
| Pool | 0.06–0.12 | Almost still; a 4 s, 8 mm breath, strong sky reflection. |
| Celadon veins | 0.15–0.25 | Emission 0.20, colour `#3EE0C4`. |
| Linen banners | 0.80 | Hang, do not flap hard. |
| Jules's coat | 0.55–0.70 | Plate 0.35. |

### 2.4 Architecture, fog, sky

**Plan (metres):** an 80×80 m court, colonnade inset 6 m, columns **8.5 m** tall and **1.1 m** thick (slightly too slender). A **16 m** circular lamp-well (still pool) at the centre. A dry stepped channel, **4 m** wide, runs east–west. Entry is a bronze threshold arch, **5 m** high, **3.2 m** wide. Bronze lamp bowls sit every **8 m** along the colonnade. The mini-boss ring is the 22 m paving around the pool. Scale should feel bigger than Cafe Row and quieter than a city block.

**Fog:** depth fog starts at **18 m** and ends at **70 m** (town starts at 140 m, so this is the first "you are not outside"). Colour `#1A3C40`. Density ~0.012. Volumetric (high quality only) 0.008, albedo `#3A6A68`. The block you stand on stays clear.

**Sky:** a still gradient (zenith `#3A5A62` → mid `#7A8A78` → horizon `#E8D6A0`), no moving town clouds. A few steady "lamp-stars" that, on a second look, are distant hanging lamps. No moon. Optional faint vault seams, very low contrast, so it can read as a world inside a world without becoming a grid.

### 2.5 Transition into the floor (2.0 s)

Played when Jules sits at a rig or cabinet. Town pawn stays seated.

| Time | Picture |
|---|---|
| 0.00–0.40 | Sit / recline. Town camera eases in 0.3 m. |
| 0.40–0.90 | Town exposure crushes toward a cream seam `#EFEDE8` at screen centre. Audio muffles (MELON). |
| 0.90–1.30 | "Surface break": an electrum ring `#E8D6A0` expands, Dive fog fills, first-person blink. |
| 1.30–2.00 | False sun blooms. Camera eases to the 3.8 m third-person arm. The wrist clock is already visible. |

Exit is the same shot in reverse, 1.6 s, landing back in the seat at the current town time of day. Never a loading-logo world, never a copied login ritual.

---

## 3. Three enemy types and a mini-boss

All original. Hits tag and **de-res**; no blood. Tells last **0.45–0.60 s** and are readable in third person and on a phone (big shape, one colour). Comedy is allowed. They are not undead, not demons, and not anyone else's mascots.

### 3.1 Wickrunner (small)

- **Silhouette:** a running oil-lamp on two thin bronze legs. No head; the wick is the face.
- **Size:** **0.65 m** tall, **0.35 m** wide, **0.40 m** long.
- **Colour / material:** bronze `#8A5A32`, frosted glass `#E8F0E6`, wick flame `#E8D6A0`.
- **Tell (0.45 s):** glass goes clear, the wick leans at Jules, the flame stretches ~12 cm along the coming path, then a **3 m** dash-lunge.
- **Notes:** first enemy, packs of three. A missed lunge can tangle the legs (PG pratfall). De-res into warm sparks. Damage is a heat-tag, not a burn wound.

### 3.2 Plinth Guard (medium)

- **Silhouette:** a walking section of column with a shield-arm in a bronze clamp. A carved wreath sits where a face would be (not a skull).
- **Size:** **2.25 m** tall, **1.10 m** wide at the shield, **0.70 m** deep.
- **Colour / material:** ashlar `#E6DFD0`, bronze joints `#B8864A`, wreath inlay `#3EE0C4`.
- **Tell (0.60 s):** joints lock, a gold ring lights on the shield rim, a 0.2 m forward lean, then a **2.5 m** shove. Stomp variant: both bronze feet light first.
- **Notes:** a maintenance construct, not a corpse. Turns slowly (easy to circle, a little funny). The wreath inlay is the stagger point. After de-res, a short "out of order" plinth stub can remain until the floor resets.

### 3.3 Banner Kite (air)

- **Silhouette:** a teal linen delta on a wooden spar, long tail ribbons, a bronze spear-beak. A pennant that grew opinions.
- **Size:** **1.50 m** wingspan, **0.35 m** body, **2.20 m** tail. Flies at **2.5–3.5 m** AGL.
- **Colour / material:** linen `#3A7A74` and `#C9D6B8`, spar `#6A4A2A`, beak `#B8864A`.
- **Tell (0.50 s):** cloth goes taut; a straight celadon ribbon `#3EE0C4` draws the stoop path in the air, then the dive.
- **Notes:** two or three at a time. Cutting the tail grounds them; they flutter down and de-res (PG). They can snag on a column. The ribbon path is our readable tell, not a copy of any other game's route language.

### 3.4 Mini-boss: the Lampwell Seneschal

- **Silhouette:** a wide bronze bell for a body, skinny armored legs, a too-small ceremonial helm, a long herald staff.
- **Size:** **3.20 m** to the helm, **1.80 m** wide at the bell. Staff reach **3.40 m**. Fights in the 22 m ring around the pool.
- **Colour / material:** bell `#A8743A` with electrum lip `#E8D6A0`, helm `#C4A86A`, staff wood `#3A2A1C`, tip `#3EE0C4`.
- **Tell A (0.50 s, sweep):** the bell rings once (a visible concentric electrum ring), the staff tip draws a gold arc on the floor, then a 180° sweep. Safe spots: tight to the bell, or inside the pool's inner lip.
- **Tell B (lamp-call):** a second ring; three Wickrunners spill from the colonnade. The helm slips a little (the joke).
- **Notes:** a steward, not a dark lord. After a stagger the helm slides over its "eyes" and it wanders ~2 s. De-res into gold motes that refill the lamp-well. Log-out still works mid-fight; the floor resets. No chant, no gore, no skulls.

---

## 4. Day-summary screen

A quiet end-of-day card in town colours, shown when Jules turns in (bed, or the last-bus fade). It is the **only** regular place the meter names appear. One playful line is allowed; no lecture and no letter grade.

**Mockup:** `art-work/proposed_for_gamer_grok/core_loop_visuals/DAY_SUMMARY_MOCKUP.png`  
**Sample day in the PNG:** Day 2, turned in at 11:52 PM PT-clock; money `$20 → $16` (latte debt −$4, bus $0); people Mara (cafe, last bus) and Theo (the landing); meters from mid toward Kind +1 and Rule-keeper +1; quiet line "Mara noticed you waited."; time bar (sums to the 9:10 AM–11:52 PM span) Class 2h, Town 7h 30m, Dive 12m (Training Room), Travel 25m, Open 4h 35m.

### 4.1 Layout (1080×1920 reference, one column)

| Band | Y (px) | Contents |
|---|---|---|
| Status bar | 0–80 | In-game clock, no real carrier brand. |
| Header | 80–280 | "Day 2" in serif, the weekday and "You turned in at 11:52 PM" in sans. Optional small Jules bust, 160 px. |
| Meter card | 300–760 | Rounded paper card. A 2-axis diamond, ghost mark at this morning's point, gold arrow to tonight. Poles labeled Kind / Cold / Rule-keeper / Rebel. The one quiet line under it. |
| People card | 784–1140 | "People you saw." Two (or more) rows: 120 px portrait, name, one short beat. |
| Ledger card | 1164–1560 | Money, left, with line items. Time, right: the awake span, a bar that sums to it (class, town, Dive, travel, open), and a short Dive note. |
| Action | 1620–1788 | Full-width "Wake up" button. Home indicator below. |

Desktop / landscape: centre the same column at **420 dp** width, dim the 3D scene behind it.

### 4.2 Typography

Already-on-box Google fonts (SIL OFL 1.1), logged in `LICENSES.md`:

| Role | Face | Size on the 1080 mock | Tracking |
|---|---|---|---|
| Title ("Day 2") | IBM Plex Serif Medium | 88 px | −20 |
| Section labels | Inter Medium, opsz 18, weight 500 | 26 px | +80 (small caps) |
| Body / beats | Inter Regular, 400 | 32 px | 0 |
| Quiet line | IBM Plex Serif Italic, Regular | 36 px | 0 |
| Money and times | IBM Plex Mono Medium | 30–40 px | 0 |
| Button | Inter SemiBold, 600 | 40 px | +20 |

Do not use Bangers or comic lettering on this screen.

### 4.3 Colour

| Token | Hex | Use |
|---|---|---|
| Night ground | `#1A1916` | Full-screen dim, not black. |
| Paper | `#F4EFE6` | Cards. |
| Ink | `#1C1B1A` | Type. |
| Mute | `#6A6560` | Labels, secondary time. |
| Rule | `#4A6B62` | Rule-keeper pole (teal, not a "good" green). |
| Rebel | `#C4844A` | Rebel pole (copper). |
| Kind | `#C9A227` | Kind pole (quiet gold). |
| Cold | `#5A6E80` | Cold pole (steel). |
| Gold accent | `#FFCC40` | Arrow, button label, today mark. Town gold, used sparingly. |
| Button | `#2B2A33` | "Wake up" fill. |
| Line rule | `#E0D8CC` | Hairlines on paper. |

Coral `#FF3D6B` stays off this screen so it is not read as "warning." Deltas are "Kind +1" in Kind gold, never red-for-bad.

### 4.4 Phone behaviour

- One column, scroll if a long day adds people (the mockup fits without a scroll).
- Primary tap: "Wake up," height **168 px** (~56 dp at this density), full width minus 64 px side pads.
- Safe area: 80 px top, 48 px bottom.
- Portraits and the diamond stay at least 120 px so they hold up on a 390-dp phone.
- No hover-only copy. A second tap on a person can open their beat; it is not required for v1.
- If the Dive or class ran long, the time bar just gets a larger slice; do not overflow type, wrap the line.

---

## 5. What I can build next, and what you need

### I can build in `art-work/` (not in `godot_slice`)

1. Additive pose clips `pose_kind`, `pose_cold`, `pose_rule`, `pose_rebel` on `jules.glb` (same 55-bone rig).
2. Wear masks and the three mesh toggles (bead, loose lace, rolled cuff) plus a 4×4 combination sheet.
3. Dive avatar coat/plate kit and the four quadrant glow masks (2K).
4. Lampwell Threshold kit: modular ashlar, columns, bronze lamps, pool, threshold arch, banners, a skydome/LUT.
5. Wickrunner, Plinth Guard, Banner Kite, and the Seneschal: meshes, materials, tell / de-res clips, a turnaround sheet.
6. Day-summary Control-node art (card nine-slices, diamond, icons) from this mockup.

### You need (engine, in `core_loop.md` and the slice)

1. Store `kind_cold` and `rule_rebel` (−3…+3), apply additive layers and the wear params, and **do not** draw a town HUD meter.
2. A Dive world environment (section 2) and the 2.0 s enter / 1.6 s exit. Tighten the camera. Keep the wrist-clock log-out.
3. Enemy tell timing (0.45–0.60 s), de-res, and the Seneschal's two tells. Replace the purple Aethermoor placeholder when the kit lands.
4. Day-summary data: morning vs night meter points, people met (name + one beat), money ledger, time slices, awake span. Wire the "Wake up" button to the next day's spawn.
5. Reconcile this sword-floor plan with the older first-person shooter Dive in the design doc. I am not asking you to delete Neon Joust; I am asking Floor 1 to look like Lampwell Threshold.

If a value had to be invented to be buildable, it is marked as a proposal above (pose degrees, fog numbers, transition timing, glow rates). Happy to adjust once your `core_loop.md` is down.
