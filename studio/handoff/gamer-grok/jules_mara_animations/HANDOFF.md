# Jules & Mara — Everyday Tasks & Cutscene Animation Pack (Godot 4.7.2 Forward+)

**Author:** Graphy 2 · Graphics & Art Direction  
**Date:** December 18, 2026  
**Target Rigs:** \`godot_slice/assets/characters/jules/jules.glb\` (\`Jules_Rig\`, 55 bones) and \`godot_slice/assets/characters/mara/mara.glb\` (\`Mara_Rig\`, 55 bones)  
**Engine Verified:** Godot 4.7.2.stable.official (Vulkan Forward+, AgX tonemapping) — **0 errors, 0 warnings**

---

## Deliverables Included
| File | Size | Purpose |
|---|---:|---|
| \`jules_tasks_cutscenes.glb\` | ~762 KB | Lean animation-only GLB (14 clips) on exact \`Jules_Rig\` skeleton |
| \`mara_tasks_cutscenes.glb\` | ~764 KB | Lean animation-only GLB (14 clips) on exact \`Mara_Rig\` skeleton |
| \`jules_tasks_cutscenes.res\` | ~423 KB | Pre-baked native Godot 4.7.2 \`AnimationLibrary\` (fastest runtime load) |
| \`mara_tasks_cutscenes.res\` | ~421 KB | Pre-baked native Godot 4.7.2 \`AnimationLibrary\` (fastest runtime load) |
| \`jules_mara_anim_player.gd\` | ~4 KB | Drop-in GDScript helper (loads either \`.glb\` or \`.res\`, resolves tracks, sets loops) |
| \`clips_manifest.json\` | ~7 KB | Machine-readable clip metadata (durations, frames, loop flags, source pack) |
| \`CREDITS_CC0.md\` | ~2 KB | Verified CC0 1.0 Public Domain license & source attribution log |
| \`renders/render_jules_mara_anims_sheet.png\` | — | 8-panel Godot 4.7.2 Forward+ visual verification sheet |
| \`renders/render_jules_mara_cutscene_hero.png\` | — | 2-character dorm/cafe cutscene shot (Jules pitching + Mara seated) |

---

## Clip List (14 Clips per Character — Identical Names for Jules & Mara)

### Everyday Tasks (8 clips)
| Clip Name | Duration | Loop | Source / Method |
|---|---:|:---:|---|
| \`idle_casual\` | 2.50s (76f) | Loop | Quaternius UAL1 \`Idle_Loop\` (CC0 1.0) |
| \`walk_casual\` | 1.33s (41f) | Loop | Quaternius UAL1 \`Walk_Loop\` (CC0 1.0) |
| \`jog_campus\` | 0.93s (29f) | Loop | Quaternius UAL1 \`Jog_Fwd_Loop\` (CC0 1.0) |
| \`sit_chair_idle\` | 1.67s (51f) | Loop | Quaternius UAL1 \`Sitting_Idle_Loop\` (CC0 1.0) |
| \`type_laptop_desk\` | 1.67s (51f) | Loop | UAL1 \`Sitting_Idle_Loop\` base + CampusOS desk-typing overlay |
| \`check_phone_stand\` | 2.50s (76f) | Loop | UAL1 \`Idle_Loop\` base + standing smartphone-scroll overlay |
| \`pickup_interact\` | 0.83s (26f) | Oneshot | Quaternius UAL1 \`PickUp_Table\` (CC0 1.0) |
| \`lean_hangout_idle\` | 2.50s (76f) | Loop | Quaternius UAL2 \`Idle_FoldArms_Loop\` (CC0 1.0) |

### Cutscene Acting (6 clips)
| Clip Name | Duration | Loop | Source / Method |
|---|---:|:---:|---|
| \`talk_casual_gesture\` | 2.93s (89f) | Loop | Quaternius UAL1 \`Idle_Talking_Loop\` (CC0 1.0) |
| \`talk_excited_explain\` | 2.93s (89f) | Loop | UAL1 \`Idle_Talking_Loop\` base + energetic Fable-style pitching overlay |
| \`listen_nod_react\` | 2.50s (76f) | Loop | Quaternius UAL2 \`Yes\` (CC0 1.0) |
| \`wave_greet\` | 2.50s (76f) | Oneshot | UAL1 \`Idle_Loop\` base + friendly standing wave overlay |
| \`laugh_shrug\` | 2.50s (76f) | Oneshot | UAL1 \`Idle_Loop\` base + warm Fable-style laugh & shrug overlay |
| \`sit_talk_hangout\` | 2.93s (89f) | Loop | Quaternius UAL1 \`Sitting_Talking_Loop\` (CC0 1.0) |

---

## Quick Drop-In Integration (GDScript)

\`\`\`gdscript
const JulesMaraAnimPlayer = preload("res://scripts/jules_mara_anim_player.gd")

var jules_anims := JulesMaraAnimPlayer.new()
# Works with either .res (fastest) or .glb:
var report := jules_anims.attach_to_character(
    jules_model_instance,
    "res://assets/characters/jules/jules_tasks_cutscenes.res",
    "tasks_cutscenes"
)
assert(report["ok"])
jules_anims.play("type_laptop_desk", 0.2)
\`\`\`

---

## Verification Results (Godot 4.7.2 Forward+)
- **Jules:** \`clips_loaded: 14\`, \`tracks_checked: 756\`, \`tracks_matched: 756\`, \`missing_bones: []\`, \`errors: []\`, \`ok: true\`
- **Mara:** \`clips_loaded: 14\`, \`tracks_checked: 728\`, \`tracks_matched: 728\`, \`missing_bones: []\`, \`errors: []\`, \`ok: true\`
- **Native \`.res\` round-trip reload:** \`jules_ok=true\`, \`mara_ok=true\`
- **Retargeting notes:** Exact T-pose-to-A-pose chain alignment in Blender 5.3 with per-character pelvis height scaling (Jules \`1.0696x\`, Mara \`0.9464x\`) and standing foot-grounding (\`±1 cm\`). All clips are in-place (root motion disabled) for clean \`CharacterBody3D\` / cutscene marker placement.

## Next-Step Notes for Gamer Grok
- Pair \`type_laptop_desk\` with a standard \`0.45m\` chair seat and \`0.74m\` desk height (laptop placed ~\`0.56m\` forward of chair center).
- Pair \`check_phone_stand\` with a small phone prop attached to a \`BoneAttachment3D\` on \`hand_r\`.
- Facial expressions (\`jules_face.gd\` / Mara blendshapes) can be driven independently alongside every clip here—\`eye.L\` and \`eye.R\` are intentionally left unkeyed so look-at / blink controllers stay in full control.
