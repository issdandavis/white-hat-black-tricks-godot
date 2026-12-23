# Tribute room (Harbor End memory room): scene audio handoff for Gamer Grok

From MELON DIABLO, Dec 18, 2026. Issac asked to bring his late friend into *White Hat, Black Tricks* ("I want him to live on in my game") and then said "Add it in. Do what you need to get the whole scene gameifed."

**Nothing in `godot_slice/` was changed.** Everything here is in `audio-work/scenes/tribute_room/` for Gamer Grok to copy in and wire.

## 1. What this is
A quiet, optional memory room in Harbor End: a cluttered hangout with two acoustic guitars, a small floor amp and cables, a couch, a bare mattress, a black leather jacket with a red patch, and rain on the window. The music is **the real recording** of Issac's friend playing and singing with a second guitarist (Issac's clip, 2:04). No generated music, no synth, no score added on top.

Tone rules for this room (heavy-moment rules): room tone and silence carry it. No stingers, no choir, no drones, no fail sound, no score swell. The song is never talked over.

## 2. Files and where they go
Suggested install folder: `res://audio/tribute/` (Gamer Grok's choice; keep names).

| File (in this folder) | Length | Integrated | True peak | Use |
|---|---|---|---|---|
| `tribute_jam_full.ogg` | 124.7 s | -14.3 LUFS | -1.5 dBTP | The full cleaned recording, plays once, diegetic from the cassette / the room |
| `tribute_jam_loop.ogg` | 18.0 s | -14.2 LUFS | -1.9 dBTP | Seamless loop of the instrumental break (source 1:25.0 to 1:44.0), bed for the strum-along |
| `sfx/room_tone_tribute_loop.ogg` | 30.2 s | -26.1 LUFS | -12.0 dBTP | Quiet room tone with faint rain on the window, loops |
| `sfx/guitar_pickup_setdown.ogg` | 1.25 s | -24.2 LUFS | -7.0 dBTP | Inspecting / picking up a guitar (wooden body taps) |
| `sfx/guitar_strum_01.ogg` | 1.60 s | -23.7 LUFS | -5.8 dBTP | Strum-along chord 1 |
| `sfx/guitar_strum_02.ogg` | 1.70 s | -21.7 LUFS | -6.3 dBTP | Strum-along chord 2 |
| `sfx/guitar_strum_03.ogg` | 1.70 s | -21.8 LUFS | -5.9 dBTP | Strum-along chord 3 |
| `sfx/amp_click_hum_on.ogg` | 2.50 s | -43.0 LUFS | -9.1 dBTP | Amp switch on + soft hum settling |
| `sfx/amp_click_off.ogg` | 1.70 s | -34.1 LUFS | -7.5 dBTP | Amp switch off, hum stops |
| `sfx/floor_couch_sit.ogg` | 2.60 s | -29.1 LUFS | -7.8 dBTP | Sitting down on the floor by the couch |
| `sfx/tape_deck_play.ogg` | 1.30 s | -32.1 LUFS | -7.4 dBTP | Pressing play on the cassette / recorder |

All .ogg, Vorbis, 44.1 kHz stereo (same as the rest of the pack). Machine-readable list: `tribute_scene_manifest.json`.
Previews for Issac: `preview_tribute_scene.mp3` (46 s scene walk-through) and `preview_tribute_jam_full.mp3` (the full cleaned song).

Lyric map of the full recording (from the earlier viewing notes), seconds from start:
0:03 "Sounds familiar" · 0:11 · 0:19 · 0:27 · 0:35 chorus · 0:52 · 1:01 · 1:10 "You and me fell like Portland rain..." · 1:18 chorus · **1:25 to 1:44 instrumental break (the loop)** · 1:44 · 1:52 to end.

Cleanup done on the recording: de-clip, 70 Hz high-pass for phone handling rumble, gentle 2:1 compression, level to about -14 LUFS. At about 1:46 the right channel caught a handling bump that clipped and rumbled; for 1:46.3 to 1:48.6 the right channel is replaced by the left channel (crossfaded), so the bump is gone. A short quiet dip right after it is in the original and was left alone. Nothing was pitch-shifted, re-sung, or replaced.

## 3. Playable loop
1. **Find it.** An unmarked door or stair in Harbor End (Gamer Grok picks the spot; upstairs over a shop fits). Prompt: `[E] go in`.
2. **Enter.** Over 2.5 s, fade the town music (`Music` bus players) and street ambience down to silence, and fade `room_tone_tribute_loop.ogg` in. Leave about 1 s of just room tone before anything else.
3. **Look around (all optional).** Each prop is an inspect point using the existing prompt pill / inspect pattern:
   - Acoustic guitar A / guitar B: `guitar_pickup_setdown.ogg`. Flavor: "Two acoustics. One has a capo still clamped on the second fret."
   - Floor amp: first look turns it on (`amp_click_hum_on.ogg`), next look turns it off (`amp_click_off.ogg`). Flavor: "Small practice amp. The gain knob is taped at three."
   - Leather jacket with red patch on the couch arm: no sound or a very soft cloth moment (reuse `floor_couch_sit.ogg` at -10 dB if wanted). Flavor: "Black leather, red patch on the shoulder. Still holds its shape."
   - Mattress, cables, window with rain: text only, room tone carries it.
   Flavor lines are placeholders for Issac to approve or rewrite. Keep them plain and kind; no jokes, no mention of how he died unless Issac writes it.
4. **Sit on the floor by the couch.** `floor_couch_sit.ogg`. Prompt: `[E] sit on the floor`. Two choices, both fine:
   - **Play the tape**: `tape_deck_play.ogg`, then `tribute_jam_full.ogg` from the start, uninterrupted. Player can stand up any time; standing fades the song out over 1.5 s.
   - **Pick up the guitar and play along**: `tribute_jam_loop.ogg` fades in over 1.0 s. Three soft chord prompts appear in time with the loop (suggested at 0.0 s, 6.0 s, 12.0 s of each 18 s pass, repeating). Pressing the matching input plays `guitar_strum_01/02/03.ogg`. **No fail state, no score, no timer penalty**: a missed or late press just does nothing, and the loop keeps playing. Leaving the guitar ends it with a 1.5 s fade.
5. **Keepsake.** After either the full song has played through once, or two passes of playing along, the worn guitar pick (or the cassette) becomes takeable. `Inventory.add(state, "tribute_guitar_pick")` and set `state.flags["tribute_room_heard"] = true`. It shows up in the dorm room as a small desk/shelf item (Graphy 2). Replay is always allowed.
6. **Leave.** Room tone fades out over 2.0 s, town music and ambience come back over 3.0 s. Let it breathe; no sting on exit.

## 4. Godot 4.7 wiring notes
Buses in the live build are created at runtime by `Ambience.make_buses()` in `scripts/ambience.gd`: `Music` (-6 dB), `Ambience` (-3 dB), `SFX` (0 dB), `UI` (-2 dB), all sending to Master. There is no `default_bus_layout.tres`.

- **Room tone:** `AudioStreamPlayer` (non-positional is fine inside the interior), bus `Ambience`, stream `Ambience.ogg_loop("res://audio/tribute/sfx/room_tone_tribute_loop.ogg")`, volume 0 dB.
- **Full song:** `AudioStreamPlayer3D` placed at the cassette/recorder prop, bus `Music`, loop off, `unit_size` 3.0, `max_distance` 14, volume -2 dB.
- **Instrumental loop:** `AudioStreamPlayer3D` at the floor spot by the couch, bus `Music`, `Ambience.ogg_loop(...)`, volume -4 dB so the player's strums sit on top.
- **Strums and prop sounds:** `AudioStreamPlayer3D` at the prop, bus `SFX`, volume 0 dB (files are already peaked around -6 to -9 dBTP). Strums: do not retrigger faster than 150 ms.
- **Town music duck on enter:** `Ambience` already fades music with `set_music(minute, on_block, heavy, delta)` over 2.5 s for heavy beats. Easiest: while inside the tribute room, drive the music players down the same way (treat it like `heavy = 1`), and also fade the exterior ambience players to -60 dB over 2.5 s. Restore on exit over 3.0 s.
- **Loop flag:** loops must set `.loop = true` on the Ogg stream (as `Ambience.ogg_loop` does); the files themselves have no loop metadata.
- **Interact keys:** follow `interiors.gd` style, e.g. `tribute:sit`, `tribute:tape`, `tribute:guitar`, `tribute:amp`, `tribute:jacket`, `tribute:keep`.

## 5. Visual notes for Graphy 2
Cluttered small room, warm lamp light, grey rain on the window. Props: two acoustic guitars (one with capo), small floor amp with cables, worn couch, bare mattress on the floor, black leather jacket with a red patch on the couch arm, a cassette/recorder, and a worn guitar pick as the keepsake. Lived-in, not grim; no drug props needed.

## 6. Open points for Issac
- Please listen to both previews. I checked levels, peaks, waveforms and loop joins by measurement and waveform/spectrum view, but nobody has done a listening pass yet.
- Approve or rewrite the placeholder flavor lines, and decide whether the friend's name appears anywhere.
- The recording is Issac's personal clip of his friend. Fine for the prototype; confirm before any public release.
