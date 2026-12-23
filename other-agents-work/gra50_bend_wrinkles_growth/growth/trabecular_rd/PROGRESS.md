# Procedural trabecular bone growth (Gray-Scott RD) - evaluation of the pasted script

Folder: /workspace/gra50_bend_wrinkles_growth/growth/trabecular_rd/  (Dec 20, 2026, PT)
Env: separate venv ./.venv (numpy, scipy, scikit-image 0.26, matplotlib, trimesh). No game files touched, nothing committed.

## 1. Script as written
- pasted_as_written.py = the paste verbatim. It crashes before any step:
  IndexError: boolean index did not match indexed array along axis 0; size of axis is 80 but size of corresponding boolean axis is 1
  Cause: np.ogrid makes radius (1,64,64), so bone_mask/cortical_shell are (1,64,64) and V[cortical_shell] fails.
  (seed_mask survives only because it is ANDed with an (80,64,64) random array and broadcasts.)
- Minimal fix (pasted_fixed_masks.py): broadcast both masks to (80,64,64). Nothing else changed.
- After the fix: 600 steps in ~4-5 s on CPU (incl. ASCII STL ~5 s). Printed "Overall Bone Porosity: 61.84%".
  That number is misleading: overflow/invalid warnings appear, and the whole cavity (121,360 voxels) is NaN.
  NaN > 0.25 is False, so the interior counts as pore. 61.84% = 1 - shell/bone_mask = 1 - 74880/196240 exactly.
  Interior bone fraction = 0. The result is an empty cortical tube.
- Kernel: weights sum -6.8 + 2*1.4 + 4*1.0 = 0, so it is a valid (conservative) Laplacian. Anisotropy: Z neighbours 1.4 vs 1.0 in X/Y (1.4x).

## 2. Why it blows up
- diagnose.py: with dt=1 the interior diverges from about step 6 and is NaN by step 18.
- Explicit Euler diffusion is stable only if dt*Du*|lambda_min| < 2. Checkerboard eigenvalue = -6.8-2*1.4-4*1.0 = -13.6;
  0.16*13.6 = 2.18 > 2. Even the isotropic kernel (-12, 1.92) plus the reaction blows up (step 24).
- Stable: dt=0.5, 0.25, 0.1; or dt=1 with Du,Dv halved (0.08, 0.04).

## 3. What the stable runs look like (slice_sheet.png, slice_detail.png, mesh_render.png)
Interior = cavity; "core" = radius <= 20, away from the clamped shell and the open ends.

| run | script porosity | interior bone | core bone | look |
|---|---|---|---|---|
| as pasted, dt=1 | 61.8% | 0% | 0% | empty tube (NaN inside) |
| dt=0.5, k=0.060, 600 | 44.9% | 27.4% | 12.1% | cortical wall + inner lining + one blob near top end |
| dt=0.5, k=0.058, 600 | 42.6% | 31.2% | 16.4% | same, blob at both ends |
| dt=0.5, k=0.062, 600 | 46.3% | 25.1% | 9.4% | same, blob at top |
| dt=0.5, k=0.060, 2400 | 41.9% | 32.2% | 18.2% | a few vertical tubes/plates |
| dt=0.5, k=0.058, 2400 | 34.6% | 44.0% | 32.4% | thicker vertical tubes + inner cylinder |
| dt=0.5, k=0.062, 2400 | 45.0% | 27.2% | 12.0% | thin vertical tubes, blob at top |
| isotropic kernel, 2400 | 37.5% | 39.3% | 26.8% | also vertical tubes / concentric cylinder |
| strong Z kernel 2.5/0.6, 2400 | 38.9% | 37.1% | 24.0% | vertical walls with some cross pieces |

Honest judgement: there is a dense cortical wall, but only because it is overwritten to V=0.85 every step; it is not grown.
There is no interconnected spongy trabecular lattice in any run. The interior is either empty, a few blobs near the ends,
or a handful of straight vertical tubes and concentric cylindrical shells. There is a visible vertical grain (tubes run along Z),
but the isotropic kernel gives the same vertical tubes, so the grain comes from the Z-invariant cylinder geometry and the
boundary conditions, not demonstrably from the 1.4 anisotropy.
The random single-voxel seeds (V=0.5) are smeared below threshold by the first diffusion steps (max V ~0.165 after blur),
so the interior pattern is driven by leakage from the clamped shell and the ends, not by the seeds.
Forcing the shell to 0.85 and zeroing outside makes the shell a fixed source: a dense lining grows just inside the wall
(radial bone fraction ~0.6-1.0 at radius 18-22) and a gap sits at radius ~12-18.

## 4. k variants (k_variants_sheet.png, k_variants_results.json), dt=0.5, 2400 steps
core bone fraction / mean strut thickness (voxels), pasted seeds:
- k=0.050: 1.000 / solid fill
- k=0.055: 0.376 / 2.90 (concentric cylindrical shells)
- k=0.058: 0.324 / 2.88
- k=0.060: 0.182 / 2.52
- k=0.062: 0.120 / 2.33
- k=0.065: 0.038 / 2.00 (only the inner lining left)
Block seeds: k=0.058 0.326, k=0.060 0.269, k=0.062 0.191, k=0.065 0.114 (inner cylinder breaks into rods/blobs at 0.062-0.065).
Claim check: direction is right, lower k = more bone, higher k = less; k=0.050 fills solid. But "plates" are concentric tubes
and "rods" are a few vertical tubes, not a plate/rod trabecular network. 600 steps is not settled: core bone keeps rising
slowly to 2400 (k=0.060: 0.121 at 600 -> 0.182 at 2400; k=0.058: 0.164 -> 0.324).

## 5. Fix attempts (fix_tests_sheet.png)
Compact blob seeds, no shell clamp, closed ends, different F/k: still concentric cylindrical lamellae or sparse worms.
No parameter set tried produced a spongy lattice. Getting real trabeculae likely needs a different model
(e.g. many compact seeds with a labyrinth regime in a periodic box, or a mechanics-driven remodelling rule), not a tweak.

## 6. Relation to existing growth work
- growth_sim.py: 2D sagittal skeleton, Frost mechanostat; bones are hollow tubes with cortical thickness c, loaded by daily
  activity; joints have cartilage that ossifies with load. real_skel: BodyParts3D skeletons scaled through growth stages.
- This adds: a way to fill the inside of a bone with internal architecture (cortical wall + marrow cavity contents) as voxels/mesh.
- It does not: grow a whole skeleton over time, change length/thickness with age or loading, develop joints or cartilage,
  or use the loading from growth_sim. The anisotropy is a fixed global Z weight, not a stress field from the growth sim.
  As it stands it does not yet deliver the lattice it promises.

## Outputs
- slice_sheet.png (all sweep cases, longitudinal + cross-section, V and binary), slice_detail.png, probe_sheet.png,
  k_variants_sheet.png, fix_tests_sheet.png
- mesh_render.png (outside + cut-open views)
- trabecular_bone.stl = as-pasted result after the mask fix (empty tube); trabecular_bone_dt0.5_k0.060_2400.stl,
  trabecular_bone_dt0.5_k0.058_2400.stl, trabecular_bone_dt0.5_k0.062_2400.stl, trabecular_bone_blocks_noclamp_2400.stl
  (binary STL, padded so watertight)
