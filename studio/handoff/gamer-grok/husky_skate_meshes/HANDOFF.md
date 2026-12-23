# Harbor End — Articulated Skateboard Meshes (stiff / soft presets) for lean-to-carve physics

**Date:** Dec 17, 2026 (PT)  **Engine verified:** Godot 4.7.2 Forward+ (Vulkan 1.4.305, llvmpipe) — **0 errors, 0 warnings**
**Source:** /workspace/husky-skate-meshes/  **Handoff:** studio/handoff/gamer-grok/husky_skate_meshes/
**Originality:** 100% original meshes, textures and code, generated from scratch in Blender 5.3 + NumPy/PIL. Nothing was copied from the HUSKY repo (CC BY-NC 4.0). Only the published facts in /workspace/husky-research/SUMMARY.md and the paper (joint ranges, coupling equation, identified tilt PD gains) informed the numbers.

## Files
| File | What |
| --- | --- |
| assets/harbor_board_stiff.glb | Stiff preset (95A), articulated, packed PBR textures |
| assets/harbor_board_soft.glb | Soft preset (82A), same node tree, packed PBR textures |
| scripts/articulated_board_rig.gd | ArticulatedBoardRig helper: binds the tree and drives deck roll, baseplate roll, truck yaw and wheel spin |
| ui/ui_board_stiff_icon.png, ui/ui_board_soft_icon.png | 512x512 board-select icons (transparent background, label badge) |
| renders/render_husky_board_articulation.png | 1920x1080 4-panel Forward+ verification render (A underside/bushings, B griptape bolts, C left carve -11.5 deg, D right carve +11.5 deg + wheel spin) |
| renders/verify.log, renders/clearance_report.json | Node/articulation checks and deck-roll sweep clearance data |
| blender/, tools/ | Rebuild scripts (build_articulated_boards.py, gen_textures.py, render_boards.gd, clearance.gd, verify_articulation.gd) |

## Node tree (identical in both GLBs)
    harbor_board_<preset>            (glTF scene root)
    +-- BoardRoot                    origin on the ground under the deck centre
        |-- DeckPivot                origin (0, 0.09675, 0) = deck mid-plane centre; ROLL about local Z (long axis)
        |   |-- Deck                 surfaces: GripTape (top), DeckGraphic_<preset> (bottom), MaplePly (ply edges)
        |   |-- GripStripe_Nose      preset-coloured stripe on the nose grip
        |   |-- GripStripe_Tail      light grey stripe on the tail grip
        |   |-- Bolt_F_1 .. Bolt_F_4 front truck bolts (nose colour: gold stiff / teal soft)
        |   +-- Bolt_R_1 .. Bolt_R_4 rear truck bolts (steel) - nose vs tail readable from above
        |-- FrontTruckBaseplate      origin (0, 0.091, -0.185); baseplate, pivot cup, kingpin, washers, barrel + cone bushings, nut
        |   +-- FrontTruckHangerPivot  kingpin-axis pivot (rest rotation tilts local Y onto the 30 deg kingpin)
        |       |-- FrontHanger, FrontAxle, FrontHangerKingpinBoss, FrontHangerPivotNose
        |       |-- WheelFL          spin about local X axle (+ hub ring, bearing, axle nut, spin dot)
        |       +-- WheelFR
        +-- RearTruckBaseplate       origin (0, 0.091, +0.185)
            +-- RearTruckHangerPivot
                |-- RearHanger ...
                |-- WheelRL
                +-- WheelRR

Godot frame after import: **+Y up, -Z = nose/forward, +X = board right**.
Note: the baseplates are children of BoardRoot, not of DeckPivot (as specified), so the rig rolls them together with the deck about the same axis.

## Dimensions
- Deck 0.81 m long x 0.215 m wide, 11.5 mm thick, concave (7.5 mm rise at rails), nose/tail kicks. Deck underside 0.091 m above ground.
- Truck centres at z = -/+0.185 (wheelbase 0.370 m). Wheel radius **0.027 m**, wheel width 0.032 m, wheel centres at x = +/-0.100.
- Kingpin rake 30 deg from vertical (tan 30 = 0.5774).

## Driving it
    var rig := ArticulatedBoardRig.new()
    rig.bind(board_instance)                 # instance of harbor_board_stiff.glb or harbor_board_soft.glb
    rig.set_roll_rad(physics_deck_roll)      # or set_roll_deg(); clamped to +/-11.5 deg (0.2 rad)
    rig.spin_wheels(forward_speed_mps, delta) # or set_wheel_spin(angle)

