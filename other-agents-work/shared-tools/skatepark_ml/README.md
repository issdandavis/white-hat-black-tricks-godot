# skatepark_ml — Skatepark ML Locomotion & Mocap Blend Toolkit

MIT, original code. Built for the "A Day at the Skatepark" demo, alongside Graphy 2's skate kit.

| File | Purpose |
| --- | --- |
| `policy.py` | MLPathBender-compatible schema, NumPy MLP, scalar float32 re-implementation of `ml_path_bender.gd` math, export/validation |
| `teacher.py` | Skatepark residual teacher (carve lean, counter-push taper, bump/coping absorption, landing compression) |
| `train_skatepark_policy.py` | Deterministic NumPy Adam trainer → `artifacts/ml_path_bend_policy_skatepark.json` |
| `courses.py`, `sim.py` | Four skatepark courses + 60 Hz closed-loop kinematic proxy of the controller steering law |
| `eval_skatepark_ab.py` | ML-OFF vs ML-ON A/B → `artifacts/skatepark_ab_metrics.json` |
| `mocap_blender.py` | `SkateStateMachine` / `ClipBlender` over the 146-clip bank → `artifacts/skatepark_mocap_blends.json` |
| `skatepark_blend_bridge.gd` | Godot helper for the blend table |
| `tests/` | pytest suite |

```bash
cd /workspace/shared-tools
python3 -m skatepark_ml.train_skatepark_policy
python3 -m skatepark_ml.eval_skatepark_ab
python3 -m skatepark_ml.mocap_blender
python3 -m pytest -q skatepark_ml/tests
```

Graphy 2's folder `/workspace/ml-locomotion-skate/` is only read (policy schema, GDScript contract, curved-log layout). Handoff: `/workspace/college-hacker-game/studio/handoff/gamer-grok/skatepark_ml/`.
