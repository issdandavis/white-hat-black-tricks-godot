# Skatepark Audio Playtest Audit & v2 Polish (MDSM-17)

MELON DIABLO (Sound & Music), Dec 17, 2026. `godot_slice/` was read only for this pass; nothing in it was edited.

Audited code: `godot_slice/` at HEAD `ac46aff` ("add --skatepark launcher, fix live event/grind/M-key wiring..."). That commit came after `88d8fa4` (the 31-clip wiring) and fixed two dead-audio bugs, so this audit covers the current code, not just `88d8fa4`.

Method: read the scripts, import files and the playtest report (`docs/playtest/SKATEPARK_PLAYTEST_REPORT_DEC17.md`), and measured the clips. I did not run Godot myself, to avoid writing into `godot_slice/.godot` or `renders/`. Where I cite in-game levels, they come from Gamer Grok's playtest telemetry.

## 1. What is wired now

| Area | Finding | Severity |
|---|---|---|
| Event source | `88d8fa4` listened for a `park_event` signal that does not exist, so every one-shot (push, pop, land, lock, bail, combo) was silent. `ac46aff` connects `player.skate_event(kind, info)`. Fixed. | was blocker |
| Grind loop | `88d8fa4` checked `player.grind`; the real variable is `player.grinding`, so grind loops were silent. `ac46aff` fixes it and routes `kind == "ledge"` to the stone loop. Fixed. | was blocker |
| Wood surface | `skatepark.gd:754` passes `on_wood = false` always, and `on_park_event` is called without `on_wood` (`skatepark.gd:143`). `skate_roll_wood_loop`, `skate_land_wood_01` and `skate_land_wood_02` can never play. The cedar GLB trimesh colliders (`skatepark.gd:459`) have no `surface` meta, so they read as "paved". | major |
| Push sound | `player.gd` emits no "push" event (events: bail, combo_bank, grind_start/end, land, lip_start/end, manual_start/end, pop, revert, trick, trick_start). `skate_push_01..04` never play. The push happens in `player.gd:754-757` (`_push_cd = 0.55`). | major |
| Combo step chime | `land` is emitted at `player.gd:981`, and the trick is added to the combo afterwards in `_park_land_score()` (`player.gd:986` -> 1387). So `combo_names.size()` lags by one trick: the first trick landing plays no step (count reads 1 -> `skate_combo_01`, the lowest), and each later landing plays the previous step. Also every landing plays a combo chime, even a plain ollie with no combo. | major |
| Combo drop on bail | `bail()` clears `combo_names` (`player.gd:1107-1108`) before emitting `bail` (`1110`). `combo_count` is then 1, so `skate_combo_drop` never plays. | major |
| Ambience phases | `set_day_phase()` hard-switches: active bed `0.55` linear (-5.2 dB), others -80 dB, instantly. There is no crossfade over time, despite the "equal-power crossfade" comment. Pressing L jumps from one bed to the next. Phases change only by L or the starting hour (`_initial_phase`), not gradually through the day. | major |
| 2D vs 3D | All 14 players are `AudioStreamPlayer` (2D), all on Master. No bus assignment. Fine for the player's own board, but the 8 NPC skaters make no sound, and nothing is placed in the park (no bowl/water/lamp emitters). | moderate |
| Buses | Town audio creates Music -6 / Ambience -3 / SFX 0 / UI -2 buses (`scripts/ambience.gd:24-33`). The skatepark controller never assigns a bus, so there is no separate music/SFX/ambience control and no ducking. | moderate |
| Loop flags | All `.ogg.import` files say `loop=false`; the controller sets `loop = true` at runtime on the loaded `AudioStreamOggVorbis`. Works, but fragile if a stream is ever duplicated. | minor |
| One-shot variation | Round-robin works (shared counter). `pitch_scale` is always 1.0, so no pitch variation. The 6-voice pool can steal a still-ringing sound (e.g. a 1.8 s combo chime) if more than 6 one-shots overlap. | minor |
| Grind start/stop | Loop gains switch instantly per physics frame (no smoothing). Lock one-shot + loop start together is fine, but loop stops dead on grind_end / going airborne. | minor |

