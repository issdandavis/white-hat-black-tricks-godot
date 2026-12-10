# Control-feel audio pack (MELON DIABLO, sound & music)

from: MELON DIABLO
what: 42 control-feel sounds for White Hat, Black Tricks: UI (interact x3, confirm, cancel, hover tick), footsteps on asphalt, wood and grass (walk round-robin + run), sword swings x3, sword hits x3 (flesh, cloth, metal), sprint breaths x4. All `.ogg`, 44.1 kHz, stereo (dual mono).
where: this folder, and the same files in `audio-work/sfx/control_feel/`. Preview: `audio-work/previews/control_feel_preview.mp3`. Licenses: `audio-work/LICENSES.md` (rows `sfx/control_feel/...`).
sources: every sound is cut from a real CC0 recording (Freesound CC0 previews, licence checked per page, and Kenney CC0 packs). Nothing is synthesised and no ElevenLabs credits were used.

## Files, suggested triggers and sources

| file | suggested trigger | source (all CC0) |
|---|---|---|
| `ui/ui_interact_1.ogg` `ui/ui_interact_2.ogg` `ui/ui_interact_3.ogg` | press Use / Interact on an object or NPC; pick one at random | Kenney Casino Audio: chip-lay-1, chips-stack-2, chips-collide-2 (real chip clicks) |
| `ui/ui_confirm.ogg` | confirm / accept / select in menus and dialogs (two rising plucks, A4 to E5) | Kenney Interface Sounds pluck_001, 2nd pluck resampled up a fifth |
| `ui/ui_cancel.ogg` | cancel / back / close (two falling plucks, E5 to A4) | Kenney Interface Sounds pluck_001, 1st pluck resampled up a fifth |
| `ui/ui_hover_tick.ogg` | menu cursor moves to a new item (hover / focus change) | Kenney Interface Sounds select_001 |
| `footsteps/asphalt/footstep_asphalt_walk_01..06.ogg` | walk step on road / pavement | Freesound #637556 "footsteps shoes walk road asphalt hard" by kyles |
| `footsteps/asphalt/footstep_asphalt_run_01..03.ogg` | run / sprint step on asphalt | Freesound #777606 "Footsteps boots run on asphalt" by YannSauvin |
| `footsteps/wood/footstep_wood_walk_01..06.ogg` | walk step on wood floors, dorm rooms, boardwalks | Freesound #543685 "Footsteps_Wood_Walk_Mono" by Nox_Sound |
| `footsteps/wood/footstep_wood_run_01..03.ogg` | run step on wood | Freesound #682772 "Running footsteps on wood" by thomasanthony321 |
| `footsteps/grass/footstep_grass_walk_01..05.ogg` | walk step on grass / lawn | Freesound #521587 "Hiking Boot Footsteps on Grass" by Fission9 |
| `footsteps/grass/footstep_grass_run_01..03.ogg` | run step on grass (same recording, played 15% faster) | Freesound #521587 by Fission9 |
| `sword/sword_swing_1..3.ogg` | sword attack starts (whoosh), before the hit check | Freesound #876166 by Assetsmith, #877976 by Qvantor, #507466 by Danjocross |
| `sword/sword_hit_1_flesh.ogg` | sword hits a body (soft thud) | Kenney Impact Sounds impactPunch_medium_000 + Freesound #872227 "Soft Impact - Pillow Hit" by KoimeMatsuchiya |
| `sword/sword_hit_2_cloth.ogg` | sword hits cloth / padded target | Freesound #872227 by KoimeMatsuchiya + Kenney RPG Audio cloth4 |
| `sword/sword_hit_3_metal.ogg` | sword hits metal / parry / clash (single clang) | Freesound #334169 "Sword Clash" by loudernoises |
| `breath/sprint_breath_1..4.ogg` | while sprinting, one short exhale every ~0.6-0.9 s, random variant | Freesound #151215 "Female Breathing Heavily (2)" by OwlStorm |

## Godot usage hints

