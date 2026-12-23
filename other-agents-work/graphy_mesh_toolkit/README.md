# Graphy mesh toolkit: hand sculpt checking

Built Dec 20, 2026 to help Graphy judge the Jules and Mara hand sculpts against Issac's reference.
Everything lives in this folder. Nothing here writes into /workspace/jules-mara-hands-sculpt.

## What is here

| path | what it is |
|---|---|
| run_check.sh | One command: copy a sculpt .blend here, export its hands, score right and left, update the summary |
| scripts/export_hands.py | Blender script. Pulls both hand meshes (rest pose, Basis shape key), rig joints, finger weights and nails out of a character .blend into an .npz |
| scripts/measure_hand.py | Scores a hand .npz against shape targets. Writes reports/<name>.txt/.json and renders/<name>_profiles.png |
| scripts/handmesh.py | Shared helpers (finger frames, cross-sections by ray cast, palm rays) |
| scripts/summary_table.py | Collects all reports into reports/SUMMARY.md |
| scripts/compare_sheet.py | Side-by-side sheets of hand renders next to Issac's reference |
| scripts/extract_mpfb_hand.py | Blender script. Makes the default MPFB human and cuts out the right hand |
| scripts/render_obj_views.py | Blender script. Clay renders of a hand .obj from both flat sides and the side |
| reference_mesh/mpfb_base_hand_r.obj/.blend | CC0 MakeHuman/MPFB base right hand, 1622 verts, all quads, with joint positions in mpfb_base_hand_r_joints.json |
| reference_mesh/LICENSE.txt | License notes |
| reference_mesh/issac_hand_reference_DO_NOT_SHIP.jpg | Copy of Issac's reference. Copyrighted, judging only, never ship it |
| inputs/ | Copies of sculpt files taken out of the sculpt folder, plus exported .npz and preview copies |
| reports/ | Measurement results. SUMMARY.md has the table |
| renders/ | Profile plots, comparison sheets, MPFB base renders |

## How to run

Check a new sculpt (reads the sculpt folder, writes only here):

    cd /workspace/graphy_mesh_toolkit
    ./run_check.sh /workspace/jules-mara-hands-sculpt/jules_sculpt_v9gn.blend

Step by step, if you want:

    cp -p /workspace/jules-mara-hands-sculpt/<file>.blend inputs/
    /workspace/gamedev/bin/blender -b inputs/<file>.blend -P scripts/export_hands.py -- inputs/<file>.blend inputs/<file>.hands.npz
    python3 scripts/measure_hand.py inputs/<file>.hands.npz --name <file>
    python3 scripts/measure_hand.py inputs/<file>.hands.npz --name <file>_left --side l
    python3 scripts/summary_table.py

Comparison sheets:

    python3 scripts/compare_sheet.py --set v8
    python3 scripts/compare_sheet.py --set v9
    python3 scripts/compare_sheet.py --images ref.jpg a.png b.png --labels Ref A B --out renders/custom.png

MPFB base hand:

    /workspace/gamedev/bin/blender -b -P scripts/extract_mpfb_hand.py
    /workspace/gamedev/bin/blender -b -P scripts/render_obj_views.py -- reference_mesh/mpfb_base_hand_r.obj renders/mpfb_base

Note: do not start Blender with --factory-startup for MPFB work; that unloads the extension.

## What the scores mean

Each finger is sliced into cross-sections along its bone chain. From those slices:

- pip_bead, dip_bead: how far the finger thickness at the PIP / DIP joint rises above the thinner spots on either side, divided by finger thickness. A smooth finger is near 0. A bead is a bump with dips beside it, so it scores high.
- bead_width: the same idea sideways (beads bulge to the sides too).
- shaft_dip: how much the shaft between joints is pinched or flattened below the line joining its ends. Catches ring-like grooves.
- tip_fullness: finger radius at 88-94% of length divided by radius at 78%. Higher means the tip keeps its width (rounder).
- taper: radius at 80% divided by radius at 40%. A gentle even taper is about 0.72 to 0.90. Lower means the finger narrows too fast toward the tip.
- thenar_pad, hypothenar_pad: how much deeper the palm is at the thumb-side pad and pinky-side pad than at the palm centre, divided by palm length.
- mcp_knuckle_mm: dorsal rise of the knuckle row on the back of the hand, in mm. Reported, not graded.

Target ranges are guides based on the look of the reference (soft low knuckles, rounded tips, gentle taper, full pads). They are not anatomy measurements. Thumb numbers are listed per finger but not averaged, because the thumb frame is less reliable.

## Results (right hand; left hands match)

