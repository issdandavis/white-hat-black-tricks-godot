# Camera & POV: what climbing and hunting games teach us (Dec 11, 2026)

**For:** Issac's ask, "we want the POV of the character to feel smooth: over the shoulder or first person. Look up climbing and hunting games."
**Built from it:** `tools/camera_rig_godot/` (Godot 4.7 addon, demo, tests, screenshots). Handoff: `studio/handoff/gamer-grok/camera_rig/note.md`.
**Link check:** every link below was opened or curl-checked on Dec 11, 2026. Fandom wikis and Destructoid answer curl with a 403, but WebFetch or search read them the same day (marked *read via fetch*).

---

## 1. Climbing games

| Game | What the camera / HUD does | What we take |
|---|---|---|
| **Zelda: Breath of the Wild / Tears of the Kingdom** | The camera pulls far back while Link climbs, so the wall and route read at a glance; one analysis notes the pull-back is so wide that small hand-placement errors never show. The **stamina wheel** sits beside Link, only appears when it matters, has no fancy frame, and the drain shown during an action tells you what that action costs. | Climb mode pulls back (arm 4.2 → 6.2 m) and widens the view by 6°. A plain stamina ring sits beside the reticle **only while climbing** and turns red when low. |
| **Jusant** | Both hands are on the triggers. The left stick hunts for the next hold, and the camera stays on the right stick, so you look up the wall to plan a route. Stamina can be topped up by resting (L3), but each rest shrinks the bar until you're back on the ground. Sunlit walls drain stamina faster. | The camera frames *up* the wall (a pitch bias of +0.32 rad) and leans toward the next hold (`climb_focus`). The resting-but-capped stamina idea would suit the skate/parkour stamina in game design. |
| **Assassin's Creed** | The design aim was "your movements tell the camera where to go": the camera follows your route instead of making you steer it all the time. | **Auto-recentre** while climbing turns the camera to face the wall after 0.5 s with no camera input. It never fights your own steering, and reduced motion turns it off. |
| **Uncharted** | Wider-FOV spline cameras on climbs "give the player a clearer view of affordance options". Handholds are stacked so a missed jump still catches a lower ledge. Holds are colour-readable. | Wider FOV on walls, plus readable holds (warm coral, like Jules's accent) in the demo wall. Level art should stack holds and keep them on one consistent colour key. |
| **Shadow of the Colossus** | The camera always lets you steer, but drifts toward good framing (rule of thirds) and pulls wide so the colossus reads as huge. | Climb framing biases upward and outward. Big-structure climbs (water tower, clock tower) should use the same pull-back. |

Links:
- BotW stamina wheel: https://zeldawiki.wiki/wiki/Stamina_Wheel; "BotW fixed stamina" HUD analysis: https://www.youtube.com/watch?v=yGkG3VGWtls; "How Link's climbing animation works" (camera pull-back): https://www.youtube.com/watch?v=hRD1EstmSPs; climb/stamina design interview: https://www.destructoid.com/you-could-originally-regain-stamina-while-climbing-in-zelda-breath-of-the-wild-but-miyamoto-nixed-it/ *(read via fetch)*
- Jusant: https://www.gamedeveloper.com/design/unlocking-the-catharsis-of-climbing-in-meditative-puzzler-jusant; GMTK breakdown: https://gmtk.substack.com/p/this-years-most-innovative-game-is; controls: https://www.spottis.com/games/jusant-controls/
- Assassin's Creed parkour evolution (IGN, archived): https://web.archive.org/web/20180927204554/https://www.ign.com/articles/2014/09/26/the-evolution-of-assassins-creeds-parkour
- Uncharted: designer note on wide-FOV climb cameras and stacked holds: https://x.com/PopRelics/status/1047929193525211136; Kotaku climbing review: https://kotaku.com/uncharted-4s-climbing-reviewed-1775667916
- Shadow of the Colossus camera: https://www.youtube.com/watch?v=bdBMA-3Crng and https://www.youtube.com/watch?v=Bd9HoH7iZJI

## 2. Hunting games

| Game | What it does | What we take |
|---|---|---|
| **theHunter: Call of the Wild** | Running raises your **heart rate**, which widens aim wobble. **Holding your breath (Shift)** steadies the aim for a short time, then you lose it. Tracks glow cyan for the animal you're tracking and white for others (colours can be changed), with a cone pointing to the next track. Headlamp-only track highlights at night. | `Heart` (exertion → sway) and `Breath` (hold Shift while aiming: sway ×0.12, then a forced gasp with sway ×1.6 for 1.5 s) are in the rig. The breath ring sits by the reticle. For tracking clues, use a cyan/white highlight with a direction cone and let players change the colours (see §5). |
| **Red Dead Redemption 2** | The camera button cycles third-person distances and first person (hold = cinematic). First-person settings include FOV, **head-bob (full / reduced)**, auto-level, and per-context first-person options. Eagle Eye slows time and lights trails blue; you can only use it at walking speed. | The POV key cycles between over-the-shoulder and first person. Head-bob is a 0–1 slider and off with reduced motion. For "clue sense" (planned), use a timed, walking-only highlight like Eagle Eye. |
| **Way of the Hunter** | **Hunter Sense** highlights can be switched on and off one by one (blood, tracks, bodies) for immersion or accessibility. | Every highlight helper should have its own toggle and not be all-or-nothing. |
| **Monster Hunter (World / Rise / Wilds)** | Camera **distance** and **FOV** are settings (Japanese guides recommend the farthest distance to read the monster). There are separate look and aim speeds and invert options. A **Focus camera** turns you toward the target, while a lock-on **Target camera** keeps it framed. | The settings have separate look and aim sensitivity, invert X/Y, and an FOV slider. `look_at_point()` is the hook for a focus/lock-on button. |

Links:
- theHunter COTW heart rate: https://thehuntercotw.fandom.com/wiki/Heart_Rate *(read via fetch/search)*; tracks: https://thehuntercotw.fandom.com/wiki/Tracks *(read via search)*; beginner guide (breath, track colours, headlamp): https://indiefaq.com/guides/284-the-hunter-call-of-the-wild.html
- RDR2 Eagle Eye: https://reddead.fandom.com/wiki/Eagle_Eye *(read via search)*; controls (camera cycle): https://primagames.com/tips/red-dead-redemption-2-controls; first-person settings (FOV, head-bob): https://www.gamerevolution.com/guides/450339-best-way-to-play-red-dead-redemption-2 *(read via search)*
- Way of the Hunter Hunter Sense options: https://www.youtube.com/watch?v=DHEiKGm6qnY; highlight toggles thread: https://steamcommunity.com/app/1288320/discussions/0/4286935937413384722/
- Monster Hunter camera: https://www.gamesradar.com/monster-hunter-rise-lock-on-target-focus-camera/; MHW focus/target camera: https://www.youtube.com/watch?v=MqlxzyliJ88

## 3. General camera feel

- **Treat smoothing as a spring, not a lerp.** `lerp(a, b, k*delta)` feels different at 30 and 144 fps and can pop. We use Daniel Holden's exact critically damped spring with a half-life setting: it's the same at any frame rate and never overshoots from rest (tested). Changing mode mid-blend just retargets the spring, so there's no pop. https://theorangeduck.com/page/spring-roll-call
- **Collision:** a SpringArm3D sphere cast. It pulls in at once when something blocks the view and eases back out over about 0.3 s, matching the Dec 9 godot_slice rule. It respects the camera-only wall layer 5 (`CameraColliders.LAYER`). https://docs.godotengine.org/en/stable/classes/class_springarm3d.html
- **John Nesky, "50 Game Camera Mistakes" (GDC):** avoid linear stick sensitivity, provide invert, ignore accidental input (deadzone), don't let the pivot drift too far, don't use a small FOV, don't **shift FOV rapidly**, and don't shake the camera. Our sprint FOV kick (+6° max) uses a slow spring (≥0.28 s half-life), and aim zoom is the one fast FOV change. https://www.youtube.com/watch?v=C7307qRmlMI, https://www.gamedeveloper.com/design/video-50-common-game-camera-mistakes----and-how-to-fix-them
- **Shoulder swap:** standard in third-person shooters. It glides over about 0.25 s, and the offset shrinks when a wall is right beside your head, so the camera never clips.
- **Look-ahead:** the pivot leads by 0.22 s of velocity (capped at 1.2 m) on foot and doesn't lead while aiming or in first person.
- **Head-bob:** first person only, synced to footfalls (two dips per stride), and zero when standing still.
- **Stick curve:** radial deadzone, then output = input^1.8, plus a turn boost (up to ×1.5) after holding the stick at the edge for 0.25 s. The boost is off while aiming.
- **Aim sensitivity scaled to zoom:** at 2× zoom the view turns half as far per mouse count, so the reticle feels the same.

## 4. Motion sickness and accessibility

The Xbox Accessibility Guideline 117 checklist asks for: a way to turn off or scale camera shake, bob, and motion blur; adjustable FOV; adjustable look sensitivity (horizontal and vertical); the option to **disable automatic camera movement**; and **a choice of first or third person**. The rig's `CamRigSettings` covers all of these:

| Setting | Default | Notes |
|---|---|---|
| `fov` / `fov_first_person` | 65° / 72° | slider 55–95° (vertical). First person defaults wider because that helps most people who get motion sick |
| `head_bob` | 0.5 | 0 = off |
| `fov_kick` | 1.0 | 0 = off |
| `sway` | 1.0 | aim sway scale (breath-hold still works at 0) |
| `reduced_motion` | off | one switch: no bob, no FOV kick, no roll, sway ×0.35, no auto-recentre |
| `auto_recenter` | on | climb / board drift-behind |
| mouse / pad sensitivity, deadzone, curve, turn boost, aim sensitivity, invert X/Y | | all clamped on load |
| `fp_body` | on | see your own body in first person; the head is never drawn |

Links: https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/117, https://gameaccessibilityguidelines.com/avoid-vr-simulation-sickness-triggers/ (relevant to Dive sequences too), https://accessiblegames.com/accessibility-tags/camera-comfort/

## 5. Stealth readability: Bully prefects

In Bully, the **trouble meter** has about 6 levels (yellow → orange → red). Prefects, faculty, and police show a **yellow vision radius that turns red** when they spot you. At low trouble they only yell, at orange they try to bust you, and at red a grab busts you instantly. You lose them by breaking line of sight until the meter drains, or by going inside the dorm or class. https://bully.fandom.com/wiki/Trouble_Meter *(read via fetch)*, https://bully.fandom.com/wiki/Prefects *(read via search)*

What this means for the camera (the demo's `sneak_prefect` shot shows the first two points):
1. **Crouch/sneak** lowers the camera 0.55 m and shortens the arm, so cover reads as cover. Nothing else about the camera changes, which keeps the player oriented.
2. Sight cones have to read from the **default over-the-shoulder height**. That means a flat, translucent yellow fan on the ground at the prefect's eye height, not a 3D volume that only reads from above.
3. **Alert pull-back (built and tested):** the locomotion hint `"alert": 0..1` eases the arm back by 0.6 m and widens the FOV by 4° (like the climb pull-back) so you can see who's around. Reduced motion turns it off. The game decides when to send it, e.g. a prefect within about 15 m × trouble meter above zero.
4. Don't auto-turn the camera toward a prefect (Nesky: "rotating to look at nearby targets"). Use a screen-edge marker instead.

## 6. Decisions for White Hat, Black Tricks

1. **POV key = Y** (keyboard). V is already `route_view`, C is `low_cam`, K is Build Mode, and P is photo mode. There's no free pad button, so R3 swaps shoulders **while aiming**, and the POV cycle is keyboard-only until Gamer Grok frees a pad button. Changing POV is suggested for the D-pad if `route_view` moves.
2. **Aim = right mouse or LT.** This replaces godot_slice's "hold RMB to drag-look" habit once the rig owns the look controls (the mouse is captured in play anyway).
3. **Breath = Shift or L3 while aiming only** (the same key as Run, but you can't run and aim at once).
4. First person never renders Jules's head. The body is optional (`fp_body`).
5. Climb, dialogue, sitting, and cutscenes all blend over 0.35–0.5 s. Aim zoom blends over 0.09 s, and nothing cuts unless asked to (`halflife = 0`).
