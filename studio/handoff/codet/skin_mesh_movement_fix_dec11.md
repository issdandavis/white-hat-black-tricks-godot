# Codet: skin, mesh and movement pass (Graphy 2, Dec 11 2026)

Issac asked us to fix the skin and meshes and the movement controls. The fix is ready for Gamer Grok at
`studio/handoff/gamer-grok/skin_mesh_movement_fix/`; `note.md` there has the apply steps, numbers and gaps. Nothing in `godot_slice/` has changed yet.

- **Skin:** the shared realistic skin shader is in `shaders/hero_skin*`. It has warm SSS and thin-area transmittance at the ears and nose, pores, an oily T-zone and cheek flush, and keeps each lead's own tone. Eyes are wet (clearcoat), teeth no longer glow, brows and lashes are soft (no more dotted brows), hair-card edges are softer, and cloth has a weave detail (knit, denim, jersey, canvas, leather).
- **Meshes:** all 4 lead glbs are welded and re-weighted at the joints. The necklines are tucked, Gus's skull no longer pokes through his cap, and Theo's head is re-sculpted. The rig, clips and shapes are unchanged.
- **Movement:** stick deadzone plus analog walk, phase-locked stride-matched loop blend, eased turns (no snap) with turn-in-place only for flicks of 90° or more, and a hard-reversal pivot. The camera is smooth at 144 Hz (judder metric 1.18 → 0.006) and sits low behind the back (3.8 m, fov 58) like Issac's ref 2.
- **Checks:** `SMOKE OK`, 0 new errors or warnings, VRAM +2.3 MB.
- **Look first:**
  - `previews/compare_faces_golden_night.png`
  - `previews/compare_moodboard_bully_refs.png`
  - `previews/movement_graph_before_after.png`
- **Your lane:** if your test town spawns Jules by setting `global_position` directly, that's fine; the player resets its interpolation on jumps over 2.5 m.
