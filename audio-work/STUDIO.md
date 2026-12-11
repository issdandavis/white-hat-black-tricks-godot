# Audio studio (MELON DIABLO)

Free Linux tools for cutting, arranging and mixing White Hat, Black Tricks sound. Work lives in this `audio-work/` folder. Do not edit `godot_slice/`.

FL Studio is not installed. It is Windows and Mac only, and it is paid. The free stand-ins on this Debian 13 box are **Ardour 8** (the main mixer, closest to an FL-style session), **LMMS** (music loops and instrument snippets) and **Audacity** (quick cuts and conversions). If Issac really wants FL project files, FL Studio can be tried later under Wine with his own license. That is not set up here.

## What's installed

| Tool | Version | Where it lives | How to launch |
|---|---|---|---|
| Ardour | 8.12.0 (`1:8.12.0+ds-1` from Debian trixie) | `/usr/bin/ardour`, `/usr/bin/ardour8-lua`, `/usr/bin/ardour8-export`, `/usr/bin/ardour8-new_session` | `ardour` (GUI), `ardour8-lua` (headless Lua) |
| Ardour LV2 plugins | same 8.12.0 package `ardour-lv2-plugins` | `/usr/lib/lv2/a-comp.lv2` and friends | loaded automatically |
| x42-plugins | `20240611+ds-1` | `/usr/lib/lv2/` (includes x42-dpl, meters, fil4, …) | loaded automatically |
| LSP plugins (LV2) | `1.2.21-5` (`lsp-plugins-lv2`) | `/usr/lib/lv2/lsp-plugins.lv2` | loaded automatically |
| Calf plugins | `0.90.3-4+b1` | `/usr/lib/lv2/calf.lv2` | loaded automatically |
| Zam plugins | `4.2+ds-1` | `/usr/lib/lv2/Zam*.lv2` | loaded automatically |
| SoX | 14.4.2 (`14.4.2+git20190427-5+b3`) | `/usr/bin/sox` | `sox` |
| FFmpeg | 7.1.5 (`7:7.1.5-0+deb13u1`) | `/usr/bin/ffmpeg` | already on the box |
| LMMS | 1.2.2 | extracted AppImage at `/workspace/gamedev/tools/lmms/squashfs-root/`, wrapper `/workspace/gamedev/bin/lmms` | `lmms` or `/workspace/gamedev/bin/lmms` |
| Audacity | 4.0.2 | extracted AppImage at `/workspace/gamedev/tools/audacity/squashfs-root/`, wrapper `/workspace/gamedev/bin/audacity` | `audacity` or `/workspace/gamedev/bin/audacity` |

LMMS and Audacity were already on the box as part of the portable gamedev toolkit in `/workspace/gamedev` (see `/workspace/gamedev/README.md`). Settings for those AppImages are kept under `/workspace/gamedev/tools/<app>/config` so they survive a box update. Both wrappers were checked: `lmms --version` prints `LMMS 1.2.2`, and `audacity --version` prints `Audacity4 4.0.2`.

Ardour, the plugin packs and SoX were installed from Debian trixie with apt.

### Dialogue-scene template (mixer layout)

`studio/templates/DialogueScene/` is a blank Ardour session used as the starting mixer for long-form dialogue:

- **Dialogue tracks** (Jules, Izack, Mara, Dean, Gus, Theo), each a stereo audio track routed into the Dialogue bus
- **Ambience**, **SFX** and **Music** tracks, routed to the master
- **Dialogue** bus with a light ACE Compressor (stereo): 2:1, 3 dB knee, −16 dB threshold, 15 ms attack, 120 ms release, +1 dB makeup (`urn:ardour:a-comp#stereo`)
- **Master** with x42-dpl Digital Peak Limiter (stereo), threshold −1 dB, true-peak mode on, so the ceiling is **−1 dBTP** (`http://gareus.org/oss/lv2/dpl#stereo`)

Rebuild it with:

```bash
/workspace/college-hacker-game/audio-work/tools/ardour_session.py --write-template
```

## Opening the GUI on this box

This machine has a graphical desktop. Check the display first (`echo $DISPLAY`; it is often `:8` on this box). Then:

```bash
# Put the portable gamedev tools on PATH if you want LMMS or Audacity too
export PATH="/workspace/gamedev/bin:$PATH"

# Ardour (open a session folder or the .ardour file)
ardour /workspace/college-hacker-game/audio-work/studio/templates/DialogueScene/DialogueScene.ardour
ardour /workspace/college-hacker-game/audio-work/scenes/mock_cafe_door/mock_cafe_door.ardour

# LMMS and Audacity
lmms
audacity
```

