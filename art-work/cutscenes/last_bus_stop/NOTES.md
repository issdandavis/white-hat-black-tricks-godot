# Last Bus at the Cafe Row stop (Graphy 2, Dec 5, 2026)

**Why this beat:** of the two candidates, the last-bus stop is the better specified for pictures. `docs/writing/02_mara_cafe_counter.md` section F gives the place (Cafe Row stop), the time (23:15–23:45, last bus 23:45), who is there (Mara after close, Jules because he showed up, Gus\* driving), the props (the dead rider counter by the door, the clipboard), and the exact lines. `04_last_bus_essay.md` (B, C, P2a) adds the same facts from the essay side. It also reuses what we already have: the Cafe Row set, its bus stop and bus, and the night light swap. Mara at the cafe counter needs a cafe interior set we don't have yet (only the 2D window card), and her workplace is still an open question (Union counter vs. cafe vs. diner).
Tone: quiet, warm, a little funny (the counter that "counts zero with confidence"). The last panel is the quiet part: **no gag, no chibi, no music cue implied**. The darkness guide's heavy beats are not in this scene.

## Files
| File | What |
|---|---|
| `bg_cafe_row_stop_last_bus_1920x1080.png` (+ `_2208x1242`) | The empty stop at 11:31 PM: lit shelter, timetable (LAST BUS 23:45), laundromat and cafe windows still glowing, water tower against a violet sky |
| `panels/lb_panel_01_night_creature_*` | Mara waits at the shelter after close; Jules walks up. MARA: "Look at you. A night creature." |
| `panels/lb_panel_02_sit_anywhere_*` | The bus is in. Mara and Jules at the curb. GUS\* (off, from the door): "Harbor loop. Sit anywhere." MARA: "Closers ride the last bus. Every night. Count us." |
| `panels/lb_panel_03_counts_zero_*` | Insert: the rider counter by the door reads RIDERS 000. "Beeps, then nothing." / "So it counts zero." / "It counts zero with confidence. Like the dean." |
| `panels/lb_panel_04_eleven_minutes_*` | Through the bus window: Mara looks out at the town, Jules beside her. "Nobody needs anything from me for eleven minutes." / "Want me to stop talking?" / "You weren't talking. ...Keep doing that." |
| `*_lettered_1920x1080.png` | Same with bubbles/captions |
| `last_bus_strip_800w.png` | 800 px vertical strip (title, bg, 4 panels, long dark gap before the quiet panel) |
| `krita/*.kra` | Layered Krita files per shot (open and hand-paint on the "HAND PAINT here" layer) |
| `raw/` | Unpainted blockouts |
Sources: `art-work/src/cutscenes/md_render.py` (shots `lb_bg`, `lb1`..`lb4`, `light_lastbus`, `bus_open`), `md_finish.py` (paint + Krita), `md_strip_lb.py` (panels + strip).

## Camera (game coords; Godot fov = vertical, sensor 36 mm)
| Shot | Camera -> target | Lens / fov | Notes |
|---|---|---|---|
| bg | (-23.5, 1.65, 4.2) -> (-9.0, 2.4, -3.0) | 28 mm / 39.8 | Standing in the road west of the stop, looking east up Front St |
| 1 | (-18.2, 1.5, 2.4) -> (-13.6, 1.3, -1.8) | 35 mm / 32.3 | Mid-wide; shelter left, street right |
| 2 | (-16.6, 1.7, -1.4) -> (-12.4, 1.4, 0.9) | 32 mm / 35.1 | Behind them on the sidewalk; the bus fills the right half |
| 3 | 0.62 m in front of the counter, slightly from the left | 60 mm, f/2.4 (tall frame) | Rendered tall (1104x1242) and set on a night-paper panel |
| 4 | (0.25, 2.05, -1.2) -> (-1.0, 1.95, 2.6) | 45 mm / 25.4 | Outside the bus, eye level with the window band; town lights reflect in the glass |
Pan/zoom (2208x1242 master in a 1920x1080 window): bg slow push 1.00 -> 1.05 over 8 s, fade in. Panel 1 pan right x 0.45 -> 0.55, 6 s. Panel 2 hard cut, hold 3 s. Panel 3 hard cut in, tiny 1.00 -> 1.04 zoom on the "000", 2.5 s (time the beep SFX to the cut). Panel 4: 1.0 s fade, then a very slow pan left (x 0.54 -> 0.46 over 16 s) so the town slides by in the reflection. **Lingerable, no auto-advance**, like the build's ride (`[E]` gets off).

## Lighting: `light_lastbus()` = `light_night()` + shelter tube
Moon az 205 / elev 30, #9FB4FF, 0.35; sky 0.07 blue; sodium street lamps #FFB46A 900 W every ~15 m; pink cafe and cyan laundromat neon spill; window/sign/interior-card emission x1.8–3. Shelter: a cool tube #E2F2FF (150 W area + emissive strip). Panel 2 adds a lit bus interior box (#DDEBFF); panel 4 adds a cabin light (#DCE8FF, 90 W) and a small warm key through the window (#FFB46A). Painted with the `night` mood (key 0.50, shadow floor = 0.8 x #1C2058 violet-navy: never black).

