# Harbor End vehicle pack (Graphy 2, Dec 16 2026)

Five original vehicles to replace the boxy placeholder bus and give traffic a matching PNW look. `godot_slice/` was not touched.
Built in `/workspace/college-hacker-game/art-work/vehicles/`; verified in the tiny standalone project `/workspace/vehicle-preview` (3.7 MB, no godot_slice copy).

## Contents
- `files/vehicles/glb/*.glb`: 5 models, textures embedded (Godot extracts copies next to the .glb on import; that's normal)
- `files/vehicles/textures/*.png`: source textures (destination sign, plates, side logos), 512-1024 px
- `files/vehicles/prefabs/*.tscn`: one base prefab per vehicle + 3 colour-variant prefabs each (`_variant_a/b/c`), plus `vehicle_prefab.gd`
- `files/vehicles/vehicle_catalog.json`: dims, tris, wheel nodes, forward axis, variants
- `files/preview_project/`: the preview scene/script used for the stills
- `previews/`: vehicles_lineup_day.png, bus_harbor_loop_closeup.png, vehicles_night_lights.png (Godot 4.7.2 Forward+, Vulkan/llvmpipe)

## Vehicles
| id | tris total | size incl. mirrors (m) | forward |
|---|---|---|---|
| bus_harbor_loop | 12,570 (body 6,522 + 4 x 1,512) | 9.44 long (X) x 3.20 wide (Z) x 3.40 high | +X |
| car_pnw_wagon | 11,300 (body 5,732 + 4 x 1,392) | 2.00 x 1.60 x 4.86 long (Z) | +Z |
| car_compact_sedan | 11,428 (body 5,316 + 4 x 1,528) | 1.99 x 1.46 x 4.80 | +Z |
| car_harbor_pickup | 11,600 (body 5,488 + 4 x 1,528) | 2.18 x 1.84 x 5.53 | +Z |
| car_trade_van | 11,414 (body 5,302 + 4 x 1,528) | 2.30 x 2.54 x 5.78 | +Z |

All: +Y up, pivot = footprint centre on the ground (tyres touch y=0). Body mesh node `Body`; wheels `Wheel_FL`, `Wheel_FR`, `Wheel_RL`, `Wheel_RR` with origins at the wheel centres (FL/RL = left side).

## Orientation check against godot_slice (read-only)
- Traffic cars (`scripts/traffic/vehicle_models.gd`): "+Z = forward, +Y = up, origin = centre of the footprint on the ground". Our 4 cars match. Wheel spin in `vehicle.gd`: `w.rotation.x = _spin` -> car wheels spin about local X (axle along X). Ours match.
- Loop bus (`world_builder.gd` `_bus_stop`): 9 x 2.5 m box with long axis X; placed with `rotation.y = atan2(-d.z, d.x)` (`beats.gd`, `traffic.gd`), so it faces **+X**. `bus_harbor_loop.glb` is authored +X forward, so it drops in with no rotation. Bus wheel axles are along Z, so spin bus wheels with `rotation.z`.
- Riders on the bus are placed at local (-0.8..0.3, 0.62, -0.5) and the ride cam at (-1.2, 2.4, -4.2): consistent with X = length.

## Drop-in
1. Copy `files/vehicles/` to `godot_slice/vehicles/` (nothing existing is overwritten). Run `godot --headless --path . --import` once.
2. **Bus:** in `world_builder.gd` `_bus_stop()`, instead of the box()/cyl() calls, do:
   ```gdscript
   var model: Node3D = preload("res://vehicles/prefabs/bus_harbor_loop.tscn").instantiate()
   bus.add_child(model)
   ```
   Keep the `bus` Node3D itself (beats.gd, traffic, ambience and intro all hold refs to it). Remove the old boxes, the window band and the two "LAST BUS" Label3D signs.
   **Watch:** `beats.gd` line ~74 does `(bus.get_child(1).get_child(0) as MeshInstance3D).material_override` to make windows see-through. With the new model the child order changes, so point it at the Body surface named `glass_side` instead (find by material name).
   Ghost buses are `bus.duplicate()`, so they pick up the new model automatically.
3. **Traffic cars:** in `vehicle.gd setup()`, instance `res://vehicles/prefabs/car_compact_sedan.tscn` (sedan), `car_pnw_wagon.tscn` (hatchback) or `car_trade_van.tscn` (van/shuttle) instead of the procedural meshes, and collect wheels with `model.wheels()`. Spin with `rotation.x += v*dt/r`. Tail/brake: `model.set_braking(brake)`; night: `model.set_night(true)` when the clock is dark. Collision boxes can stay as they are (sizes are close to TYPES).
4. Colour variants: set `variant = 0..2` on the prefab root, call `set_variant(i)`, or instance a `_variant_x.tscn`. Palettes live in `vehicle_prefab.gd` PALETTES.

## Lighting
Headlights are emissive warm/LED white (1.0, 0.95, 0.86); tail lights emissive red; the bus destination sign is amber LED and reads "HARBOR STATE · LOOP". `set_night(true)` raises emission (head 4.0, tail 2.6, brake 5.0). No spot lights are included; add headlight SpotLight3Ds if wanted.

## Known weak spots (honest)
- No interiors: dark glass hides the cabin, so the bus riders placed inside won't be visible unless the `glass_side` surface is made alpha like beats.gd does now.
- The windshield edge on the bus front corner has a slightly jagged black patch where the side glass meets the windscreen.
- Body sides are smooth lofted shapes, fairly plain: door seams/handles are thin and subtle, no panel gaps or weathering except the faded sedan variant.
- Pickup bed is open with a closed tailgate, but plain (no cargo).
- Bus is a little shorter-nosed and taller-looking than a real city bus; charming, not exact.
- Logo text reads correctly on the side shown in the close-up; plates are small and only readable up close.
- Preview renders are software Vulkan (llvmpipe); look is right, performance numbers aren't meaningful.
