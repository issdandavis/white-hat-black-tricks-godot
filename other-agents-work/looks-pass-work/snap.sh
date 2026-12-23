#!/bin/bash
# light per-step snapshot of godot_slice text files (scripts, scenes, .import, docs, project) — full backup is godot_slice.bak-2026-12-05-r1
cd /workspace/college-hacker-game/godot_slice && tar czf /workspace/looks-pass-work/step_backups/$1.tgz --exclude=.godot --exclude=logs --exclude='*.png' --exclude='*.jpg' --exclude='*.glb' --exclude='*.ogg' --exclude='*.wav' --exclude='*.mp3' --exclude='*.ttf' --exclude='*.otf' . && ls -la /workspace/looks-pass-work/step_backups/$1.tgz
