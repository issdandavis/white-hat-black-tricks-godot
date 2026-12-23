# v10 status: Day 1 mission (Bully-style first day research → original Harbor End first day)

Request t83u, Sat Dec 5 2026, 11:42 AM PT. All times PT.

## Step 0: start (about 11:45 AM PT)
- Backup: godot_slice_versions/v10-step0-pre-2026-12-05.
- Baseline bench started: `tools/godot_runs/run.py v9_bench` → gamer_grok_tools/v10_bench_BASE.log.

## Step 1: research: DONE (about 11:56 AM PT)
- docs/research/first_day_mission_research.md: 14 findings (13 verified, 1 unverified), 9 borrows, implementation notes, MLA Works Cited.

## Step 2: Day 1 mission code: DONE (about 12:00 PM PT)
- Baseline bench finished 11:53 AM PT: gamer_grok_tools/v10_bench_BASE.log (26 views).
- Backup before code: godot_slice_versions/v10-step2-pre-code-2026-12-05.
- New scripts/day_one.gd (DayOne): 8 beats, objective tracker HUD (top right), [J] day planner, [B] soft marker (gold light column + ring), wayfinding arrow + distance, Dot the orientation guide (waits ahead, never follows), Mara waves at the Cafe Row stop, 6 signposts, welcome-week bunting/banner/chalkboard.
- New scripts/v10_demo.gd: --shots_v10, --movie_v10. main.gd: --day1 start, wiring, _smoke_v10 (25 checks). beats.gd: day1 focus/interact, sleep hook.
- Graphics: gold 0.5 m caps on every ledge end (town_builder.gd); outskirts trees dither out within 0.8-3.2 m of the camera (the v9b "foreground plane" was the camera passing through a pine, not mist).
- Smoke: SMOKE OK.

## Step 3 — movement / animation pass (Graphy 2's MOVEMENT_ANIMATION_PROPOSAL.md)
Backup: godot_slice_versions/v10-step3-pre-moveanim-2026-12-05 (art backups: art-work/characters/3d/backups/before_moveanim_dec5/).
- Re-imported jules/mara/theo.glb (jules 24 clips incl. zeus_raise/zeus_hold, mara 22, theo 21). HeroModel shadow-off rules untouched.
- hero_model.gd: per-clip loop modes (one-shots play once), clip_speeds.json speed matching (playback = game speed / clip speed,
  clamp 0.5–1.6), gait-aware loop pick (player) and ratio pick with hysteresis (NPCs), one_shot()/stop/hold API, root motion
  via AnimationMixer.root_motion_track (Root bone), fidget_yawn after 8–15 s idle, talk_explain / talk_angry, laugh on
  Point & Laugh, zeus_raise -> zeus_hold in the Zeus costume, grip_r / grip_l finger poses for bolt / sword.
- player.gd: walk 1.5 (default, brisk), jog 3.3 (hold Shift), sprint 5.2 (tap Shift, then hold) with ~0.5 s build-up;
  run_stop skid when letting go above 4.5 m/s; turn-in-place clips (turn_l90 / turn_r90 / pivot_180) finished to the exact
  heading in code (turn_r90 only turns ~81°); walk_start / walk_stop; jump take-off / air hold / land; vault clip;
  camera damping with speed look-ahead.
- NPC pacing: Mara/Theo/Ione 1.6 m/s (walk_brisk, x1.08–1.25). Doors / Dive untouched (they teleport / seat the player).
- Deviation: no separate AnimationTree — root motion runs through the AnimationPlayer's mixer so the skate seek and code
  overlays keep working. Foot IK deferred (proposal said optional).
- Export include_filter now also carries assets/characters/clip_speeds.json.
- Smoke: 21 new MOVE checks (speeds 1.50/3.30/5.20, skid 0.85 s, sprint build 0.53 s, loop modes, picks, scales,
  turn_r90 -> -89.7°, 15 grip bones, zeus_raise, laugh, fidget 9.6 s, talk clips). Full checks: SMOKE OK, ALL CHECKS PASSED,
  pytest 92, choicescript 30.

