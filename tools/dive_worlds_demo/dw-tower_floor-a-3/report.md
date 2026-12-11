# Dive world report: Spiral Floor

- **Verdict:** PASS
- **Id:** `dw-tower_floor-a-3`  |  **Seed:** 3  |  **Rank:** A  |  **Theme:** Tower Floor (Marble & Test)
- **Floors:** 4  |  **Rooms:** 43  |  **Sigils:** 17  |  **Code locks:** 4  |  **Hidden rooms:** 4
- **Red gate:** floor 1 (exits sealed until the guardian falls; log-out still works)
- **Overflow:** after 4 in-game days, harmless glitch mobs leak into Student Union

> One floor of an endless tower; every hall is an exam hall and the examiner is watching.

## Validation
0 errors, 0 warnings.

## Floor 1: The Hundred-Step Rings  (RED GATE)
Critical path: f1.r00 -> f1.r01 -> f1.r03 -> f1.r06 -> f1.r08. Gate needs: f1.sigil1, f1.sigil2, f1.sigil3, f1.sigil4, f1.sigil5, f1.sigil6.

| room | type | title | objective | music |
|---|---|---|---|---|
| f1.r00 | Safe Town | Ivory Save Garden | Rest, trade and touch the waypoint to save. No combat here. | `dive/tower_floor/town/i3` |
| f1.r01 | Trial | Spiral Trial of Nerve | Survive 5 waves. | `dive/tower_floor/trial/i3` |
| f1.r02 | Mob Arena | Ledger Chase Ring | Tag 4 elites before they reach the gate. | `dive/tower_floor/arena/i3` |
| f1.r03 | Code Lock | Hundred-Step Patch Room | Open the terminal and write the unlock program. Code: `unlock(tasks)` (sort_by_priority). | `dive/tower_floor/code/i3` |
| f1.r04 | Puzzle | Ascent Scale Hall | Balance the scales using 7 weights. | `dive/tower_floor/puzzle/i3` |
| f1.r05 | Puzzle | Ivory Glyph Vault | Repeat a 7-glyph sequence. | `dive/tower_floor/puzzle/i3` |
| f1.r06 | Puzzle | Ascent Plate Court | Step on 7 plates in the order the lights show. | `dive/tower_floor/puzzle/i3` |
| f1.r07 | Puzzle | Ledger Scale Hall | Balance the scales using 6 weights. | `dive/tower_floor/puzzle/i3` |
| f1.r08 | Boss Gate | Hundred-Step Sealed Door | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: The Proctor Eternal (Lv 57, 3 phases). | `dive/tower_floor/red_gate/i3` |
| f1.r09 | Hidden Room | Ivory Glitch Pocket | Find the way in, then open the cache. | `dive/tower_floor/hidden/i3` |
| f1.r10 | Trial | Spiral Trial of Nerve | Survive 5 waves. | `dive/tower_floor/trial/i3` |

## Floor 2: The Ledger Causeway
Critical path: f2.r00 -> f2.r02 -> f2.r04 -> f2.r05 -> f2.r07. Gate needs: f2.sigil1, f2.sigil2, f2.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f2.r00 | Safe Town | Ascent Waypoint | Rest, trade and touch the waypoint to save. No combat here. | `dive/tower_floor/town/i3` |
| f2.r01 | Trial | Spiral Trial of Nerve | Survive 5 waves. | `dive/tower_floor/trial/i3` |
| f2.r02 | Mob Arena | Ascent Arena | Clear 5 waves. | `dive/tower_floor/arena/i3` |
| f2.r03 | Puzzle | Spiral Plate Court | Step on 7 plates in the order the lights show. | `dive/tower_floor/puzzle/i3` |
| f2.r04 | Code Lock | Ascent Terminal Door | Open the terminal and write the unlock program. Code: `unlock(tasks)` (sort_by_priority). | `dive/tower_floor/code/i3` |
| f2.r05 | Trial | Ascent Trial of Footing | Ring 6 bells across the rooftops. | `dive/tower_floor/trial/i3` |
| f2.r06 | Mob Arena | Ledger Hold | Hold the point for 90 seconds. | `dive/tower_floor/arena/i3` |
| f2.r07 | Boss Gate | Hundred-Step Guardian Hall | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: The Proctor Eternal (Lv 58, 3 phases). | `dive/tower_floor/boss/i3` |
| f2.r08 | Hidden Room | Examiner's Off-Map Room | Find the way in, then open the cache. | `dive/tower_floor/hidden/i3` |
| f2.r09 | Mob Arena | Ivory Hold | Hold the point for 90 seconds. | `dive/tower_floor/arena/i3` |

