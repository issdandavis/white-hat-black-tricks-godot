#!/bin/bash
cd /workspace/college-hacker-game/godot_slice/tools/agent_client
for c in "$@"; do
  python3 test_character.py $c --port 18794 > /workspace/brief-1209-work/char_${c}_rendered.out 2>&1
  echo "$c exit=$? $(tail -1 /workspace/brief-1209-work/char_${c}_rendered.out)"
done
echo RUN_RENDER_DONE
