"""skatepipe: seeded skateboard path testing and mesh-driven animation for White Hat, Black Tricks.

Stages (see README.md):
  S0 scanner.py   - classify skateable geometry (Harbor End town_data.gd + world_kit r16/glb)
  S1 graph.py     - directed skate path graph with costs, grades, clearance, reachability
  S2/S3 runner.py - deterministic seeded maneuver runner + per-tick telemetry
  S4 anim_gen.py  - deterministic Godot 4.7 Animation / AnimationLibrary .tres generator
MIT licensed, original code.
"""
__version__ = "0.1.0"
SCHEMA_SCAN = "skate_scan/1"
SCHEMA_GRAPH = "skate_graph/1"
SCHEMA_TELEMETRY = "skate_telemetry/1"
SCHEMA_REPORT = "skate_report/1"
SCHEMA_CLIPS = "skate_clips/1"