## Step 4 — locomotion clip + movie re-record (12:25–13:21 PT)
Backup: godot_slice_versions/v10-step4-pre-loco-2026-12-05
- `-- --movie_v10_loco` (V10Demo.movie_loco): real input (Input.action_press) on Cafe Row, side camera: walk, walk_stop,
  turn-in-place (90° + pivot_180), jog, tap-hold sprint + run_stop skid, jump, Point & Laugh, idle yawn.
  Output renders/v10_locomotion.mp4 (31 s). Script: gamer_grok_tools/v10_loco_movie.sh.
- DayOne.demo_hidden hides the tracker for clips. movie_v10 now passes gait hints (jog for the bus, walk/jog behind Ione),
  cuts long tour legs after 2.5 s, shorter class (first take was 72 s; re-recording to land in 45–60 s).
- Media run 1: v10_locomotion.mp4, v10_first_day.mp4 (72 s take, replaced), shots 259–271 re-taken.

## Step 5 — cutscene player + Moving Day opener (parent queue item 1)
- scripts/cutscene_player.gd (CutscenePlayer, CanvasLayer 90): JSON per cutscene in data/cutscenes/<id>.json; still
  panels with sine-eased pan + zoom (Tween), fade for place changes / hard cut for jokes, speech bubbles + captions
  (cream paper, violet ink, coral names), SFX word, gag inserts popping with a 0.15 s overshoot, breathing hold on the
  last panel, 2-choice prompt (buttons or [1]/[2]). [E]/Space/click = next line, [Esc] = skip to the choice.
