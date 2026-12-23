#!/usr/bin/env bash
# Regenerate every asset in godot_slice/audio (music, stingers, sfx, ambience, preview reel) + QA report.
# Needs: python3 with numpy scipy soundfile pyloudnorm (matplotlib only for analyze.py); ffmpeg with libvorbis + libmp3lame.
#   pip install numpy scipy soundfile pyloudnorm matplotlib
set -euo pipefail
cd "$(dirname "$0")"
python3 gen_music.py "$@"
if [ $# -eq 0 ]; then
  python3 gen_sfx.py
  python3 gen_ambience.py
  python3 make_reel.py
  python3 verify.py
fi
