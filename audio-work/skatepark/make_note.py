import json
q = {r['file']: r for r in json.load(open('qa/qa_results.json'))}
man = {m[0].split('/')[-1]: m[2] for m in json.load(open('../tools/skatepark_manifest.json'))}
order = ['skate_roll_concrete_loop','skate_roll_wood_loop','skate_push_01','skate_push_02','skate_push_03','skate_push_04','skate_ollie_pop_01','skate_ollie_pop_02','skate_ollie_pop_03','skate_land_concrete_01','skate_land_concrete_02','skate_land_concrete_03','skate_land_wood_01','skate_land_wood_02','skate_grind_metal_loop','skate_grind_stone_loop','skate_grind_lock_01','skate_grind_lock_02','skate_bail_01','skate_bail_02','skate_bail_03','skate_combo_01','skate_combo_02','skate_combo_03','skate_combo_04','skate_combo_bank','skate_combo_drop','amb_harbor_skatepark_morning','amb_harbor_skatepark_afternoon','amb_harbor_skatepark_dusk','mus_skatepark_day_loop']
rows=[]
for n in order:
    r=q[n+'.ogg']; kind='loop' if r['loop'] else 'one-shot'
    src=man[n+'.ogg'].replace('|','/')
    rows.append(f"| `{n}.ogg` | {r['dur']:.2f} s | {kind} | {r['lufs']:.1f} | {r['tp']:.1f} | {src} |")