## 2. Mix levels in engine (delivered LUFS + Godot gain)

| Layer | Delivered | Godot gain | Effective |
|---|---|---|---|
| Music `mus_skatepark_day_loop` | -17.0 LUFS | -10.0 dB | ~-27.0 LUFS |
| Ambience (active phase) | -25.1 LUFS | x0.55 = -5.2 dB | ~-30.3 LUFS |
| Roll loop at top speed | -19.1 LUFS | x0.65 = -3.7 dB | ~-22.8 LUFS |
| Grind loop | -19.1 LUFS | x0.35..0.85 = -9.1..-1.4 dB | ~-28.2..-20.5 LUFS |
| Push / pop / land | ~-18 LUFS | -5.0 / -3.5 / -3.0 dB | ~-23 / -21.5 / -21 LUFS |
| Bail | ~-18 LUFS | -2.5 dB | ~-20.5 LUFS |
| Combo step / bank | ~-18 LUFS | -6.5 / -4.0 dB | ~-24.4 / -22 LUFS |

Reading: music sits ~4 dB under full-speed rolling and ~4-6 dB under pops, landings and bails, so it does not drown the tricks. It sits ~3 dB over the ambience bed. Balance is reasonable, but the music plays wall-to-wall from the moment the park loads (M mutes it).

## 3. Comparison with the Fable reference and classic skate audio

Reference: `docs/research/YOUTUBE_REF_EUMGRBDTOLC_DEC17.md` and `/workspace/youtube_refs/eUMgrbdTOLc/` (GameSpot's "Fable - 18 Minutes Of Questing Gameplay", Playground Games' Bowerstone demo; new Fable, not Fable II). Study only; none of that audio is used in our pack.

| Benchmark (measured in the reference) | Our skatepark now | Gap / action |
|---|---|---|
| Dynamic range: quiet Guild/exploration -21.1 LUFS vs combat/ending -13.7 LUFS, overall -16.3 LUFS, a ~4-7 LU lift for action | Steady bed: ambience ~-30, music ~-27, tricks ~-21. The mix barely changes between cruising and a big combo or bail. | Add a lift on action: let combo steps rise in level with the combo (e.g. +1 dB per step), give bails a short ambience/music duck (-4 dB, 150 ms attack, 600 ms release), and let the roll bed drop in the air. |
| Music cues cluster at transitions, intro, story beats and ending, not wall-to-wall | Music loops continuously (32 bars, 71 s) | Start music on arrival, fade it down ~6 dB after ~2 loops while cruising, bring it back up on combo_bank or phase change. Keep M mute. |
| Voiced crowd barks ("Hero!", laughter) sell living districts | NPC reactions are HUD text only; no voiced or spatial barks | Add short spatial reaction barks from nearby skaters on land/combo/bail (can reuse existing ElevenLabs NPC voices later; 0 spent here). |
| Per-region ambience beds crossfade cleanly across districts | Three time-of-day beds hard-cut on L | Crossfade over 2-3 s with equal-power gains; optionally drive phase continuously from the clock. |
| Classic skate games (THPS / Skate): wheels change with surface, speed drives pitch and volume, tricks have variation, grinds lock then scrape | Speed -> volume and pitch works (0.85-1.25x). Surface change missing (wood). No pitch variation on one-shots. Lock + loop layering OK once grinding is detected. | Wire wood, add push events, ±4% random pitch on pushes/landings/bails. |

Honest summary: the pack itself is solid, but in `88d8fa4` the trick sounds and grind loops were never triggered. `ac46aff` fixed that. Still missing in game: wood sounds, push sounds, the combo drop, and correct combo step order. The time-of-day change is a hard cut, and the park is all 2D with no NPC or world emitters. Against the Fable reference, the biggest gap is dynamics: Fable lifts the mix for action and uses music at moments, while our park plays the same bed and music throughout.

## 4. Recommendations for Gamer Grok (exact places)

