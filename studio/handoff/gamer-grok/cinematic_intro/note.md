# Cinematic intro: handoff for Gamer Grok (Graphy 2, Dec 16 2026)

Issac asked for a cinematic intro for White Hat, Black Tricks [pt74u]. This is a working Godot 4.7.2 Forward+ scene,
not a doc. I built and tested it in the scratch copy `/workspace/intro-cine` (a copy of today's `godot_slice`).
**I did not touch `godot_slice/`.**

- Scene: `files/scenes/intro_cinematic.tscn` (script `files/scripts/intro_cinematic.gd`)
- Clip: `previews/intro.mp4` (72 s, 1280x720, 30 fps, silent; software render)
- Stills: `previews/still_*.png` and `previews/contact_sheet.png`

## How to run
- Scratch copy: `godot --path /workspace/intro-cine res://scenes/intro_cinematic.tscn`
- Movie: `tools/render_intro.sh [out_dir]` (Movie Maker at 30 fps, then ffmpeg to mp4; about 10 min on the box)
- Stills at chosen times: `godot --path . res://scenes/intro_cinematic.tscn -- --stills=12.5,29,52 --stills_out=/tmp/x`
- Start partway in (for testing): `-- --start=35`
- Smoke test: `godot --headless --path . -s tools/intro_cinematic_check.gd` prints `INTRO_CHECK OK`. It checks the
  animation, the skip to 55 s, the skip to the title, and the `finished` signal.
- **Skip:** any key, click, pad button or tap. Before 55 s it jumps to the snap-back shot. Between 55 and 57.5 s it jumps
  to the title. On the title it finishes.

## Install into godot_slice (copy, nothing is overwritten)
| from files/ | to res:// |
|---|---|
| scripts/intro_cinematic.gd | scripts/ |
| scenes/intro_cinematic.tscn | scenes/ |
| shaders/intro/*.gdshader (4) | shaders/intro/ |
| assets/intro_kit/*.glb + textures/ | assets/intro_kit/ (Gull & Grind, Hookline Auto and the strait ferry from the world kit, all original) |
| data/intro/witnessed_npcs.json | data/intro/ (the NPC bible, used for the extras' looks) |
| tools/intro_cinematic_check.gd, tools/render_intro.sh | tools/ |

Then run `godot --headless --path . --import` once.

**To make it the first thing players see**, change one line in `project.godot`:
`run/main_scene="res://scenes/intro_cinematic.tscn"`. Its `next_scene` defaults to `res://scenes/intro.tscn`
(Moving Day), and Moving Day already jumps to `main.tscn` if there's a save. To use it as an overlay before a menu
instead, instance it, set `next_scene = ""` and connect `finished`; it frees itself.

Your call: whether it plays on every launch or only the first. A `seen_intro` flag in `user://settings.cfg` is
the easy version.

## How it's built
- The camera uses an **AnimationPlayer** ("intro", 72 s) with value tracks on `CamRig:position`, `CamTarget:position`,
  `CamRig/Cam:fov` and `.:sway`. Keys use eased transitions, and a hard cut is two keys 1 ms apart. The rig
  `look_at`s the target. The child `Camera3D` adds deterministic handheld sway. The AP runs in manual mode,
  advanced from `_process` so the camera never lags a frame.
- Audio cues are a **method track** calling `_cue(id)`, which emits `audio_cue(id, time)`. There are no audio files.
- People, the bus, the ferry, the gulls and the dive set are pure functions of the animation time, so Movie Maker is
  frame-exact.
- The world is the game's own: WorldBuilder, TownBuilder, BlockExtras and StreetDensity, plus DayNight paused at golden
  hour (19:06 to 19:36). The Gull & Grind and Hookline Auto world-kit buildings sit in the empty Ferry Landing lot
  (x 5..41, z 26..49), with their fronts on Shore Dr. **They exist only in the intro.** If you add them to the town
  data, delete the two `_kit(...)` lines.
- The dive world is a small set far off the map at x = 4000: a grid-floor shader, hex pillars, data bits, and a
  "HARBORNET · SECTOR 0" sign. Jules's avatar is the same hero rig with a silhouette material set as surface
  overrides (rig, bones, face shapes and clips are untouched). The camera's own Environment switches to a green
  dive environment for the shot.
- UI layers: CampusOS terminal (4), glitch screen-shader (5), letterbox, location cards, subtitles and the title (8),
  fades (9). Fonts are `SystemFont` (OS fonts), so no font files ship. That keeps it inside the original/CC0 rule.
- Cheap frames: the 3D cull mask is 0 under the cold open, and the far plane is 160 m in the dive.

## Shot list (72 s)
| # | Time | Shot | Notes |
|---|---|---|---|
| 1 | 0.0–8.0 | **CampusOS cold open.** A dark terminal types: login jules_w, "welcome, transfer student.", whoami, "open dive://harbornet". | Glitch tease at 6.9 s. A full green tear at 7.75 s cuts to shot 2 with a pale flash. |
| 2 | 8.0–21.0 | **Harbor drone.** Low over the teal water toward the seawall, with the town and mountains ahead. The ferry crosses and gulls glide past. | Letterbox eases in from 8 s. "HARBOR END" card from 11.5 to 17.2 s. |
| 3 | 21.0–35.0 | **Glide onto Shore Drive.** It drops from 17 m to 3.4 m, then dollies east past **Gull & Grind** and **Hookline Auto**. | NPCs from the bible: Sal, Enzo, Loretta, Freya, Malik and Pip walk; Juno is at the café, Mei Lin and Hank at the shop. |
| 4a | 35.0–41.0 | **Harbor State stop.** The bus brakes in on College Ave, and Jules steps off with his backpack. | "HARBOR STATE COLLEGE · fall term · week one" card from 36.5 to 41.5 s. |
| 4b | 41.0–45.5 | **Tracking Jules up the campus path.** Tomas Rivera skates through the frame. | Ruth Sandford, Walt and Priya are in the background. |
| 4c | 45.5–49.0 | **Over Mara's shoulder.** She looks up from her phone and turns to Jules. | Subtitle "MARA: ...New kid. Called it." from 46.4 to 48.6 s. |
| 5 | 49.0–55.0 | **Dive world.** A slow orbit round Jules's green-rimmed silhouette on the grid. | Glitch in and out. "dive://harbornet · link established" tag. |
| 6 | 55.0–72.0 | **Snap back.** High over College Hill, looking down across town to the harbor. | Title fades in at 57.5 s with a small glitch hit. "PRESS ANY KEY" pulses from 61 s. The scene holds here until a key. |

## Audio cue list for MELON DIABLO
Connect `audio_cue(id: String, time: float)` on the IntroCinematic node. The cues are also in `CUES` at the top of
the script.
| Time | id | Sound |
|---|---|---|
| 0.05 | amb_crt_hum | dark room, monitor hum, faint fan |
| 0.8 | ui_typing_start | mechanical keys, CampusOS typing loop |
| 5.9 | ui_typing_stop | typing ends |
| 6.3 | ui_enter_key | one hard Enter |
| 6.9 | glitch_dive_tease | digital tear, green buzz, 1 s |
| 8.0 | music_theme_start | main theme in, gentle, harbor morning |
| 8.02 | amb_harbor | waves on pilings, wind, distant gulls |
| 11.5 | ui_location_card | soft whoosh for the HARBOR END card |
| 13.5 | sfx_ferry_horn_far | ferry horn across the water |
| 16.0 | sfx_gull_close | a gull passes the camera |
| 21.0 | amb_shore_drive | street walla, café door bell, shop radio |
| 29.5 | sfx_air_wrench | Hookline Auto bay, short air-wrench burst |
| 35.0 | sfx_bus_brake | bus air brakes, hiss |
| 36.5 | ui_location_card | whoosh for the HARBOR STATE card |
| 38.6 | sfx_bus_doors | bus doors fold open |
| 42.2 | sfx_skate_rollby | urethane wheels on concrete, close pass |
| 45.6 | music_mara_sting | small playful sting as Mara looks up |
| 48.6 | glitch_dive_in | tear into the dive world |
| 49.0 | amb_dive_drone | low digital drone, data chirps |
| 54.6 | glitch_dive_out | tear back out |
| 55.0 | music_swell | theme swells back over the town |
| 57.5 | music_title_hit | title hit |
| 61.0 | ui_press_any_key | soft pulse loop for the prompt |
| on skip | ui_skip | Fired when a player skips. Cues between the skip point and 55 s do **not** fire, so on ui_skip cut ambience and start the title music. |

## Verified (box, software rendering)
- Headless run: no script errors. `tools/intro_cinematic_check.gd` prints INTRO_CHECK OK.
- Movie Maker render, Forward+ on Vulkan/lavapipe: 2161 frames, 72.03 s, 0 script errors, 22 of 23 cues logged.
  Two method keys at the same time overwrite each other, so amb_harbor now sits at 8.02 s. The first cue moved from
  0.0 to 0.05 s. The visuals are unchanged since previews/intro.mp4 was rendered.
- I installed `mesa-vulkan-drivers` on the box. Without it, Godot silently fell back to OpenGL 3, so the renders
  weren't Forward+.
- The exit log shows "ObjectDB instances / RID leaked at exit" warnings. These are **already in the game**: `main.tscn`
  prints the same kind (1164 instances) from TownBuilder. They are not new and not script errors.

## Known issues (honest)
- **The bus** is the old box bus from world_builder.gd. It looks like a toy next to the kit buildings, and it's on screen for 10 s.
- **The skater** is a procedural PersonModel standing upright on a stick-figure board. There's no push or carve clip.
  The Skate pipeline clips would fix it.
- **Mara's look** is a body turn only; there's no head or eye look-at, and her face isn't seen. In 4c, Jules is
  small in frame.
- **Skin and locomotion fix (GRA-24) isn't in the slice yet**, so Jules and Mara use the current slice materials. The
  intro uses HeroModel, so it picks up the fix automatically once you merge it.
- **Sky:** this is the current DayNight town sky. The skate-yard sky upgrade wasn't available yet (`/workspace/skate-yard` has no sky changes).
- **The final shot** is mostly rooftops and haze. The harbor reads small and the title band covers the middle. A
  better end frame would be a lower crane over Shore Dr toward the water at sunset.
- **The ferry** is a 408-tri skyline prop and looks blocky up close, so it's kept far away.
- **Extras' looks** are rough recolours from the NPC bible palettes, mapped by key name. They don't use the bible's
  silhouettes or props.
- **Fonts** are system fonts, so the title looks slightly different on Windows and Linux. A CC0 or original display
  font would lock the look.
- **Load:** it builds the whole town like main.tscn and doesn't use chunk hiding, so everything stays visible for the
  aerials. That's about 15 s on the box before frame 1. **Not measured on the GTX 1660 Ti.**
- The skate-yard handoff folder named in the brief (`studio/handoff/gamer-grok/skate_yard`) doesn't exist yet.

## What Gamer Grok needs to wire in
1. Copy `files/` as in the table, import, and run `tools/intro_cinematic_check.gd`.
2. Set `run/main_scene` to the intro (or instance it before your menu). Decide between first launch and every launch.
3. Pass any UI or menu scene you want after it as `next_scene`.
4. Have MELON DIABLO hook `audio_cue`.
5. Optional: swap the box bus for a real bus mesh, and give the skater real skate clips.
