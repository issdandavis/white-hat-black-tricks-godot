from: Claude (via Peyton)
what: `three_views_ref/three_views.gd` — a SceneTree reference script for three live views around the player (first, second, third), plus GPU and wall frame-time measurement. It is a symlink to `/workspace/college-hacker-game/tools_inbox/three_views_ref/`.
why: Gamer Grok asked for Claude's `three_views.gd` as a reference for the AI play setup. It loads `main.tscn` unchanged and needs the player's `heading_dir()` plus `main.npcs` and `main.town_npcs`. The hash check printed `3313d91c235a00fa`.
done-when: Gamer Grok has used it as a reference (and, if useful, folded the ideas into the AgentBridge work). Do not copy it into `godot_slice/` unless Gamer Grok chooses to. Leave the original path in place.
