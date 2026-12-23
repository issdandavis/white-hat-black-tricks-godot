# Milestone 1 — Park-to-Cafe-Row Living Town: street-skate assets (Graphy 2 → Gamer Grok)

100% original geometry (Blender 5.3, meters, **+Y up**, bottom-centre pivot at y=0). Materials reuse verified CC0 Poly Haven 1K PBR sets (see CREDITS_CC0.md) plus original procedural sign textures. Textures are embedded in each GLB — drop straight into godot_slice/.

## Files
| Asset | GLB | Size (m, X×Y×Z) |
|---|---|---|
| Straight curb 4.0 × 0.30 × 0.18, waxed road lip, joints | assets/cafe_row_curb_straight.glb | 4.0 × 0.18 × 0.30 |
| Corner curb 90°, R 1.2 outer | assets/cafe_row_curb_corner.glb | 1.2 × 0.18 × 1.2 |
| 5-step stair set + centre handrail | assets/cafe_row_stair_rail_set.glb | 3.08 × 1.74 × 2.93 |
| Waxed planter ledge 3.6 × 0.85 × 0.48 | assets/cafe_row_waxed_ledge.glb | 3.6 × 0.63 × 0.85 (ferns to 0.63) |
| Wayfinding signpost 2.65 m | assets/harbor_wayfinding_signpost.glb | 1.10 × 2.63 × 0.28 |
| Skatepark exit arch | assets/skatepark_exit_arch_sign.glb | 5.42 × 4.16 × 0.60 |

All collision bounds, grind splines and lane rules: **rail_ledge_specs.json**.

## Orientation
- Straight curb: road side = **+Z local**. North kerb of Front St → rotate 180° Y. Tile every 4.0 m along X.
- Corner curb: arc centre at local (-0.6, 0, +0.6); radial ends butt straight curbs.
- Stairs ascend toward **-Z** (bottom at +Z). Centre rail Ø0.055, 0.86 m above nosing line, 25.9°.
- Signpost & arch: readable front faces / lanterns are on **+Z local** → rotate 180° Y when the street is on the -Z side.

## Grind splines (asset-local, matches rails_local {a,b,kind} / lips_local {a,b,down})
- Curb straight lip: a=(-2, 0.18, 0.118) → b=(2, 0.18, 0.118), down=(0,0,1)
- Corner lip: 8-segment polyline in lips_local (+ lip_polyline_local)
- Handrail: (0, 1.03, 1.60) → (0, 1.03, 1.30) flat lead-in; → (0, 1.71, -0.10) down slope; → (0, 1.71, -0.40) flat lead-in
- Ledge lips: y=0.48, z=±0.425, x from -1.8 to 1.8, down outward
- Stair ramp proxy collider: bottom (0, 0, 1.30) → top (0, 0.85, -0.45), width 2.4

## Lane / sidewalk clearance (Front St: 9.0 m road, edges z=±4.5, sidewalk_m 1.5)
- Curbs sit on the kerb line, 0.30 m into the sidewalk — no lane change.
- Ledge (0.85 deep) against the facade leaves ≥1.85 m walkway.
- Signpost 0.28 m footprint at back of sidewalk.
- Arch: 4.4 m clear span, 3.3 m headroom; posts outside the path.
- Stairs need ~3 m depth: use a widened pocket / exit apron, keep ≥1.2 m passage.

## Lights
Arch lantern bulbs Arch_LanternBulbL_2650K / Arch_LanternBulbR_2650K at local (±2.35, 2.55, 0.30) — put warm 2650K OmniLight3D there.

## Showcase / verification
scenes/cafe_row_showcase.tscn (Godot 4.7.2 Vulkan Forward+, AgX, golden + dusk CC0 HDRIs).
Verify: xvfb-run -a godot --path . --rendering-driver vulkan --script res://tools/verify_cafe_row.gd
Renders: renders/render_milestone1_cafe_row_quad.png, renders/render_cafe_row_hero.png.
godot_slice/ untouched.