- data/cutscenes/moving_day.json + assets/cutscenes/moving_day/ (Graphy 2's panels 1, 6, 8 clean masters + 2 inserts).
- A new game (no save) now opens on the cutscene; the landing is set up silently behind it; the last panel's choice
  is the couch choice (beats.couch_from_cutscene) and play goes live on the landing. `-- --no-cutscene` skips it.
- Smoke: 4 cutscene checks (loads, 3 panels / 15 lines / 2 inserts / THUNK / choice, Esc skip, silent landing setup).
- Screens: `-- --shots_v10_cutscene` -> screenshots-town/280–282.
- Licenses logged (art_assets_and_licenses.md "v10"); no outside assets.

## Step 6 — agentic NPCs, opt-in only (parent queue item 2)
Backup: godot_slice_versions/v10-step5-pre-agentic-2026-12-05
- Copied Codet's addon (addons/agentic_npc/, 6 scripts) and data (data/npcs/, data/npc_worlds/, data/npc_catalog.json).
- main.gd: `-- --agentic-npcs` attaches drivers for theo + ines only (prints AGENTIC_NPCS n); drv.update(delta, clock)
  in _process. Default OFF. Mara not opted in (beats read her schedule).
- Test: smoke with --agentic-npcs -> AGENTIC_NPCS 2 driver(s), SMOKE OK. One warning: theo wants 'library_desk',
  not in his spot table -> falls back to his authored schedule (Codet's data). Godot also prints 3 "Unexpected NUL"
  notices from the "\u0000unset" sentinel in npc_brain.gd:57 (harmless; for Codet).
- No marker named jules_* in our spots. world_build chunks (tools/world_build_godot/) not brought in (time).

## Step 7 — wrap (clip re-record, after-bench, checks, exports)
- 13:21 PT re-record of v10_first_day.mp4 was only 12.1 s (cut off on the Cafe Row walk). Likely cause: v10_movie.sh piped Godot into `grep | head`, so one stack line matching `at: res` would close the pipe and kill the recording. Fixed: Godot now logs to renders/work/v10_movie_godot.log.
- movie_v10 now opens with ~7 s of the Moving Day cutscene (panel 1, a few bubbles, then cancel), then the Day 1 beats, retimed to land in 45–60 s (tour capped at 8 s, class 6 s, dive 3.5 s).
- After-bench path typo fixed (tools/godot_runs/run.py lives under college-hacker-game/, not godot_slice/).

### Step 7 done (1:43–2:19 PM PT)
- Re-recorded `renders/v10_first_day.mp4`: 54.77 s (ffprobe 54.766667), all MOVIE_BEAT markers printed (cutscene, room, phone, bus, tour, class, dive, roam, golden, done). Opens with ~7 s of the Moving Day still-panel cutscene, then the Day 1 beats. Fixed `v10_movie.sh` so Godot logs to `renders/work/v10_movie_godot.log` instead of being piped into `grep | head`.
- Locomotion clip still at `renders/v10_locomotion.mp4` (31 s).
- After-bench: first `run.py v9_bench` at 1:52 PM PT exited BENCH_FAILED (outskirts-on printed no BENCH_V9 lines). Outskirts-off finished. Outskirts-on re-run 2:10–2:16 PM PT and merged (26/26 samples) in `gamer_grok_tools/v10_bench_AFTER.log`. Report: `godot_slice/docs/v10_perf_report.md`. Tool status FAIL (8 low/medium out_on regressions); draw counts almost unchanged; high pond p95 427.9→202.8 ms and high quad p95 414.0→227.8 ms improved. BASE out_off was at load 14.52, so those gains are partly load.
- hbt_checks.py: ALL GREEN (with warnings). game 92, campusos 332, choicescript 30, godot_runs 48; drift warning (5 of 6 shared files differ) — expected, not a merge.
- Private exports rebuilt (v7_exports.sh): web-export/index.pck 24,267,268 bytes, windows-export/WhiteHatBlackTricks.exe 268,967,456 bytes, EXPORTS_DONE 1:59:20 PM PT. dorm_items.json remains in these private packs (not a public build).
- Screens: screenshots-town/259–271 (Day 1 + Graphy checks), 280–282 (cutscene panels 1, 6, 8).

## Step 8 — outskirts-on bench regression, sprint slide, library_desk
Backup: godot_slice_versions/v10-step8-pre-perf-2026-12-05
Plan: re-bench outskirts-on on an idle box (1-min load under 2) to rule out load. If the low/medium regression remains, bisect dither / bunting / Day 1 HUD / camera, fix the cause, keep the pine near-camera fix. Then sprint-slide polish and Theo's library_desk spot.

### Step 8 wrap (stopped 3:08 PM PT — AI player bridge now has priority)
Backup: godot_slice_versions/v10-step8-pre-perf-2026-12-05

**Done**
- Idle outskirts-on re-bench, 2:22–2:27 PM PT, start load 1.18 (under 2). The low/medium regression is real, not just box load. Draws barely moved. Full table is in `docs/v10_perf_report.md` (Step 8 idle confirmation).
- Cause: `DISTANCE_FADE_PIXEL_DITHER` was on the shared foliage material (every tree paid a Lavapipe discard tax). Fix landed in `scripts/outskirts.gd`: cheap material by default; the near-fade material (min 0.8 m, max 3.2 m, same pine fix) is used only when the camera is within 8 m of a 100 m forest chunk.
- Sprint slide: `hero_model.gd` `_loop_clip_speed()` treats the sprint clip as 0.16 m/s slower so playback goes from ~x1.26 to ~x1.31.
- Theo `library_desk`: `npc_hookup.gd` merges `all_spots` into a per-NPC spots copy (library_desk lives in `town.spots`; TownNPC starts with `world.spots` only). Smoke checks added.
- Idle after-fix bench watcher was stopped so it would not start a new run.
- `tools/hbt_checks.py` 3:08 PM PT: ALL GREEN (with warnings). game 92, campusos 332, choicescript 30, godot_runs 48; expected campus_os drift warning.

**Deferred (unstarted or not finished)**
- After-fix outskirts-on re-bench (needed to record post-dither numbers on an idle box). First attempts were blocked by other agents' Godot/Blender/Krita; the box was still at load ~30 at 3:05 PM PT.
- Private export rebuild.
- Board row update.

**Low / medium outskirts-on (BASE → idle-before, mean ms)**
- low quad 118.5 → 163.8 (+38%); low pond 99.5 → 119.9 (+20%); low aerial 96.5 → 99.4 (+3%); low crossroads 80.7 → 68.0 (−16%).
- medium quad 140.5 → 239.4 (+70%); medium pond 148.9 → 211.8 (+42%); medium aerial 152.7 → 205.2 (+34%); medium crossroads 126.5 → 165.3 (+31%).
