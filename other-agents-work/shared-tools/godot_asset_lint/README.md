# godot_asset_lint

Read-only asset and import linter for Godot 4 projects. It never writes inside the project and never launches Godot.
Python 3.9+, needs Pillow.

## Checks

| Check | Severity | What it flags |
|---|---|---|
| texture_oversized | warn | texture longer than max_texture_dim (2048; 4096 for 2D) |
| texture_npot | warn | 3D texture that is not power-of-two |
| texture_not_vram_compressed | warn | 3D texture with compress/mode other than 2 (VRAM Compressed) |
| texture_no_mipmaps | warn | 3D texture with mipmaps off |
| normal_map_flag | warn | file named like a normal map but compress/normal_map=0 |
| giant_file | warn | image over 4 MB or GLB over 16 MB on disk |
| lods_disabled | warn | GLB import with meshes/generate_lods=false and over 500 triangles |
| embedded_texture_duplicate | info | GLB embedded textures that are byte-identical to PNG files beside it |
| orphan_import / orphan_uid | warn / info | sidecar whose source file is gone |
| missing_import | info | importable asset with no .import sidecar |
| missing_reference | error | res:// path in code/scenes/data that does not exist |
| missing_reference_optional | warn | missing, but guarded by file_exists, or an extension-less folder path (optional mount) |
| missing_reference_example | info | missing, referenced only from a *.example.* file |
| duplicate_file | warn (info in renders/logs/docs) | byte-identical files (1 KB and up) |
| possibly_unused | info | asset whose file name appears nowhere in scripts, scenes, data, docs or GLBs |
| license_unlogged / license_log_missing | warn / error | asset folder not covered by CREDITS.txt, docs/art_assets_and_licenses.md or --license-log |
| stale_import_cache / import_cache_extra_variants | info | .godot/imported outputs from older versions, or unreferenced plain .ctex beside VRAM variants |
| log_files / junk_file | info | *.log / *.jsonl, __pycache__, *.tmp, *~ etc. (.bak files are counted but never flagged) |

Dynamic paths (with %s, string concatenation, <placeholders>, or take prefixes like play_take(".../whiff", 3)) are skipped.
UI, cutscene, renders, logs, docs and addon folders are treated as 2D or non-game.

## Usage

    cd /workspace/shared-tools/godot_asset_lint
    python3 godot_asset_lint.py /path/to/godot_project --out /tmp/lint
    python3 godot_asset_lint.py PROJECT --license-log ../art-work/LICENSES.md --fail-on warn --json-out r.json --md-out r.md
    python3 godot_asset_lint.py PROJECT --config my_config.json

Config keys (JSON): ui_globs, nongame_globs, two_d_globs, max_texture_dim, max_texture_dim_2d, giant_file_mb,
giant_model_mb, license_logs, license_ignore_globs, unused_ignore_globs, junk_globs.

Exit codes: 0 ok, 1 findings at or above --fail-on (default error; warn; never), 2 bad input, 3 environment.

Reports are deterministic: findings are sorted by severity, check and path.

## Tests

    python3 -m pytest -q -p no:cacheprovider