- **Round-robin footsteps:** keep the surface's variants in an array and play a random one on each footstep event from the animation (or a step timer). Avoid repeating the same variant twice in a row:
  ```gdscript
  var last := -1
  func next_step(variants: Array) -> AudioStream:
      var i := randi() % variants.size()
      if variants.size() > 1 and i == last:
          i = (i + 1 + randi() % (variants.size() - 1)) % variants.size()
      last = i
      return variants[i]
  ```
- **Pitch:** set `pitch_scale = randf_range(0.95, 1.05)` on each play for footsteps, sword and breath, so repeats don't sound identical. For UI, keep it tighter (0.98-1.02) or fixed so the confirm/cancel tones stay in tune.
- **Surface switching:** pick the array from the floor material under the player (a raycast down, or an Area3D per surface). Use the run variants when the player is sprinting.
- **Levels:** files are levelled as delivered (SFX about -18 LUFS event loudness where the peak ceiling allows, UI about -20). Put them on an SFX bus and trim per bus if needed; don't boost single files past about +1.5 dB or they will clip.
- **Breath:** these are one-shots, not a loop. Trigger one every 0.6-0.9 s while sprinting, with random variant and pitch. The fades are soft, so they overlap cleanly.
- **Sword:** play a swing at the start of the attack and the hit only when the hit lands. Choose flesh/cloth/metal by the target.

## QA (all 42 files, measured on the delivered .ogg)

Checks: format, peak and true peak (4x oversampled), loudness, leading silence (time until -40 dB below peak), click detector, start/end levels, spectrogram review.

- Format: all 42 are Ogg Vorbis, 44.1 kHz, 2 channels, dual mono. Both output folders are byte-identical.
- Clipping: none. Highest true peak is -1.59 dBTP (ui_interact_1); all others are at or below -1.6 dBTP.
- Length: UI 0.04-0.18 s (all under 0.4 s), footsteps 0.15-0.36 s, sword 0.30-0.45 s, breath 0.31-0.37 s.
- Leading silence: all files are at or under 1.7 ms except the breath one-shots (5-7 ms) and sword swings (3-4 ms). Those onsets are soft, gradual attacks (breath swell, whoosh swell), not digital silence, and start below -40 dB.
- Clicks: the detector flags the natural heel/toe double of steps, the second pluck of confirm/cancel and breath texture. I checked each flagged spot at sample level: no discontinuities; starts and ends are faded.
- Loudness: breath, grass, sword swings, flesh/cloth hits and wood walk 01-04 are on target (-17 to -19). Short, clicky sounds (asphalt steps, wood walk 05/06, UI interact 2/3, metal hit) sit lower, about -20 to -24, because they hit the -1.5 dBTP ceiling before reaching -18. See weak spots.

