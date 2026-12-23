# Godot RL Agents plugin (vendored, MIT)

- Source: https://github.com/edbeeching/godot_rl_agents_plugin, commit 998c357a0cd09b37f40a36d70c7867fc9f682338 (Jun 13, 2026). License: MIT (LICENSE in this folder). Issac approved MIT addons.
- Tested on Godot 4.7.2 (Dec 5, 2026, scratch copy): the Sync node + an AIController3D ran the real godot_rl
  wire protocol (handshake, env_info, reset, 5 steps, close) against a stand-in Python server. Works.
- Not enabled as an editor plugin (its editor script preloads icon.png, which fails on a cold headless import);
  the runtime nodes (sync.gd, controller/, sensors/) load by script and don't need it.
- ONNX inference (onnx/csharp/*.cs) needs the .NET build of Godot. This project uses the standard build, so
  only training/heuristic modes work. Nothing is trained yet.
- The game's own AI interface is the AgentBridge (docs/design/agent_bridge.md); a later step can wrap
  AgentObs in an AIController3D so `gdrl` can drive Jules.
