"""Rebuild ../LICENSES.md: every .ogg in audio-work gets a row. Files listed in a *_manifest.json with
'Kenney' in their source note are logged as CC0 Kenney material; everything else is original (made by code)."""
import csv, glob, json, os, re
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
T = os.path.join(A, "tools")
man = {}
for mf in glob.glob(f"{T}/*_manifest.json"):
    for rel, dur, src in json.load(open(mf)):
        man[rel] = src
ARCH_V2 = os.path.join(A, "archive", "brief_sfx_v2_synth", "brief_sfx_manifest.json")
if os.path.exists(ARCH_V2):    # archived synth v2 SFX: source notes live in the archive manifest
    for rel, dur, src in json.load(open(ARCH_V2)):
        man["archive/brief_sfx_v2_synth/" + rel[len("sfx/"):]] = src
FS = {}
if os.path.exists(f"{A}/third_party/freesound_cc0/fs_sources.json"):
    FS = json.load(open(f"{A}/third_party/freesound_cc0/fs_sources.json"))
LINEROWS = {}
if os.path.exists(f"{A}/voice/lines.csv"):
    for r in csv.DictReader(open(f"{A}/voice/lines.csv")):
        LINEROWS[r["id"]] = r
CAST = json.load(open(f"{A}/voice/cast.json")) if os.path.exists(f"{A}/voice/cast.json") else {}
SCRIPTS = {"music/harbor_end_jaunt": "make_block_theme.py", "sfx/bus/": "make_bus_stop.py", "ambience/amb_laundromat": "make_laundromat.py",
           "ambience/amb_cafe": "make_cafe.py", "sfx/footsteps/": "make_footsteps_doors.py", "sfx/doors/": "make_footsteps_doors.py",
           "sfx/gestures/": "make_gestures.py", "sfx/fight/": "make_fight.py", "sfx/lab/": "make_lab.py", "sfx/moving_day/": "make_fight.py", "music/harbor_day_theme": "make_day_night_themes.py", "music/harbor_night_theme": "make_day_night_themes.py", "music/harbor_sunset_sting": "make_day_night_themes.py", "voice/babble_synth_v1/": "voicelib.py (formant-synth v1, archived)", "sfx/boxes/": "make_brief_sfx_real.py", "sfx/hearing/": "make_brief_sfx_real.py", "sfx/evidence/": "make_brief_sfx_real.py", "sfx/trivia/": "make_brief_sfx_real.py", "sfx/voyage/": "make_brief_sfx_real.py", "sfx/soda/": "make_brief_sfx_real.py", "sfx/excalibur/": "make_brief_sfx_real.py", "archive/brief_sfx_v2_synth/": "make_brief_sfx_synth_v2.py (archived synth v2)", "archive/brief_sfx_v1/": "make_brief_sfx_v1.py (archived synth v1)"}
def script_for(rel):
    for k, v in SCRIPTS.items():
        if rel.startswith(k):
            return v
    return "tools/"
KPACKS = {"Impact Sounds": "https://kenney.nl/assets/impact-sounds", "RPG Audio": "https://kenney.nl/assets/rpg-audio", "Interface Sounds": "https://kenney.nl/assets/interface-sounds",
          "Sci-Fi Sounds": "https://kenney.nl/assets/sci-fi-sounds", "Casino Audio": "https://kenney.nl/assets/casino-audio", "Digital Audio": "https://kenney.nl/assets/digital-audio", "UI Audio": "https://kenney.nl/assets/ui-audio"}
