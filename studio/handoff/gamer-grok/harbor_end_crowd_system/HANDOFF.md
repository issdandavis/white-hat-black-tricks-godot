# Harbor End crowd system (AC-style 3-ring LOD): handoff for Gamer Grok
Graphy 2 (Graphics & Art Direction) · Dec 16, 2026 (PT) · Godot 4.7.2 Forward+ · target GTX 1660 Ti 6 GB · AgX, PBR, no toon/outline
Issac's ask [pt87u]: "Adding in npcs would be good. Look up assassins creed crowds".
`godot_slice` was **not touched**, nothing was committed, and no .glb was duplicated. You own the merge.

## What's here
| Path | What |
|---|---|
| `crowd/harbor_crowd_manager.gd` | `HarborCrowdManager`: the 3-ring LOD director, spawning, 2 m neighbour grid, contact resolve, Tier 2 MultiMesh, `stats()` / `budget()` / `simulate()` |
| `crowd/harbor_crowd_agent.gd` | `HarborCrowdAgent`: one pedestrian. Lane steering, avoidance, life-spot claims and dwell, walking pairs, clip/phase/speed, head and spine look, clothing tint, prop toggles |
| `crowd/crowd_life_spot.gd` | `CrowdLifeSpot` (`@tool` Node3D): `WINDOW_SHOP`, `CHAT_PAIR`, `LEAN_CURB`, `AWNING_SHELTER`, `PHONE_PAUSE`. Facing is local +Z. Occupancy lock, cooldown, min/max dwell, `start_occupied`. Shows a coloured cone in the editor only |
| `crowd/crowd_cloth_tint.gdshader` | Garment re-tint that keeps the texture detail (PBR, light rain dampness) |
| `crowd/crowd_far_walker.gdshader` | Tier 2 walker: limb swing and bob in the vertex shader from `INSTANCE_CUSTOM`, jacket from the instance colour |
| `harbor_end_street_populated.tscn` | Instances `res://harbor_end_street_preview.tscn` unchanged, plus `CrowdFrame` (−4° pitch = the street), 20 `LifeSpots`, 3 crowd cameras and the `HarborCrowd` manager |
| `renders/` | `render_crowd_hero.png`, `render_crowd_sidewalk_closeup.png`, `render_crowd_flow_overview.png` (1280×720, from the saved .tscn) |
| `tools/` | `build_populated.gd` (builds the .tscn) and `verify_crowd.gd` (5 s fixed-tick sim + checks + renders) |
| `AC_CROWD_RESEARCH.md` | Sourced AC1/AC2/Unity/Mirage takeaways and how each one maps to this code |
| `logs/` | Final verify/render log, play-mode smoke log, build log: 0 errors, 0 warnings |

