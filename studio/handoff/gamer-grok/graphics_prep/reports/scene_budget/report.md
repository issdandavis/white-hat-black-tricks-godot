# scene_budget report

Project: /workspace/college-hacker-game/godot_slice  
Scenes: 13 (.tscn). Runtime captures: 0. Over budget: 0

Budget: draw_calls 1500, lights 64, mesh_instances 3000, nodes 6000, primitives 3e+06, shadow_lights 12

Note: the game scenes contain only a root node; the world is built in GDScript at run time. Static .tscn counts therefore say little, and the script constructor counts below are a project-wide lower bound (a constructor inside a loop runs many times). Use the runtime capture for real per-scene numbers.

## Static .tscn counts

| Scene | Nodes | Lights | Shadow lights | Mesh instances | Instances |
|---|---|---|---|---|---|
| res://addons/godot_rl_agents/sensors/sensors_2d/ExampleRaycastSensor2D.tscn | 6 | 0 | 0 | 0 | 0 |
| res://addons/godot_rl_agents/sensors/sensors_2d/RGBCameraSensor2D.tscn | 7 | 0 | 0 | 0 | 0 |
| res://addons/godot_rl_agents/sensors/sensors_2d/RaycastSensor2D.tscn | 1 | 0 | 0 | 0 | 0 |
| res://addons/godot_rl_agents/sensors/sensors_3d/ExampleRaycastSensor3D.tscn | 2 | 0 | 0 | 0 | 0 |
| res://addons/godot_rl_agents/sensors/sensors_3d/RGBCameraSensor3D.tscn | 7 | 0 | 0 | 0 | 0 |
| res://addons/godot_rl_agents/sensors/sensors_3d/RaycastSensor3D.tscn | 7 | 0 | 0 | 0 | 0 |
| res://arcade/approved/parry_pulse/view.tscn | 1 | 0 | 0 | 0 | 0 |
| res://scenes/dive_lampwell.tscn | 1 | 0 | 0 | 0 | 0 |
| res://scenes/interiors/cafe_row_coffee.tscn | 1 | 0 | 0 | 0 | 0 |
| res://scenes/interiors/harbor_pawn.tscn | 1 | 0 | 0 | 0 | 0 |
| res://scenes/intro.tscn | 1 | 0 | 0 | 0 | 0 |
| res://scenes/main.tscn | 1 | 0 | 0 | 0 | 0 |
| res://scenes/skatepark/skatepark.tscn | 1 | 0 | 0 | 0 | 0 |

## Code-built nodes (GDScript constructors, project-wide)

Light constructors: 27. shadow_enabled = true assignments: 4

| Type | Constructors |
|---|---|
| Area3D | 1 |
| AudioStreamPlayer3D | 3 |
| CPUParticles3D | 3 |
| Camera3D | 19 |
| CollisionShape3D | 27 |
| Decal | 3 |
| DirectionalLight3D | 4 |
| GPUParticles3D | 1 |
| Label3D | 22 |
| MeshInstance3D | 85 |
| MultiMeshInstance3D | 8 |
| Node3D | 114 |
| OmniLight3D | 18 |
| RigidBody3D | 1 |
| SpotLight3D | 5 |
| StaticBody3D | 21 |
| WorldEnvironment | 3 |

| Script | Light constructors |
|---|---|
| addons/player_build/pb_pieces.gd | 1 (SpotLight3D 1) |
| scripts/academy_rooms.gd | 1 (OmniLight3D 1) |
| scripts/block_extras.gd | 1 (OmniLight3D 1) |
| scripts/campus_crowd.gd | 1 (OmniLight3D 1) |
| scripts/day_night.gd | 2 (DirectionalLight3D 1, SpotLight3D 1) |
| scripts/dive.gd | 1 (OmniLight3D 1) |
| scripts/dive_env_lampwell.gd | 2 (DirectionalLight3D 1, OmniLight3D 1) |
| scripts/gadgets/gadgets.gd | 1 (SpotLight3D 1) |
| scripts/hearing.gd | 2 (OmniLight3D 2) |
| scripts/inspect_view.gd | 2 (OmniLight3D 2) |
| scripts/interior_dress.gd | 4 (OmniLight3D 2, SpotLight3D 2) |
| scripts/interiors/cafe_interior.gd | 1 (OmniLight3D 1) |
| scripts/interiors/pawn_interior.gd | 1 (OmniLight3D 1) |
| scripts/outskirts.gd | 1 (OmniLight3D 1) |
| scripts/skatepark/skatepark.gd | 1 (OmniLight3D 1) |
| scripts/town_builder.gd | 1 (OmniLight3D 1) |
| scripts/world_builder.gd | 2 (OmniLight3D 2) |
| tools/skatepark_stills.gd | 1 (DirectionalLight3D 1) |
| tools/skatepark_stills2.gd | 1 (DirectionalLight3D 1) |
