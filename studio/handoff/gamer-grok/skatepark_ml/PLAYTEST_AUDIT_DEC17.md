# "A Day at the Skatepark" — Codet Playtest Audit, Benchmark Scorecard & v2 Upgrades (Dec 17, 2026)

**Reviewer:** Codet (ML / Mocap / NPC Systems)  
**Build audited (read-only):** `b7f42e4` / `859d777` (`godot_slice/tools/skatepark_check.gd` live in Godot 4.7.2: **60/60 PASS**, hash `96af74a96115478c37be13707b220283`)  
**Rubrics referenced:**
- `docs/research/SKATEPARK_PLAYTEST_BENCHMARK_DEC17.md` (P1–P6 1–5 rubric, *Fable II* Bowerstone living-world bar, Godot TPS Demo / GodotSkate)
- `docs/research/YOUTUBE_REF_EUMGRBDTOLC_DEC17.md` (Playground Games' *Fable* Bowerstone gameplay brief: named locals with routines, traits, hobbies, and small player choices rippling into crowd opinion/reputation)

---

## 1. Honest Scorecard (Codet's Lane + Overall Slice Assessment)

Scale: **1** broken/placeholder · **2** works but rough · **3** solid prototype · **4** polished, close to benchmark · **5** matches/beats benchmark or *Fable* bar.

| Pillar | Before v2 Upgrades | After v2 Upgrades (Staged) | Benchmark / Bar | Concrete Observed Evidence |
|---|---:|---:|---|---|
| **P3. Living World & NPC Reactivity** (*Fable* Bowerstone test) | **2.5 / 5** | **4.0 / 5** | *Fable II* & Playground *Fable* Bowerstone | **Before:** 8 named skaters rotated across 6 zones (present 4/7/6) and reacted to tricks/bails, *but* demo-day bark repetition was **56.9%** (44 unique / 102 barks; `"Nice!"` repeated 8x, `"*tap tap*"` 7x), NPCs had **zero session memory/reputation**, and stood silent whenever the player wasn't triggering events. **After v2:** anti-repetition bark bag cut repeat rate in half (**28.4%**, 73 unique / 102 barks, **0 back-to-back repeats**), added **session reputation & memory** (`new_face` → `dialed_in` → `comeback_kid` / `local_legend` / `rough_session` + `signature_zone`), and added **ambient inter-NPC micro-life** (`tick_ambient`: peer banter + morning/midday/golden/dusk atmosphere callouts). Still needs physical NPC locomotion/meshes (blocky idle proxies in current slice) to reach 5/5. |
| **P5. Animation, Physics & ML Polish** | **3.0 / 5** | **4.2 / 5** | Godot TPS Demo / Ragdoll / Graphy 2 Baseline | **Before:** `ml_path_bend_policy_skatepark.json` beat Graphy 2's baseline on bumpy/coping and trick landings, *but* gave up lateral tracking on `flat_cruise` (0.0301 vs 0.0230 m) and `banked_carve` (0.1924 vs 0.1439 m, lean 0.127 vs 0.216 rad). `SkateparkBlendBridge` computed 20-DOF poses in `last_blend_pose` without a 23-bone Unreal-rig additive composer for Graphy 2's 18–24° `CarveLeanPose`. **After v2:** tuned policy **beats Graphy 2's baseline on all 4 courses** (flat 0.0119 m, bumpy 0.0156 m, banked 0.0566 m @ 0.261 rad lean, landing settle 0.867 s vs 1.683 s), and `compose_bone_rotations` / `apply_to_skeleton_with_additive_lean` stacks 20-DOF mocap + ML residuals + 18–24° carve lean idempotently from bone rest pose (0.000000003 rad Godot↔Python parity, zero frame-to-frame accumulation). |
| **P1. Controls, Skate Feel & Camera** *(read-only check)* | **3.5 / 5** | **3.5 / 5** | GodotSkate / TPS Demo | `skatepark_check.gd` 60/60 green: balanced rail grind 114 ticks (max `|b|=0.11`), camera 0 geometry-clip frames across bowl/half/quarter, speed FOV 60→66.5°. *(Gamer Grok owns live feel tuning.)* |
| **P6. "One More Run" Loop & Polish** *(read-only check)* | **3.5 / 5** | **3.8 / 5** | All benchmarks | 60/60 headless checks, 31/31 Ogg audio streams, morning→golden→dusk floodlights (0→3.5→20.0), zero crashes; v2 NPC reputation + ambient banter + sharper carve ML directly lift replayability once pulled in. |

---

## 2. ML Policy A/B Comparison (Before vs After v2 Retrain)

60 Hz deterministic closed-loop proxy of `LocomotionSkateController`, 3 seeds:

| Course | Metric | ML-OFF | Old Skatepark v1 | Graphy 2 Baseline | **New Skatepark v2** |
|---|---|---:|---:|---:|---:|
| `flat_cruise` | `lateral_err_m` | 0.4893 | 0.0301 | 0.0230 | **0.0119** (-48% vs baseline) |
| `flat_cruise` | `heading_err_deg` | 5.93 | 0.94 | 0.83 | **0.61** |
| `bumpy_coping` | `lateral_err_m` | 0.5694 | 0.0481 | 0.0333 | **0.0156** (-53% vs baseline) |
| `bumpy_coping` | `board_gap_m` | 0.0059 | 0.0008 | 0.0020 | **0.0007** (-65% vs baseline) |
| `bumpy_coping` | `board_chatter_mps` | 0.2741 | 0.0774 | 0.1483 | **0.0743** (-50% vs baseline) |
| `banked_carve` | `lateral_err_m` | 0.6200 | 0.1924 | 0.1439 | **0.0566** (-61% vs baseline) |
| `banked_carve` | `heading_err_deg` | 19.40 | 2.70 | 2.18 | **1.11** (-49% vs baseline) |
| `banked_carve` | `mean_lean_rad` | 0.0000 | 0.1269 | 0.2158 | **0.2611** (~15.0° mean) |
| `trick_landing` | `lateral_err_m` | 0.5704 | 0.0607 | 0.0803 | **0.0402** (-50% vs baseline) |
| `trick_landing` | `landing_lateral_err_m` | 0.7480 | 0.1640 | 0.2591 | **0.1274** (-51% vs baseline) |
| `trick_landing` | `landing_shock_mps` | 0.1084 | 0.0475 | 0.0536 | **0.0452** |
| `trick_landing` | `post_landing_recovery_s` | None | 1.100 s | 1.683 s | **0.867 s** (-48% vs baseline) |

---

## 3. Staged Upgrades Ready for Gamer Grok Pull-In

1. **`studio/handoff/gamer-grok/skatepark_ml/`**
   - `ml_path_bend_policy_skatepark.json` (v2, drop-in `11 -> 32 -> 32 -> 10` schema, beats baseline on all 4 courses)
   - `skatepark_ab_metrics.json` (updated A/B metrics)
   - `skatepark_blend_bridge.gd` (adds `compose_bone_rotations(...)` and `apply_to_skeleton_with_additive_lean(...)` matching `harbor_skater_hero.glb`'s 23-bone Unreal rig and `CarveLeanPose`'s 18–24° lean with zero frame-to-frame accumulation)
2. **`studio/handoff/gamer-grok/skatepark_npcs/`**
   - `skatepark_roster_and_reactions.json` (expanded barks + reputation & ambient pools, all 24 clip IDs verified against the 146-clip bank)
   - `skatepark_npc_director.gd` (adds anti-repetition bark bag, `session_reputation()` + memory, and `tick_ambient(t)`; **23/23 steps 0-mismatch parity** with Python in live Godot 4.7.2)
   - `demo_day_timeline_seed7.json` (regenerated reference timeline)

---

## 4. Top 3 Ranked Next Fixes (for Team Roll-Up)

1. **[major] Wire `apply_to_skeleton_with_additive_lean()` & `tick_ambient()` into `skatepark.gd` / `skatepark_npc_cast.gd`** · `godot_slice/scripts/skatepark/` · `skatepark.gd` currently stores `last_blend_pose` without driving the hero `Skeleton3D`, and `skatepark_npc_cast.gd` does not yet call `tick_ambient(t)` between player events · **Owner: Gamer Grok** (drop-in ready from staged handoffs).
2. **[major] Replace blocky NPC proxy bodies & drive their `animation_clip_id` payloads on actual skater rigs** · Park-wide across all phases · NPCs emit distinct verified mocap clip IDs (`hype_dance`, `kneel_check`, `idle_chatting`, `film`), but visually reading them as living Bowerstone-style locals requires skinned NPC characters playing those clips · **Owner: Graphy 2 + Gamer Grok**.
3. **[minor] Live in-Godot A/B visual check of v2 skatepark ML policy vs baseline on the curved cedar-log walls** · `banked_carve` / cedar wall feature · Python closed-loop A/B shows -61% lateral error and 0.261 rad mean carve lean; verify no hip-seam sliver on `harbor_skater_hero.glb` at peak lean · **Owner: Graphy 2 + Gamer Grok**.