ORIG = "Original, made by MELON DIABLO for Issac Davis"
rows_o, rows_k, rows_m, rows_f, rows_e = [], [], [], [], []
LINES = {r[0]: r[2] for r in json.load(open(f"{A}/voice/spoken_samples/_lines.json"))} if os.path.exists(f"{A}/voice/spoken_samples/_lines.json") else {}
KOKORO = "Kokoro-82M v1.0 (hexgrad), Apache-2.0 weights, run offline via kokoro-onnx (MIT)"
for p in sorted(glob.glob(f"{A}/**/*.ogg", recursive=True)):
    rel = os.path.relpath(p, A)
    if rel.startswith("third_party") or rel.startswith("control_feel_work/"):   # downloaded source packs / scratch, not deliverables
        continue
    src = man.get(rel, "")
    if rel.startswith("archive/brief_sfx_v1/"):   # superseded first version of the brief SFX (same sources as sfx/...)
        src = man.get("sfx/" + rel[len("archive/brief_sfx_v1/"):], "")
    if rel.startswith("lessons/math98/"):   # MATH 98 study audio: ElevenLabs paid-plan speech (+ code-made music box and re-tune for the lesson 3 song)
        b = os.path.basename(rel)
        extra = ""
        if b.startswith("lesson_03"):
            extra = " Lesson 3 also has the rhyme SUNG: the same ElevenLabs speech re-tuned and re-timed offline (WORLD vocoder, `lessons/math98/_work/sing.py`) to the traditional public-domain tune Pop Goes the Weasel, over a music box made from code (`_work/assemble.py`)."
        rows_e.append(f"| `{rel}` | MATH 98 study audio (script: `lessons/math98/audio_scripts.md`, Peyton's lessons), ElevenLabs `eleven_v4`, one take per piece, generation ids in `lessons/math98/_work/gens.json`.{extra} Loudness-levelled with ffmpeg/pyloudnorm | ElevenLabs paid plan, commercial license, generated Dec 2026 | Paid-plan (Creator) terms; commercial use allowed | https://elevenlabs.io |")
        continue
    if rel.startswith("kits/"):   # character sound kits (kits/<char>/out): ElevenLabs paid-plan voice lines + CC0 footsteps/cloth + code-made jingle and motif
        import json as _j
        base = os.path.basename(rel); ch = rel.split("/")[1]
        mf = f"{A}/kits/{ch}/_manifest.json"
        row = next((r for r in _j.load(open(mf)) if r["file"] == base), {}) if os.path.exists(mf) else {}
        if row.get("kind") == "voice":
            rows_e.append(f"| `{rel}` | character kit voice line for new character Ori Fernhollow, ElevenLabs `eleven_v4`, voice Sheldon, one take (pack `kit_01`, ids in `kits/{ch}/_sessions.txt`), text \"{row.get('text', '')}\" | ElevenLabs paid plan, commercial license, generated Dec 2026 | Paid-plan (Creator) terms; commercial use allowed | https://elevenlabs.io |")
        elif row.get("kind") == "footstep":
            rows_f.append(f"| `{rel}` | character kit footstep for Ori Fernhollow: {row.get('src', '')}, layered and level-matched by `kits/kit_build.py` | Kenney; Freesound users Fission9, brandondelehoy (CC0) | CC0 1.0 | https://kenney.nl/assets/impact-sounds ; https://freesound.org/people/Fission9/sounds/521587/ ; https://freesound.org/people/brandondelehoy/sounds/494797/ |")
        else:
            rows_o.append(f"| `{rel}` | character kit signature motif for Ori Fernhollow: {row.get('src', 'original')}, `kits/kit_build.py` | MELON DIABLO | {ORIG} | n/a |")
        continue
    if rel.startswith("scenes/"):   # multi-character dialogue scenes (tools/scene_mix.py): ElevenLabs paid-plan lines + logged SFX/ambience, mixed offline
        parts = rel.split("/"); sid = parts[1]; tj = f"{A}/scenes/{sid}/{sid}_timing.json"
        if not os.path.exists(tj): continue
        T = json.load(open(tj)); base = os.path.basename(rel)
        if "/lines/" in rel:
            ln = next((l for l in T["lines"] if l["file"] == "/".join(parts[2:])), None)
            what = f"scene line, ElevenLabs `eleven_v4`, one take (generated in a per-speaker pack, ids in `voice/scenes/_packs_gen.json`), tagged text `{(ln or {}).get('tagged', '').replace('|', '/')}`; script source: {(ln or {}).get('source', '')}"
        elif base.endswith("_ambience_bed.ogg"):
            what = "Ardour session ambience bed: the scene's ambience bed(s) from `ambience/` (code-made and Kokoro-based beds, see their rows) summed at scene level, `tools/scene_ardour.py`"
        elif base.endswith("_dry_dialogue.ogg"):
            what = f"dry dialogue-only stem of scene `{sid}`: the ElevenLabs `eleven_v4` lines placed on the timeline, no room, SFX or ambience, `tools/scene_mix.py`"
        else:
            what = f"full mix of scene `{sid}`: ElevenLabs `eleven_v4` dialogue (paid plan) over ambience from `ambience/` and SFX from `sfx/` (each logged in its own row), plus a light code-made room tone/reverb, `tools/scene_mix.py`"
        rows_e.append(f"| `{rel}` | {what} | ElevenLabs paid plan, commercial license, generated Dec 2026 | Paid-plan (Creator) terms; commercial use allowed; mix layers per their own rows | https://elevenlabs.io |")
        continue
    if rel.startswith("voice/lines/") or rel.startswith("voice/elevenlabs/") or rel.startswith("voice/overheard/"):
        lid = os.path.splitext(os.path.basename(rel))[0]
        if rel.startswith("voice/overheard/"):
            group = [r for r in LINEROWS.values() if r.get("group") == lid]
            txt = " / ".join(f"{r['speaker']}: {r['text']}" for r in group)
            rows_m.append(f"| `{rel}` | overheard two-person snippet, each side spoken by {KOKORO} (voices: " + ", ".join(sorted({CAST.get(r['speaker'], {}).get('voice', '?') for r in group})) + f"), `tools/make_lines.py`. \"{txt}\" PLACEHOLDER writing | Kokoro model: hexgrad (Apache-2.0); lines: MELON DIABLO (placeholder) | Apache-2.0 (model); lines original | https://huggingface.co/hexgrad/Kokoro-82M |")
            continue
        r = LINEROWS.get(lid, {})
        status = (r.get("status") or "")[:60]
        txt = (r.get("text") or "").replace("|", "/")
        if rel.startswith("voice/elevenlabs/"):
            if not r: continue
            if "/_archive_freetier/" in rel:
                rows_e.append(f"| `{rel}` | ARCHIVED early audition clip, ElevenLabs free plan (not used by the game; the same line was re-generated on the paid plan in `voice/elevenlabs/<speaker>/`), tagged text `{(r.get('tagged') or '').replace('|', '/')}` | ElevenLabs free tier: non-commercial; do NOT ship this archived file | Free-tier terms, archive only | https://elevenlabs.io |")
                continue
            rows_e.append(f"| `{rel}` | ElevenLabs `eleven_v4`, voice {r.get('el_voice') or 'preset voice'}, one take, tagged text `{(r.get('tagged') or '').replace('|', '/')}`; source: {r.get('source', '')[:140]}; status: {status} | ElevenLabs paid plan, commercial license, generated Dec 2026 | Paid-plan (Creator) terms; commercial use allowed | https://elevenlabs.io |")
            continue
        vc = CAST.get(r.get("speaker", ""), {}).get("voice", "?")
        rows_m.append(f"| `{rel}` | NPC/character line spoken by {KOKORO}, voice {vc}: \"{txt}\" ({status}), `tools/make_lines.py` | Kokoro model: hexgrad (Apache-2.0); line text: see status | Apache-2.0 (model); lines original or Issac's own writing | https://huggingface.co/hexgrad/Kokoro-82M |")
        continue
    if rel.startswith("voice/spoken_samples/"):
        rows_m.append(f"| `{rel}` | spoken by {KOKORO}, `tools/make_spoken.py`. {LINES.get(rel, '')} | Kokoro model: hexgrad (Apache-2.0); line text: MELON DIABLO | Apache-2.0 (model); lines original | https://huggingface.co/hexgrad/Kokoro-82M |")
        continue
    if rel.startswith("ambience/amb_crowd"):
        rows_m.append(f"| `{rel}` | campus/cafe/night crowd bed: many overlapping real-word conversations spoken by {KOKORO} (stock voices, whole sentences from the placeholder NPC lines, low level so only snatches are intelligible), mixed with reverb and original formant laughs, `tools/make_crowd.py` (archived grain-murmur beds: `ambience/archive/`) | Kokoro model: hexgrad (Apache-2.0); mix: MELON DIABLO | Apache-2.0 (model); mix original | https://huggingface.co/hexgrad/Kokoro-82M |")
        continue
    if rel.startswith("voice/babble_grain_v2/"):
        rows_m.append(f"| `{rel}` | ARCHIVED babble v2: {KOKORO} speech sliced into syllable grains and shuffled, `tools/make_voices_grain_v2.py` (had join clicks, archived) | Kokoro model: hexgrad (Apache-2.0); mix: MELON DIABLO | Apache-2.0 (model); mix original | https://huggingface.co/hexgrad/Kokoro-82M |")
        continue
    if rel.startswith("voice/babble_nonsense_v3/") and not rel.startswith("voice/babble_synth_v1/"):
        rows_m.append(f"| `{rel}` | character babble (v3): made-up nonsense words spoken in one pass by {KOKORO} (speak lines, checked with a speech recogniser for real words), or a Kokoro interjection (ooh, hah, ugh, hmm, ha-ha) for barks, `tools/make_voices.py` | Kokoro model: hexgrad (Apache-2.0); mix: MELON DIABLO | Apache-2.0 (model); mix original | https://huggingface.co/hexgrad/Kokoro-82M |")
        continue
    if rel.startswith("voice/spoken_samples/"):
        continue  # listed as a group in the Kokoro section, not as original synth
    if "freesound #" in src:
        ids = re.findall(r"freesound #(\d+)", src)
        pages = " ; ".join(FS[i]["page"] for i in ids if i in FS)
        rows_f.append(f"| `{rel}` | {src} | " + ", ".join(sorted({FS[i]["user"] for i in ids if i in FS})) + f" (Freesound); Kenney where noted; MELON DIABLO for the stingers | CC0 1.0 (each page checked) | {pages} |")
        continue
    if "Kenney" in src:
        packs = [k for k in KPACKS if k in src]
        if not packs and "impact" in src.lower(): packs.append("Impact Sounds")
        if not packs: packs.append("RPG Audio")
        rows_k.append(f"| `{rel}` | {src} | Kenney (Kenney Vleugels) | CC0 1.0 | " + " ; ".join(KPACKS[k] for k in packs) + " |")
    else:
        rows_o.append(f"| `{rel}` | made from code by `tools/{script_for(rel)}` | MELON DIABLO | {ORIG} | n/a |")
