# White Hat, Black Tricks: art bible (v6, Fri Dec 4 2026, PT)

Owner: art direction / graphics (Grok Bot for Issac). Engine and gameplay code belong to Gamer Grok,
and design docs to Peyton. This page is the rulebook for how Harbor End *looks* and how big things are.
Numbers here are already in code: `scripts/art_direction.gd` (class `ArtDirection`).

## 1. The look in one line

**Storybook realism.** Real-world sizes, real light and real materials, but warmer, cleaner, and a
little exaggerated in shape and colour. It should be funny without being a cartoon.

What we take from each reference (we borrow ideas only, never copy assets, names or maps):

| Reference | What we borrow |
|---|---|
| **Fable** (Playground Games; called "Fable 4" by fans, out Feb 23, 2027) | A warm fairytale glow. Golden sun with cool shade, lush greens, big soft clouds. Faces and bodies a bit larger than life. The humour is dry and awkward and comes from the world, not from slapstick. Ralph Fulton says the fairytale idea "runs through our art style, it runs through our world building", and calls the humour a "really grounded, awkward style of humour" inspired by *The Office* and *Peep Show* (RPG Site, Jan 22 2026). The release date is from GamesIndustry.biz (Nov 25 2026). |
| **Bully** | A mix of stylised and real. The small town is packed with shops, signs and seasons. |
| **Mirror's Edge / PANLINE** | Colour shows the route: coral and gold mark what you can climb or ride. Clean white trim. |
| **Skate 3 / skate.** | Streets you can read at a glance. Ledges, rails and curbs are built for the board. |
| **Sims / Project Zomboid** (see `docs/research/sims_skate3_zomboid.md`) | Lived-in rooms and real-sized furniture. A town that looks used. |

Full research: `docs/research/next_gen_look_reference.md` and `real_vs_vr_world_reference.md`.

## 2. Palette (`ArtDirection.PAL`)

Bases stay quiet and accents stay loud. If a wall, a lawn and a rail are all equally loud, the rail has lost.

| Role | Hex | Rule |
|---|---|---|
| Route coral | `#FF3D6B` | Only on things you can ride or climb. Never muted. |
| Route gold | `#FFCC40` | Ledge ends, hero trim, a few signs. |
| Neon pink / cyan | `#FF40BF` / `#33F2FF` | Signs and night glow only, never whole walls. |
| Warm white trim | `#EFEDE8` (in code: `TownArt.CONCRETE` 0.94/0.93/0.91) | Storybook stone. The old cool white looked like a hospital. |
| Asphalt | `#47474D` | Darker than any wall. Cracks, oil and lane paint carry the detail. |
| Sidewalk | `#C9C5BE` | Warm stone, never lavender. |
| Grass | `#668F55` | Lush and a little warm, with big sun-dried patches. Never candy `#8CD98C`. |
| Leaves | `#3F7A3A`, `#5E9443`, `#2F5E3F` (+ a pine set and a yellow-green set) | Three greens on every tree so the canopy has depth. |
| Brick / siding / plaster / metal | warm red-brown / cream wood / sun-warmed render / cool ribbed grey | `ArtDirection.WALL_TINT`: campus is brick, Larkspur is siding, downtown is plaster or brick, the Yards are metal. |
| Water | deep `#12455C` to shallow `#29808C` | Teal harbour, lighter by the seawall. |
| Window glow | `#FFCC85` | Warm rooms at night. |

## 3. Lighting moods by time of day (`ArtDirection.MOODS`)

`DayNight.apply()` blends between these keyframes with a smooth curve. The clock times are unchanged.

| Time | Mood | Sun | Sky / haze | Grade |
|---|---|---|---|---|
| 6:00 dawn | Peach and lilac, quiet | low, warm peach, weak | peach horizon, ground mist | soft contrast |
| 7:30 morning | Fresh, slightly golden | warm white | clear blue, low haze | normal |
| 9:30 to 16:30 day | Clean, sunny, readable | warm white, strongest | **blue** sky, almost no haze near you | crisp, saturation about 1.03 |
| 19:25 golden hour | **The Fable look**: long shadows, honey light | gold | warm haze band, glowing cloud rims | most saturated |
| 20:35 sunset | Coral and apricot (matches our route colour) | apricot | pink-orange sky | warm |
| 21:40 blue hour | Indigo sky, first signs and windows on | moon | indigo | neon starts to sing |
| 23:00 to 4:30 night | Fun last-bus night, never a purple cave | small cool moon | deep blue, stars | warm windows, neon x2.8, wet streets |