## Floor 3: The Spiral Depths
Critical path: f3.r00 -> f3.r01 -> f3.r05 -> f3.r06. Gate needs: f3.sigil1, f3.sigil2, f3.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f3.r00 | Safe Town | Ivory Rest Plaza | Rest, trade and touch the waypoint to save. No combat here. | `dive/tower_floor/town/i3` |
| f3.r01 | Code Lock | Examiner's Patch Room | Open the terminal and write the unlock program. Code: `unlock(nums)` (sum_evens). | `dive/tower_floor/code/i3` |
| f3.r02 | Trial | Ledger Trial of Speed | Reach the bell in 74 seconds. | `dive/tower_floor/trial/i3` |
| f3.r03 | Mob Arena | Hundred-Step Chase Ring | Tag 4 elites before they reach the gate. | `dive/tower_floor/arena/i3` |
| f3.r04 | Puzzle | Spiral Beam Room | Turn 7 mirrors so the beam reaches the crystal. | `dive/tower_floor/puzzle/i3` |
| f3.r05 | Mob Arena | Hundred-Step Hold | Hold the point for 90 seconds. | `dive/tower_floor/arena/i3` |
| f3.r06 | Boss Gate | Spiral Crown Room | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: The Proctor Eternal (Lv 59, 3 phases). | `dive/tower_floor/boss/i3` |
| f3.r07 | Mob Arena | Ledger Hold | Hold the point for 90 seconds. | `dive/tower_floor/arena/i3` |
| f3.r08 | Mob Arena | Ledger Arena | Clear 5 waves. | `dive/tower_floor/arena/i3` |
| f3.r09 | Hidden Room | Spiral Glitch Pocket | Find the way in, then open the cache. | `dive/tower_floor/hidden/i3` |
| f3.r10 | Puzzle | Ascent Glyph Vault | Repeat a 7-glyph sequence. | `dive/tower_floor/puzzle/i3` |

## Floor 4: The Ivory Commons
Critical path: f4.r00 -> f4.r01 -> f4.r04 -> f4.r06 -> f4.r07 -> f4.r09. Gate needs: f4.sigil1, f4.sigil2, f4.sigil3, f4.sigil4, f4.sigil5.

| room | type | title | objective | music |
|---|---|---|---|---|
| f4.r00 | Safe Town | Examiner's Lantern Square | Rest, trade and touch the waypoint to save. No combat here. | `dive/tower_floor/town/i3` |
| f4.r01 | Trial | Hundred-Step Trial of Footing | Ring 6 bells across the rooftops. | `dive/tower_floor/trial/i3` |
| f4.r02 | Mob Arena | Hundred-Step Chase Ring | Tag 4 elites before they reach the gate. | `dive/tower_floor/arena/i3` |
| f4.r03 | Puzzle | Examiner's Plate Court | Step on 7 plates in the order the lights show. | `dive/tower_floor/puzzle/i3` |
| f4.r04 | Puzzle | Hundred-Step Scale Hall | Balance the scales using 7 weights. | `dive/tower_floor/puzzle/i3` |
| f4.r05 | Puzzle | Spiral Glyph Vault | Repeat a 6-glyph sequence. | `dive/tower_floor/puzzle/i3` |
| f4.r06 | Code Lock | Ivory Locked Relay | Open the terminal and write the unlock program. Code: `unlock(signals)` (max_signal). | `dive/tower_floor/code/i3` |
| f4.r07 | Puzzle | Spiral Plate Court | Step on 6 plates in the order the lights show. | `dive/tower_floor/puzzle/i3` |
| f4.r08 | Hidden Room | Spiral Secret Nook | Find the way in, then open the cache. | `dive/tower_floor/hidden/i3` |
| f4.r09 | Boss Gate | Spiral Guardian Hall | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Stair-Serpent (Lv 60, 4 phases). | `dive/tower_floor/boss/i3` |
| f4.r10 | Mob Arena | Spiral Chase Ring | Tag 4 elites before they reach the gate. | `dive/tower_floor/arena/i3` |

## Files
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-tower_floor-a-3/world.json`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-tower_floor-a-3/maps/floor_1.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-tower_floor-a-3/maps/floor_2.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-tower_floor-a-3/maps/floor_3.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-tower_floor-a-3/maps/floor_4.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-tower_floor-a-3/maps/world_card.png`