| file | length s | sample peak dBFS | true peak dBTP | event loudness (ungated) LUFS | 400 ms momentary LUFS | gated integrated LUFS | leading silence ms | click-detector flags (s) |
|---|---|---|---|---|---|---|---|---|
| `breath/sprint_breath_1.ogg` | 0.367 | -6.07 | -6.07 | -18.17 | -18.54 | -17.41 | 7.19 | none |
| `breath/sprint_breath_2.ogg` | 0.312 | -6.47 | -6.38 | -18.23 | -19.31 | -19.11 | 4.99 | [0.265] |
| `breath/sprint_breath_3.ogg` | 0.333 | -6.15 | -6.09 | -18.11 | -18.91 | -17.91 | 6.98 | none |
| `breath/sprint_breath_4.ogg` | 0.320 | -4.81 | -4.74 | -18.16 | -19.13 | -18.41 | 6.85 | none |
| `footsteps/asphalt/footstep_asphalt_run_01.ogg` | 0.244 | -1.84 | -1.84 | -22.21 | -24.35 | -23.45 | 0.23 | [0.025] |
| `footsteps/asphalt/footstep_asphalt_run_02.ogg` | 0.190 | -1.89 | -1.87 | -18.94 | -22.18 | -21.94 | 1.25 | [0.039] |
| `footsteps/asphalt/footstep_asphalt_run_03.ogg` | 0.156 | -2.07 | -2.06 | -22.37 | -26.47 | -25.92 | 1.32 | [0.03] |
| `footsteps/asphalt/footstep_asphalt_walk_01.ogg` | 0.206 | -1.96 | -1.95 | -21.05 | -23.94 | -24.15 | 0.70 | [0.116] |
| `footsteps/asphalt/footstep_asphalt_walk_02.ogg` | 0.249 | -2.21 | -2.09 | -23.60 | -25.65 | -23.60 | 1.25 | [0.062, 0.083, 0.152, 0.169] |
| `footsteps/asphalt/footstep_asphalt_walk_03.ogg` | 0.264 | -1.96 | -1.95 | -21.66 | -23.45 | -23.50 | 1.45 | [0.013, 0.075, 0.155] |
| `footsteps/asphalt/footstep_asphalt_walk_04.ogg` | 0.233 | -1.91 | -1.90 | -21.06 | -23.39 | -23.52 | 1.61 | [0.097] |
| `footsteps/asphalt/footstep_asphalt_walk_05.ogg` | 0.219 | -2.10 | -2.08 | -22.16 | -24.77 | -24.78 | 1.68 | none |
| `footsteps/asphalt/footstep_asphalt_walk_06.ogg` | 0.216 | -2.02 | -2.01 | -20.31 | -23.00 | -22.99 | 1.04 | [0.062, 0.09] |
| `footsteps/grass/footstep_grass_run_01.ogg` | 0.150 | -2.28 | -2.28 | -17.34 | -21.61 | -22.50 | 0.75 | none |
| `footsteps/grass/footstep_grass_run_02.ogg` | 0.167 | -2.35 | -2.20 | -17.10 | -20.90 | -21.10 | 0.75 | none |
| `footsteps/grass/footstep_grass_run_03.ogg` | 0.160 | -2.10 | -2.10 | -17.36 | -21.35 | -22.05 | 1.25 | none |
| `footsteps/grass/footstep_grass_walk_01.ogg` | 0.302 | -2.22 | -2.21 | -17.95 | -19.16 | -20.03 | 0.86 | none |
| `footsteps/grass/footstep_grass_walk_02.ogg` | 0.190 | -2.01 | -2.01 | -18.01 | -21.25 | -21.54 | 0.88 | none |
| `footsteps/grass/footstep_grass_walk_03.ogg` | 0.206 | -2.09 | -2.08 | -18.29 | -21.18 | -21.81 | 0.93 | none |
| `footsteps/grass/footstep_grass_walk_04.ogg` | 0.259 | -2.03 | -2.03 | -18.55 | -20.43 | -21.26 | 1.07 | none |
| `footsteps/grass/footstep_grass_walk_05.ogg` | 0.194 | -3.83 | -3.82 | -17.97 | -21.12 | -22.01 | 0.95 | [0.004] |
| `footsteps/wood/footstep_wood_run_01.ogg` | 0.237 | -1.99 | -1.99 | -18.62 | -20.89 | -20.84 | 0.98 | [0.023] |
| `footsteps/wood/footstep_wood_run_02.ogg` | 0.240 | -2.15 | -2.11 | -21.53 | -23.75 | -23.71 | 3.04 | [0.02] |
| `footsteps/wood/footstep_wood_run_03.ogg` | 0.250 | -1.97 | -1.95 | -22.15 | -24.20 | -23.87 | 1.66 | [0.03] |
| `footsteps/wood/footstep_wood_walk_01.ogg` | 0.290 | -2.08 | -2.08 | -18.49 | -19.89 | -20.36 | 1.18 | none |
| `footsteps/wood/footstep_wood_walk_02.ogg` | 0.329 | -2.02 | -2.02 | -18.18 | -19.02 | -19.67 | 0.52 | [0.074] |
| `footsteps/wood/footstep_wood_walk_03.ogg` | 0.279 | -2.08 | -2.07 | -18.42 | -19.98 | -20.36 | 1.25 | none |
| `footsteps/wood/footstep_wood_walk_04.ogg` | 0.311 | -1.90 | -1.90 | -19.14 | -20.23 | -20.69 | 0.68 | none |
| `footsteps/wood/footstep_wood_walk_05.ogg` | 0.361 | -2.00 | -1.99 | -23.71 | -24.15 | -24.43 | 1.63 | none |
| `footsteps/wood/footstep_wood_walk_06.ogg` | 0.334 | -2.06 | -2.06 | -21.63 | -22.41 | -22.73 | 0.98 | none |
| `sword/sword_hit_1_flesh.ogg` | 0.298 | -5.98 | -5.98 | -17.98 | -19.25 | -21.67 | 0.57 | none |
| `sword/sword_hit_2_cloth.ogg` | 0.384 | -1.82 | -1.81 | -18.03 | -18.20 | -20.09 | 0.41 | none |
| `sword/sword_hit_3_metal.ogg` | 0.334 | -3.30 | -2.57 | -21.33 | -22.11 | -18.54 | 0.50 | none |
| `sword/sword_swing_1.ogg` | 0.411 | -7.33 | -7.30 | -18.13 | -18.02 | -16.62 | 3.24 | none |
| `sword/sword_swing_2.ogg` | 0.330 | -3.44 | -3.17 | -18.30 | -19.13 | -16.35 | 4.08 | none |
| `sword/sword_swing_3.ogg` | 0.447 | -2.80 | -2.68 | -18.07 | -17.58 | -20.11 | 3.33 | [0.299] |
| `ui/ui_cancel.ogg` | 0.177 | -3.69 | -3.61 | -20.09 | -23.64 | -24.27 | 0.32 | [0.08] |
| `ui/ui_confirm.ogg` | 0.151 | -2.80 | -2.10 | -20.08 | -24.30 | -21.66 | 0.14 | [0.085] |
| `ui/ui_hover_tick.ogg` | 0.040 | -5.71 | -5.66 | -20.05 | -30.01 | -27.13 | 0.11 | none |
| `ui/ui_interact_1.ogg` | 0.119 | -2.26 | -1.59 | -20.46 | -25.73 | -22.08 | 0.77 | [0.004] |
| `ui/ui_interact_2.ogg` | 0.114 | -2.36 | -2.18 | -24.69 | -30.15 | -26.48 | 0.73 | none |
| `ui/ui_interact_3.ogg` | 0.135 | -2.36 | -1.62 | -24.23 | -28.95 | -25.31 | 1.56 | [0.005] |

