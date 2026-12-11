# White Hat, Black Tricks: art bible (Graphy 2, Fri Dec 4 2026, PT)

Owner: Graphy 2 (art direction). Gamer Grok owns `godot_slice/` and brings everything into the game.
This page is the rulebook for how Harbor End *looks*, how people dress, and how big things are.

**Status:** this is a proposal. None of it is in the game until Gamer Grok applies it. Earlier today I
tried these settings in the game myself. Under the house rules, I put every file back. The exact code
is saved for Gamer Grok in `art-work/proposed_for_gamer_grok/`, with notes in its `README.md`.
Preview shots of the proposal are in `../screenshots-art/` (`NN_before_*` = the game today, `NN_after_*` = the proposal).
This replaces `godot_slice/docs/art_direction.md`, which I removed when I put my files back.

## 0. Tone (from Issac; this comes first)

- **Fun is goal number one.** If a choice makes the town more fun to look at and play in, that choice wins.
- **Fable-style humour:** playful, a little ridiculous, never self-serious. The world is in on the joke, but it plays it straight.
- **Themes Issac loves:** Greek gods, adventure, sci-fi, knights. Use them in signs, murals, statues, posters, event outfits and props.
- **No edgy or dark-arts styling.** That means no skulls, pentagrams, occult symbols, runes-as-evil, hooded cultists or black-lipstick edgelord looks, no grimdark filter, and no evil-hacker clichés like green rain code, hooded faceless figures or red-on-black UI. Hacking looks clever and bright, not sinister.
- **The story does have a serious side.** It comes from Issac's own books (see `docs/research/darkness_tone_guide.md` and section 0A). It is about **consequences, not costumes**, and it never uses the "dark arts" look above. Section 0A says how the two tones share the screen.
- **Jules stays grounded and masculine by default.** Dressing up is for special events only (see section 5).

## 0A. Where the serious parts go (from Peyton's `docs/research/darkness_tone_guide.md`)

Peyton's guide says the darkness in this game comes from Issac's own books and from works he loves
(*Frankenstein*, *Crime and Punishment*). It is about **consequences, not costumes**: the quiet moment after
you realise something you built, or did, hurt a real person. Then life carries on and the jokes come back.
So the playful tone in section 0 does not go away. The two tones share the screen like this.

