# Bend-driven skin wrinkles + baby-to-adult growth prototype (White Hat, Black Tricks)

Prototype work, staged outside the core game. Nothing in `godot_slice` was changed. No reference photos of Issac's hands are included.
Work dir: `/workspace/gra50_bend_wrinkles_growth`. Staged copy: `/workspace/college-hacker-game/studio/handoff/gamer-grok/bend_wrinkles_growth/`. Progress log: `PROGRESS.md`.

## Main growth deliverable: real skeleton shape (`growth/`)
Issac asked for real growth skeleton models (2:20 PM PT) and was not happy with the flat block-figure pictures. The growth stages and the normal-vs-disuse comparison were rebuilt on a real skeleton:
- `growth/renders/growth_stages_real_skeleton.png`: 8 stages, fetus ~5 mo to 18 y, normal activity, one scale.
- `growth/renders/growth_normal_vs_disuse_real_skeleton.png`: normal activity (top) vs disuse after birth (bottom).
- `growth/renders/real_refs_vs_simulation.png`: real reference photos of fetal, newborn and child skeletons next to our stages, with credits.
- `growth/renders/real_vs_simulation_notes.md`: measured proportions and where our stages differ from real growth.
- `growth/real_skel/growth_real_skeleton_sequence.mp4`: normal (left) vs disuse (right), fetus to 19 y, on the real skeleton (if present).
- Individual stage renders: `growth/real_skel/renders/real_{normal,disuse}_<age>.png`.

How it works (`growth/real_skel/grow_real_skeleton.py`, Blender):
- Base mesh: BodyParts3D 4.0 adult skeleton, one mesh per bone (CC BY 4.0).
- Size: overall height follows the simulation's stature at that age.
- Proportions: the mesh is re-mapped vertically, segment by segment, to age-typical head and leg fractions (head ~1/4 of length at birth, ~1/7.5 adult; legs short in infants). The same map moves every bone, so joints stay connected.
- Thickness: each bone is scaled across its shaft by the simulation's bone radius relative to the normal adult, divided by the stature fraction. Loading history therefore controls how robust the bones look.
- Growth plates: long-bone ends are tinted cartilage-blue while the simulation's cartilage fraction is high.

Limits: the base is an adult skeleton. The infant skull, ribcage and pelvis are scaled adult shapes, the pose stays standing, and there are no separate epiphyses or fontanelles. See the notes file.

Licences: `growth/real_refs/LICENSES.md` lists every source URL, licence and credit (BodyParts3D CC BY 4.0; reference photos CC BY / CC BY-SA from Wikimedia Commons).

## 1. Moving and bending: `bend/`
**Finding:** in the baked v10 task/cutscene GLBs (`jules-mara-hands-sculpt/anim_out/{jules,mara}_tasks_cutscenes_v10.glb`), every finger joint is frozen in `type_laptop_desk`, `talk_excited_explain` and `check_phone_stand`. Measured in Blender playback, no finger joint changes more than 0.5° across the clip, for either character.

**Fix (staged copies):** `bend/add_finger_motion.py IN.glb OUT.glb` adds 24 fps finger-curl deltas on top of the baked pose. Outputs: `bend/{jules,mara}_tasks_cutscenes_v10_bend.glb`.

| char | clip | v10 joints moving >1° (of 30) | bend joints moving >1° | largest bend |
|---|---|---|---|---|
| jules/mara | type_laptop_desk | 0 | 26 | 11.6° |
| jules/mara | talk_excited_explain | 0 | 30 | 23.3° |
| jules/mara | check_phone_stand | 0 | 18 | 14.0° |

Strips: `bend/strips/bend_sheet_{jules,mara,all}.png` (top row v10 frozen, bottom row bend).
Videos: `bend/video/mp4/`. Single clips are `<char>_<clip>_<v10|bend>_<view>.mp4`; side-by-side comparisons are `<char>_<clip>_<view>_v10_vs_bend.mp4` (left v10 original, right bend fix), 9 comparisons at 12 fps. Assembled by `bend/assemble_videos.sh`.

## 2. Self-texturing wrinkles from joint bend: `wrinkle/`
Formula (stiff film on soft substrate, J. Appl. Phys. 127, 111101 (2020), eqs. 2–4):
- λ = 2πh (Ē_f / 3Ē_s)^(1/3)
- ε_c = (1/4)(3Ē_s / Ē_f)^(2/3)
- A = h·sqrt(ε/ε_c − 1) if ε > ε_c, else 0

Values (`wrinkle_params.json`): h = 0.4 mm, film E_f = 100 kPa, substrate E_s = 10 kPa, ν = 0.45, giving λ = 3.75 mm and ε_c = 0.112. Skin compression ε = θ_flex · d_palm / L_zone, limited to the palm-facing side.

**Softened (Dec 20, afternoon):** the first Godot version looked dense and hatched, with speckles. Changes in `godot/skin_wrinkle.gdshader`:
- crease half-width 0.075 → 0.11 λ (softer lines)
- visual strength 0.55 of the formula amplitude, normal gain 0.5, darkening 0.22
- joint envelope narrowed to 0.40 of the zone half-length, so creases stay near the joints
- anti-aliasing fades creases smaller than a pixel, which removes the speckles
Older versions are kept as `skin_wrinkle_v1_dense.gdshader` and `skin_wrinkle_v2_soft.gdshader`; old renders are in `godot/renders_v1_dense/`.
Sheets: `wrinkle/godot_wrinkle_sheet.png` (straight / half / bent, Jules and Mara) and `wrinkle/godot/renders/soften_before_after.png`.

Files:
- `bake_wrinkle_attrs.py`: bakes per-vertex joint coordinates into UV maps `wrinkle_a`, `wrinkle_b`.
- `pack_godot_attrs.py`: packs attributes into COLOR_0 for the Godot Compatibility renderer.
- `wrinkle_render.py`: Blender material; renders in `r/`; sheet `blender_wrinkle_sheet.png`.
- `godot/`: standalone Godot 4.7 project (`skin_wrinkle.gdshader`, `wrinkle_driver.gd`, `main.gd`).
  Run: `xvfb-run -a godot --path godot --rendering-driver opengl3 --script main.gd -- --char jules|mara [--out DIR] [--off]`.

## 3. Growth simulation: `growth/`
`growth_sim.py OUT` is a pure-numpy simulation from fetal age −0.6 y to 20 y in 5-day steps (`SEDENTARY=1` for disuse). It uses Frost's mechanostat for bone modelling and remodelling, a genetic length curve modulated by Hueter–Volkmann, and joint cartilage growth, congruence and ossification driven by load and motion. Runs: `out_normal/`, `out_disuse/`. `growth_viz.py` makes the plots and the older flat block-figure pictures (`growth_plots.png`, `growth_stages_{normal,disuse}.png`, `growth_normal_vs_disuse.png`, `growth_thigh_sections.png`, `growth_sequence.mp4`), kept for reference.
