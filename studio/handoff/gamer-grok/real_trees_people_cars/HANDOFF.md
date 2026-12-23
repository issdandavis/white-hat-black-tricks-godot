# Real PNW Trees, Everyday NPCs & Coastal Vehicles Handoff

Drop-in Godot 4.7.2 Forward+ realism upgrade replacing stacked-cone trees and mannequin NPCs, plus 3 everyday coastal vehicles (meters, +Y up, bottom-center pivot y = 0).

## Assets
- **Branching Alpha-Card PNW Trees (`assets/foliage/`):**
  - `douglas_fir.glb` — tapered bark trunk, spreading branches, layered alpha-scissor evergreen boughs
  - `blossom_alder.glb` — gnarled trunk/limbs with airy pink cherry-blossom branch cards
  - `coastal_maple.glb` — spreading deciduous PNW broad-leaf canopy
  - *Material note:* Use `ALPHA_SCISSOR` (`alpha_scissor_threshold = 0.45`, double-sided `CULL_DISABLED`) for crisp dappled Forward+ shadows.
- **Upgraded Everyday NPCs (`assets/npcs/`):**
  - `npc_skater_flannel.glb`, `npc_skater_hoodie.glb`, `npc_spectator_rainjacket.glb`, `npc_spectator_beanie.glb`
  - Sculpted faces, layered PNW jackets/flannels/hoodies, jeans, belts, and skate sneakers.
- **Everyday Coastal Vehicles (`assets/vehicles/`):**
  - `car_compact_sedan_black.glb` (~4.55 × 1.80 × 1.47 m)
  - `truck_coastal_pickup_tan.glb` (~5.25 × 1.95 × 1.78 m)
  - `car_sport_coupe_silver.glb` (~4.68 × 1.88 × 1.35 m)
  - Separate wheel nodes (`Wheel_FL`, `Wheel_FR`, `Wheel_RL`, `Wheel_RR`) for rolling animations.

## Verification
- Integrated and rendered in `/workspace/day-at-the-skatepark/` under Godot 4.7.2 Vulkan Forward+ (AgX).
- 100% original meshes + CC0 Poly Haven `pine_bark` PBR and procedural textures (zero private photos).