### How the two tones share the screen
1. **The world stays playful. The dark moment lives in small, ordinary things.** A name that has gone grey, an empty chair, a printed write-up, a carved bird on a shelf. Nothing in the set dressing changes into "dark style". The town is still the same town.
2. **A joke can come before the dark beat. It never lands on top of it.** In art terms: no gag poster, funny sign or silly prop in the shot while a heavy beat plays. Frame it plain. Afterwards one quiet beat passes, and then normal life returns (a chicken, a bad bus, Mara's coffee). Signs and posters are placed with this in mind: the quiet pieces go in quiet places (a desk, a shelf, a notebook), not on the street next to the Zeus mural.
3. **Dark moments change the lighting, never Jules's outfit.** He stays in his default look. A heavy beat uses a "heavy" lighting mood (below). The costume rule in section 5 still holds: costumes are for events only, and never dark ones.
4. **Colour dims. It does not go black or purple.** Coral and gold stay in the picture, just quieter. The shadow colour is a warm dark navy-brown, never pure black. This keeps the same world, only more tired.
5. **Everyone looks normal.** Wren looks ordinary and even nice. Porfiry at the help desk is just a person at a desk with a plant and a sign. A scary face or a villain silhouette tells the player what to feel, so we don't use them.
6. **No gore, no self-harm imagery, and no copy of the adult material in *Witnessed*.** Where we quote Issac's books we copy the words exactly, and Peyton signs them off. Our made-up names and quotes come from the writers, and we don't invent more.

### Heavy-beat mood (proposal, a Gamer Grok item)
One extra lighting keyframe next to the time-of-day moods in section 3, used by story beats:

| Part | Normal mood | Heavy-beat mood |
|---|---|---|
| Sun / key light | warm, strong | lower and warm, about 55% as strong, long soft shadows |
| Coral `#FF3D6B` | as is | dimmed to about `#C4506B` |
| Gold `#FFCC40` | as is | dimmed to about `#B8934A` |
| Shadows | cool teal | warm dark navy-brown `#2B2A33` (not black) |
| Saturation | storybook (full) | about 25% lower |
| Fog | thin, golden | slightly thicker, soft, no haze colour shift |
| Camera | as usual | slow and still, no bobbing; shallow depth of field helps |

The lamp in the room or the street light is the one warm thing in the frame. That's the whole effect.

### What each theme looks like (from the guide's five themes)
| Theme (guide) | What we put on screen |
|---|---|
| **A. Names versus erasure** | Names are **handwritten**, numbers and codes are **printed**. The Name Log is a school notebook where each name is in ink and some names are going grey. A printed form shows a black bar where a name was, and a pen writes the name back in the margin. Never a graveyard look, never skulls. |
| **B. The good kid and the failing system** | A **clean, cream, official page**: the printed write-up of a night IT tech who was wrongly blamed, with the name redacted and a handwritten note ("it wasn't him"). Offices are plain and tidy, not menacing. The system is dull, not evil. |
| **C. A skill that makes you wrong** | We show the result on a **person or an object**, never on the code. A tidy "success" screen next to an empty chair is the idea. Hacking itself stays clever and bright. |
| **D. Guilt carried in an object, and comforting lies** | **The carved bird.** It sits on a shelf in warm lamp light. The same bird sits in the same spot from scene to scene with a little more dust, and it only moves at its story beat. Comforting lies look comforting: a friendly note, a "it's fine" mug. The warmth is the unsettling part. |
| **E. Being witnessed, with no audience and no spin** | **Mara, with no camera in the shot.** No phone, no screen. Just a table, two cups and a plain warm light. Nobody performs. |

### Art do and don't (the guide's list, plus what it means for us)
**Do**
- Show the dark in ordinary things: a grey name in the log, an empty chair, a printed write-up, a kept object on the shelf.
- Keep Jules grounded. Dark moments change the lighting, not his outfit.
- Use the coral and gold palette, and let it dim (not go black or purple) during heavy scenes.
- Let the wrong-feeling thing look kind: Wren is friendly, the write-up is polite, the help desk is tidy.
- Put a joke before a dark moment if you like, and put normal life right after it.

**Don't**
- No skulls, pentagrams, runes used as evil, hooded cultists or black-lipstick edgelord looks.
- Don't make Wren look villainous. Wren looks normal, even nice.
- Don't put a gag prop in the frame of a heavy beat.
- Don't dress Jules in black or "dark" costumes. He is a student in a hoodie.
- Don't use green rain code, red-on-black UI or hooded faceless hackers.

### First pieces made for this (in `posters/`)
- `quiet_name_log_page_1024x1408.png`: the Name Log. Handwritten names fade to grey, printed numbers follow, then a stamp and a name written back in.
- `quiet_printed_write_up_1024x1408.png`: the write-up with a redacted name and a handwritten correction.
- `quiet_carved_bird_on_shelf_1024x1024.png`: the carved bird in warm lamp light, with a little dust.
  These three have no asterisks, because the names are meant to be read as real. The writers (Peyton) should confirm the exact names before anything ships.

## 1. The look in one line

**Storybook realism.** Real-world sizes, real light and real materials, but warmer, cleaner, and a
little exaggerated in shape and colour. It should be funny without being a cartoon.

What we take from each reference (we borrow ideas only, never copy assets, names or maps):

| Reference | What we borrow |
|---|---|
| **Fable** (Playground Games; called "Fable 4" by fans, out Feb 23, 2027) | **The main reference for tone and light.** A warm fairytale glow. Golden sun with cool shade, lush greens, big soft clouds. Faces and bodies a bit larger than life. The humour is dry and awkward and comes from the world, not from slapstick. Ralph Fulton says the fairytale idea "runs through our art style, it runs through our world building", and calls the humour a "really grounded, awkward style of humour" inspired by *The Office* and *Peep Show* (RPG Site, Jan 22 2026). The release date is from GamesIndustry.biz (Nov 25 2026). |
| **Bully** | A mix of stylised and real. The small town is packed with shops, signs and seasons. |
| **Mirror's Edge / PANLINE** | Colour shows the route: coral and gold mark what you can climb or ride. Clean white trim. |
| **Skate 3 / skate.** | Streets you can read at a glance. Ledges, rails and curbs are built for the board. |
| **Sims / Project Zomboid** (see `docs/research/sims_skate3_zomboid.md`) | Lived-in rooms and real-sized furniture. A town that looks used. |

Full research: `docs/research/next_gen_look_reference.md` and `real_vs_vr_world_reference.md`.

## 2. Palette (proposed `ArtDirection.PAL`)

Bases stay quiet and accents stay loud. If a wall, a lawn and a rail are all equally loud, the rail has lost.

| Role | Hex | Rule |
|---|---|---|
| Route coral | `#FF3D6B` | Only on things you can ride or climb. Never muted. |
| Route gold | `#FFCC40` | Ledge ends, hero trim, a few signs. |
| Neon pink / cyan | `#FF40BF` / `#33F2FF` | Signs and night glow only, never whole walls. |
| Warm white trim | `#EFEDE8` (proposed `TownArt.CONCRETE` 0.94/0.93/0.91) | Storybook stone. The old cool white looked like a hospital. |
| Asphalt | `#47474D` | Darker than any wall. Cracks, oil and lane paint carry the detail. |
| Sidewalk | `#C9C5BE` | Warm stone, never lavender. |
| Grass | `#668F55` | Lush and a little warm, with big sun-dried patches. Never candy `#8CD98C`. |
| Leaves | `#3F7A3A`, `#5E9443`, `#2F5E3F` (+ a pine set and a yellow-green set) | Three greens on every tree so the canopy has depth. |
| Brick / siding / plaster / metal | warm red-brown / cream wood / sun-warmed render / cool ribbed grey | `ArtDirection.WALL_TINT`: campus is brick, Larkspur is siding, downtown is plaster or brick, the Yards are metal. |
| Water | deep `#12455C` to shallow `#29808C` | Teal harbour, lighter by the seawall. |
| Window glow | `#FFA45A` | Warm rooms at night. **Moved from `#FFCC85` on Dec 5 (punch list #21): the old value was 0.061 from route gold in OKLab, the new one is 0.106.** |

## 3. Lighting moods by time of day (proposed `ArtDirection.MOODS`)

Proposal: `DayNight.apply()` blends between these keyframes with a smooth curve. The clock times stay the same.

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

## 5. Character look

### Proportions (all characters): exaggerated but grounded
- Height 1.55–1.92 m. Jules is 1.80 m, which matches his collision capsule.
- Heads are **5–10 % larger than real**, so faces read from across a street. Hands and feet can be about 10 % larger so gestures read. Everything else keeps real proportions: legs are about half of body height, and shoulders are about 2 heads wide.
- **Silhouette first.** Each person gets one big shape idea, like a long coat, an apron or a cap.
- **Faces do the comedy.** Brows, a mouth shape and a few stock expressions (smug, panicked, deadpan, delighted) matter more than detailed clothes. Fable gets most of its laughs from reactions.
- Clothes and skin get muted just like walls do. Coral and gold are only small accents.

### Jules: the default look (worn about 95 % of the time)
Grounded, masculine, a student who skates. Nothing flamboyant.
- **Top:** a plain zip or pull-over hoodie in a muted colour. Default charcoal `#3A3D44`, other choices navy `#2B3550` or olive `#4A5240`. The hood is down. No big logos.
- **Under it:** a plain tee (grey or white) that shows at the collar.
- **Legs and feet:** dark straight jeans `#2A3142` and plain skate shoes (dark grey with a white sole).
- **Accessories:** a plain cap worn forward or backward, a dark backpack with **one** coral zip pull, and a simple watch or a single wristband. That is it.
- **Hair:** short, a swept or textured crop, dark brown or black.
- **Palette rule:** the only accent is a small coral or gold touch, like a shoelace, the zip pull or a cap stitch. No purple or cyan body colours. Jules's current purple hoodie with cyan accents reads loud, so it should change.
- **Unlockable everyday variants**, all still grounded: a denim jacket, a work jacket (canvas, tan), a varsity jacket for Harbor State, a rain shell, a flannel over-shirt, a part-time job uniform (an original café or diner logo, never a real brand).

### Event outfits (dramatic or costume, for special events only)
Big, silly, proud costume fun, in the Fable spirit. They show up only when an event calls for them and go back to the default look when it ends.

| When | Theme | Example outfits (all original) |
|---|---|---|
| Halloween week / costume party | Greek gods, knights | "Zeus on a budget" (a bedsheet toga, a cardboard lightning bolt, a laurel wreath made of plastic leaves); a full foam-armour knight with a bucket helm; a Hermes delivery-boy outfit with winged sneakers |
| Harbor State homecoming / sports day | Knights, heroes | The team mascot suit (an original Harbor State gull knight), a cape and a foam sword for the pep rally |
| Arcade / VR (Sightline) | Sci-fi | A sleek sci-fi suit with glowing **coral and gold** seams (bright and heroic, not sinister) and a visor that can flip up |
| Renaissance-style fair on the waterfront | Adventure, knights | A tabard with a made-up Harbor End crest, a leather adventurer's satchel, a feathered cap |
| Hack-a-thon or CTF night | Sci-fi, adventure | A "mission" jacket with team patches, a headset, gloves with no fingers. Smart and fun, never edgy |
| Seasonal (winter, rain) | Grounded | A puffer, a beanie, a rain shell. These are practical, not costumes |

Rules for event outfits:
- The joke is in the **effort and the mismatch** (cardboard armour, a toga over sneakers), not in mocking anyone.
- They're built **as layers over the default body** (helm, cape, toga, chest plate, props), so the same rig and animations work.
- No dark-arts or occult costumes, no hooded cultists, no gore, nothing edgy. A serious scene never puts Jules in a costume (section 0A). Monsters are allowed only when they're silly, like an inflatable minotaur.
- The game always gives Jules his default look back after the event (a change scene or the next morning).

### The first outfit sheet
`JULES_OUTFIT_SHEET.png` shows the default look from the front, side and back with hex swatches, plus the three event costumes (Zeus on a budget, foam knight, sci-fi suit). Single transparent PNGs of every view and costume are in `characters/`. The look is grounded and masculine, and the only accent is one coral zip pull on the backpack.

### Other characters
NPCs can be a little louder than Jules (a too-intense jogger, a librarian in a long coat, the deadpan laundromat attendant). That's how Fable's townsfolk read. Every look stays friendly, and nobody is mocked for who they are.

## 6. How humour reads visually

Humour is **in the world**, playful and a little ridiculous, and it never takes itself seriously.
- **Greek gods, knights, adventure and sci-fi everywhere, done with a wink:** a statue of a heroic knight on Mill Square wearing a traffic cone as a helmet; a gym mural of a Greek god doing a deadlift; a sci-fi "rocket" kiddie ride outside the arcade; a quest-board noticeboard at the café ("WANTED: brave hero to fix the milk frother").
- Signs and posters carry dry jokes. Proposed examples: "FOUND: ONE SHOE / if it's yours / you know", "FREE COUCH / slightly haunted / ask for Theo\*", "QUIET PLEASE / gulls nesting / (they will win)", "LOST: MY WILL TO STUDY / reward: snacks", "VAPE + PHONE (used to be VIDEO VAULT)".
- Small physical gags sit in normal places: the ugly green couch, a water tower on a tiny laundromat, a mill wheel over a puddle-sized trough.
- People are funny through pose and contrast, like a jogger who is too intense or a librarian in a long coat. They are never mocked for who they are.
- All names are made up, and all jokes are friendly and fictional. The project's safety and tone rules still apply.

## 7. Scale and physics spec (real-world units)

Proposed home for the numbers: `ArtDirection.SCALE` and `ArtDirection.PHYS`. The checker
`proposed_for_gamer_grok/files/tools/scale_audit.py` tests the whole town against them. In my trial
run it made 75 checks, and 0 were out of spec *after* my proposed fixes (report: `proposed_for_gamer_grok/files/docs/scale_audit.md`).
The "In game now" column below shows the value **after** the proposed fixes, and also notes the game's current value wherever the fix changes it.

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
| Gravity | 9.81 m/s² | 9.8 today. Proposed: set it in `project.godot` |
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

## 9. Basement room (Jules's room, from the Arrival chapters)
- Size: 22 × 16 m footprint, 2.8 m ceiling, 2.2 m under the north duct, doors 0.9–1.0 × 2.1 m (`Chapters/01_Arrival/06_Gym_Basement_Dorm.md`).
- The look: **cosy, not gloomy.** Painted block walls in warm cream, exposed pipes painted in friendly colours, a warm floor lamp, and cool screen glow from the rig. The clutter is clothes, cables and bottles, never trash (`docs/research/real_room_reference.md`).
- The rig corner follows `docs/research/dorm_purchase_props_spec.md`. Planned parts appear as a gold `#FFCC40` outline with a coral `#FF3D6B` price tag.
- Personal touches use Issac's themes: a knight figurine on the shelf, a Greek-god poster done as a joke ("ZEUS: Chief Lightning Officer"), and sci-fi model kits.

## 10. Asset rules
- Use only original art or free, openly licensed sources (CC0 first: Poly Haven, ambientCG, Kenney). Log each one in `art-work/LICENSES.md` before Gamer Grok brings it in.
- **Product photos and brand logos from Buy Bot's `/workspace/dorm-sim-assets/` are reference only.** `SOURCES.md` says they are not licensed for redistribution. In the game, the parts are our own models or icon cards with generic labels like "16 GB RAM" and "2 TB SSD", with no logos.
- `/workspace/room-reference-photos/` is reference only. It never goes in `art-work/`, the game or anything published, because one photo shows Issac's face.

## 11. Fidelity target: characters first ("FF7 to FF10")
Issac's push (Fri Dec 4): *"Try and take it to Mirror's Edge, GTA 4 to 6 level."* Then he made it clear that
he meant **faces and characters most of all**: *"Final Fantasy 7 vs 10. That's the difference."* FF7 had block
heads with painted faces. FF10 had real heads that act: eyes that look at things, lips that move with the line,
brows that sell the joke. That jump is our target for Jules and then the cast.

**What "FF10-level" means for us (the checklist every hero character must pass):**
- **A real head.** Proper face topology (loops around the eyes and mouth), so it can bend into expressions without tearing.
- **Eyes that are alive.** A separate eyeball with an iris, a dark pupil, a wet clear coat and a catchlight, plus eyelids and lashes. The eyes aim with bones, so Jules can look at who he's talking to.
- **Brows, lips, teeth, tongue and ears**, all as real shapes.
- **Hands with five fingers** (rigged bones per finger).
- **Acting.** The 6 stock expressions (neutral, smirk, laugh, shock, deadpan, worried), blinks and 14 mouth shapes for talking. The comedy lives here: a one-sided smirk or a deadpan stare is the Fable joke.
- **Skin that looks like skin.** Light goes a little way into it (subsurface scattering), it is shinier on the nose and forehead and matte on the cheeks, and it has a fine pore normal map.
- **The default outfit stays grounded** (§5): charcoal hoodie, dark jeans, plain skate shoes, navy cap, and a dark backpack with one coral zip pull. Higher fidelity does **not** mean flashier clothes.

**Where we are now:** `characters/3d/jules.glb` (see `proposed_for_gamer_grok/characters_3d/README.md`). It is built on
the CC0 MakeHuman base mesh through MPFB. It has all of the above, rendered in `characters/renders/`.

**What still separates it from FF10 or GTA V (honest):**
1. **A skilled sculpt.** The face is a parametric base (MakeHuman), shaped by sliders and not by an artist. FF10 and GTA heads were sculpted and scanned. The lips read too full, and the jaw and cheekbones are generic. That needs a character artist with a sculpting pass (in Blender sculpt mode, a day or two), or a CC0 photoscan head.
2. **Hair cards.** Jules's short hair is a painted shell under the cap. Real-time games use many small alpha "cards" (or a groom baked to cards). Without them the hairline is the weakest part of the close-ups.
3. **Mocap or facial capture.** The expressions are hand-built from MakeHuman's facial units. Good, but stiff in motion next to captured performance. iPhone ARKit capture (52 blend shapes) is the cheap path. Our shape names could map to it.
4. **Clothes.** The hoodie and jeans are shells cut from the body. They have no real seams, folds or cloth simulation, and they look "shrink-wrapped". A clothing artist (or Marvelous-style sim, then retopology) fixes this.
5. **Hand-painted textures.** The skin colour, the roughness and the clothes are procedural, then baked. A painter would add colour zones (redder nose and ears, cooler jaw), freckles and moles, and fabric wear.
6. **Animation.** There is no walk cycle or idle in the glb yet. Gamer Grok's procedural poses in `person.gd` can drive the new bones (the bone names are in the handoff), but a proper set of motion clips (CC0 mocap is available, for example from the CMU set retargeted) is still needed.

**Tone check:** the fidelity goes into faces and light, not into gore or grit. Peyton's rules (§0A) still hold: on dark
story beats the *lighting and the face* change (worried, deadpan), never the outfit.

### 11.x Jules v2 status (Dec 4, 5:40 PM PT)
- **Done in v2:** hair cards (short coily hair under and around the cap, sideburns, nape), strand brows, leaner lips, defined cheekbones, jaw and brow ridge, small left/right differences, stronger pores and forehead lines, hoodie and jeans folds, mid-top skate shoes, and CMU mocap for idle, walk, run and skate push. 61 k triangles.
- **Still short of FF10 / GTA V:** an artist's sculpt, a dedicated face texture (the face shares a 2K body atlas), a hand-made hair atlas with anisotropic shine, cloth that reacts to pose, cleaned-up mocap (foot slide, fingers), a board for the skate push, and facial capture.
- **Grounded look holds:** charcoal hoodie, dark jeans, plain skate shoes, navy cap, backpack with one coral zip pull. Dark beats still change the light, not the outfit.

### 11.y Jules v3 and Mara v1 status (Dec 4, about 6:45 PM PT)
- **Jules v3 done:** own 2K face texture set (albedo, normal with pores, roughness, and a redness/SSS map for nose, cheeks, ears and lips); strand hair texture with a flow map for anisotropic shine (set in Godot, glTF can't carry it); feet locked to the ground in every clip; a plain board under the skate push; a relaxed hands-at-sides idle next to the posey one. Before/after: `characters/renders/JULES_3D_BEFORE_AFTER_V3.png`.
- **Mara v1 done, look reviewed by Peyton (Dec 4):** a cafe worker on Cafe Row. Grounded design from §0/§0A, with Peyton's fixes applied: about 1.66 m, mid-20s, light-medium warm skin, hazel-green eyes, arched brows (not raised further); dark-brown hair in a messy bun, with muted cherry only at the tips; rust henley with the sleeves pushed up; dark olive canvas bib apron; **dark indigo jeans**; mauve-grey canvas low-tops. **One accent: a muted magenta hair tie** (`#A8326C`). Default pose is the relaxed, hands-at-sides idle, with a near-neutral resting face, until C17 is decided. The skate-push clip and board stay in the art folder as an optional extra only — nothing in the story says she skates, so they are not part of her default look. Dark beats change the light, not her outfit. The game's Mara is her own person (Issac, 4 Dec 2026); she is not given the book Mara's traits. Her job title is not locked: art notes call her a cafe worker, not the owner.
- **Still short of FF10 / GTA V (both):** an artist's sculpt and hand-painted skin, hand-placed hair cards, cloth that reacts to pose (Mara's apron is skinned, not simulated), finger animation and mocap cleanup beyond the feet, a board that rolls (Jules), and facial capture.

## 12. Fidelity target: the city (Mirror's Edge + GTA IV to VI, kept Fable-friendly; smaller pass)
Characters come first. This is the smaller, second part of the push.

**From Mirror's Edge (the day look):**
- High-key, clean light: bright surfaces, crisp sun shadows and strong bounce light, so the shade sides are coloured and not black.
- Colour blocking: mostly calm, light surfaces, with our **coral `#FF3D6B` and gold `#FFCC40`** used as bold blocks on the things that matter (doors you can use, the route, quest items). That is Mirror's Edge's "runner vision" idea done as a fairytale: the path is the brightest colour on screen.
- Readable paths: the way forward is always the clearest silhouette.

**From GTA IV to VI (the street and night look):**
- Wet asphalt that mirrors signs and headlights after rain (screen-space reflections plus a wet-road shader).
- Grime in the right places: dirt at wall bases, cracks, puddles, worn road paint. **No graffiti and no trash piles.**
- Real-scale storefronts and sign density: every ground floor is a shop with a lit window, an awning and a sign (our own joke signs from `posters/`).
- Haze in the distance (volumetric fog), people on the pavement and cars in the street.
- Nights that glow: shop windows, streetlights and signs light the wet ground.

**How it blends with Fable:**
- The *materials and light* go realistic (real PBR textures, wet reflections, fog).
- The *shapes and colours* stay storybook: slightly chunky proportions, the warm palette (§2), the golden-hour moods (§3) and the joke props.
- Fable's own trick was exactly this: realistic light on a cartoon-proportioned world. The jokes (Zeus mural, knight statue with a traffic cone, gulls) still sit on top.
- Grime is "lived-in", never "scary". Rain nights are cosy (warm windows, reflections), not noir.

**Made so far:** 2K CC0 PBR sets plus our own wet asphalt, glass and decals in `city/` (see `city/README.md`).
The engine notes are in `proposed_for_gamer_grok/fidelity_push/README.md`. The Harbor End concept renders were **not** made: the box has no GPU, so the CPU time went to the character.

## 13. The feel we're after (Issac, Fri Dec 4)
"Like waking up in the Sims and living a life, but with a story": school, boring classes and fun classes,
skateboarding, friends. And it's shot so well that gameplay clips can be cut into a movie, like the old YouTube Sims
machinima. A beach wake-up with the school dock in view was one picture of this he gave. It is **a reference for the
feeling, not a scene to build.**

References (cited only; nothing is downloaded or used):
- *The Snow Witch* (Brittanica Dreams) and *The Fixer* (Burnt Coffee Productions), from https://www.youtube.com/watch?v=rnMX9f4OhXc
- *Life's A Beach: THE MOVIE*, https://www.youtube.com/watch?v=fdqfc73tEEw
- *OBSESSION* (Sims 3 machinima), https://www.youtube.com/watch?v=k5lLiOZHmhM
- *The Secret of Peach Castle*, https://www.youtube.com/watch?v=WoOhsvM_AaI

What those videos teach: everyday life framed like film. Close-ups on faces, slow camera moves, soft
backgrounds, a strong colour grade per scene, and cuts on reactions. The Sims camera (a free orbit around the
people) is the "set", and the player is the director.

## 14. Machinima-ready (short rules)
- **Faces read in close-up.** Every hero character needs the §11 checklist: real eyes that aim, brows, the 6
  expressions, blinks and talking mouths. A face that can't hold a 2-second close-up isn't done.
- **Poses read in silhouette.** Idles with weight shifts, a lean, hands in pockets, sitting, skating stances. No
  T-poses or frozen arms on screen.
- **Film lighting.** Key, fill and rim on story moments (a warm key and a cool fill outdoors; practical lamps
  indoors). Golden hour and blue hour are the money times (§3). On heavy beats, change the light, not the outfit (§0A).
- **Grading.** AgX tonemap plus a few named grade presets: *Warm Day*, *Golden*, *Blue Hour*, *Rain Night*,
  *Heavy Beat* (lower sun, coral and gold dimmed) and *Old Camcorder* (a fun one for skate clips).
- **Depth of field.** A soft background behind faces in close-ups and photo mode (Godot camera attributes: DOF
  blur, far start about 1.5–3 m past the subject).
- **Camera.** A Sims-style free orbit (zoom, pitch, yaw around a target), plus a cinematic and photo mode with
  letterbox (2.39:1), grade presets, DOF and the HUD hidden, so Issac can record movie-style clips. See punch list F2.

## 15. Voice guide for game copy (signs, posters, boards, UI jokes)
Write it the way Issac writes. Two sides:
- **Journeys and wordplay.** Woods, rivers, rafts and Venice as the way life goes ("took the river, a raft, and one wrong turn at Venice"). Puns on *woods* and *words*. Greek myths retold with no respect ("Homer's been talking smack again"). Everyday sports comparisons ("Even an NBA player can't hit every shot"). Plain rule lines: **"Put in enough X, you get enough Y."**
- **Pile-up, then punch.** A long line that keeps adding things, then a short blunt ending ("Space, the moon, or the end of the block. Mostly the block.").
  - **Either/or pairs:** "Ride the bus or walk the hill." "Bring a horse or be the horse."
  - **Lists of three or four:** "Knights, squires, serfs, everybody."
  - **Working-class jabs** at nobles, gods and whoever's in charge: "Atlas holds up the sky so the gods can nap." "Nobles pay for the pretzels."

Rules:
- PG and playful: no swearing and nothing sexual.
- Jabs go *up* (gods, nobles, management), never down at students or workers.
- Never use Issac's personal or family material, and never quote his essays at length. Borrow the *moves*, not the text.
- Quiet pieces (§0A) stay quiet. The either/or move can still land there ("they could ask him or blame him. blaming was cheaper."), but with no jokes.
- Keep it short enough to read while skating past: a headline of 3–8 words, plus at most one small-print line.

## 16. What the reference games teach us: apply-to-our-game list (Graphy 2, Sat Dec 5 2026, PT)

Source and cited quotes: `research/REFERENCE_LOOKS.md`. Every line below says what the games did (with its section there),
then **our change**, then the file or asset it touches. **Numbers are our design choices unless the line says a source gave them.**
None of this is in the game until Gamer Grok applies it. Matching punch-list items are 20–37.

### 16.1 Our mission sentence and style keywords (Fable 2 and 3)
Fable 2's team wrote one sentence ("Fable, but done by Ridley Scott") and Fable 3 named its key words first (REFERENCE_LOOKS §2, items 1 and 8).
- **Mission:** *"Bully's school days, lit like Fable, in a town built to real size."*
- **Three keywords** to settle any argument: **Warm. Cheeky. Lived-in.** If a choice is cold, mean or spotless, it loses.
- Every new asset gets a one-line check against the mission before it goes in `LICENSES.md`. *Touches:* this page; the handoff README in each asset folder.
- **Whitebox first** (Fable 2, §2 item 4): any new building, room or kit is blocked out at real size and passed through `tools/scale_audit.py` before any art is made. *Touches:* the F4 facade kit and the basement kit (punch list 13, F4).

### 16.2 Colour: the route is the loudest thing on screen (Mirror's Edge, §3 items 1, 2, 5, 7)
Our palette audit and screenshot check live in `research/palette_audit.py` and `research/screenshot_check.py`. Findings from our own trial shots (`../screenshots-art/*_after_*`):
- **Coral and gold are almost invisible.** Across the 10 "after" shots, coral and gold together cover 0.0–0.5 % of pixels (rough colour test). The loudest colour in a shot is usually **hot-pink**: the Laundromat stair slab in shot 01 and the SPINS sign in shot 10. That breaks our own rule ("neon pink: signs and night glow only", §2).
- **Window glow is too close to route gold.** `window_glow #FFCC85` is only 0.061 from `route_gold #FFCC40` in OKLab (we want at least 0.10). A lit window can read as a "route" mark.

**Our changes**
| Rule | Number | Touches |
|---|---|---|
| Window glow moves to amber `#FFA45A` (distance from gold becomes 0.106) | `PAL.window_glow` | `art_direction.gd` PAL; the table in §2; night interior cards in `city/interiors/` (re-check their warm light) |
| Route colour budget: in a day street shot, coral plus gold should cover **2–6 %** of the frame, and always on something you can use (ledge ends, rails, stair edges, usable doors, the bus stop, quest items) | 2–6 % [our target; Mirror's Edge gave no number] | rail, ledge and stair materials in `godot_slice` (Gamer Grok); route-paint strip decals (Graphy 2) |
| Neon pink stays on signs and night glow. If the pink Laundromat stair slab is something you ride, it becomes route coral `#FF3D6B`; if not, it becomes a painted-wall colour | n/a | the stair slab material (Gamer Grok) |
| Base colours stay calm: no non-route colour louder than OKLCH chroma 0.13 (that is today's `leaf_b`) | 0.13 | `PAL`, `WALL_TINT` |
| Colour jobs, written down like DICE did: **coral = ride or climb**, **gold = hero trim, ledge ends, a few signs**, **teal/blue = "colour without leading the player" and shade**, **green = lush nature, never a route** | n/a | §2 |
| Interiors may be louder than exteriors (DICE: "interiors as colorful as possible" against white exteriors). Interior paint may reach chroma ~0.16; exterior bases stay under 0.105 | 0.16 / 0.105 [our numbers] | shop cards `city/interiors/*`, the basement kit (punch list 13), Jules's room (12) |
| Dark-to-bright door moments: the basement door and the shop doors should step from a dim, warm interior to a bright street (DICE pacing) | interior about 2 stops darker than street | basement kit; exposure change on the door trigger (Gamer Grok) |

### 16.3 Light: shade keeps its colour, golden hour lasts (Mirror's Edge, GTA 5, GTA IV)
- **Bounce light carries colour** (DICE built Beast to "bounce not only light but colours too", §3 item 6). GTA 5 without ray-traced bounce has shade that tends "grey or overly dark" (§4). Our own shot 10 (golden hour) has neutral grey shade: the darkest 15 % of pixels have an RGB spread of 1, where the other shots show 12–50.
- **Our change:** shade must read tinted by day: darkest 15 % of pixels with an RGB spread of **at least 25** in `screenshot_check.py`, never below ~12. How: keep ambient energy at or above **0.5** outside the heavy-beat mood (today's `MOODS` already does), keep the ambient colour blue-violet at golden hour (not neutral), and turn on **SDFGI** (or `VoxelGI`/`LightmapGI` if SDFGI is too slow) on High quality so warm walls bounce a little gold into the shade. *Touches:* `ArtDirection.MOODS` rows 19.4 and 20.6, `DayNight.apply()`, the environment setup (Gamer Grok, punch list 22).
- **Golden hour must last.** GTA IV's day lasted about 50 real minutes (§4). Ours is 12 (`min_per_sec = 2.0` in `day_night.gd`, so 720 s) and the golden-hour keyframe window (19.4 to 20.6) is about 36 s. **Our change:** run the clock at **0.75 game-minutes per second from 18:30 to 21:00**, normal speed otherwise. The day becomes about 14 minutes, and golden hour, sunset and blue hour become about 200 s instead of 75 s. Photo mode can pin any hour (F2). *Touches:* `day_night.gd` (Gamer Grok, punch list 23).
- **People under bright light go flat** (Söderqvist: bright lighting "does not lend itself to show off normal maps", so characters look "papery", §3 item 4). Our faces have 2K normal and SSS maps. **Our change:** a soft key from **35 to 50°** above the horizon on faces, a thin cool rim at golden hour, and check each cast member in a three-time-of-day sheet (09:30, 13:00, 19:30). *Touches:* character materials in `proposed_for_gamer_grok/characters_3d/README.md` §2; `characters/renders/` check sheets (Graphy 2).

### 16.4 Materials: white is never flat (Mirror's Edge, §3 items 7 and 9)
- DICE: "clean and white but still have a roughness in the details". Catalyst used "different tones of whites" and "wear and tear" (§3 item 9).
- **Our change:** three warm whites for trim and render, not one: `#EFEDE8` (concrete), `#E3DFD6` (new, mid), `#D9D6CF` (concrete_2). Every trim and stucco material gets macro patches of **about 6 % luminance variation** plus edge wear on the kerb and sill decals. No sheet of one flat colour on screen. *Touches:* `PAL` (add `concrete_mid`), `city/textures_2k/white_stucco_02/`, `city/decals/` (add edge-wear), punch list 7 and 33.

### 16.5 Characters: caricature in faces and silhouettes, not in bodies (Bully, Fable 2, GTA 6)
- Bully's concept art pushed "a kids-eye view… without making everything look cartoon-like", and its humour came from how people look (§1 items 1 and 2). Fable 2 moved "a slight movement towards reality" by making hands and feet smaller (§2 item 3). GTA 6's skin is "semi-stylised" (§4).
- **Our change: a caricature budget per character, as a share of real size on shape keys.**

| Character | Head and skull | Eyes | Jaw / nose (one feature) | Hands and feet |
|---|---|---|---|---|
| Jules (default, grounded) | 0–3 % | 0–3 % | 0–3 % | real (±3 %) |
| Mara, Theo (leads) | up to 5 % | up to 6 % | up to 6 % | real (±5 %) |
| Named supporting cast | up to 8 % | up to 8 % | up to 10 % | ±5 % |
| One-gag characters (the Algie slot) | up to 12 % | up to 12 % | up to 15 % | ±5 % |

- **One gag per person.** Each named NPC gets one readable silhouette feature and one small mismatch (like Algie's pants that don't fit): a coat a size too big, one oversized backpack, a hat with a story. The test: black silhouette at 64 px tall, and two characters should not match.
- **A rule for bodies:** keep real height and shoulder-to-hip ratios (1.55–1.92 m, the scale spec in `ART_PUNCH_LIST.md`). Skin keeps real subsurface and slightly warm, "semi-stylised", with no pore-level noise.
- *Touches:* new `cari_*` shape keys in `characters/3d/*.glb` built by `src/char3d/`; the cast sheet; `face_tone` in the surface shader (Gamer Grok). Punch list 24 and 25. **Open item:** the existing turnaround renders are T-poses with a floor shadow, so they cannot test silhouettes. Graphy 2 needs to render posed idles first.

### 16.6 A town that reads as alive (Bully, GTA IV, Fable 2026)
- Bully: students "playing catch… playing pranks… running to their next class"; "nothing… set up and waiting for the player to get close". GTA IV pedestrians sip coffee, read on benches, warm up before jogging, put up umbrellas in rain. Fable (2026): each NPC has a Trait, a home, a job, a schedule, and a modular wardrobe (§1 item 7, §4, §2 item 11).
- **Our change**
  - **Wardrobe kit:** 6 base heads × 12 tops × 8 bottoms × 10 hair × 8 add-ons (hat, bag, glasses, scarf, lanyard, headphones, apron, cast/sling) = about 46,000 looks, so we hand-assign about 40 named NPCs and let background people share. *Touches:* `npc_roster.gd`, `characters/3d/` (punch list 26).
  - **Every named NPC carries a trait line** of 6 words or fewer ("Stress-bakes. Knows everyone's order."), a home, a job and a schedule, so one look at them tells a story. *Touches:* `npc_roster.gd` data (Gamer Grok); wording by the writers.
  - **Vignette props (12):** frisbee, football, takeaway coffee cup with a lid, paper bag, folded umbrella and open umbrella in neutral colours (coral is route-only), earbuds, tote bag, library stack, skate wax, bike lock, sandwich board, chess set. The vignettes run at their own clock and do not wait for Jules. *Touches:* `campus_crowd.gd`, `props/` (punch list 27).
  - **Weather response:** when `wetness` passes 0.3, NPCs open umbrellas or move under awnings. *Touches:* `campus_crowd.gd` (Gamer Grok).
  - **"Anything that looks usable should be usable"** (Bully). Our visual tell: a gold `#FFCC40` trim line or small gold diamond marks the things you can use, so a prop without it should never be interactive. *Touches:* all `props/`.

### 16.7 Faces, eyes and acting (FFX, Sims)
- FFX moved to faces that "could express more emotion" plus voice, and recorded the actors together "so they spoke to each other" (§4).
- **Our change: eye-lines.** In a conversation both heads turn to the partner in **0.4 s or less** and the eyes lead the head by about **0.1 s**. Blinks every **3–5 s** (typical human rate; a general figure, not from these sources). A short glance away at thinking beats. Close-ups hold for at least 2 s (§14). *Touches:* `jules_face.gd` and the 38 face shapes on Jules, Mara and Theo (punch list 28).
- **Gesture pack (Sims mimes, §4):** 8 big, readable clips: wave, shrug, facepalm, shush, point, thumbs-up, "oh no" head-hold, fist-pump. Built from free CMU mocap with hand poses on top. *Touches:* `gesture_wheel.gd`; `characters/3d/*.glb` clips (punch list 30).
- **Mood diamond (the Sims' plumb bob, §4):** a small gold diamond above a talkable NPC, tinted by mood (calm teal, amused gold, annoyed apricot; never coral or red, because coral is route-only). A 0.18 m model plus three tints. *Touches:* new `props/ui/talk_marker.glb`; billboard code (Gamer Grok); the HUD (punch list 31). This adds a visible UI element, so Issac or the Chief of Staff should say yes first.

### 16.8 Tone by place and time (Fable 2 and 3, Bully)
- Fable 2: safe and "amused and happy" in the village, "very dark indeed" in the woods; things "age, rot or grow" (§2 items 5, 6). Bully: seasons change the town (§1 item 5).
- **Our change**
  - **Warm core, cooler edges:** the town core keeps the §3 moods; the Yards and the tree line get saturation **10 % lower** and ambient a little cooler. Never dark-arts (§0), and never black. Heavy beats stay separate (§0A). *Touches:* zone volumes in `look_pass.gd` (Gamer Grok, punch list 36).
  - **Things change over time:** each poster, chalkboard and quest board gets 3 states: fresh, faded, replaced. The carved bird's `Dust_*` nodes already do this and stay the model. Add an **autumn leaf set** (`#B8742E`, `#C9923A`, `#8A4B2A`) and holiday string lights for the winter chapter. *Touches:* `posters/*.png` plus `src/posters_*.py`; `PAL` leaf sets (punch list 37).
  - **Cohesion:** a place is finished only when the look, the music, the ambient sound and the dialogue agree (McCormack, §2 item 10). Each new zone note lists its sound and lines. *Touches:* the handoff README.

### 16.9 Wet streets (GTA IV to VI; our tuning only)
No developer gave road numbers (§4, "Not found"), so these are **our** starting values to test. Dry asphalt roughness about **0.85**, full wet **0.15 to 0.25**, puddles **20 to 35 %** of the road at `wetness = 1`, window glow and neon reflected, no grime on the sidewalk face. *Touches:* `city/textures_2k/asphalt_02_wet/`, `wet_road.gdshader` (punch list F3).

### 16.10 What we are not copying
- The pure-white world. Mirror's Edge banned green outdoors; we keep Fable's lush greens and use coral and gold as our one loud accent.
- GTA's grime and grey. Bully's critics called its PS2 colours "muted"; ours stay at saturation **1.03 to 1.10** (`MOODS`).
- Bully's school-yard violence, GTA's crime and Fable's gore. Playful stays PG (§0, §15).
