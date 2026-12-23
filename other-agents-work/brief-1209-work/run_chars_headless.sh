#!/bin/bash
cd /workspace/college-hacker-game/godot_slice/tools/agent_client
for c in "$@"; do
  python3 test_character.py $c --headless --port 18793 > /workspace/brief-1209-work/char_${c}_headless.out 2>&1
  echo "$c exit=$? $(tail -1 /workspace/brief-1209-work/char_${c}_headless.out)"
  for f in jsonl md; do cp ../../logs/agent_runs/char_$c.$f /workspace/brief-1209-work/char_${c}_headless.$f 2>/dev/null; done
done
echo RUN_CHARS_DONE
