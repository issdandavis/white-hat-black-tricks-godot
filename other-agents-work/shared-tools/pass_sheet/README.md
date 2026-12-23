# pass_sheet

Labeled contact sheets across graphics passes, with image-diff scores. Give one folder per pass; shots are matched
by file name. Each cell shows the changed-pixel % and SSIM against the previous pass (computed by the existing
shot_diff tool). Never launches Godot and only reads the image folders.

Rows are passes by default, like Issac's "pass 3 vs pass 4 faces" sheet; --rows shots puts one shot per row.

## Usage

    cd /workspace/shared-tools/pass_sheet
    A=/workspace/college-hacker-game/art-work
    python3 pass_sheet.py \
        --pass "pass 3=$A/renders_skinfix_dec16/after_p3" \
        --pass "pass 4=$A/renders_skinfix_dec16_p4/after_p4" \
        --pass "pass 5=$A/renders_skinfix_dec16_p5/after_p5" \
        --keys common --sheet faces_p3_p4_p5.png --md-out faces.md --json-out faces.json

Regression gates (exit 1 when tripped):

- --guard 'theo_*' (glob or regex, repeatable): these shots must stay unchanged between consecutive passes
  (defaults: changed pixels <= 0.5 %, SSIM >= 0.99; tune with --stable-diff / --stable-ssim).
- --expect-change "pass 5": this pass must visibly differ from the previous one (default >= 0.05 %), which
  catches a pass that was not applied, e.g. PNGs left behind when copying GLBs.
- --fail-on-missing: exit 1 if a shot is missing from any pass.

Other options: --baseline LABEL, --include REGEX, --exclude REGEX, --keys union|common, --cell-width PX,
--title TEXT, --tolerance N (per-channel delta counted as changed, default 8).

Exit codes: 0 ok, 1 guard/expect-change/missing failure, 2 bad input, 3 environment (Pillow/numpy/shot_diff missing).

## Tests

    python3 -m pytest -q -p no:cacheprovider
