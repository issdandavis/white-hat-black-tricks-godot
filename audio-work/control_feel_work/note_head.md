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

