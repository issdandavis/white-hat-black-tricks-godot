# White Hat, Black Tricks: audio direction + cue sheet (first pass)

By MELON DIABLO (sound dept). Everything here is **synthesized from code**: no samples, no licences, safe to ship.
Regenerate/tweak with `audio/tools/build_all.sh` (see "Tools" below). Preview everything in one file: `audio/preview_reel.mp3` (about 90 s).

## 1. Musical identity

*Warm, small-town, a little dusty, with a cold blue edge when the keyboard comes out.*

| Space | Sound | Why |
|---|---|---|
| **Harbor End by day** (`campus_day`) | Lo-fi chill: swung 82 BPM boom-bap, FM electric piano on jazzy 9th chords (Cmaj9, Am9, Dm9, G13, a borrowed Fm9 for the "bittersweet new-town" turn), sub bass, vinyl dust, tape wobble. | Moving-in, coffee, the Sims-style daily routine. It has to survive hours of looping, so it is sparse and the melody drops out for two bars each cycle. |
| **Harbor End by night** (`night_town`) | Slow 72 BPM dream pop/synthwave-lite: wide detuned pads, FM bells in a long delay, half-time soft kick, a distant low bell (the Tide Clock) every 8 bars. D minor/F major colour. | Empty streets, neon, the last bus. Same town, lonely instead of cosy. |
| **CampusOS / hacking** (`campusos_tension`) | 100 BPM minor-key (Em, Cmaj7, Am7, B sus unresolved) synth arp, pumping saw bass sidechained to a heartbeat kick, clap, data blips. Stays *tense, not aggressive*: it is a sandbox and Jules is a white hat. The second 8 bars add a small lead motif. | The player is concentrating on code. Rhythmic but not distracting, and the unresolved B sus makes the loop restart feel like "one more try". |

**Motifs (reused across cues so the game sounds like one game):**
* **The "ding-up" figure**: rising Cmaj7 arpeggio of bells (C-E-G-B). It is in the CampusOS boot chime, login success, `stinger_access_granted` and `stinger_mission_complete`. Good = it goes *up*.
* **The "ding-down" figure**: descending G-E-C-G. It is in the shutdown sound and the fail/alert cues. Danger = tritone and square-wave beeps (alert) or a dissonant swell (caught).
* **Punching up, not down**: success cues are warm and bright; failure cues are blunt and short, never mocking. No cruelty stings: the game's reputation system is about *who* you hit, so the audio never rewards punching down.

**Mix rules:** music at **-14 LUFS** integrated, -1.5 dBFS ceiling (the Music bus sits at -6 dB in game). Ambience beds at -26 to -30 LUFS. UI/SFX are peak-normalised (key clicks -16 dBFS peak, chimes -4 to -7). All music/ambience loops are **sample-exact seamless** (effects tails wrap), at 44.1 kHz stereo Ogg Vorbis (about q6).

## 2. Findings in the current project (what already makes sound)