On every time of day:
- **The sun follows a real arc.** It sits about 68° high at 13:00 and about 17° at 19:30, so evenings get long shadows. The moon stays at 25°.
- **Shade is cool and light is warm.** The sky gives blue fill, the sun gives warm key light. This split is most of the storybook feel.
- **Colour grade:** `ArtDirection.grade_lut()` builds a 17x17x17 lookup in code. It adds teal to the shadows and cream to the highlights, lifts dull colours more than bright ones, and lifts the darks a little so shadows keep their colour. It runs after AgX tonemapping.
- **Fog:** the depth fog starts 140 m out, so the block you stand on is never hazy. Volumetric fog (high quality only) is thin (0.0022) and scatters forward, so a low sun gives soft light shafts instead of grey milk. The haze glows a little toward the sun (`fog_sun_scatter`).
- **Sky** (`shaders/town_sky.gdshader`): big soft clouds with lit tops and shaded bellies, a silver lining toward the sun, warm rims at golden hour, and a warm haze band on the horizon. Stars appear only after blue hour.

## 4. Material rules

- Use **one shared surface shader** (`shaders/town_surface.gdshader`). Every surface gets a real texture (brick, siding, plaster, concrete, ribbed metal, asphalt, slabs, grass). Our code generates them in `tex_gen.gd`.
- **No surface is one flat colour.** The shader adds large, soft weathering patches (about 23 m apart, 14 m on lawns, and faded areas turn slightly warm). Up-facing surfaces are a touch sun-bleached and down-facing ones a touch cooler.
- Roughness: concrete and plaster 0.7–0.9, brick 0.8–0.95, painted metal 0.35–0.55, glass 0.08–0.25, asphalt 0.8–0.95 by day and about 0.4 at night (the wet look).
- Wear is placed on purpose: oil at crossings, grime at the bases of ledges and in corners, puddles at night. No trash piles and no brown filter.
- **Water** (`shaders/town_water.gdshader`): soft rolling ripples generated in the shader (no textures), deep teal, lighter in the shallows, and sky reflection at grazing angles.
- Shapes: low-poly is fine, but silhouettes must be **round and generous** (tree crowns, awnings, roofs). Avoid razor-thin or boxy-only shapes.

## 5. Characters: exaggerated but grounded

- Height 1.55–1.92 m. Jules is 1.80 m, which is the capsule size.
- Heads are **5–10 % larger than real**, so faces read from across a street. Hands and feet can be about 10 % larger so gestures read. The rest of the body keeps real proportions: legs are about half of body height, and shoulders are about 2 heads wide.
- **Silhouette first.** Each person gets one big shape idea, like a hoodie and backpack, a long coat, an apron, or twin tails.
- Clothes and skin get muted just like walls do. Coral or gold appears only as a small accent, like a lace, a pin or a stripe.
- Still to do: expressive faces (brows, mouth shapes) and idle "character" poses, like Fable's people who react to you in a dry way.

## 6. How humour reads visually

Humour is **in the world and played straight**. Nothing winks at the camera.
- Signs and posters carry dry jokes. Examples now in the game: "FOUND: ONE SHOE / if it's yours / you know", "FREE COUCH / slightly haunted / ask for Theo\*", "QUIET PLEASE / gulls nesting / (they will win)", "LOST: MY WILL TO STUDY / reward: snacks", "VAPE + PHONE (used to be VIDEO VAULT)".
- Small physical gags sit in normal places: the ugly green couch, a water tower on a tiny laundromat, a mill wheel over a puddle-sized trough.
- People are funny through pose and contrast, like a jogger who is too intense or a librarian in a long coat. They are never mocked for who they are.
- All names are made up, and all jokes are friendly and fictional. The project's safety and tone rules still apply.