## Bodies: please read
`witnessed_npcs/` has the bible, `npcs.json` (15 NPC palettes/schedules) and concept PNGs, but **no .glb meshes**. So the crowd uses the **shared 55-bone rig bodies** (same clip names `<id>_walk`, `<id>_walk_brisk`, `<id>_idle`, `<id>_idle_relaxed`, `<id>_talk_explain` …):
- `mara` → `res://assets/characters/mara/mara.glb` (already in the slice)
- `theo` → `res://assets/characters/theo/theo.glb` (already in the slice)
- `gus` → `res://assets/characters/gus/gus.glb`. **Not in the slice yet.** Copy it from `college-hacker-game/art-work/characters/3d/gus.glb` (33 MB; it only has idle/idle_relaxed/walk/run), or drop it from `body_scenes`/`body_ids`.
- Jules is left out on purpose (the protagonist shouldn't walk past himself). Add `jules` to `body_ids` if you want him.

The 15 WITNESSED palettes plus 5 generic locals are in `HarborCrowdManager.LOOKS` (top/bottom/accent hex, preferred body, cap/apron flags). When unique NPC meshes exist, add them to `body_scenes`/`body_ids` and set each look's `body`.

In the preview project these three paths are **symlinks** to `art-work/characters/3d/*.glb`, so the res:// paths match the slice exactly.

## Integration steps
1. Copy `crowd/` to `res://crowd/` in the slice. The scripts preload their shaders by relative path, so any folder works.
2. Easiest test: copy `harbor_end_street_populated.tscn` together with `harbor_end_street_mood/` (from `studio/handoff/gamer-grok/harbor_end_street_mood/`) using the same res:// layout, and run it.
3. In the real town:
   - Add a `Node3D` "CrowdFrame" whose transform equals your street segment (origin at the near curb, −Z downhill, the same −4° pitch). Put `CrowdLifeSpot` markers under `CrowdFrame/LifeSpots`.
   - Add a `Node3D` with `harbor_crowd_manager.gd` and set `frame_path`, `spots_root_path`, `body_scenes` and `body_ids`.
   - Set `player_path` to Jules's body so people part around him and log shoulder bumps.
   - The manager is `top_level` at world origin. Agents and the MultiMesh are its children.
4. Lanes and bounds are exports in frame metres (`near_walk_x`, `far_walk_x`, `near_lanes`, `far_lanes`, `sidewalk_top_y`, `rigged_z_span`, `far_z_span`, `obstacles` = pole circles x, z, r). The defaults match `harbor_end_street_mood`:
   - road x −10..0
   - near sidewalk x 0..3 (top 0.15), with the brick curb at 3.0 and poles at x 2.7 every 30 m
   - far sidewalk x −14.2..−10 (top 0.15), with storefront glass at −14.14
   - With `world_builder.gd`'s 9 m road + 5 m sidewalks, shift the lane/bound exports to match.
5. The scene runs on its own (`auto_start`). For cutscenes or tests, set `auto_start = false` and call `simulate(1.0/60.0, n)` or `step(dt)`. `stats()` gives tier counts and states.
6. Ambient rules carried over: agents never seek the player (they only part and glance), and the content is PG.

## LOD tuning knobs (HarborCrowdManager exports)
| Knob | Default | Notes |
|---|---|---|
| `tier0_radius` / `tier1_radius` / `tier2_radius` | 24 / 55 / 140 m | AC Unity used 12 / 40 m. Ours are wider for the long downhill view |
| `tier_hysteresis` | 2 m | Stops tier flicker on a ring |
| `tier1_steer_hz` / `tier1_anim_hz` / `tier2_steer_hz` | 10 / 20 / 2 Hz | Movement is still integrated every frame |
| `tier1_cast_shadows` | true | Set false to save shadow draws: Tier 1 bodies stop casting |
| `detail_range` | 18 m | Lashes, laces, buttons, brow strands etc. (parts < 16 cm) fade out past this and never cast shadows |
| `rigged_count` / `far_count` | 28 / 44 | Rigged pool / Tier 2-only walkers (+1 proxy slot per rigged agent) |
| `spot_interest` | 0.22 | Chance per 1.5-3.5 s think tick to look for a life spot |
| `walking_pairs` | 3 | Pairs stroll at ≤1.22 m/s and only stop together at a free CHAT_PAIR |
| `contact_radius` | 0.55 m | Minimum centre distance; closer contacts are nudged apart |

## Verified (box, Godot 4.7.2 Forward+, Vulkan under xvfb, llvmpipe)
- Build, import, the play-mode smoke run (`--quit-after 300`) and the verify + render run: **0 errors, 0 warnings**. All 3 renders saved `err=0`.
- 5 s live sim (300 × 1/60 s ticks), with a player stand-in walking uphill into downhill traffic:
  - 28 rigged NPCs: Tier 0 = 13, Tier 1 = 15, Tier 2 proxies = 0. Tier 2 far MultiMesh = 33 visible at the hero camera (44 total).
  - States at 5 s: WALKING 11, GOING_TO_SPOT 2, CHAT_PAIR 8, WINDOW_SHOP 3, PHONE_PAUSE 2, AWNING_SHELTER 1, LEAN_CURB 1.
  - Min agent-to-agent distance 0.55 m. Min agent-to-player 0.64 m (they parted; 0 bumps). Min pole clearance 1.46 m. 0 out-of-bounds samples.
  - 0.86 ms per tick for the whole crowd, including the test's own O(n²) checks (box CPU).
- Body checks before each render:
  - The lowest foot bone sits **−0.015 to +0.033 m** from the sloped sidewalk surface (no floating, no sinking).
  - **0 T-pose suspects** (hands checked against shoulder height).
  - The camera framings were checked by eye: no clipping through poles, brick curb or storefronts.
- Per camera: Hero T0 13 / T1 15 / T2 34 · Sidewalk T0 16 / T1 12 / T2 32 · Flow T0 7 / T1 21 / T2 30.

## GTX 1660 Ti budget (estimates, not measured on Issac's laptop yet)
- **Rigged bodies:** about 57-68k tris each at LOD0 (mara 67.8k, theo 63.4k, gus 57.2k). The import has `generate_lods` on, so Tier 1 bodies drop automatically. Worst case with all 28 at LOD0 is about 1.8M tris. In practice ~13 are near and the rest are on auto-LOD.
- **Draw calls:** about 25 surfaces per body (713 for 28 bodies). 514 of them are tiny parts that are range-culled beyond 18 m, so mid-range bodies cost about 7 draws. Expect about 300-450 rigged draws plus shadows, which is fine for Forward+ on a 1660 Ti.
  - If you need more headroom, use `tier1_cast_shadows = false`, set `tier1_radius` to 45, or merge body surfaces in Blender.
- **Tier 2:** 72 instances × 144 tris ≈ 10k tris in **1 draw call** (+ its shadow pass). The CPU cost is just 72 transform writes per frame.
- **CPU:** about 0.6-0.9 ms per frame for the sim on the box. Animation is the main CPU cost: 13 skeletons advanced at 60 Hz and 15 at 20 Hz.

## Known limits / next steps
1. Unique NPC meshes for the WITNESSED cast (biggest variety win). Faces currently repeat across 3 bodies.
2. Lean, phone and sit clips. LEAN_CURB/PHONE_PAUSE are idle + head pitch for now, and the `laugh` clip is excluded (both arms go up).
3. Umbrellas as a rain prop toggle (attach to `hand_r`), and a "duck under the awning when it rains" rule hooked to `town_wetness`.
4. Day/night density curve (reuse `campus_crowd.gd`'s schedule idea), and reactions (scatter or glance at a loud event), like AC Unity's crowd stimuli.
5. Measure on the laptop: open the populated scene and check the profiler's frame time, with `budget()` printed in a HUD label.

## Rebuild / re-verify
- In `/workspace/street-mood-preview`:
  - `xvfb-run -a godot --headless --path . --script tools/crowd/build_populated.gd`
  - `xvfb-run -a godot --path . --rendering-driver vulkan --script tools/crowd/verify_crowd.gd -- [--secs=5] [--norender] [--shot=hero]`
- Assets: all code, shaders and the far-walker mesh are original (no third-party assets). The bodies are the team's own rig .glbs.
