# Godot 4 starter template

Copy, don't edit in place:  `cp -r /workspace/gamedev/projects/_template /workspace/gamedev/projects/my-game && cd $_ && rm -rf .git && git init -b main && git lfs install --local`

- Renderer: GL Compatibility (works without Vulkan/GPU)
- Open editor: `godot -e --path .`
- Smoke test: `godot --headless --path . -s res://tests/test_smoke.gd`
- Export: `godot --headless --path . --export-release "Linux" ../../builds/<game>/linux/game.x86_64` (also "Web", "Windows")
