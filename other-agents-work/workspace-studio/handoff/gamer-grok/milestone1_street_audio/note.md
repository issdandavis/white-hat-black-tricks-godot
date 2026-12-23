# Milestone 1: Park-to-Cafe-Row Living Town — street-skate and town audio

MELON DIABLO (Sound & Music), Dec 18, 2026. Builds on the 31-clip skatepark pack (`audio-work/skatepark/out/`).
`godot_slice/` was not edited. Nothing was pushed to GitHub. ElevenLabs characters used: **0**.

All files: Ogg Vorbis q6, 44.1 kHz, stereo. Every source is a real Freesound recording whose page was checked as CC0 (see `audio-work/LICENSES.md`). No synthesized tones are used.

## Files

| File | Duration | Type | LUFS | True peak (dBTP) | Leading silence | Source / license |
|---|---|---|---|---|---|---|
| `skate_roll_asphalt_loop.ogg` | 5.50 s | loop | -18.5 | -2.0 | n/a | freesound #398883 "skateboard_ride.wav" by PHetish (CC0), gritty stretch 11.0-17.6 s; sidewalk-seam ticks from freesound #845526 "Street skateboarding jumps" by C-V (CC0), about every 0.55 s |
| `skate_curb_drop_01.ogg` | 1.35 s | one-shot | -18.7 | -1.9 | 0.1 ms | freesound #845526 by C-V (CC0), street landing at ~15.27 s with its rebound and street roll-away |
| `skate_curb_drop_02.ogg` | 1.32 s | one-shot | -18.7 | -1.9 | 0.2 ms | freesound #845526 by C-V (CC0), street landing at ~35.81 s with rebound |
| `skate_stair_clatter_01.ogg` | 1.61 s | one-shot | -19.1 | -1.5 | 0.1 ms | freesound #533978 "17 stair" by kaekhor (CC0), rapid step-down burst at 7.84-9.45 s; peaks gently limited |
| `skate_stair_clatter_02.ogg` | 2.49 s | one-shot | -18.6 | -1.7 | 0.0 ms | freesound #533978 "17 stair" by kaekhor (CC0), step-by-step descent at 25.86-28.35 s |
| `skate_board_toss_01.ogg` | 0.97 s | one-shot | -18.5 | -2.0 | 1.2 ms | freesound #717547 "SPRTSkate_Drop-skateboard-ground-concrete_01" by nico-audio (CC0), drop plus deck bounces, then a short asphalt roll-out from the asphalt loop |
| `skate_board_toss_02.ogg` | 0.90 s | one-shot | -18.5 | -1.9 | 1.1 ms | freesound #515233 "skateboards props" by nolimitkid (CC0), single deck slap, then a short asphalt roll-out |
| `skate_board_pickup_01.ogg` | 0.51 s | one-shot | -18.6 | -3.9 | 0.3 ms | tail snap from freesound #540777 by visionear (CC0) + hand/deck catch from freesound #495817 "skateboard noises.wav" by mealwyrm (CC0) |
| `skate_board_pickup_02.ogg` | 0.45 s | one-shot | -18.6 | -1.8 | 0.7 ms | tail snap from freesound #515229 "skateboard ollie" by nolimitkid (CC0) + catch from freesound #495817 by mealwyrm (CC0) |
| `amb_cafe_row_front_st_loop.ogg` | 26.00 s | loop | -25.1 (-25.0 by ffmpeg ebur128) | -7.7 | n/a | freesound #659004 "Wind at Ocean shore." by Tom_Kaszuba (CC0, coastal breeze, same family as the Harbor End beds) + #534479 "city street cafe outside seating area.wav" by Vital_Sounds (CC0, cafe murmur) + #640600 "Small_City_Birds_Distant_Vehicles_Ambient.wav" by gokalp_gonen (CC0, distant town, kept low) |
| `sfx_campus_class_bell.ogg` | 3.04 s | one-shot | -19.0 | -4.5 | 0.2 ms | freesound #253104 "Bell Tower at NC State University" by tithe (CC0), one tower strike at ~20.25 s with its warm decay; low rumble filtered, top softened |

