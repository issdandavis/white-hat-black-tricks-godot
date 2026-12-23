# Graphics prep handoff for Gamer Grok (Codet, Dec 16 2026)

For Issac's ask [pt30u], "prep for the improved graphics and stuff". I did not edit godot_slice/. Everything here is read-only findings plus tools.

## Contents
- AUDIT.md: ranked findings with exact paths.
- reports/asset_lint/: godot_asset_lint on godot_slice (0 errors, 94 warnings, 190 info).
- reports/scene_budget/: scene_budget static report. The runtime capture was not run (see below).
- reports/faces_passes.md/.json and sheets/faces_pass2_to_pass5.png: pass_sheet across the staged face passes 2, 3, 4 and 5.
- reports/faces_p4_vs_p5.md/.json and sheets/faces_p4_vs_p5_all_shots.png: all 14 shots shared by passes 4 and 5.
- capture_counts.gd: copy of the runtime counter, for you to run on a project copy.

## Suggested order (your call)
1. Decide with Issac which face/skin pass is approved, then apply it. Right now none of passes 1-5 is in godot_slice (AUDIT #1).
   The pass notes warn that the PNGs must be copied along with the GLBs.
2. Dive textures: set compress/mode=2 and mipmaps/generate=true on assets/dive/textures/*.jpg, and compress/normal_map=1 on *_normal_* (AUDIT #5).
   tools/looks_pass/set_vram_compress.py already does this kind of change for other folders.
3. Optional disk savings: the hero GLB embedded textures are duplicated as sibling PNGs (AUDIT #2), and the import cache has about 260 MB of leftovers (AUDIT #3).
4. Add license rows for assets/dive/** in docs/art_assets_and_licenses.md (AUDIT #6).

## Checking a pass for regressions
~~~bash
cd /workspace/shared-tools/pass_sheet
# Compare the staged approved renders with renders taken after applying, matched by file name.
python3 pass_sheet.py --pass "approved=<staged render dir>" --pass "applied=<new render dir>" \
    --expect-change "applied" --sheet check.png --md-out check.md --json-out check.json
# Shots that must NOT change (e.g. Theo/Gus if a pass is Jules+Mara only):
python3 pass_sheet.py --pass "before=<dir>" --pass "after=<dir>" --guard 'theo_*' --guard 'gus_*' ...
~~~
Exit 1 means a guarded shot changed, an expected change did not happen, or (with --fail-on-missing) a shot is missing.

## Runtime perf capture (not run by Codet)
Another agent's Godot was running during this prep, and the capture writes .godot, so I skipped it.
~~~bash
cp /workspace/shared-tools/scene_budget/capture_counts.gd <project_copy>/
cd <project_copy> && xvfb-run -a /workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --path . \
   --rendering-driver vulkan --script res://capture_counts.gd -- --out=/tmp/counts.json --frames=240 \
   res://scenes/main.tscn res://scenes/skatepark/skatepark.tscn res://scenes/dive_lampwell.tscn
python3 /workspace/shared-tools/scene_budget/scene_budget.py <project_copy> --runtime /tmp/counts.json --out /tmp/budget
~~~
Check pgrep -f Godot first, and run only one Godot at a time.

## Re-running the asset lint
~~~bash
python3 /workspace/shared-tools/godot_asset_lint/godot_asset_lint.py /workspace/college-hacker-game/godot_slice \
   --license-log /workspace/college-hacker-game/art-work/LICENSES.md --fail-on never --out /tmp/lint
~~~

## Decision (Issac, Dec 16 2026, 9:52 PM PT)
Face passes: NEITHER yet. Do not apply pass 4 or pass 5 to the live game until Issac picks one.
