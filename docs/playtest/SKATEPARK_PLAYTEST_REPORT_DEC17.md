# A Day at the Skatepark — Playtest & Benchmark Report (Dec 17, 2026)

**Project:** White Hat, Black Tricks (`/workspace/college-hacker-game/godot_slice`, Godot `4.7.2.stable.official.ed1daf0bf`, Forward+)
**Build Package:** `/workspace/college-hacker-game/builds/day_at_the_skatepark_dec17/`
- **Format:** Direct-launch package (`play_skatepark.sh` + `CONTROLS.md`) using new `-- --skatepark` flag in `main.gd`.
- **Standalone `.x86_64` binary status:** Not exported — Godot 4.7.2 export templates are not installed on this box (`~/.local/share/godot/export_templates/` absent). `play_skatepark.sh` boots `godot_slice` straight into the skatepark on the board in morning light with 0 script errors (verified via `GODOT_FLAGS="--headless --quit-after 30" ./play_skatepark.sh`, exit 0).

---

## 1. Playtest Output (Peyton's §5 Template — Gamer Grok)

```
Reviewer: Gamer Grok · Game dev    Build: 859d777 + local playtest fixes    Date/time (PT): 2026-12-17 20:45 PT
Benchmarks inspected/booted:
  - TPS demo (Godot 4.7 Forward+, /workspace/skatepark-benchmark-verify/tps-demo; headless boot exit 0, .ctex/.hdr need editor --import)
  - Truck Town (Godot 4.7 Forward+, /workspace/skatepark-benchmark-verify/godot-demo-projects/3d/truck_town; headless boot exit 0, .gltf needs --import)
  - GodotSkate (Godot 4.5 Mobile, /workspace/skatepark-benchmark-verify/godot-skateboarding-game/Skategame; scripts & AnimationTree inspected)
  - Fable II Bowerstone Market (qualitative living-world rubric per SKATEPARK_PLAYTEST_BENCHMARK_DEC17.md §1)

Scores (1–5, Peyton §3 rubric):  P1 3.5   P2 3.0   P3 2.5   P4 3.5   P5 2.0   P6 3.5
Weighted total (P1/P2/P6 ×1.5, P3/P4/P5 ×1.0): 23.0 / 37.5  (Demo-ready bar: ≥ 28.0 and no pillar < 3 — NOT YET MET due to P3 & P5)

Top 3 fixes (ranked):
 1. [blocker] Stiff upright player mannequin · all phases, during pushes/carves/grinds/air · expected mocap crouch + carve lean + landing shock absorption; seen bolt-upright rider because SkateparkBlendBridge.last_blend_pose & MLPathBender ("skatepark" policy) are computed in skatepark.gd but not yet driving player.gd's rig · owner: Gamer Grok + Codet
 2. [major] Armless capsule/pill NPC fallbacks frozen on coping · Golden Hour & Dusk at bowl_lip / rail_bench_overlook (visible in playtest_02_golden_bowl_carve.png) · expected 8 distinct articulated local skaters reacting in character (Fable II bar); seen 1 hero GLB + pill primitives with no arms or idle/cheer anims · owner: Graphy 2 + Gamer Grok
 3. [major] Flat untextured tan quarter pipes + salmon dusk water band + missing GI/ReflectionProbe · all phases (water especially Dusk, playtest_03_dusk_combo_lights.png) · expected cohesive coastal materials & twilight water reflection; seen flat tan ramps next to weathered PBR concrete · owner: Graphy 2

Bugs / blockers caught & fixed during this playtest pass:
 - FIXED: skatepark.gd listened for non-existent signal "park_event" instead of player.gd's "skate_event(kind, info)" — live NPC reactions & trick SFX were silently dead until fixed.
 - FIXED: skatepark.gd checked "grind" in player instead of "grinding" in player — live metal/stone grind audio loop was always silent until fixed.
 - FIXED: M key conflict (Peyton flag) — main.gd:727 toggled the town map on M while skatepark.gd:666 toggled skatepark music on M; gated town map toggle when interiors.current == "skatepark".

Best moment of the run:
 - Switching from Golden Hour into Dusk (Lights On) while landing a 4-trick combo under the perimeter floodlights and coastal streetlamps as Nico's HUD bark ("Keep it rolling!") and the dusk coastal ambience kicked in simultaneously.
```

