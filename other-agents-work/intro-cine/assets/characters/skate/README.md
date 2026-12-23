# Skate clips (baked `Animation` resources) - Dec 9 skate hooks

`scripts/skate_clip_player.gd` (`SkateClipPlayer`, owned by `HeroModel` for Jules) loads
`res://assets/characters/skate/skate_clips.json` and the `Animation` resources it lists into Jules's
AnimationPlayer (library `skate`). **No clips are baked yet**, so there is no `skate_clips.json`: the
procedural skate pose (CMU skate-push clip + code overlays) is used, exactly as before.

- Format: see `skate_clips.example.json`. Track paths must target the Jules rig the same way the GLB's own
  clips do (relative to the AnimationPlayer's root node, e.g. `Armature/Skeleton3D:pelvis`); a clip whose tracks
  resolve nowhere is rejected and listed in `SkateClipPlayer.errors`.
- Trick names the player sends today: `ollie` (pop, params `speed`, `vy`, `from`), `land` (`fall`, `air_t`),
  `manual` (`speed`), `grind_50` / `grind_5050_ledge` (`speed`).
- Licence rule: only original / CC0 clips (no Mixamo). Log every clip in `docs/art_assets_and_licenses.md`.
- Shipping: when real clips land, add `assets/characters/skate/*.json` to both export include filters.