* **No music, no buses.** `project.godot` has no audio bus layout, so everything plays on `Master`.
* `scripts/ambience.gd` (`class_name Ambience`, built in `main.gd` ~L101 as `amb`, `amb.setup(world, self)`): 22 kHz mono **WAV** loops from `res://audio/*.wav`. `day_player` / `night_player` (`AudioStreamPlayer`, cross-faded by `set_daylight(clock.daylight())` every frame at `main.gd` ~L395), 3D emitters at `world.sound_spots[...]` for `laundromat`, `cafe`, `neon`, `radio` (Jules's apartment radio), the bus `engine` and `chime` (parented to `world.refs["bus"]`), and a one-shot `sfx` player used via `amb.play(path, db)`.
* One-shots in use: `ui_blip.wav` (`beats.gd` ~L577 cafe order, ~L695 workshop, `_on_choice` for every menu pick), `hit.wav` (`beats.gd` ~L163 couch-wrestle push, ~L320/329 punches), `amb.chime.play()` (bus arrivals, `beats.gd` ~L430, 475, 780).
* **CampusOS is totally silent**: `scripts/terminal.gd` (`CampusTerminal`, a `CanvasLayer`, `layer = 10`) has `open()`, `close()`, `closed` signal, a `LineEdit input` (`text_submitted` -> `_on_command`) and `_on_bridge(tag, ok, data)` with tags `health`, `lab`, `transit`, `run`. Commands: `help status lab submit transit run workshop done clear exit`.
* `scenes/intro.tscn` (`scripts/intro.gd`, ~69 s Moving Day cinematic) has no sound either.
* Places that want identity (from `town_data.gd` districts + `world_builder.gd`): Cafe Row (`caferow`), Old Mill Square (`downtown`, skate plaza), College Hill / Harbor State (`college`), Larkspur Heights (`heights`), Cedar Spur Yards (`yards`, KettleCloud DC-1 building), Ferry Landing (`waterfront`, Tide Clock). Time system: `DayNight.daylight()` (0 at night, 1 midday, sunrise ~6:00, sunset ~21:00); last bus 23:45.
* Old WAVs are 22 kHz mono and sound thin. They are untouched. I did not edit any engine script or scene.

## 3. Bus layout

```
Master
 |- Music     -6 dB   loops + (stingers duck it by -9 dB for their length)
 |- Ambience  -3 dB   beds below, and (suggested) the existing Ambience players
 |- SFX        0 dB   world one-shots, 3D emitters (bus engine, chime...)
 |- UI        -2 dB   CampusOS terminal, menus, toasts
 '- Voice       0 dB   reserved for future VO
```
`HarborAudio.ensure_buses()` creates this at runtime (no `.tres` needed). Optional later: a `Reverb` (small room) on `SFX`, a `Compressor` on `Master`, and `HarborAudio.muffle_music(true)` while CampusOS is open (low-pass on `Music`).

## 4. Cue sheet

Durations are as rendered. "Loop" files are seamless: set `loop = true` (the director does this).

### Music (`audio/music/`, bus **Music**)
| File | Loop? | Length | Hook (what I found) |
|---|---|---|---|
| `campus_day.ogg` | loop | 46.8 s | Default outdoor track while `clock.daylight() > 0.35`. Choose with `HarborAudio.music_for(clock.daylight(), terminal.is_open)` from `main.gd` near the `amb.set_daylight(...)` call (~L395), every second or so. |
| `night_town.ogg` | loop | 53.3 s | Same call, `daylight <= 0.35` (roughly 21:20 to 05:40 with the current `daylight()` curve; tune the 0.35 threshold). Also good for the last-bus ride (`beats.gd` `_ride_*`). |
| `campusos_tension.ogg` | loop | 38.4 s | While `CampusTerminal.is_open` (`terminal.open()` -> play; `terminal.closed` signal -> go back to `music_for(...)`). Best used for the lab (`lab` command) and the fixed-clock workshop. |
| `stinger_discovery.ogg` | one-shot | 4.5 s | Evidence/clue found: `state.flags["rode_last_bus"] = true` (`beats.gd` ~L425), `heard_bus_detail`, transit log parsed (`transit` tag). |
| `stinger_access_granted.ogg` | one-shot | 3.3 s | Lab/hack success: `_on_bridge` tag `lab` with `passed == true`, `transit` unlocked. |
| `stinger_mission_complete.ogg` | one-shot | 4.6 s | `beats.workshop_done()` success, end of the "last bus runs empty?" arc, day-end summary. |
| `stinger_alert_caught.ogg` | one-shot | 4.9 s | Reserved for the defender/"caught" state in the design doc (not in the Godot slice yet). Do not use for ordinary lab failures. |

### CampusOS + UI SFX (`audio/sfx/`, bus **UI** unless noted)
| File | Length | Hook |
|---|---|---|
| `ui_campusos_boot.ogg` | 3.7 s | First `terminal.open()` of a session (the welcome text prints at the same time). |
| `ui_window_open.ogg` / `ui_window_close.ogg` | 0.35 / 0.33 s | Later `terminal.open()` / `close()` calls. |
| `ui_campusos_shutdown.ogg` | 2.4 s | `exit`/`quit`/`logout` command only (not Esc). |
| `ui_key_click_1..4.ogg` | 0.10 s each | `terminal.input.text_changed` (pick random, pitch jitter +/-4%). `HarborAudio.play_key()` does this. |
| `ui_key_enter.ogg` | 0.16 s | `input.text_submitted` / `_on_command`. `play_key("enter")` |
| `ui_key_backspace.ogg` | 0.09 s | `text_changed` when text got shorter. `play_key("backspace")` |
| `ui_terminal_tick.ogg` | 0.05 s | Per character, for a future typewriter effect in `_println`. |
| `ui_terminal_type_burst.ogg` | 1.2 s | When a command prints a long block (`help`, lab results, `transit`). |
| `ui_login_success.ogg` | 1.4 s | `_on_bridge` `health`/`health_quiet` (CampusOS online). |
| `ui_login_fail.ogg` | 0.5 s | `_offline()` (CampusOS offline / no connection). |
| `ui_check_pass.ogg` / `ui_check_fail.ogg` | 1.25 / 0.3 s | Each `✔` / `✘` line in the lab checks loop. Play the pass ding for the first ✔ only if you do not want a machine-gun; stagger by 0.12 s. |
| `ui_submit_upload.ogg` | 1.7 s | `submit` command ("Submitting to the sandbox grader..."). |
| `ui_alert_intrusion.ogg` | 1.6 s | Sandbox error replies (`data.has("error")`), later the defender spotting a trace. |
| `ui_notification.ogg` | 2.0 s | New message/appointment pings, `main.say()` from a phone-type source. |
| `ui_toast.ogg` | 0.16 s | `main.toast(text)` (`main.gd` ~L185). |
| `ui_menu_move.ogg` / `ui_menu_select.ogg` | 0.05 / 0.26 s | `choice_menu.gd` focus move / pick; replaces `ui_blip.wav` in `beats._on_choice`. |
| `sfx_push_thump.ogg` (bus **SFX**) | 0.28 s | Couch wrestle push (`beats.gd` ~L163, `amb.play("res://audio/hit.wav", -10)`). Keep `hit.wav` for punches. |

### Ambience (`audio/ambience/`, bus **Ambience**, all loops)
| File | Length | Hook |
|---|---|---|
| `amb_harbor_waterfront.ogg` | 28 s | Ferry Landing district (`waterfront`) and the boardwalk/pier near the Tide Clock: waves, wind, pilings, far gulls, buoy bell, one distant ferry horn. Fade in by distance to the district rect (`TownData.DISTRICTS`). |
| `amb_campus_quad_day.ogg` | 26 s | College Hill / Harbor State quad in daylight: leaves, wind, bird species, distant chatter, a skateboard roll-by. Fade out at dusk with `daylight`. |
| `amb_campusos_room.ogg` | 20 s | Under the UI while CampusOS is open (and could play in Jules's bedroom near the PC): fan, 60 Hz mains hum, drive ticks, faint coil whine, quiet network chirps. `set_ambience("campusos_room", terminal.is_open, -6.0)` |

Existing `city_day`, `night`, `cafe`, `laundromat`, `neon_buzz`, `apartment_radio`, `bus_*` WAVs stay as they are. Idea for later: layer `amb_campus_quad_day` on top of `city_day` when on College Hill instead of replacing it.

## 5. Integration (HarborAudio, a new file; nothing existing was edited)

`audio/harbor_audio.gd` is a drop-in director (tested headless in Godot 4.7.2: buses, music crossfade, stinger ducking, ambience beds, SFX pool all run without errors).

1. **Import:** run `godot --headless --path . --import` once (or just open the editor). Godot generates the `.ogg.import` files.
2. **Register:** Project Settings > Autoload > add `res://audio/harbor_audio.gd` as `HarborAudio` (or `add_child(HarborAudio.new())` in `main.gd`).
3. **Hook points** (suggested; Gamer Grok owns these files):

```gdscript
# main.gd, where the terminal is created (~L123):
terminal.closed.connect(func():
	player.frozen = false
	HarborAudio.set_ambience("campusos_room", false)
	HarborAudio.muffle_music(false)
	HarborAudio.play_music(HarborAudio.music_for(clock.daylight(), false)))

# main.gd, in the code path that opens the terminal (~L520, `terminal.open()`):
HarborAudio.play_sfx("ui_campusos_boot")            # or "ui_window_open" after the first time
HarborAudio.play_music("campusos_tension", 1.0)
HarborAudio.set_ambience("campusos_room", true, -6.0)

# main.gd _process, next to amb.set_daylight(...) (~L395), about once a second:
if not terminal.is_open:
	HarborAudio.play_music(HarborAudio.music_for(clock.daylight(), false))   # no-op if unchanged

# terminal.gd _build_ui(), after input is created:
input.text_changed.connect(func(_t): HarborAudio.play_key())
input.text_submitted.connect(func(_t): HarborAudio.play_key("enter"))

# terminal.gd _on_bridge: lab results
HarborAudio.play_sfx("ui_check_pass" if checks[k] else "ui_check_fail")   # per check line
if data.get("passed", false): HarborAudio.play_stinger("access_granted")

# main.gd toast():
HarborAudio.play_sfx("ui_toast")
```

4. **Optional tidy:** point the existing `Ambience` players at the new buses (`day_player.bus = "Ambience"`, the 3D emitters `.bus = "Ambience"`, `engine/chime .bus = "SFX"`, `sfx.bus = "SFX"`) so the options menu can have Music / Ambience / SFX sliders. Existing `Ambience.looped()` casts to `AudioStreamWAV`, so new `.ogg` beds go through `HarborAudio`, not `Ambience.looped`.
5. **Options sliders:** `AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), linear_to_db(v))`.
6. **Looping files in the editor:** the director sets `AudioStreamOggVorbis.loop = true` in code. If you prefer, set Import > Loop for the music and ambience `.ogg`.

## 6. Audio-as-security ideas (optional, for the defender/security design)

* Give the AI defender a **signature sound** (a low 2-note pulse from `ui_alert_intrusion`) that gets faster as the trace nears. The player learns to *hear* a trace before the UI shows it.
* Audio "tells" for the sandbox: `ui_login_fail` for a bad check, `ui_check_pass` stacks rising pitch for each correct step (pitch_scale 1.0 -> 1.25), so the lab feels like solving a lock.
* Accessibility: every alert has a visual twin; never rely on audio alone.

## 7. Tools

`audio/tools/` (Python 3.13, numpy, scipy, soundfile, pyloudnorm, ffmpeg with libvorbis/libmp3lame):

| Script | What |
|---|---|
| `synthlib.py` | oscillators (PolyBLEP saw/square, FM bells, FM e-piano), filters, convolution reverb, delay, sidechain duck, tape wobble, circular loop buffers, LUFS master + limiter, Ogg writer |
| `gen_music.py` | the 3 loops + 4 stingers (run with a name to do one: `python3 gen_music.py night_town`) |
| `gen_sfx.py` | all UI/CampusOS SFX |
| `gen_ambience.py` | the 3 beds |
| `make_reel.py` | builds `preview_reel.mp3` |
| `verify.py` | QA table: length, LUFS, peak, loop-seam continuity |
| `analyze.py` | `python3 analyze.py file.ogg out.png` loudness + spectrogram |
| `build_all.sh` | everything, deterministic (fixed seeds) |

Easy tweaks: tempo and chords are at the top of each function in `gen_music.py` (`bpm`, `prog`, `C`/`CH` dicts), per-layer loudness is the `lvl=` (dBFS RMS) in each `mixes` dict, melodies are the `mel`/`motif` lists.

## 8. Honest limits / next steps

* This is **procedural synth, not recorded music**. It is clean, in tune, mixed and loops perfectly, but the timbres are "good game-jam / lo-fi playlist", not a hired band. The electric piano, bells and pads are the strongest; drums and the plucked melody are the weakest; the gulls/birds/crowd murmur in the ambience are stylised, not field recordings.
* No vocals, no voice acting. For those: **ElevenLabs** (character VO for Jules, Mara, Theo*, the bus announcer, a CampusOS voice), **Suno** (a title theme, a diegetic radio/cafe playlist with lyrics, a Lyric-venue band). The `Voice` bus is ready.
* Biggest quality wins next: (1) replace `apartment_radio.wav` and the cafe/laundromat WAVs (22 kHz mono) with the same-style stereo OGG ones, (2) Suno stems of `campus_day` as the reference, then re-score by hand, (3) footsteps/surface sounds (skate grind, board land, doors, fridge, washers), none made yet, (4) a dynamic stem layering system (the hacking track split into arp/bass/drums so intensity follows the lab score), (5) real field-recorded gulls/water/crowd.
* I could not audition on speakers: levels were verified with loudness meters, spectrograms and seam checks, and the director was verified in headless Godot, but a human ear pass is still needed.
