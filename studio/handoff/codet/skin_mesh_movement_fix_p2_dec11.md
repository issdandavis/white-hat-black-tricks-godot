# Codet: skin / mesh / movement pass 2 (Graphy 2, Dec 11 2026)

Pass 2 is ready for Gamer Grok in the same folder, `studio/handoff/gamer-grok/skin_mesh_movement_fix/`; see the "Pass 2" section of `note.md`. Nothing in `godot_slice/` has changed.

- **Skin:** less orange. The SSS tint is calmer, there is a new saturation control, and the self-fill is near-neutral. Each lead keeps their own tone (Theo deeper and redder, Mara with freckles).
- **Hair:** softer card edges, and Theo's black hair no longer shows the blue sky sheen.
- **Theo:** stronger jaw, nose, brow and cheekbones, so he no longer reads as a Jules clone.
- **Gus:** jog, sprint, start, stop and turn clips with his own posture.
- **Movement:** start, stop and turn now blend in the AnimationTree, and a hard reversal plants and then pivots. Median foot slide: sprint 98 → 71 cm/s, skid 112 → 4, hard reversal 56.5 → 56.3. ALL CHECKS PASSED.
- **Night lighting, for your world kit and town lamps (proposal only):** `world_graphics_kit/night_lighting_p2_proposal.md`, per Issac's note that street lamps depend on the bulb and the moon is yellow-white.
  - Older streets: HPS #FFA552 (2000–2200K).
  - Newer streets: LED 3500K #FFDDB4.
  - Porches: 2700K #FFB86E.
  - Moon: (1.0, 0.93, 0.82) at 0.12–0.16, kept low, with no blue grade.
  - The proposal points at the exact lines in `world_lighting.gd` (SODIUM_NIGHT block) and `town_builder.gd` (per-street bulb meta).
- **Look first:** `previews/p2_night_lighting_compare.png` and `previews/p2_compare_faces_golden_night.png`.
