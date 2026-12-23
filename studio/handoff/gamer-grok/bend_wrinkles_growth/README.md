# Bend-driven skin wrinkles + baby-to-adult growth prototype (White Hat, Black Tricks)

Prototype work, staged outside the core game. Nothing in `godot_slice` was changed. No reference photos are included.
Work dir: `/workspace/gra50_bend_wrinkles_growth`. Progress log: `PROGRESS.md`.

## 1. Moving and bending: `bend/`
**Finding:** in the baked v10 task/cutscene GLBs (`jules-mara-hands-sculpt/anim_out/{jules,mara}_tasks_cutscenes_v10.glb`), every finger joint is frozen in `type_laptop_desk`, `talk_excited_explain` and `check_phone_stand`. Measured in Blender playback, no finger joint changes more than 0.5° across the clip, for either character. The source clips had static fingers, and the bake wrote one finger pose per clip.

**Fix (staged copies):** `bend/add_finger_motion.py IN.glb OUT.glb` adds 24 fps finger-curl deltas on top of the baked pose:
- typing: fingers tap the keys in a rolling pattern, middle-finger PIP up to 11.6°
- gesture: fingers open and curl, PIP up to 23°
- phone: the right thumb taps and scrolls, thumb_02 up to 14°; the free left hand curls gently

Outputs: `bend/{jules,mara}_tasks_cutscenes_v10_bend.glb`.

Measurement: `bend/tips_over_time.py` (Blender) writes `bend/measure/*.json`; the summary is `bend/bend_summary.txt`.

| char | clip | v10 joints moving >1° (of 30) | bend joints moving >1° | largest bend |
|---|---|---|---|---|
| jules/mara | type_laptop_desk | 0 | 26 | 11.6° |
| jules/mara | talk_excited_explain | 0 | 30 | 23.3° |
| jules/mara | check_phone_stand | 0 | 18 | 14.0° |

Strips: `bend/strips/bend_sheet_{jules,mara,all}.png`. In each clip pair, the top row is v10 (frozen) and the bottom row is the bend version. Order: typing, gesture, phone.
Videos: `bend/video/*.mp4`.

## 2. Self-texturing wrinkles from joint bend: `wrinkle/`
Formula (stiff film on soft substrate, J. Appl. Phys. 127, 111101 (2020), eqs. 2–4):
- λ = 2πh (Ē_f / 3Ē_s)^(1/3)
- ε_c = (1/4)(3Ē_s / Ē_f)^(2/3)
- A = h·sqrt(ε/ε_c − 1) if ε > ε_c, else 0
- Ē = E/(1−ν²)

Values used (`wrinkle_params.json`):
- h = 0.4 mm, the outer skin layer (epidermis + papillary dermis)
- film E_f = 100 kPa, substrate E_s = 10 kPa, ν = 0.45 for both
- results: λ = 3.75 mm, ε_c = 0.112

Skin compression at a vertex: ε = θ_flex · d_palm / L_zone. θ_flex is the joint's bend toward the palm, measured as the twist about the bone's local X relative to rest, and clamped at 0 so extension makes no wrinkles. d_palm is the depth of the skin from the bone axis toward the palm. L_zone is the length of skin that takes up the fold. ε is weighted by the vertex's joint ownership and limited to the palm-facing side.

The wrinkle height is a narrow groove (Gaussian, sigma = 0.075 λ) repeated every λ along the finger, inside a Gaussian envelope around the joint. It is turned into a normal perturbation (bump) plus slight darkening inside the groove, so the wrinkles read as thin crease lines.

Files:
- `bake_wrinkle_attrs.py`: bakes per-vertex joint coordinates into the UV maps `wrinkle_a` (t, depth) and `wrinkle_b` (palm, slot).
- `pack_godot_attrs.py`: packs ownership, zone half-length, slot and palm into COLOR_0, because the Godot Compatibility renderer has no UV3.
- `wrinkle_render.py CHAR JOINTS PARAMS OUT [poses]`: Blender material. Renders are in `r/j7_*` and `r/j8_*`.
- `godot/`: a standalone Godot 4.7 project.
  - `skin_wrinkle.gdshader`: the shader.
  - `wrinkle_driver.gd`: reads joint flexion from the Skeleton3D and writes the 32x1 `joint_flex` texture.
  - `main.gd`: test scene.
  - Run: `xvfb-run -a godot --path godot --rendering-driver opengl3 --script main.gd -- --char jules|mara --out DIR [--off]`.
  - Renders are in `godot/renders/`.

## 3. Baby growing up by physics: `growth/`
`growth_sim.py OUT` is a pure-numpy simulation from fetal age −0.6 y to 20 y, in 5-day steps. Set `SEDENTARY=1` for disuse.

Skeleton: a 2D figure with 28 bones (trunk, head, arms, hands, a finger chain, a thumb chain, legs) and 27 joints.

Loading: an age-dependent activity mix (fetal kicks, newborn wriggle, lying play, rolling/sitting, crawl, cruise, walk, run/play, grasp play, fine hand use, carry/lift). Each activity gives a peak load in body weights and joint motion amplitudes. Bone strain = |N|/(E·A) + |M|·R/(E·I) on a hollow tube section.

Mechanostat:
- daily stimulus = Σ cycles·(ε/1000)²
- above the adapted window, modelling adds bone on the periosteal surface
- in disuse, resorption removes bone
- the genetic baseline apposition fades with maturity
- length follows the genetic growth curve, modulated by Hueter–Volkmann (compression slows growth) and by load support

Joints:
- articular radius grows with load
- congruence rises with cyclic loading
- range of motion settles around the range actually used
- cartilage ossifies with maturity and load

Runs: `out_normal/`, `out_disuse/`. `growth_viz.py` (matplotlib in `../.venv`) makes `renders/growth_plots.png`, `growth_stages_{normal,disuse}.png`, `growth_normal_vs_disuse.png`, `growth_thigh_sections.png` and `growth_sequence.mp4`.
