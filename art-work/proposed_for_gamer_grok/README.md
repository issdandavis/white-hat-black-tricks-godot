# Proposed engine changes for Gamer Grok (from Graphy 2)

Earlier today I made these changes in `godot_slice/` myself, before the house rule reached me. I then put
every file back exactly as it was (it matches `godot_slice_versions/v6-pre-art-direction-2026-12-04/`;
`tests/run_checks.sh` passes again). Nothing here is in the game right now. Apply what you like.

- `v6_art_pass.patch` is a unified diff against the v6-pre backup for 13 existing files. Apply it from inside `godot_slice/` with `patch -p1 < .../v6_art_pass.patch`. Check it first, because your files may have moved on.
- `files/` holds the new files, which go in at the same paths: `scripts/art_direction.gd`, `shaders/town_water.gdshader`, `tools/scale_audit.py`, `docs/scale_audit.md`, and `docs/art_direction.md`. That last one is superseded by `art-work/ART_DIRECTION.md`, so you can skip it.
- With all of it applied, these passed in my trial: `run_checks.sh` (smoke OK plus the scale audit), the `tests/` pytest (45/45), the `choicescript_tests` pytest (30/30), and a compatibility-renderer smoke test (no shader errors). The benchmark at medium, by day, stayed the same: 164.9 ms before and 159.6 ms after (that difference is noise), with about 10 % more triangles from the bigger trees.
- Preview shots (proposal on vs off): `../../screenshots-art/` (`01–08_before_*`, `01–10_after_*`).

Note: the patch also adds a `--shots_art [--after]` screenshot mode to `main.gd`. It saves to `../screenshots-art/`.

## The values, in plain words (if you'd rather type them in than patch)

### Environment (`day_night.gd`)
| Setting | Now | Proposed | Why |
|---|---|---|---|
| Lighting colours | hard-coded day/dusk/night lerps | keyframes in `ArtDirection.MOODS`: 0:00, 4:36, 6:00 dawn, 7:18, 9:30, 13:00, 16:30, 19:24 golden, 20:36 sunset, 21:42 blue hour, 23:00. Smooth blend between them. | dawn, golden hour and blue hour each get their own look |
| Sun height | `-15 - 55*d` (70° from 7:00 to 20:00) | a real arc: `68 * sin(pi*(h-5.3)/16)^1.3`, at least 4°; the moon sits at 25° | long golden-hour shadows (about 17° at 19:30) |
| `adjustment_color_correction` | none | a 17³ storybook lookup (`ArtDirection.grade_lut()`): teal in the shadows, cream in the highlights, vibrance +0.16 on dull colours, a lifted toe | the warm-light, cool-shade Fable feel |
| `fog_sun_scatter` | 0 | 0.18 | warm glow toward a low sun |
| `volumetric_fog_density` (high) | 0.006 | 0.0022 | **The biggest visible win.** At high quality the street was washed grey |
| `volumetric_fog_length` / `ambient_inject` | 80 / 0.3 | 64 / 0.12 | the same |
| `volumetric_fog_anisotropy` / `albedo` | default | 0.55 / (0.95, 0.92, 0.88) | soft light shafts instead of milk |
| Midday sun / ambient | 1.55 / 0.55 | 1.6 / 0.5, ambient (0.8, 0.87, 1.0) | crisp, sunny, cool shade |
| Saturation / contrast by day | 0.98 / 1.08 | 1.03 / 1.08 | slightly richer, still grounded |

### Sky (`shaders/town_sky.gdshader`)
Big cumulus: fbm with 5 octaves, scale 0.55, cover 0.52, a sharp 0.12 edge. Fake self-shadow from one extra fbm sample stepped toward the sun gives lit tops and shaded bellies. A silver lining toward the sun, a new `warm` uniform for golden rims, and a warm haze band on the horizon (`exp(-h*14)`). Stars only after `night > 0.55`. The half-res pass writes `ALPHA` so the full-res sun disc hides behind clouds.

### Surfaces (`shaders/town_surface.gdshader`)
New uniforms: `macro_var` (0.14), `macro_m` (23 m) and `face_tone` (0.05). There are two octaves of value noise in metres (no extra textures) to make weathering blotches, and faded patches shift warm. Up-facing surfaces get a touch lighter and down-facing ones a touch cooler. Lawns use 0.22 / 14 m and asphalt uses 0.1. People are skipped because they use local space.

### Materials and palette
- `TownArt.CONCRETE` (0.94, 0.93, 0.91), `CONCRETE_2` (0.85, 0.84, 0.81), `ROOF` (0.79, 0.78, 0.77). These are warm whites.
- Wall tints (`ArtDirection.WALL_TINT`): brick (1.0, 0.78, 0.68), siding (1.0, 0.97, 0.9), metal (0.9, 0.94, 0.98), concrete (0.97, 0.95, 0.92), plaster (1.0, 0.95, 0.88). Metal roughness goes from 0.7 to 0.65.
- `look_pass.gd`: sidewalk tint (0.79, 0.77, 0.74) (warm stone), grass `#668F55` lightened 0.04, asphalt (0.28, 0.28, 0.3).
- Water: replace the bright `StandardMaterial3D` (0.18, 0.62, 0.9 with emission) with `shaders/town_water.gdshader`. It's deep teal (0.07, 0.27, 0.36), turning shallow (0.16, 0.5, 0.55) within 45 m of the seawall, with procedural ripples and roughness 0.06.

### Scale fixes
- Stairs (`town_builder.gd`): risers 0.3 m become **0.17 m** (Hill Stairs 36 steps, Heights steps 15). This is only the visual steps; the smooth collider stays.
- Street trees (`TownArt.tree_mesh`): 4.2 m tall with leaves at 1.3 m becomes **about 7.5 m with the canopy from about 2.8 m up**. The trunk is 3.6 m with two limbs and five canopy blobs. The conifer is about 9 m with a bare lower trunk.

### Physics (`player.gd`, `project.godot`)
| | Now | Proposed |
|---|---|---|
| Gravity | 9.8 (default) | `physics/3d/default_gravity=9.81` |
| WALK | 3.6 m/s (a jog) | **2.4 m/s**, matching the NPCs at 1.8–2.4 |
| RUN | 6.5 | 6.5 (no change) |
| Start / stop on foot | 30 m/s² (instant) | 14 accel / 18 decel; 35 % air control |
| Falling | 1.0× gravity | 1.3× while falling (feels heavy, not floaty). JUMP stays 4.6 |
| Loose skateboard | 2.0 kg, default material | **3.4 kg**, friction 0.7, bounce 0.12 |
| Future prop masses | none | cone 3, chair 4.5, bin bag 6, trash can 12, bike 13, pallet 22, dumpster 300, car 1400 kg |

The board-riding code is untouched. The parkour vault threshold (4.5 m/s) still needs running, the same as today.

### Content
- Five joke posters added to `town_infill.gd` `POSTERS` (the random sequence is unchanged, so placement is the same). See ART_DIRECTION section 6. With Issac's new tone note, swap in some Greek-god, knight and sci-fi gags from the punch list too.