If there is no desktop session, a virtual display works for a smoke test (`xvfb-run -a ardour …`) but you will not see the window. JACK is present; Ardour sessions created by the script use the Dummy backend (`Silence`) so they also open without a sound card. In the GUI you can switch to the box's audio backend if you want to listen.

There is a memory-lock warning from Ardour (`ulimit -l`). It is noisy but has not blocked headless session work.

## Scripted workflow (cut and mix from a timing file)

`tools/ardour_session.py` builds an Ardour session from a JSON file of line files and start times, plus optional ambience, music and SFX. It is meant for full conversations and scenes: after it runs, open the session in the Ardour GUI and nudge fades, levels and overlaps by hand.

```bash
# Blank mixer template only
audio-work/tools/ardour_session.py --write-template

# Build a scene and bounce a mix
audio-work/tools/ardour_session.py audio-work/scenes/mock_cafe_door.json \
  --out audio-work/scenes \
  --export audio-work/scenes/mock_cafe_door/mix.wav
```

What the script does:

1. Runs `ardour8-lua` with `tools/ardour_build_session.lua` to create the session, tracks, Dialogue bus, compressor and limiter, and to set the session range.
2. Converts each clip to a 44.1 kHz stereo 32-bit float WAV under `interchange/<session>/audiofiles/`, applying per-clip `gain_db` if you set one. Track-level `gain_db` in the JSON is applied to the Ardour fader instead.
3. Writes Source and Region entries into the `.ardour` XML so each clip starts at the given time (Lua cannot import files headless; see below).
4. Reloads the session with `ardour8-lua` to make sure Ardour accepts it.
5. Optionally bounces the session range with `ardour8-export` to a float WAV.

Timing JSON shape (paths may be absolute, or relative to the JSON file or to `audio-work/`):

```json
{
  "name": "my_scene",
  "sample_rate": 44100,
  "tracks": { "Ambience": { "gain_db": -8 }, "Music": { "gain_db": -18 } },
  "ambience": { "file": "ambience/amb_cafe_interior.ogg", "start": 0.0 },
  "music":    { "file": "music/harbor_day_theme.ogg", "start": 0.0 },
  "lines": [
    { "file": "voice/…/izack_01.ogg", "start": 1.4, "track": "Izack" },
    { "file": "voice/…/mara_01.ogg",  "start": 7.8, "track": "Mara", "gain_db": -1 }
  ],
  "sfx": [
    { "file": "sfx/doors/door_cafe_open_1.ogg", "start": 0.6 }
  ]
}
```

A working example is `scenes/mock_cafe_door.json`, built into `scenes/mock_cafe_door/`.

That mock was used to prove the scripted path on this box: Lua created the mixer, the clips were placed on Izack, Mara, Ambience, SFX and Music, `ardour8-lua` reloaded the session without error, and `ardour8-export` wrote `scenes/mock_cafe_door/mix.wav` (48.25 s, 44.1 kHz stereo float). The bounce has sound at every placed cue, and the sample peak sits at −1.0 dBFS, which matches the true-peak limiter ceiling. The file is 48 s long because the cafe ambience loop is 48 s; it is a studio test, not a finished scene mix.


Target loudness for finished game files is unchanged: music −14 LUFS, ambience −26 to −30 LUFS, SFX and voice −18 LUFS, all 44.1 kHz stereo `.ogg`. The limiter is a safety ceiling, not a substitute for those levels.

### Headless Lua: what works, and what does not

Confirmed with Ardour 8.12's `ardour8-lua` on this box:

- `AudioEngine:set_backend("None (Dummy)", "", "")` then `AudioEngine:start()`
- `create_session(dir, name, sample_rate)` / `load_session(dir, name)` / `save_state("")` / `close_session()`
- `Session:new_audio_track` and `Session:new_audio_route` (for the Dialogue bus)
- Connecting a track's outputs to a bus with `Port:disconnect_all` and `Port:connect`
- `ARDOUR.LuaAPI.new_plugin` plus `add_processor_by_index` and `set_processor_param`
- Session range via `maybe_update_session_range`
- Export of that session with `ardour8-export`

Not available headless: `Editor:do_import` (GUI only), and `SourceFactory` is not bound in Lua, so files have to be placed by writing the session XML (which this helper does) or later by hand in the GUI.

## LMMS and Audacity, quickly

- **LMMS** is the better tool for writing short music loops and instrument hooks, then exporting WAV/OGG into `audio-work/music/`. It can render a project from the command line: `lmms render song.mmpz -f ogg -o out.ogg`.
- **Audacity** is handy for one-off cuts, fades and conversions. For repeatable scene assembly, prefer `ardour_session.py` plus the Ardour GUI so the session stays in one place.

Issac asked for an FL Studio setup for snippets, cutting and mixing. On Linux, use LMMS or Ardour for snippets, Audacity or Ardour for cutting, and Ardour for scene mixing.
