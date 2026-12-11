#!/bin/bash
# One command: rebuild everything that can be rebuilt offline from voice/lines.csv after you edit it.
#   bash tools/rebuild_voices.sh
# NOTE: ElevenLabs audio cannot be generated offline.  New or changed rows need an ElevenLabs pack first:
#   python3 tools/el_plan.py                -> writes voice/elevenlabs/_packs/pack_NNN.txt (acting-tagged prompts, one per speaker/voice)
#   (paste each pack into ElevenLabs eleven_v4 with that voice, one take)  ->  save the status files
#   voice-venv/bin/python tools/el_split.py [--asr pack_NNN] <status files>   -> voice/elevenlabs/<speaker>/<id>.ogg
# Everything below then (re)builds the Kokoro fallback, checks every line with a speech recogniser, and rebuilds scenes, beds, preview, licences.
set -e
cd "$(dirname "$0")"
PY=/workspace/voice-venv/bin/python
$PY make_lines.py                 # Kokoro fallback files for changed rows only (hash-checked); also needed for the 2 fallback lines
$PY qa_asr.py                     # faster-whisper small.en float32 on every ElevenLabs file (skips lines already checked; use --only id,id to force)
python3 build_final_voices.py     # picks ElevenLabs if it passed, else Kokoro -> voice/lines_final.csv + voice/overheard/snip_*.ogg
$PY make_crowd.py                 # campus / night / cafe walla beds from the final lines
$PY make_voice_preview.py         # previews/voices_preview_v5.mp3
python3 make_license_log.py
python3 verify_voice.py | head -12