Loop seams (decoded ogg): the sample step across the wrap is smaller than the median step inside the loop for both loops (asphalt 0.0024 vs 0.0038; Cafe Row 0.0008 vs 0.0025), so there is no click. The 50 ms level change across the wrap is 0.57 dB for Cafe Row. For the asphalt loop it is -4.6 dB, which is close to the loop's own typical 50 ms change of 3.4 dB because the gritty texture is naturally bumpy.

## Godot wiring notes for Gamer Grok

**Roll surface (asphalt / concrete / wood).** Keep three looping players: `skate_roll_concrete_loop`, `skate_roll_wood_loop`, `skate_roll_asphalt_loop`. Tag street and sidewalk colliders with `surface = "asphalt"` (park floor stays "concrete", cedar "wood"). On a surface change, crossfade the old loop out and the new one in over ~120 ms, keeping playback position in sync so speed changes stay smooth. Use the same speed mapping as the park rolls: volume_db = lerp(-30, 0, pow(s, 0.6)), pitch_scale = lerp(0.85, 1.25, s). Fade out over ~60 ms in the air.

**Curb drops.** When the board rolls off a curb or ledge edge and lands on the street (a small drop that is not an ollie), play `skate_curb_drop_01/02` round-robin, with pitch_scale randf_range(0.96, 1.04). Start it on the landing frame.

**Stair sets.** When the rider goes down a stair set without a trick, play `skate_stair_clatter_01/02` round-robin at the first step contact. `_01` is a quick burst (~0.3 s of hits, then roll-out); `_02` is a slower step-by-step descent. Match the choice to stair length if you like. Fade the roll loop down ~3 dB while the clatter plays.

**Mount / dismount.** On mount (drop the board to ride), play `skate_board_toss_01/02`. On dismount (pop the tail up and catch), play `skate_board_pickup_01/02`. Round-robin, +/-4% pitch.

**Zone ambience crossfade (Harbor End Skatepark <-> Cafe Row / Front St).** `amb_cafe_row_front_st_loop` is 26.00 s and -25 LUFS, the same as `amb_harbor_skatepark_morning/afternoon/dusk`. Put all four on the Ambience bus as looping players, started together. Drive the zone blend z from 0 (skatepark) to 1 (Cafe Row) by player position along the path between them, and use equal-power gains: skatepark beds *= cos(z*PI/2), cafe row *= sin(z*PI/2). Make a full zone change take about 2.5 s. Keep the existing morning/afternoon/dusk blend inside the skatepark side. Do not hard-switch.

**Campus class bell.** Play `sfx_campus_class_bell` once on daily schedule transitions (morning to afternoon, afternoon to dusk, class period changes), on the Ambience bus or SFX bus at about -3 dB so it stays subtle and distant. Do not loop it.

## Preview

`audio-work/previews/milestone1_street_audio_preview.mp3` (53 s): concrete roll, wood roll, asphalt roll (with seam ticks); curb drops 01/02; stair clatters 01/02; toss-downs 01/02; pick-ups 01/02; Harbor End morning -> 2.5 s equal-power crossfade -> Cafe Row / Front St -> crossfade -> Harbor End dusk (beds lifted ~7 dB for easy listening); campus class bell.

## Honest ear-check notes

- I checked these by waveform, spectrogram, envelope and loudness measurements. There is no audio playback or listening model on this computer, so nobody has heard them by ear yet. Issac's listen is still needed.
- The asphalt loop is built from a gritty real skateboard-ride recording. Its source surface is not labelled "asphalt" on the Freesound page, so please confirm by ear that it reads as rough street rather than just "grainy".
- Stair clatter 01 has a loud opening burst, so it sits at -19.1 LUFS after peak limiting (still within ~-18 to -19).
- The Cafe Row murmur comes from a real outdoor cafe recording that is band-limited above ~6 kHz, so it sounds a little soft on top. That suits a distant bed.
- The campus bell is one real tower strike with a warm ring, not a multi-note chime.