out = f"""# audio-work licenses

Every sound in this folder is listed here (rebuilt by `tools/make_license_log.py`).

## Part 1: sounds made from Kenney's free CC0 packs (downloaded)
CC0 means "public domain": free for any use, no credit needed. Credit to Kenney (kenney.nl) is polite and I've kept it here anyway.
- **Impact Sounds** v1.0, by Kenney, CC0 1.0: https://kenney.nl/assets/impact-sounds (license text: `third_party/kenney/Impact-Sounds_License.txt`)
- **RPG Audio** by Kenney, CC0 1.0: https://kenney.nl/assets/rpg-audio (license text: `third_party/kenney/RPG-Audio_License.txt`)
- Also used for the hologram/card sounds and as layers (same Kenney CC0 licence, same HydeCo re-host, each zip includes Kenney's License.txt): **Interface Sounds**, **Sci-Fi Sounds**, **Casino Audio**, **Digital Audio**, **UI Audio** (links in the table). Superpowers (Sparklin Labs, CC0) *Medieval Fantasy* and *RPG Battle System* sound packs are also downloaded to `third_party/kenney/` but nothing from them is used yet.
- Honest note on where the zip files came from: kenney.nl's download button needs a web browser session, which I don't have. I took the same unchanged packs
  from the HydeCo free library, which re-hosts them and says "CC0 1.0, source kenney.nl": `https://hydecogames.com/art/sounds/data/packs/kenney-impact-sounds.zip` and `.../kenney-rpg-audio.zip`.
  Each zip includes Kenney's own License.txt saying CC0. The zips are kept in `third_party/kenney/`.
- The files below are those Kenney sounds trimmed, level-matched, resampled to 44.1 kHz where needed, and sometimes layered with my own sounds.

| File | What I did (pack file names) | Author | License | Source page |
|---|---|---|---|---|
""" + "\n".join(rows_k) + f"""

## Part 1b: real recordings from Freesound, all CC0 (the redone brief SFX)
Each sound's own Freesound page was opened and its licence read as "Creative Commons 0" before download (log: `third_party/freesound_cc0/fs_sources.json`, field `license_cc0_verified`). I downloaded the site's 128 kbps mp3 preview of each (the originals need a login), so these are re-encoded copies: fine for a prototype, replace with the full-quality WAVs before shipping. Files are sliced, filtered, layered and levelled; the musical stingers on top are my own synth.

| File | Sources (Freesound id, title, author) + other layers | Author | License | Source pages |
|---|---|---|---|---|
""" + "\n".join(rows_f) + """

## Part 2: original sounds (nothing downloaded)
Self-synthesized: {ORIG}.

| File | How | Author | License | URL |
|---|---|---|---|---|
""" + "\n".join(rows_o) + """

## Part 3: sounds made with an open-weight AI voice model (run offline on this box, no paid service)
- **Kokoro-82M v1.0** by hexgrad, **Apache-2.0** (weights and the model card say so): https://huggingface.co/hexgrad/Kokoro-82M . Run with **kokoro-onnx** (MIT, thewh1teagle): https://github.com/thewh1teagle/kokoro-onnx (ONNX files from its `model-files-v1.0` release).
  The model card says it was trained only on permissive or non-copyrighted audio (public domain, Apache/MIT, and synthetic audio from large providers' TTS, no open-TTS output or voice clones); two CC BY sets are credited there (Koniwa tnc, CC BY 3.0, and SIWIS, CC BY 4.0, both non-English; we use only English voices). Credit line, if the game ever shows credits: "Voice samples made with Kokoro-82M (Apache-2.0)".
- Voices used (all stock Kokoro voices, not clones of real people), taken from `voice/cast.json`: main cast Jules am_liam, Mara af_nova, Izack am_michael, Gus am_onyx, Theo bm_fable, Dean bm_daniel, Tanner am_adam, Pip af_sky, Herald bm_george; campus townsfolk use the other stock voices (e.g. af_bella, af_heart, af_river, af_aoede, am_puck, am_eric, am_fenrir, am_echo, am_santa, bf_isabella, bf_emma, bf_lily, bf_alice, bm_lewis, af_sarah, af_nicole, af_kore, af_alloy, af_jessica). The line text of every `voice/lines/` and `voice/overheard/` file is in the table and in `voice/lines.csv`; townsfolk lines are placeholders written by MELON DIABLO, main-character lines come from Issac's script drafts (`docs/writing/11_vo_scripts_v2.md`), Peyton's notes and Issac's own books (cited in `lines.csv`).
- Its text-to-phoneme helper (espeak-ng, GPL-3.0, via the espeakng-loader package) is a tool that ran on the box. It adds nothing to the audio, so no GPL material ships. The model files themselves are not in the game; they sit in `third_party/kokoro-onnx/` (git-ignored; `tools/fetch_kokoro.sh` re-downloads them).
- Non-commercial models (such as XTTS) were deliberately not used.

| File | How | Author | License | Source |
|---|---|---|---|---|
""" + "\n".join(rows_m) + """

## Part 5: ElevenLabs voices (paid plan, commercial license)
**ElevenLabs paid plan, commercial license, generated Dec 2026.** Every file in `voice/elevenlabs/<speaker>/` (all main-character lines and all NPC/townsfolk lines in `voice/lines.csv`) was generated in Dec 2026 on Issac's ElevenLabs Creator plan, model `eleven_v4`, one take per pack (no re-rolls), with acting tags such as [warm] or [startled, flustered] kept in the `tagged` column of `voice/lines.csv`. Several lines are generated together in one request and then cut apart at the deliberate pauses (`tools/el_plan.py`, `tools/el_split.py`). The stock ElevenLabs voices used are listed per file below (and in `voice/elevenlabs/_packs.json`); none is a clone of a real person made by us. Credits and generation ids: `voice/elevenlabs/_packs_gen.json`; raw downloads: `voice/elevenlabs/_raw/` (git-ignored). Optional credit line, if the game shows credits: "Voices by ElevenLabs". The earlier free-plan audition clips (including 27 `eleven_v3` clips from an earlier teammate) were moved to `voice/elevenlabs/_archive_freetier/`; they are NOT cleared for commercial use and are not used by the game. **Scenes (Dec 2026):** the six multi-character dialogue scenes in `scenes/<scene_id>/` (lines, dry stems, full mixes) use the same paid-plan ElevenLabs `eleven_v4` voices, 28 one-take packs (16,386 characters, ids in `voice/scenes/_packs_gen.json`, raw mp3s in `voice/scenes/_raw/`, git-ignored); the mixes layer the already-logged `ambience/` beds and `sfx/` files plus a code-made room tone and reverb. Lines marked `draft` in each scene's script and timing JSON are connective writing for Issac to review.

| File | How | License note | Terms | Source |
|---|---|---|---|---|
""" + "\n".join(rows_e) + """

Tools used (programs, not sounds, so no credit needed): Python (numpy, scipy, soundfile, pyloudnorm) and ffmpeg.
If another downloaded sound is ever added, add its author, license and exact page link **before** it goes into the game.

## Part 4: spoken sample lines, extra notes (Kokoro TTS; per-file rows are in Part 3)

These files are in `voice/spoken_samples/`. They are short joke lines I wrote, spoken by the open-weight **Kokoro-82M** model running offline. They are not a person's recorded voice.

- Kokoro-82M model weights: Apache License 2.0, by hexgrad. https://huggingface.co/hexgrad/Kokoro-82M
- kokoro-onnx (the tool that runs the model): MIT License, by thewh1teagle. https://github.com/thewh1teagle/kokoro-onnx
- Model files kept in `third_party/kokoro-onnx/` (see `tools/fetch_kokoro.sh`). Line list and which built-in voice was used: `voice/spoken_samples/_lines.json`. Made by `tools/make_spoken.py`.

The words of the spoken samples are original (MELON DIABLO, for Issac Davis). The performance is produced by that Apache-2.0 model.

Issac asked for real words instead of Sims-style babble, so the current voices are real spoken English lines (`voice/lines/`, `voice/overheard/`, and the ElevenLabs hero lines in Part 5), all driven by `voice/lines.csv`. The older gibberish sets are archived, not deleted: the nonsense-word set `voice/babble_nonsense_v3/` and the grain-spliced `voice/babble_grain_v2/` (both Part 3), and the first formant-synth babble `voice/babble_synth_v1/` (Part 2, original code-made audio, maybe useful for a robot character).

## Previews
`previews/control_feel_preview.mp3` is a listen-through of the 42 control-feel sounds (UI, footsteps on asphalt/wood/grass, sword swings and hits, sprint breath), in group order with short gaps. It is made from the `sfx/control_feel/` files above with no re-levelling, so it carries the same licenses (Freesound CC0 and Kenney CC0).
`previews/day_night_preview.mp3` is a short listen-through of the day theme, the sunset sting, and the night theme. It is made from the original files above, so it carries the same license: original, made by MELON DIABLO for Issac Davis.
`previews/voices_preview_v4.mp3` is the current voices reel (a walk through the campus: NPC lines and overheard snippets over a crowd bed, then main-character lines with ElevenLabs paid-plan voices (Part 5) and Kokoro snippets (Part 3)). `previews/brief_sfx_preview_v3.mp3` is the real-recording brief-SFX reel (Part 1b layers plus Kenney CC0 plus my synth stingers). Older reels (`voices_preview.mp3`, `voices_preview_v2.mp3`, `voices_preview_v3.mp3`, `brief_sfx_preview_v2.mp3`, and files in `previews/archive/`) are superseded versions of the same kind of material. Kokoro-derived audio follows the Apache-2.0 model license of Part 3; the mixes are original.

`previews/brief_sfx_preview.mp3` is a short listen-through of the remaining first-playable brief sounds (boxes, the Hearing, hologram cards, trivia, Gus's voyage, the soda offering, and the Excalibur sofa). It is made from the files above, so it carries the same licenses as those files (original, plus a few Kenney CC0 layers).

`previews/voices_preview.mp3` is a short listen-through of the babble voices, spoken sample lines, and crowd beds. The babble parts are original (made from code). The spoken lines and crowd beds use Kokoro-82M (Apache-2.0), as in Part 3 and Part 4.

"""
open(os.path.join(A, "LICENSES.md"), "w").write(out)
spoken = len([p for p in glob.glob(f"{A}/voice/spoken_samples/*.ogg")])
print(len(rows_k), "Kenney rows,", len(rows_o), "original rows,", len(rows_m), "Kokoro-derived rows,", spoken, "spoken samples")
