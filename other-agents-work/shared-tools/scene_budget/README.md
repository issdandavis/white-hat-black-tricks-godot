# scene_budget

Per-scene performance budget report for Godot 4 projects. Read-only; the Python side never launches Godot.

- Static: parses every .tscn (nodes, instanced scenes, lights by type, shadow-casting lights, mesh instances,
  shadow casters). Many projects build their world in GDScript, so it also counts node and light constructors
  and shadow_enabled = true assignments in .gd files. That is a project-wide lower bound: a constructor in a loop runs many times.
- Runtime: reads the JSON written by capture_counts.gd, which the engine owner runs. It loads each scene,
  waits --frames (default 240), walks the tree and records nodes, lights, shadow lights, mesh instances,
  MultiMesh instances, shadow casters, surfaces, particles, decals, draw calls, primitives and video/texture memory.
  Runtime numbers are checked against the budget.

Default budget per scene: nodes 6000, lights 64, shadow_lights 12, mesh_instances 3000, draw_calls 1500,
primitives 3000000. Override with --budget file.json.

## Usage

    cd /workspace/shared-tools/scene_budget
    python3 scene_budget.py /path/to/godot_project --out /tmp/budget
    python3 scene_budget.py PROJECT --runtime counts.json --budget budget.json --md-out b.md --json-out b.json

Runtime capture (engine owner; use a copy of the project so its .godot cache is not touched):

    cp capture_counts.gd /path/to/project_copy/
    godot --path /path/to/project_copy --rendering-driver vulkan --script res://capture_counts.gd -- \
        --out=/abs/counts.json --frames=240 res://scenes/main.tscn res://scenes/skatepark/skatepark.tscn

Exit codes: 0 within budget, 1 a runtime scene is over budget, 2 bad input, 3 cannot write reports.

## Tests

    python3 -m pytest -q -p no:cacheprovider
