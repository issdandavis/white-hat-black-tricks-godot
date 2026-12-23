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
