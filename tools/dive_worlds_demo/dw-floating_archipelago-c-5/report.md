# Dive world report: Driftwind Moorings

- **Verdict:** PASS
- **Id:** `dw-floating_archipelago-c-5`  |  **Seed:** 5  |  **Rank:** C  |  **Theme:** Floating Archipelago (Sky Glass)
- **Floors:** 2  |  **Rooms:** 16  |  **Sigils:** 6  |  **Code locks:** 2  |  **Hidden rooms:** 2
- **Overflow:** after 7 in-game days, harmless glitch mobs leak into Rec Center VR pods

> Islands of grass and glass drift above a sea of clouds, stitched together by light bridges.

## Validation
0 errors, 0 warnings.

## Floor 1: The Skyglass Spiral
Critical path: f1.r00 -> f1.r02 -> f1.r03 -> f1.r04 -> f1.r06 -> f1.r07. Gate needs: f1.sigil1, f1.sigil2, f1.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f1.r00 | Safe Town | Highreed Save Garden | Rest, trade and touch the waypoint to save. No combat here. | `dive/floating_archipelago/town/i2` |
| f1.r01 | Trial | Skyglass Trial of Speed | Reach the bell in 60 seconds. | `dive/floating_archipelago/trial/i2` |
| f1.r02 | Mob Arena | Updraft Chase Ring | Tag 3 elites before they reach the gate. | `dive/floating_archipelago/arena/i3` |
| f1.r03 | Puzzle | Highreed Scale Hall | Balance the scales using 6 weights. | `dive/floating_archipelago/puzzle/i2` |
| f1.r04 | Code Lock | Updraft Terminal Door | Open the terminal and write the unlock program. Code: `unlock(pings)` (count_up_nodes). | `dive/floating_archipelago/code/i2` |
| f1.r05 | Hidden Room | Skyglass Hidden Cache | Find the way in, then open the cache. | `dive/floating_archipelago/hidden/i2` |
| f1.r06 | Puzzle | Highreed Scale Hall | Balance the scales using 5 weights. | `dive/floating_archipelago/puzzle/i2` |
| f1.r07 | Boss Gate | Highreed Crown Room | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Warden of the Updraft (Lv 22, 2 phases). | `dive/floating_archipelago/boss/i3` |

## Floor 2: The Driftwind Commons
Critical path: f2.r00 -> f2.r01 -> f2.r02 -> f2.r04 -> f2.r05 -> f2.r06 -> f2.r07. Gate needs: f2.sigil1, f2.sigil2, f2.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f2.r00 | Safe Town | Skyglass Lantern Square | Rest, trade and touch the waypoint to save. No combat here. | `dive/floating_archipelago/town/i2` |
| f2.r01 | Trial | Driftwind Trial of Focus | Cross the hall without being tagged. | `dive/floating_archipelago/trial/i2` |
| f2.r02 | Mob Arena | Cloudhook Hold | Hold the point for 75 seconds. | `dive/floating_archipelago/arena/i3` |
| f2.r03 | Hidden Room | Lantern Secret Nook | Find the way in, then open the cache. | `dive/floating_archipelago/hidden/i2` |
| f2.r04 | Puzzle | Highreed Glyph Vault | Repeat a 6-glyph sequence. | `dive/floating_archipelago/puzzle/i2` |
| f2.r05 | Code Lock | Updraft Locked Relay | Open the terminal and write the unlock program. Code: `unlock(signals)` (max_signal). | `dive/floating_archipelago/code/i2` |
| f2.r06 | Puzzle | Skyglass Glyph Vault | Repeat a 6-glyph sequence. | `dive/floating_archipelago/puzzle/i2` |
| f2.r07 | Boss Gate | Highreed Boss Gate | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Glass Choir Kite (Lv 23, 3 phases). | `dive/floating_archipelago/boss/i3` |

## Files
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-floating_archipelago-c-5/world.json`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-floating_archipelago-c-5/maps/floor_1.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-floating_archipelago-c-5/maps/floor_2.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-floating_archipelago-c-5/maps/world_card.png`