1. **Wood detection** (`skatepark.gd:754` and `:143`): tag the cedar trimesh colliders with `surface = "wood"` when creating them (`skatepark.gd:459`), then
   `var on_wood := player.surface == "wood"` and pass it to `update_motion(spd_a, not air_a, gr_a, on_wood, stone_g)` and `on_park_event(ev, cc, on_wood)`.
2. **Push sound**: in `skatepark.gd` _physics_process, watch `player._push_t`: when it goes from 0 to >0 (a push started), call `audio_ctrl.on_park_event({"kind": "push"})`. Or emit a "push" skate event in `player.gd:757`.
3. **Combo step order**: compute the count after scoring. Either move `_skate_ev("land")` after `_park_land_score()` in `player.gd`, or in `skatepark.gd:141-143` defer the land sound one frame (`call_deferred`) before reading `combo_names.size()`. Only play the step chime when `combo_count >= 2`, so single ollies don't chime.
4. **Combo drop**: in `bail()`, emit the combo size in the event (`{"combo": combo_names.size()}`) before clearing, and in `skatepark.gd` pass that to `on_park_event`. Or check `combo_count` from the event dict inside `on_park_event`.
5. **Ambience crossfade**: in `skatepark_audio.gd set_day_phase`, tween the three gains over 2.5 s with equal-power curves: `g_out = cos(t*PI/2)`, `g_in = sin(t*PI/2)`, scaled by 0.55. Don't snap to -80 dB.
6. **Buses**: call `Ambience.make_buses()` (or equivalent) and assign music -> "Music", ambience -> "Ambience", rolls/grinds/one-shots -> "SFX". Then music can be ducked and volumes set in one place.
7. **Smoothing**: in `update_motion`, smooth roll and grind gains with ~40 ms attack and ~120 ms release instead of jumping, and fade pitch changes.
8. **Pitch variation**: in `_play_one_shot`, use `pitch_scale = randf_range(0.96, 1.04)` for pushes, landings and bails.
9. **Spatial life (next pass)**: put NPC skate loops on `AudioStreamPlayer3D` attached to the 8 skaters (unit size ~4 m, max distance ~35 m), plus a water/surf emitter at the seawall. This is the Fable "living district" layer.
10. **Dynamics**: duck music and ambience by ~4 dB for 0.6 s on bail; raise combo chimes +1 dB per step up to +3 dB.
11. v2 files: drop in `studio/handoff/gamer-grok/skatepark_audio/`. `skate_grind_metal_loop.ogg` is now 3.00 s instead of 4.00 s; looping is unchanged.

## 5. v2 clip fixes

| Clip | v1 | v2 | Result |
|---|---|---|---|
| `skate_grind_metal_loop.ogg` | 4.00 s, join at 3.74-3.76 s (flux 558 vs median 132), second repeat join near 2.6 s, wrap step 0.0208 | 3.00 s, one continuous stretch of freesound #845524 (4.52-7.52 s), one 0.20 s loop crossfade | max flux 340 (a natural transient in the source), wrap flux 147, wrap step 0.0022 (median 0.0067); -19.1 LUFS, -5.4 dBTP |
| `skate_ollie_pop_03.ogg` | 0.14 s, cut right before its natural rattle and ringing tail | 0.44 s, same source #348321 extended to 1.985 s, 60 ms fade | fuller natural tail; -18.4 LUFS, -4.3 dBTP |
| `skate_land_concrete_03.ogg` | 0.15 s | unchanged | source ends in silence after the landing; decays to ~-58 dB rel. peak; not truncated |
| `skate_push_01..04` | -18.2..-18.3 LUFS | unchanged | balanced within 0.1 LU |
| other 27 clips | | unchanged, byte-identical | |

Other loops checked (stone grind, both rolls, ambiences, music): no new seam problems found in the flux scan.

QA picture: `audio-work/skatepark/v2/qa_v2_metal_ollie.png`.

Listening caveat: checked by measurement, waveform and spectrogram only; I could not play audio aloud here. Issac's ear check is still needed, especially the metal grind across the wrap and ollie 03.