---

## 2. Peyton's 6-Pillar Scorecard (1–5 Scale, Weighted)

| # | Pillar (Weight) | WHBT Skatepark | Benchmark Score | Evidence (observed Dec 17, 2026) |
|---|---|---:|---:|---|
| 1 | **Controls, Skate Feel & Camera** (×1.5) | **3.5** | **4.5** (GodotSkate / TPS demo) | Charged ollie scales cleanly (0.51 m tap → 0.90 m full charge), carve 84.8 deg/s, QP air 3.87 m, 0 bowl camera clipping frames, FOV punch 62.8°–66.5°. Trails GodotSkate's dedicated `player_pipesnap` / `character_input_buffer` and TPS demo's `FastNoiseLite` camera trauma shake on landings/bails. |
| 2 | **Visual Craft, Lighting & World Cohesion** (×1.5) | **3.0** | **4.5** (TPS demo / Truck Town) | 3-phase lighting (Morning → Golden Hour → Dusk floodlights + streetlamps) and curved cedar-log kit read clearly; dragged down by flat untextured tan quarter pipes, flat salmon dusk Strait water strip, and no `VoxelGI`/`ReflectionProbe` bounce (TPS demo uses `VoxelGI` + 3 `ReflectionProbe`s; Truck Town uses AgX `tonemap_mode=4` + cohesive sky/fog moods). |
| 3 | **Living World & NPC Reactivity** (×1.0) | **2.5** | **5.0** (*Fable II* Bowerstone) | Deterministic 8-skater roster shifts zones across morning (4), golden (7), dusk (6) and emits live HUD barks (`Gus: "Nice carve."`, `June: "*board tap*"`, `Nico: "Keep it rolling!"`, `Priya: "Everybody bails!"`). Fails the "never mannequins" bar: most NPCs render as frozen armless pill primitives rather than animated locals with distinct habits. |
| 4 | **Audio & Spatial Atmosphere** (×1.0) | **3.5** | **4.0** (TPS demo / pack bar) | 31/31 `.ogg` streams load with 0 errors; concrete roll scales -80 dB → -6.1 dB (1.16× pitch), 3-phase ambience crossfades cleanly (-5.2 dB active / -80 dB inactive), M mute clean (conflict fixed). Missing dynamic `on_wood` surface detection in `skatepark.gd` so wood-roll clips don't trigger on the cedar ramp yet. |
| 5 | **Animation, Physics & ML Polish** (×1.0) | **2.0** | **4.5** (TPS demo / GodotSkate) | `MLPathBender` (`skatepark` policy) and `SkateparkBlendBridge` (10 states / 32 transitions) run fast and cleanly in code, **but neither is wired to `player.gd`'s skeleton yet**, leaving the rider standing bolt-upright on rails and carves. GodotSkate tilts `skeleton_3d` live via `set_vis_balance()` + `AnimationTree`; TPS demo uses full root-motion `AnimationTree`. |
| 6 | **"One More Run" Demo Loop & Polish** (×1.5) | **3.5** | **4.0** (All) | `play_skatepark.sh` boots straight into the park with 0 errors, crisp HUD (phase badge, ollie charge bar, centered balance meter, score/combo/barks), deterministic 60/60 skatepark + 71/71 loop checks, 4.0 ms mean headless physics step. Needs world-space feedback & rider animation to make players instantly crave another run. |
| | **Weighted Total (max 37.5)** | **23.0** | **33.25** | **Gap to demo-ready bar (≥ 28.0, no pillar < 3):** raise P5 (2.0 → 3.5+) and P3 (2.5 → 3.5+) first. |

