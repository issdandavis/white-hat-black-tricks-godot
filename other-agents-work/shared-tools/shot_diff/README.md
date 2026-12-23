# shot_diff

Compare two folders of screenshots, match files by name (with an optional
regex to normalize names), and flag visual changes over a configurable
threshold. For each pair it computes:

- a **pixel-difference percentage** — the share of pixels whose max
  per-channel delta exceeds a tolerance (default 8 of 255)
- **SSIM** (luma, standard 11×11 Gaussian) implemented with Pillow + numpy
  (SciPy is used for the blur when installed; there is a numpy fallback).
  scikit-image is not required.

It writes a **diff heatmap** and a **side-by-side** image for every pair,
plus a **contact sheet** of the biggest changes, a markdown summary, and
JSON. Exit code is **1** when regressions are found, so it can gate checks.
Never launches Godot. Python 3.9+; requires Pillow and numpy.

Size mismatches, images present on only one side, unreadable files, and
non-image files (notes, videos, etc.) are listed clearly. By default a size
mismatch is still compared after resizing the candidate to the baseline
size; use `--no-resize` or `--fail-on-size-mismatch` to treat it more
strictly. Missing keys do not fail the check unless you pass `--fail-on-missing`.

## Usage
```bash
cd /workspace/shared-tools/shot_diff

# Two folders whose file names already line up
python3 shot_diff.py /path/to/baseline_shots /path/to/candidate_shots \
    --out /tmp/shot-diff --percent 1 --ssim 0.95

# Real art-pass before/after set living in one folder (screenshots-art).
# First split them into two folders; the regex is shown if you keep the
# original names and want to strip a token instead:
#   01_before_cafe_row_morning.png  +  01_after_cafe_row_morning.png
#   → key 01_cafe_row_morning.png
python3 shot_diff.py "$BEFORE_DIR" "$AFTER_DIR" \
    --out /tmp/shot-diff-art \
    --baseline-label before --candidate-label after \
    --name-regex '_(?:before|after)_' --name-replace '_' \
    --percent 1 --ssim 0.95 --tolerance 8

# Write both formats; use the exit code as a check gate
python3 shot_diff.py base/ cand/ --out /tmp/shot-diff --percent 1 \
    --json-out /tmp/shot-diff/report.json --md-out /tmp/shot-diff/report.md
echo $?    # 0 = no regressions, 1 = regressions (or a --fail-* condition)
```
```python
import sys; sys.path.insert(0, "/workspace/shared-tools/shot_diff")
from pathlib import Path
from shot_diff import scan_folder, compare_sets, render_markdown, write_artifacts

base = scan_folder(Path("baseline"), side="baseline", label="v8")
cand = scan_folder(Path("candidate"), side="candidate", label="v9")
report = compare_sets(base, cand, percent=1.0, ssim_min=0.95, tolerance=8)
write_artifacts(report, Path("/tmp/shot-diff"))
print(render_markdown(report))
```

Options:

| Flag | Meaning |
|---|---|
| `--out DIR` | **Required.** Heatmaps (`diffs/`), side-by-sides (`pairs/`), `contact_sheet.png`, `shot-diff.md`, and `shot-diff.json` |
| `--percent N` | Flag a pixel-diff of ≥ N% (default **1**; `0` disables) |
| `--ssim N` | Flag when SSIM is < N (default **0.95**; `0` disables) |
| `--tolerance N` | Per-channel 0–255 delta ignored when counting changed pixels (default **8**) |
| `--combine any\|all` | When both thresholds are set: flag if **any** (default) or **all** are met |
| `--name-regex REGEX` | Normalize names before matching. With `--name-replace`, runs `re.sub`. With capturing groups and no replace, the key is the concatenation of groups. Otherwise matches are stripped. The file extension is kept. |
| `--name-replace REPL` | Replacement for `--name-regex` (requires the regex) |
| `--recursive` / `-r` | Scan subfolders; keys include the relative path (`town/gate.png`) |
| `--baseline-label` / `--candidate-label` | Names in the report and on the sheets |
| `--json` | JSON to stdout instead of markdown |
| `--json-out FILE` / `--md-out FILE` | Also write the report to a file (`shot-diff.md` is always written under `--out`) |
| `--no-images` | Report only — skip heatmaps, pair images, and the contact sheet |
| `--contact-limit N` | Max pairs on the contact sheet (default **12**, largest changes first) |
| `--thumb-width N` | Contact-sheet panel width in pixels (default **320**) |
| `--no-resize` | Do not resize size-mismatched pairs; skip metrics and mark them `size_mismatch` |
| `--fail-on-missing` | Exit 1 if a key exists in only one folder |
| `--fail-if-no-overlap` | Exit 1 when the two folders share no keys |
| `--fail-on-size-mismatch` | Exit 1 when any compared pair has different pixel dimensions |
| `--fail-on-unreadable` | Exit 1 when a matched pair cannot be decoded |

A key is the relative file path (or the name after `--name-regex`). Pixel Δ %
and SSIM are classified independently; a row fails if either metric trips the
gate (`--combine any`, the default). Improvements / unchanged pairs are listed
but do not fail the check. Missing keys, ignored non-image files, and size
mismatches are listed and, by default, do not fail.

Exit codes: `0` no regressions · `1` regressions found (or a `--fail-*`
condition) · `2` bad input (missing folder, no images, duplicate keys after
normalization, invalid threshold or regex).

## Tests
`cd /workspace/shared-tools/shot_diff && python3 -m pytest -q` (no Godot
launched; fixtures are synthetic images built in `tmp_path`). When
`/workspace/college-hacker-game/screenshots-art` is present, one test splits
its `_before_` / `_after_` pairs and runs a real comparison.

## Real screenshot sets on this box

| Folder | What it is | How to compare |
|---|---|---|
| `/workspace/college-hacker-game/screenshots-art` | 8 before/after art-pass pairs (plus 2 after-only golden-hour shots), all 1280×720 | Split `_before_` / `_after_` into two folders (see example under Usage) |
| `/workspace/college-hacker-game/screenshots-slice` | 19 named beat shots, 1280×720 | Diff against a later slice recapture with the same file names |
| `/workspace/college-hacker-game/screenshots-town` | 239 town / character / camera shots, 1280×720, many `_before_` / `_after_` names with different numeric prefixes | Split into two folders and use `--name-regex '^\d+_(?:before\|after)_'` so `093_before_jules_face_closeup.png` and `100_after_jules_face_closeup.png` share a key. Some scenes have more than two captures — those will collide and need a tighter split |
| `/workspace/college-hacker-game/renders/` | Mostly mp4 tours; ignored as non-images. A couple of stills may live under `renders/work/` | Only useful if a stills subfolder is paired with another run |

Gamer Grok's shots recipes (`gamer_grok_tools/*shots*.sh` and the
`godot_headless` recipe runner) write into the folders above. Do not edit
`godot_slice/` or `gamer_grok_tools/`.
