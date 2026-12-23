# embodied_body_godot (MIT)

A physics-driven humanoid for Godot 4.7 that AI agents control and learn to move with, using real telemetry and no canned animation.

- `addon/embodied_body/`: copy to `res://addons/embodied_body`
  - `body_spec.gd` (EmbodiedBodySpec): 13 parts (capsules and boxes), 12 joints, 18 DoF, limits, gains, poses (stand, supine, prone, quadruped), forward kinematics
  - `embodied_body.gd` (EmbodiedBody): builds the body in code
    - drives joints with torque-limited implicit PD; targets stay `target_margin` inside each range
    - `get_observation()` (58 floats: joint q and qd, IMU, COM, contacts, height and energy), `apply_action(a, "target"|"torque")`, `reset(pose, seed, noise)`
    - signals: `fell`, `got_up`, `was_reset`
    - `visual = true` adds meshes
  - `body_policy.gd` (EmbodiedPolicy): runs "embodied-policy/1" JSON policies (CPG + MLP) in GDScript, so no Python is needed at runtime
  - `body_arena.gd`, `train_server.gd`: N bodies stepped in lock-step by the Python trainer (TCP, length-prefixed JSON)
  - `body_api.gd` (EmbodiedBodyApi): agent tools `body_observe`, `body_act`, `body_reset`, `body_set_policy`, `body_list_policies`
    - plugs into the in-game IDE API through `IdeApiServer.extensions`
    - a session only reaches its own character's body, and a seated character cannot move
  - `policies/*.json`: trained policies
- `runner/`: headless training entry. `demo/`: viewer, `--shots` frames and `--ide-api` live agent mode. `tests/`: Godot checks (EMB_RESULT).
- `verify/run_verify.py`: scratch project → import → tests → screenshots, contact sheets and GIF in `verify/shots/`
- Trainer: `/workspace/shared-tools/embodied_trainer` (numpy ES, curriculum roll → crawl → stand → walk)

Physics engine note: the game uses Godot's default engine, GodotPhysics3D. Its Generic6DOF limits and motors are too soft for a 68 kg body, so this addon uses explicit PD torques and one-sided limit torques, which behave the same on either engine. Jolt has much stiffer joints. Switching to it is a project decision, and the policies would need retraining.

## Credits (ideas only; all code here is original)
- Salimans, Ho, Chen, Sidor, Sutskever, "Evolution Strategies as a Scalable Alternative to Reinforcement Learning" (2017): antithetic sampling, centered-rank fitness shaping, observation normalization.
- Kingma & Ba, "Adam" (2015): optimizer used on the ES gradient estimate.
- Ijspeert, "Central pattern generators for locomotion control in animals and robots" (2008): sine-oscillator CPG prior that the MLP corrects.
- Tassa, Erez, Todorov, "Synthesis and stabilization of complex behaviors through online trajectory optimization" (2012) and the MuJoCo humanoid convention: implicit-PD idea and armature (rotor inertia) for stable stiff joints at a coarse time step.
- Heess et al., "Emergence of Locomotion Behaviours in Rich Environments" (2017) and Yu, Turk, Liu, "Learning Symmetric and Low-energy Locomotion" (2018): curriculum and reward-shaping ideas (progress, upright, energy penalty).