note = f"""# Skatepark Audio & Soundscape: "A Day at the Skatepark"

Made by MELON DIABLO (Sound & Music), Dec 17, 2026. Work folder: `audio-work/skatepark/` (scripts, sources, QA). Final files: `audio-work/skatepark/out/` and this handoff folder (identical copies).

All skate, foley and ambience sounds are **real CC0 field recordings from Freesound** (each page checked as Creative Commons 0), edited, layered, looped and levelled offline. The combo chimes and the music are **original**, composed for this pack and rendered with FluidSynth from the MuseScore General SoundFont (MIT). **No ElevenLabs characters were used (0 spent).** No synthesized skate or ambience sounds.

Format: Ogg Vorbis (q6), 44.1 kHz, stereo.

## Files

| File | Duration | Type | Loudness (LUFS) | True peak (dBTP) | Source / license |
|---|---|---|---|---|---|
""" + "\n".join(rows) + """

Full license rows: `audio-work/LICENSES.md` (rebuilt by `tools/make_license_log.py` from `tools/skatepark_manifest.json`).

## Godot integration notes (for Gamer Grok)

**Buses:** suggested `Music`, `Ambience`, `Skate` (rolls, pushes, ollies, landings, grinds, bails) and `UI` (combo chimes). Keep Music around 0 dB on its bus, Ambience about -3 to -6 dB under it, Skate SFX about -2 to 0 dB.

**Looping:** in the Godot import dock set `loop = true` (and loop_offset 0) for every `*_loop.ogg` and all three `amb_harbor_skatepark_*.ogg`, then reimport. Loops were built with equal-power crossfades and checked at the wrap point.

**Roll loops (speed):**
- Play `skate_roll_concrete_loop` on concrete and `skate_roll_wood_loop` on the cedar-log ramps/walls and wooden surfaces. Keep one `AudioStreamPlayer3D` per surface and crossfade between them over ~80-120 ms when the surface changes.
- Drive both by speed `s` (0..1 = speed / top speed):
  - volume_db = lerp(-30, 0, pow(s, 0.6)); mute or fade out below s = 0.05.
  - pitch_scale = lerp(0.85, 1.25, s) for concrete; lerp(0.88, 1.18, s) for wood (wood is already warmer/hollower, so keep its pitch change a bit smaller).
- While airborne, fade the roll out over ~60 ms.

**Pushes / ollies / landings / bails (round-robin):**
- Pick the next variant in turn (or at random without immediate repeats) and add `pitch_scale = randf_range(0.95, 1.05)` (+/-5%) each time.
- Pushes: play on each push input; the scuff leads and the wheel surge follows.
- Ollie: play the pop on the tail-snap frame.
- Landings: use `skate_land_wood_*` when landing on cedar/wood, `skate_land_concrete_*` otherwise. Scale volume by impact: roughly -6 dB for small drops up to 0 dB for big ones.
- Bails: `skate_bail_01..03`, playful board clatter plus tumble. Optionally duck music by 2-3 dB for ~0.5 s.

**Grinds:**
- Rail (metal coping/rails): `skate_grind_metal_loop`. Stone ledges/hubbas: `skate_grind_stone_loop`.
- On grind start play `skate_grind_lock_01` (metal) or `skate_grind_lock_02` (stone), then start the matching loop ~20-40 ms later.
- Speed mapping like rolls: pitch_scale lerp(0.9, 1.15, s), volume_db lerp(-18, 0, s). Fade the loop out over ~80 ms when the grind ends.

**Combo chimes:**
- Trick 1 -> `skate_combo_01`, trick 2 -> `skate_combo_02`, trick 3 -> `skate_combo_03`, trick 4 and beyond -> `skate_combo_04` (C5, E5, G5, B5: a rising Cmaj7 lift).
- For chains longer than 4, keep `skate_combo_04` and raise pitch_scale by one semitone per extra trick, capped at +5 semitones.
- Landing and banking the combo -> `skate_combo_bank`. Bailing a combo -> `skate_combo_drop` (soft, low, muted; not a buzzer).

**Ambience, morning -> afternoon -> dusk:**
- Three `AudioStreamPlayer`s on the Ambience bus, all looping and started together in sync.
- Day progress t from 0 (morning) to 1 (dusk):
  - t 0..0.5: morning = cos(t*PI), afternoon = sin(t*PI), dusk = 0
  - t 0.5..1: afternoon = cos((t-0.5)*PI), dusk = sin((t-0.5)*PI), morning = 0
  - Use linear amplitude gains (equal power), not dB, for the crossfade.

**Music:** `mus_skatepark_day_loop` is 71.11 s = exactly 32 bars at 108 BPM, loops at the bar boundary. Set loop = true. Suggested level -16 to -18 LUFS as delivered; leave headroom for SFX.

## QA summary

- All 31 files: Vorbis, 44.1 kHz, stereo.
- Loudness: one-shots and combo chimes -17.5 to -19.4 LUFS; roll and grind loops -19.0 to -19.1 LUFS; ambiences -25.1 LUFS; music -17.0 LUFS.
- True peak: every file <= -1.5 dBTP (highest -1.5 on `skate_bail_01`). A lookahead limiter was applied where needed.
- One-shot onsets: all <= 2 ms except `skate_land_concrete_01` (6 ms) and `skate_ollie_pop_02` (8 ms), which have a soft natural lead-in before the hit. 1.5 ms fade-ins, tails faded.
- Loop seams (rolls, grinds, 3 ambiences, music): checked the sample step across the wrap against the file's typical sample steps, the 50 ms level change across the wrap, and waveform + spectrogram pictures of the wrap (`qa/seam_*.png`). No clicks or level jumps at any seam. Music seam step 0.0003 vs median step 0.0046.
- Preview: `audio-work/previews/skatepark_audio_preview.mp3`, about 95 s, -17.3 LUFS: rolls, pushes, ollies, landings, grinds, locks, bails, combo steps + bank + drop, ambience sweep morning -> afternoon -> dusk, then ~22 s of the music.

## Caveats for Issac's ear check

- I checked everything with measurements, waveform and spectrogram inspection. I could not play audio aloud on this machine, so a human listen is still needed.
- Pushes are a real tennis-shoe scuff layered with a real skateboard wheel-roll surge (no clean isolated real push recording was found).
- `skate_ollie_pop_03` is a very short (0.14 s) single pop.
- The stone grind loop is a real concrete-slab grind, slowed about 12% for a heavier ledge scrape, repeated with crossfades to reach 3.2 s.
- The wood roll comes from a skateboard rolling on a wooden bridge; the wood landings come from wooden ramp recordings.
"""
open('note.md','w').write(note)
print(len(note))