---

## 3. Measured Telemetry & ML Policy A/B (`tools/skatepark_playtest.gd`)

- **Controls & Physics:** Push speed from rest `1.60 m/s` (0.5 s) → `3.16 m/s` (1.0 s) → `4.78 m/s` (1.5 s); carve `84.8 deg/s` at 6.0 m/s; tap ollie `0.51 m` (39 air frames) vs max-charge ollie `0.90 m` (52 air frames); quarter pipe peak `3.87 m` (62 air frames); kickflip → manual combo chains cleanly; 0 bowl camera clipping frames (`3.38 m` mean height, FOV `62.8°–66.5°`); headless step `4.0 ms` mean / `17.6 ms` p95.
- **ML Policy A/B (120-step banked cedar-log curve + bumpy landing shock):**

| Metric | `baseline` (`ml_path_bend_policy.json`) | `skatepark` (`ml_path_bend_policy_skatepark.json`) | Delta |
|---|---:|---:|---:|
| Mean `spine_lean_bend` | `18.41°` | `14.65°` | **-20.4%** (steadier) |
| Peak `spine_lean_bend` | `20.26°` | `22.20°` | **+9.6%** (deeper carve) |
| **Landing/bump shock max lean** | `19.81°` | `7.55°` | **-61.9% shock damping** |
| Mean `board_carve_roll` | `0.1313 rad` (`7.52°`) | `0.2265 rad` (`12.98°`) | **+72.5% more roll** |
| Inference latency | `880.2 µs/call` | `732.3 µs/call` | **16.8% faster** |

- **8-Skater NPC Cast:** 8/8 spawned; active count shifts `4` (morning) → `7` (golden) → `6` (dusk); `+15` reactions on live trick/combo/bail events (`65` total).
- **Audio:** `31/31` `.ogg` streams loaded; concrete roll `-80.0 → -6.1 dB` (`1.16×` pitch); wood roll `-6.1 dB`; stone grind `-3.8 dB`; ambience `-5.2 dB` active / `-80.0 dB` inactive across all 3 phases; `M` mute cycles `false → true → false` with map conflict fixed.
- **Action Playtest Shots Inspected:**
  - `builds/day_at_the_skatepark_dec17/shots/playtest_01_morning_rail_grind.png`
  - `builds/day_at_the_skatepark_dec17/shots/playtest_02_golden_bowl_carve.png`
  - `builds/day_at_the_skatepark_dec17/shots/playtest_03_dusk_combo_lights.png`

---

## 4. Top 5 Highest-Leverage Fixes (Ranked by Player-Visible Impact)

1. **Wire `SkateparkBlendBridge` + `MLPathBender` (`skatepark` policy) into `player.gd`'s hero rig** (owner: Gamer Grok + Codet) — drives crouch, carve lean, `set_vis_balance`-style rail lean, and shock compression on the live rider (lifts P5 from 2.0 → 3.5+).
2. **Replace all armless capsule/pill NPC fallbacks with articulated `harbor_skater_hero.glb` variants + idle/cheer/cruising loops** (owner: Graphy 2 + Gamer Grok) — eliminates mannequins and unlocks the *Fable II* living-crowd feel (lifts P3 from 2.5 → 3.5+).
3. **Unify ramp PBR materials + add `ReflectionProbe` + fix dusk Strait water color** (owner: Graphy 2) — replaces flat tan quarter pipes and salmon dusk water band (lifts P2 from 3.0 → 4.0).
4. **Add tactile camera & particle juice** (owner: Gamer Grok) — lightweight `FastNoiseLite` trauma shake (like `tps-demo`) on heavy landings/bails + subtle grind sparks & pop dust (lifts P1 & P6).
5. **Wire `on_wood` surface metadata for cedar-ramp roll/landing audio + world-space NPC bark bubbles** (owner: Gamer Grok + MELON DIABLO) — activates the already-loaded wood audio loops on the cedar kit and brings NPC reactions into the 3D world.
