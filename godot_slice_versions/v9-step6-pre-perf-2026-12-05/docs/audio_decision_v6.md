# Audio: what happened to MELON DIABLO's early files in godot_slice/audio (Dec 4, 2026, ~7:35 PM PT)

MELON DIABLO's first pass (about 2:45 PM PT) was dropped straight into `godot_slice/audio/` instead of the
staging folder. Nothing in it was wired into the game. Decision, file by file:

| File(s) | Decision | Why |
|---|---|---|
| `music/*.ogg`, `sfx/ui_*.ogg`, `ambience/amb_campus_quad_day, amb_campusos_room, amb_harbor_waterfront` | **Keep** in `audio/` | Original (made in code), clean, small. `night_town.ogg` now plays softly on the block late at night. The rest wait for the CampusOS / campus / waterfront hookups. MELON's own gap list flags `campusos_tension`, `stinger_alert_caught`, `ui_alert_intrusion`, `ui_login_fail`, `ui_check_fail` as too serious, so those stay **unused** until the playful redo lands in `audio-work/`. |
| `harbor_audio.gd` (+ `.uid`) | **Move out** (not deleted) | Never wired, and it would have been a second audio system next to `scripts/ambience.gd`. Its one good idea, the Music / Ambience / SFX / UI buses at MELON's levels, is now built into `Ambience.make_buses()`. |
| `tools/` (Python generators) | **Move out** (not deleted) | Source scripts, not game files. MELON's current tools live in `audio-work/tools/`. |
| `preview_reel.mp3` | **Move out** (not deleted) | A 2 MB review file that would have shipped inside both exports. |
| `AUDIO_PLAN.md` | **Move** to `docs/audio_plan_v1_melon.md` | Docs belong in `docs/`. MELON notes its "cold blue edge" wording is out of date. |

Moved files are kept at `godot_slice_versions/melon_audio_first_pass-2026-12-04/` (and in the
`v6-step4-pre-2026-12-04` backup).

## Wired in now (from `audio-work/`, per its README)
- `music/harbor_end_jaunt.ogg`: the block theme. It loops on the Music bus while Jules is on Cafe Row,
  07:00–21:00. Late at night (21:30–05:00) the soft `night_town` plays instead, at half level. It fades out when
  Jules leaves the block, and on heavy story beats (`clock.heavy`), leaving the room sound (the darkness rule).
- `sfx/bus/`: `bus_idle_loop` replaces the old engine hum on the bus. `bus_arrive` plays when a run pulls in at
  the Cafe Row stop, and `bus_depart` plays when its dwell ends. The last bus pulls in at 23:42 and **leaves at 23:45 on
  the dot**, and the smoke test checks that order and timing. The old two-beep chime stays as the "stop requested" ding.
- `ambience/amb_laundromat_interior.ogg` replaces the thin `laundromat.wav`. `amb_cafe_interior.ogg` replaces `cafe.wav` too
  (it was done and the README places it).
- Fight: whiffs, light and heavy punches, and "oof" replace `hit.wav` in the cafe-steps fight.
- Gesture wheel sounds: see step 5.

The old 22 kHz WAVs (`city_day`, `night`, `neon_buzz`, `apartment_radio`, `bus_chime`, `ui_blip`, `hit`) stay until
replacements exist (AUDIO_GAP_LIST #7–#9, #11 are "not yet").