## Gaps
- Panel 3 and the bus in panels 2 and 4 are still brighter than a night scene should be (the yellow bus body picks up the cabin and shelter lights; the paint pass's gold route-accent push is switched off for the bus panels). A darker bus material for night would fix it.
- Panel 4: Jules and Mara sit close and their heads overlap a little; the bus pillar cuts the frame in two (it reads as a window divider).
- Gus\* has no 3D model, so he stays off-panel (voice from the door). A Gus model would let panel 2 show him at the wheel.
- The bus interior is a simple box set (seats, light strip, see-through glass) made for this shot; the people are seated by bending hips and knees; their legs are hidden by the bus side.
- No headlights shot (the bus "pulling in" is implied by the cut, not shown with motion).
- The clipboard / notebook beat (file 04 P2b) is not drawn; it would be a good fifth panel later.

<!-- ROUND3 -->
## Round 3 (Dec 5, 2026, PT): acting density pass, 19 panels

Follows `docs/research/storyboard_density_micro_movements.md` (Chief of Staff): §5 panel lists, the micro-movement checklist, and §4's game comparison
(cut-ins/portraits over existing masters for hands, the counter, the clipboard and the offered can; same crop + new face for hideous/perfect;
bodies still while a line is read, micro-loops only on silent holds; punch cut-ins in our own palette, never Persona red/black).
Dialogue is only from docs/writing/01 §A, 02 §F and 04 (eb_g1). Gus stays off-panel. No chibi on the landing hold or the window.

- Panel files: `panels/lb_r3_NN_<slug>_{2208x1242,1920x1080,lettered_1920x1080}.png`. Round-2 panels moved to `panels/round2/`.
- Machine-readable list for the Godot player: `panels_round3.json` (same fields as the table; `hold_s` 0 = lingerable, never auto-advance).
- Hold seconds are silence-plus-read at roughly 15 characters per second with a 1.2 s floor; lines should be in-engine text (VO/localisation).
- Micro-loops (2-3 frame) belong only on silent holds/beat panels: lb 1, 2, 3, 5, 16, 19.
- Krita layered files: `krita/<tag>.kra` (kept out of git by `art-work/cutscenes/.gitignore`).

| # | Beat (micro-movement) | Camera | Pan / zoom (Godot) | Hold s | Lines | File |
|---|---|---|---|---:|---|---|
| 1 | Empty Cafe Row stop, night first; timetable may flutter | 28mm, the bg camera | slow push 4%, fade in | 3.0 | (silent) | `panels/lb_r3_01_empty_stop_2208x1242.png` |
| 2 | Mara at the shelter, weight on one hip, looking down the street | 40mm mid | hold, breath loop ok | 2.2 | (silent) | `panels/lb_r3_02_mara_after_close_2208x1242.png` |
| 3 | Jules walks up, hands in his hoodie pocket, half silhouette | 38mm low from the curb | slow 3% pan with him | 1.8 | (silent) | `panels/lb_r3_03_jules_approaches_2208x1242.png` |
| 4 | Her head turns; a thought-change blink; small smile. His hands stay in his pocket | 35mm mid-wide, shelter and street | hold | 2.6 | MARA: "Look at you. A night creature." (`02F_familiar`) | `panels/lb_r3_04_night_creature_2208x1242.png` |
| 5 | Anticipation: headlight bloom catches their faces; slight lean, no blink | 40mm two-shot from the street | hold | 1.6 | (silent) | `panels/lb_r3_05_headlights_2208x1242.png` |
| 6 | The bus pulls in, darker body, door open, cabin spill on the curb | 28mm low from the stop | 2% push | 2.4 | GUS (off): "Harbor loop. Sit anywhere." (`eb_g1`) | `panels/lb_r3_06_bus_arrives_2208x1242.png` |
| 7 | Curb, the two of them and the bus; she tips her head to the door | 32mm wide at the curb | hold; two lettering stages | 3.6 | MARA: "Closers ride the last bus. Every night. Count us." (`02F_closers`) / MARA: "Last bus. Gus doesn't wait, so don't make him." (`02F_scripted`) | `panels/lb_r3_07_closers_ride_2208x1242.png` |
| 8 | Boarding insert: Jules's hand closes on the rail, weight up the step | 42mm insert | hold | 1.3 | (silent) | `panels/lb_r3_08_boarding_rail_2208x1242.png` |
| 9 | Aisle: they walk in past empty seats (no invented riders) | 30mm from the back of the bus | slow 3% push | 3.0 | MARA: "Every night. Me, the dish guy, two nurses off the clinic shift." (`F1`) | `panels/lb_r3_09_every_night_2208x1242.png` |
| 10 | Anticipation: Mara's finger heads for the dead counter | 36mm over her shoulder | hold | 2.4 | MARA: "See the rider counter by the door? Dead for weeks." (`F2a`) | `panels/lb_r3_10_the_finger_2208x1242.png` |
| 11 | The tap: it beeps; the numbers do not change | 50mm insert, tight on the box | hard cut on the beep | 2.0 | MARA: "Beeps, then nothing." (`F2b`) | `panels/lb_r3_11_beep_2208x1242.png` |
| 12 | Jules glances at the box: small head tilt, a squint | 60mm single | hold | 1.8 | JULES: "So it counts zero." (`F2c`) | `panels/lb_r3_12_counts_zero_2208x1242.png` |
| 13 | One-sided smile; she flicks the counter with a knuckle | 44mm from Jules's side | hold | 2.8 | MARA: "It counts zero with confidence. Like the dean." (`F2d`) | `panels/lb_r3_13_with_confidence_2208x1242.png` |
| 14 | Insert: the driver's clipboard tally, coffee ring; Gus off-panel | 45mm insert on the dash | hold | 2.6 | MARA: "Driver keeps a clipboard tally. Nobody ever asks for it." (`F3`) | `panels/lb_r3_14_clipboard_2208x1242.png` |
| 15 | Just sat: she looks at him, then away; a weight shift into the seat | 30mm from the front of the aisle | hold, breath | 3.2 | MARA: "So when the dean says 'empty'... he means 'not counted.'" (`F4`) | `panels/lb_r3_15_not_counted_2208x1242.png` |
| 16 | Wider: empty bus, shoulders settle, the town in the glass | 24mm from the back | very slow push 2% | 3.2 | MARA: "...You can just ride. I like the quiet part." (`F5`) | `panels/lb_r3_16_the_quiet_part_2208x1242.png` |
| 17 | Through the window: she looks out, his profile still, heads clear | 40mm through the glass | very slow pan 3% | 4.0 | MARA: "This is my favorite part of the day. Nobody needs anything from me for eleven minutes." (`F6`) | `panels/lb_r3_17_eleven_minutes_2208x1242.png` |
| 18 | Closer on Jules: he almost speaks; a hesitant hand | 62mm through the glass | hold | 2.2 | JULES: "Want me to stop talking?" (`F7`) | `panels/lb_r3_18_stop_talking_2208x1242.png` |
| 19 | Hold: a blink, a small smile, her head to the glass | 58mm through the glass | lingerable, no auto-advance | linger | MARA: "You weren't talking." (`F8a`) / MARA: "...Keep doing that." (`F8b`) | `panels/lb_r3_19_keep_doing_that_2208x1242.png` |

### Flow (no choice in this beat)

```
[lb 01-08 stop -> bus -> boarding] -> [lb 09-14 aisle, counter, clipboard] -> [lb 15-19 seat + window, lingerable]
                                                                                      |
                                                                         [E] gets off (game never ends it)
```
Optional later, not boarded: F9, the get-off lines, 04 P2b notebook examine.


### Round 3 gaps (Last Bus)
- 19 panels (doc's 18, with the F2 counter line split into finger + tap). Cut-ins over existing masters: 8 (rail), 11 (counter, punch cut-in), 14 (clipboard). Others are full renders.
- Night is darker everywhere: the bus is a dim ochre body with low warm window glow, cabin/shelter lights cut about 3x, no gold route accent on the bus. The window panels (17-19) are still murky on purpose; Jules and Mara no longer overlap and the pillar no longer splits the frame.
- Mara's 02 line ids (`02F_*`, `F2a`-`F2d`, `F8a/b`) are my labels for the split lines; the text itself is verbatim. Gus never appears; panel 6 is a bus exterior.
- Panel 9's aisle has no other riders (none invented). Panel 3 is a near-silhouette on purpose.
- No micro-loop frames painted. `.kra` hand-paint layers empty.


---

## Round 4 (Dec 9, 2026, PT): micro-loops for 17 and 19
Frames in `last_bus_stop/loops/` with `loops.json` (box x/y/w/h in the 2208x1242 master space, sequence, timings), and `*_preview.png`:
- `lb17_breath_up.png`: both figures lift a hair through the glass. Cycle: rest 3.0 s, fade 1.0 s, up 1.6 s, fade 1.0 s, rest 1.2 s. Panel 17 keeps its slow 3% pan; run the loop at the same time.
- `lb19_eyes_open.png`: Mara's lids lift from low to open. Play once after "You weren't talking.", 1.6 s rest, fade 0.25 s, 1.1 s open, fade back. No cycle, no auto-advance.
- No blink frame for 17 (the eyes are sub-pixel through the glass; the rendered blink sat below the grain).
How Godot plays them: see the playback section in `../moving_day_test/NOTES.md` (Tween alpha on a child overlay at the box position; pause under spoken lines). Panels and strip of Last Bus did not change in round 4.
