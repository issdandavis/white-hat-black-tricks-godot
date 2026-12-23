#!/bin/bash
# per-step snapshot of godot_slice text files for the Dec 9 brief (full backup: godot_slice.bak-2026-12-09-r1)
cd /workspace/college-hacker-game/godot_slice && tar czf /workspace/brief-1209-work/step_backups/$1.tgz --exclude=.godot --exclude=logs --exclude='*.png' --exclude='*.jpg' --exclude='*.glb' --exclude='*.ogg' --exclude='*.wav' --exclude='*.mp3' --exclude='*.ttf' --exclude='*.otf' --exclude='*.jsonl' . && ls -la /workspace/brief-1209-work/step_backups/$1.tgz