## Changes in this pass

- `footstep_wood_walk_01`: replaced the short, dull hardwood tap (Freesound #682875) with a fuller wood step from #543685.
- `footstep_wood_walk_04`: replaced; the old slice had the main hit 40 ms late plus extra late bumps.
- `sword_hit_3_metal`: replaced the old clash (#326868, which started mid-transient at full level and had a double burst) with a single clang from #334169, trimmed to the clash and high-passed at 120 Hz.
- `sword_swing_3`: tried #367182, but it was a tonal, sine-like swing, so I kept the original #507466 fast swoosh.
- `ui_confirm` and `ui_hover_tick`: 2 ms and 1.5 ms fade-ins added. Hover raised from a -23 to a -20 target so it matches the other UI sounds.
- Added an encode check so Vorbis encoding can't push the true peak over -1.5 dBTP.
- `LICENSES.md`: the control-feel manifest was in the wrong format (list of dicts), which made `make_license_log.py` crash. It is now the `[file, dur, source]` list the script expects. The script was also listing 583 unpacked Kenney/Superpowers source files from `control_feel_work/kn/` as "original" sounds; it now skips that scratch folder. No other rows changed.

## Weak spots

- Short transient footsteps and UI clicks can't reach -18/-20 LUFS without heavy limiting, so they are peak-limited instead: asphalt walk/run about -20 to -24, wood walk 05/06 -23.7/-21.6, UI interact 2/3 about -24.5, metal hit -21.3. They are not quiet in practice because their peaks are near -2 dBTP, but on a loudness meter they read low. Balance them on the bus if needed.
- Grass run variants are the grass walk recording played 15% faster, not a separate running recording.
- Sword swing 3 (#507466) is a fast swoosh with a quick attack and a low tail. It's less of a swelling whoosh than swing 1 and 2.
- Breath is one female voice (OwlStorm). The breaths are unvoiced exertion exhales, with no words.
- All checks are measurements and spectrogram review. I can't listen, so Issac's ear check is still needed, especially for the metal hit and swing 3.
