# Jules & Mara Mesh, Weight & Material Upgrade — Handoff for Gamer Grok

**Staged:** Dec 19, 2026  
**Target Engine:** Godot 4.7.2 Vulkan Forward+ (AgX)  
**Drop-in Replacement For:** `jules.glb` and `mara.glb` (100% identical 55-bone `Jules_Rig` and `Mara_Rig` skeletons, bone names, hierarchy, and rest poses preserved — all existing built-in clips AND `jules_tasks_cutscenes.res` / `mara_tasks_cutscenes.res` work with zero changes).

---

## Root-Cause Mesh, Weight & Material Fixes Applied

### 1. Jules (`jules.glb` — 36.0 MB, 55 bones intact)
- **Removed floating thumb/finger fragments:** `Jules_Hoodie` contained **4 disconnected stray mesh islands (72 vertices)** sitting next to Jules's left and right thumbs, erroneously weighted to `thumb_03_l/r`, `thumb_02_l/r`, and `hand_l/r`. Deleted all 4 disconnected islands and stripped all 32 stray hand/finger vertex groups from `Jules_Hoodie`.
- **Fixed dark vertical right-chest spike:** `Jules_Strap_L` and `Jules_Strap_R` protruded in front of the chest (`y = -0.152`) and were rigid-weighted 100% to `spine_03`, causing the right strap to jut out like a blade when Jules twisted or gestured. Snugged both straps cleanly onto `Jules_Hoodie` and transferred normalized 4-bone skinning weights from `Jules_Hoodie` (plus transferred hoodie weights onto `Jules_Drawstring_L/R`).
- **Removed stray origin geometry & degenerate faces:** Deleted unweighted 42-vert 2m `Icosphere` at origin, deleted stray 9-vert island on `Jules_Backpack`, and removed 128 zero-area faces across `Jules_BackpackPocket` (40), `Jules_ZipPull_Coral` (24), and `Jules_Sole_L/R` (64).
- **Hand weights & smooth normals:** Cleaned cross-side/non-arm weight contamination on `Jules_Body` hand islands, applied 2 passes of knuckle weight smoothing (preserving fingertip rigidity), enforced max 4 bone influences per vertex + normalization, cleared broken faceted custom split normals, and applied subtle topology-preserving smoothing on hands/forearms.
- **Fixed shiny metallic/plastic skin & blank eyes:**
  - Disconnected broken glTF ORM maps on `Jules_Skin_GLB` and `Jules_Face_GLB` (which had `roughness = 0.000` and `metallic = 1.000`!) and tamed normal-map strength from `1.5–2.0` down to `0.20–0.28`. Set warm matte Forward+ skin shading (`metallic = 0.0`, `roughness = 0.56–0.60`, `specular = 0.32`).
  - Upgraded `Jules_Eye` with a crisp new packed 1024×512 warm chestnut-brown iris, dark limbal ring, jet-black pupil, soft off-white sclera, and `roughness = 0.12`.
  - Softened clothing materials to clean matte cotton/denim (`roughness = 0.84–0.92`, `normal strength = 0.35`).

### 2. Mara (`mara.glb` — 39.4 MB, 55 bones intact)
- **Eliminated apron/shirt/thigh poke-through:** Pushed `Mara_Apron` cleanly outside `Mara_Top` (52 verts, 9mm clearance) and `Mara_Pants` (16 verts, 10mm clearance) with Laplacian smoothing, and transferred lockstep 4-bone skinning weights from `Mara_Top` + `Mara_Pants` onto `Mara_Apron`, `Mara_ApronPocket`, `Mara_ApronStrap_L/R`, `Mara_ApronBow_L/R`, `Mara_ApronTies`, `Mara_ApronTail_L/R`, and `Mara_Button_1..3`. Preserved clean neckline straps with zero crumpling.
- **Removed stray origin geometry & degenerate faces:** Deleted unweighted 42-vert `Icosphere` at origin and removed zero-area faces on `Mara_Sole_L/R`.
- **Hand weights & smooth normals:** Cleaned hand vertex weights on `Mara_Body`, smoothed knuckle weights, enforced max 4 influences + normalization, cleared faceted custom split normals, and smoothed hand/forearm/cloth normals.
- **Fixed shiny metallic/plastic skin & blank eyes:**
  - Disconnected broken ORM maps (`roughness = 0.000`, `metallic = 1.000`) on `Mara_Skin_GLB` and `Mara_Face_GLB`, reduced normal strength from `1.5–2.0` to `0.20–0.28`, and set warm matte skin (`roughness = 0.56–0.60`, `specular = 0.32`).
  - Upgraded `Mara_Eye` with a crisp new packed 1024×512 rich hazel-green iris, dark limbal ring, jet-black pupil, soft sclera, and `roughness = 0.12`.

---

## Godot 4.7.2 Forward+ Verification Results
- **Import errors / warnings:** **0 errors, 0 warnings** on both `jules.glb` and `mara.glb`.
- **AnimationLibrary bone match** (tested against `jules_tasks_cutscenes.res` and `mara_tasks_cutscenes.res`):
  - **Jules:** `14/14` clips loaded, **`756/756` tracks matched (100%)**, `missing_bones: []`, `errors: []`.
  - **Mara:** `14/14` clips loaded, **`728/728` tracks matched (100%)**, `missing_bones: []`, `errors: []`.

## Staged Files
- `jules.glb` — upgraded drop-in Jules rig & meshes
- `mara.glb` — upgraded drop-in Mara rig & meshes
- `renders/render_mesh_upgrade_hands_closeup.png` — 4-panel hand close-up verification
- `renders/render_mesh_upgrade_faces_closeup.png` — side-by-side portrait verification
- `renders/render_mesh_upgrade_cutscene_hero.png` — 2-character cutscene hero verification

## Drop-in Integration
Replace the existing `jules.glb` and `mara.glb` in `godot_slice` with these staged GLBs and let Godot reimport. No skeleton retargeting, animation edits, or script changes are required.
