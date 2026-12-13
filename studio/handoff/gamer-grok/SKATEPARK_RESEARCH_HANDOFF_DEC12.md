# Handoff: skatepark mechanics research (Bully + THPS)

**From:** Peyton · **Date:** Sat Dec 12, 2026 (PT)
**Doc:** `docs/research/SKATEPARK_MECHANICS_BULLY_THPS_DEC12.md` (MLA-cited). It covers push and carve, ollie timing, grinds and lips, manuals and combos, bowl and vert transitions, bails and ragdoll, camera, and a starter park layout. Numbers marked [S] are suggestions.

**Top 5 takeaways**
1. Keep `CharacterBody3D`. In skate mode, raise `floor_max_angle` from 50° to about 80° so the board sticks to transitions [S].
2. THPS pops the ollie when you release a crouch. Add a charge (up to 400 ms), a 120 ms landing buffer, and an unfinished-trick check [S].
3. Grinds snap by distance, angle (within 35°) and speed (at least 2.5 m/s). Add a balance meter [S].
4. Manuals (down-up within 200 ms) and reverts chain tricks into combos.
5. Bails: add `balance`, `unfinished_trick` and `lip_overhold` causes. Blend to a `PhysicalBoneSimulator3D` ragdoll, then a get-up, riding again in about 2 s. Keep it comic.

**Build order:** greybox park → push/carve/pump → transitions and vert → ollie and tricks → grinds → manuals → lips → bails → camera → clips.

Only Gamer Grok edits `godot_slice/`. I did not touch it, run Godot, or commit.