| mesh | pip_bead | dip_bead | bead_width | shaft_dip | tip_fullness | taper | thenar_pad | hypothenar_pad | mcp_knuckle_mm |
|---|---|---|---|---|---|---|---|---|---|
| mpfb_base_hand_r | 0.015 | 0.002 | 0.007 | 0.001 | 0.831 | 0.634 (LOW) | 0.178 | 0.079 | 2.14 |
| jules_sculpt_v1 | 0.049 | 0.018 | 0.020 | 0.012 | 0.774 | 0.727 | 0.167 | 0.068 | 5.04 |
| jules_sculpt_v8 | 0.113 (HIGH) | 0.043 (HIGH) | 0.066 (HIGH) | 0.043 | 0.828 | 0.658 (LOW) | 0.176 | 0.099 | 8.04 |
| mara_sculpt_v8 | 0.131 (HIGH) | 0.053 (HIGH) | 0.073 (HIGH) | 0.050 | 0.842 | 0.647 (LOW) | 0.187 | 0.099 | 8.41 |
| jules_sculpt_v9an | 0.166 (HIGH) | 0.102 (HIGH) | 0.071 (HIGH) | 0.142 (HIGH) | 0.950 | 0.667 (LOW) | 0.161 | 0.112 | 7.25 |
| jules_sculpt_v9gn | 0.048 | 0.024 | 0.032 | 0.025 | 0.766 | 0.704 (LOW) | 0.152 | 0.117 | 7.25 |
| target range | 0.00..0.05 | 0.00..0.04 | 0.00..0.04 | 0.00..0.06 | 0.72..1.00 | 0.72..0.90 | 0.06..0.20 | 0.03..0.15 | - |

Rows:
- mpfb_base_hand_r: the CC0 MakeHuman base hand. Smooth, no beads, but plain tube fingers with no knuckles or nails.
- jules_sculpt_v1: first sculpt pass, before the knuckle bumps grew.
- jules_sculpt_v8, mara_sculpt_v8: the v8 finals.
- jules_sculpt_v9an: first v9 attempt (05:30 PT).
- jules_sculpt_v9gn: later v9 attempt (about 05:42 PT).
- jules_sculpt_v9hn: latest v9 attempt at the time of writing (05:45 PT). Graphy is still working, so re-run ./run_check.sh on newer files.

What it shows:
- v8 has bead knuckles. PIP bead 0.113 (Jules) and 0.131 (Mara), against 0.049 on v1 and a 0.05 limit. Sideways bulge is also high (0.066 / 0.073).
- v8 fingers narrow too fast toward the tips (taper 0.658 / 0.647, below 0.72). That matches the "pointed tips" in the palm view.
- v9a made it worse: the shafts between joints got pinched (shaft_dip 0.142), which reads as ring grooves.
- v9g brought beads back into range (pip 0.048, dip 0.024) and removed the pinching, but taper is still a bit low (0.704) and the renders still show faint ring bands and slim fingers on the palm side.
- v9h removed the beads almost completely (pip 0.014, dip -0.003, meaning the DIP is slightly thinner than the shaft beside it). The fingers are now smooth tubes, but taper is still low (0.693), so the palm-view tips still narrow toward the ends, and the fingers still look slimmer than the reference.
- Palm pad depth scores are inside the target range on every version. The "flat palm" complaint is not picked up by pad depth, so judge the palm from the renders.

## Why the bead knuckles kept happening

The sculpt scripts (sculpt_hands.py, v6, v7, v8) build knuckles by adding bumps: a Gaussian bump along each finger at the MCP, PIP and DIP joints, pushed out along the dorsal direction, plus a sideways widening of about 0.3 to 0.35 of the bump height. v8 used mcp 1.9 mm, pip 1.3 mm, dip 0.7 mm. A Gaussian bump on a round tube is a bead by construction, and the sideways part makes it bulge all around. Each new pass was layered on the last sculpt, so bumps and the dips beside them (creases cut just before each joint) stacked up. The passes were judged mostly from dorsal renders, where a bead can look like a knuckle.

v9 tried to fix this by smoothing each finger's cross-section profile, but early v9 runs pinched the shafts between joints and shrank the fingers (Graphy's own notes say the smoothing cost about 18% of finger width), which made slim, grooved fingers.

## MPFB

MPFB 2.0.18 is installed and enabled as a Blender extension (portable install beside Blender 5.3). It can make a full human with hands, and its hand targets only change finger length, diameter, spacing and hand scale. It has no knuckle, nail or finger-joint sculpt targets. The base hand is the same mesh Jules and Mara already use, so it is a clean starting point and a topology reference, not a better anatomical hand. No other hand model was found on this computer. Nothing was downloaded.

## Honest limits

This toolkit measures and compares. It does not sculpt. It can tell you whether beads, pinching, taper and tip fullness moved toward the target after a pass, which is faster and more objective than eyeballing renders. It cannot make the hands match the reference by itself. Getting there still needs sculpting: start from the smooth base shape, keep joint definition low and broad instead of adding bumps, keep finger width through the tip, and check each pass with run_check.sh plus the comparison sheet.

Limits of the numbers: tip_fullness did not separate "pointed" tips well; taper tracked that complaint better. Palm pad depth did not capture "flat palm". The profile plots (renders/*_profiles.png) show the raw shapes, so look at them when a score seems off.

## Software already on this computer

- Blender 5.3.0 (/workspace/gamedev/bin/blender), with MPFB 2.0.18 installed and enabled as an extension.
- Godot 4.7.2 (/workspace/gamedev/bin/godot).
- Krita 6.0.5, GIMP, Pixelorama 1.2.4 (2D painting and pixel art; not mesh tools).
- MediaPipe 1.5.0 and OpenCV 5.1.0 in /workspace/hand-joint-ml/.venv (Graphy's finger-joint work; can find hand landmarks in photos and video).
- System python3 has numpy 2.5.5 and Pillow 13.0.0, which is all the toolkit scripts need.
- No GPU. Renders use software rendering on the CPU (8 cores).
- No dedicated mesh tools such as MeshLab or Instant Meshes were found. None were installed, because the gap was judging the shape, not retopology.

Nothing in the sculpt folder was changed. Files there were only copied out.