- **Deck roll:** DeckPivot rolls about local Z. Input sign: **negative = left carve** (left rail, -X, drops), positive = right carve. Verified: at -11.5 deg the left edge sits at y=0.0768 and the right edge at y=0.1167.
- **Baseplates** roll with the deck about the same deck axis.
- **Truck yaw coupling** (published relation tan sigma = tan lambda * sin gamma, lambda = 30 deg):
  - at |roll| 11.5 deg, |sigma| = **6.57 deg**; at 6 deg, 3.45 deg.
  - Front and rear hangers yaw in **opposite** directions. The hanger pivots also counter-roll, so hangers, axles and wheels stay level and planted (wheel centre y = 0.027 at every roll).
  - Yaw is applied about world vertical through each hanger pivot origin.
- **Wheels** spin about their local X axle; the axle axis is unchanged by spinning (verified).

## Clearance / wheel bite (programmatic, both presets)
Deck triangles sampled at <=2.5 mm spacing against each wheel cylinder (r 27 mm, half-width 16 mm), swept over 47 roll angles from -11.5 to +11.5 deg:
| Roll | Min deck-wheel clearance | Deck/wheel AABB overlap |
| --- | ---: | --- |
| 0 deg | 41.37 mm | none |
| +/-11.5 deg | **23.03 mm** (worst case in sweep) | none |

Zero clipping at +/-11.5 deg.

## Preset differences
| | Stiff | Soft |
| --- | --- | --- |
| Bushings | deep crimson 95A boardside barrel, obsidian roadside cone | seafoam teal 82A boardside barrel, amber roadside cone |
| Trucks | charcoal steel | brushed silver |
| Wheels | cream-white hard street wheels, red hub ring | translucent-look warm amber cruiser wheels, teal hub ring |
| Underside graphic | Harbor End Skate Co. - Lighthouse / Coastal Pines (dark slate + burnt amber) | Harbor End Cruiser Club - Olympic Ferry / Sunset Wave (maple + coastal teal/coral) |
| Front (nose) bolts / nose stripe | gold | teal |
| Tilt PD hints (paper App. H) | Kp 34.835, Kd 0.540 (T 0.107 s) | Kp 14.677, Kd 0.402 (T 0.185 s) |

Physics values are hints for the integrator; the meshes only carry the visual distinction.

## Integration notes for Gamer Grok
1. Copy assets/*.glb and scripts/articulated_board_rig.gd into the project, instance the preset GLB under the board body, and call rig.bind().
2. Feed the physics deck-roll each frame with set_roll_rad(). If your physics uses the opposite roll sign, negate it; the rig's convention is negative = left carve.
3. If you drive nodes yourself instead of using the rig, keep the hanger counter-roll (hangers must stay level). Rotating the hanger pivot directly will tilt the wheels with the deck.
4. No collision shapes are included (visual meshes only). Add simple shapes in godot_slice if needed.

## Compatibility with Gamer Grok's current husky_skate_rig.gd (read-only check of godot_slice)
godot_slice/scripts/skatepark/husky_skate_rig.gd (untracked, Gamer Grok's work) expects a different contract, so these GLBs will NOT drop straight into HuskySkateRig.apply_articulation():
- Frame: their board frame is +Z forward, +X left. These GLBs use the glTF/Godot default -Z forward, +X right. Fix: put the GLB under a wrapper Node3D rotated 180 deg about Y.
- Node names/paths: they look up direct children DeckPivot, FrontTruckPivot, RearTruckPivot, with wheels under the truck pivots. Here DeckPivot is under BoardRoot, the truck nodes are FrontTruckBaseplate/FrontTruckHangerPivot and RearTruckBaseplate/RearTruckHangerPivot, and the wheels sit under the hanger pivots. Easiest path: call ArticulatedBoardRig instead, or add name lookups with fallbacks.
- Driving: their code sets rotation.z / rotation.y directly and spins wheels with rotation.x. Doing that on FrontTruckHangerPivot would overwrite its 30 deg kingpin rest tilt and roll the wheels with the deck. Use rig.set_roll_rad() + rig.set_wheel_spin(), or compute transforms the same way the rig does.
- Scale: their rig uses wheelbase 0.56 m, truck z +/-0.28, wheel radius 0.035 m, deck about 0.56 m + kicks. These boards are realistic: 0.81 m deck, wheelbase 0.370 m, wheel radius 0.027 m. Their husky_skate_check.gd asserts truck z within 0.04 m of +/-0.28, so that check needs updating or the visual board needs scaling. Uniform scaling does not change the angles.
- Sign: their deck_lean + means lean left. The rig's input uses negative = left carve, so pass -deck_lean to rig.set_roll_rad() if the wrapper keeps our local frame. Please confirm visually once wired.
- Bushings: their rig recolours FrontBushing/RearBushing nodes by preset. Here each preset is its own GLB with its bushing colours baked in, so swap the GLB when the preset changes.