## 7. Scale and physics spec (real-world units)

The numbers live in `ArtDirection.SCALE` and `ArtDirection.PHYS`. `tools/scale_audit.py` checks the
whole town against them on every `tests/run_checks.sh` run. The latest report is `docs/scale_audit.md`, with 75 checks and 0 out of spec.

| Thing | Spec | In game now |
|---|---|---|
| Player height | 1.80 m (people 1.55–1.92) | 1.80 m capsule |
| Doors | 2.03 m house, up to 2.45 m shop with frame; 0.8–1.3 m wide | shop door 2.3 x 1.25 m |
| Storey | 2.8–3.3 m homes, 3.5–5 m shops | 3.2 m town floors, 3.5 m Cafe Row flat |
| Street width | 2 lanes at 3–3.7 m, so 7–12 m (a 5.5–6 m court is fine) | 9 m streets, 6 m Larkspur Ct |
| Sidewalk / curb | 1.8–4 m / 0.10–0.18 m | 3 m / 0.16 m |
| Stairs | 0.15–0.19 m risers (target 0.17), 0.28–0.6 m treads | **fixed:** 0.17 m risers (was **0.3 m**, which is knee-high) |
| Handrails / guards | 0.86–1.1 m | 0.9 m stairs, 1.0 m seawall and pier |
| Skate rails / ledges | 0.25–0.75 m / 0.15–0.9 m | 0.4–0.6 m / 0.25–0.6 m |
| Bench seat | 0.42–0.48 m | 0.46 m |
| Street lamp | 4–9 m | 4.75 m (a pedestrian lamp) |
| Street tree | 5–12 m, canopy at least 2.4 m above the sidewalk | **fixed:** about 7.5 m with the canopy from about 2.8 m up (was 4.2 m tall with leaves at **1.3 m**, so people walked through them) |
| Car | 3.8–5.2 m long, 1.4–1.9 m tall | 4.2 x 1.8 x 1.5 m |
| Bike wheel | 0.30–0.36 m radius | 0.32 m |
| Road grade | at most 20 % | 15–16 % (College Ave, Larkspur ramps) |
| Gravity | 9.81 m/s² | set in `project.godot` |
| Walk / run | real walk is 1.3–1.5 m/s and a run is 5–7 m/s; we use **2.4 / 6.5** | **fixed:** walk was 3.6 m/s, which is a jog. It now matches the NPCs (1.8–2.4) |
| Start / stop | lean in at 14 m/s² and plant your feet at 18 m/s² | was 30, which was instant |
| Jump | about 1 m apex (kept game-sized) | 4.6 m/s, so a 1.08 m apex. When falling, gravity is x1.3, so a jump feels heavy, not floaty. Air control is 35 %. |
| Skateboard | 3.2–3.6 kg, friction 0.7, bounce 0.12 | **fixed:** 3.4 kg (was 2.0 kg) |
| Future prop masses | cone 3, chair 4.5, bin bag 6, trash can 12, bike 13, pallet 22, dumpster 300, car 1400 kg | in `ArtDirection.PHYS.masses`. The props are still static, so use these numbers when they become physics props. |

Why walking is faster than real life: the whole map is about 0.5 km across. At a true 1.4 m/s, crossing it
on foot takes 6 minutes. At 2.4 m/s it takes about 3.5 minutes, and the board and bus are faster still. That
still reads as walking next to the NPCs. Bus speed (about 14 m/s, 50 km/h) is already realistic.

## 8. Camera
- Street camera: 62° field of view at 5.5 m. Low camera: 74° at 2.4 m. Board camera: 4.6 m. All are kept. No fisheye.
- People are framed at real size, so a door is a bit taller than Jules, and a car roof comes up to his shoulder.

## 9. Asset rules
Only original or CC0 assets are allowed, and each one gets a row in `docs/art_assets_and_licenses.md` before it is committed.
For real modelled assets later, the plan is Blender plus CC0 sources (Poly Haven, Kenney, ambientCG).
