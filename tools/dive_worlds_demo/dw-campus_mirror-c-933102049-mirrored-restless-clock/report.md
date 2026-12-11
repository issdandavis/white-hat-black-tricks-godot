# Dive world report: Glitch Commons

- **Verdict:** PASS
- **Id:** `dw-campus_mirror-c-933102049-mirrored-restless-clock`  |  **Seed:** 933102049  |  **Rank:** C  |  **Theme:** Corrupted Campus Mirror (Inverted Harbor)
- **Floors:** 2  |  **Rooms:** 14  |  **Sigils:** 4  |  **Code locks:** 2  |  **Hidden rooms:** 2
- **Gate code (keyword mode):** mirrored . restless . clock
- **Overflow:** after 7 in-game days, harmless glitch mobs leak into Ferry Landing

> Harbor State College reflected wrong: the quad is upside down, the library hums, the bell tower counts backwards.

## Validation
0 errors, 0 warnings.

## Floor 1: The Mirror Rings
Critical path: f1.r00 -> f1.r01 -> f1.r03 -> f1.r04 -> f1.r05. Gate needs: f1.sigil1, f1.sigil2.

| room | type | title | objective | music |
|---|---|---|---|---|
| f1.r00 | Safe Town | Backwards Lantern Square | Rest, trade and touch the waypoint to save. No combat here. | `dive/campus_mirror/town/i2` |
| f1.r01 | Trial | Inverted Trial of Footing | Ring 5 bells across the rooftops. | `dive/campus_mirror/trial/i2` |
| f1.r02 | Mob Arena | Inverted Chase Ring | Tag 3 elites before they reach the gate. | `dive/campus_mirror/arena/i3` |
| f1.r03 | Code Lock | Afterhours Terminal Door | Open the terminal and write the unlock program. Code: `unlock(nums)` (sum_evens). | `dive/campus_mirror/code/i2` |
| f1.r04 | Puzzle | Afterhours Glyph Vault | Repeat a 6-glyph sequence. | `dive/campus_mirror/puzzle/i2` |
| f1.r05 | Boss Gate | Afterhours Crown Room | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: The Reversed Bell (Lv 22, 2 phases). | `dive/campus_mirror/boss/i3` |
| f1.r06 | Hidden Room | Afterhours Glitch Pocket | Find the way in, then open the cache. | `dive/campus_mirror/hidden/i2` |

## Floor 2: The Afterhours Spiral
Critical path: f2.r00 -> f2.r01 -> f2.r02 -> f2.r04. Gate needs: f2.sigil1, f2.sigil2.

| room | type | title | objective | music |
|---|---|---|---|---|
| f2.r00 | Safe Town | Afterhours Save Garden | Rest, trade and touch the waypoint to save. No combat here. | `dive/campus_mirror/town/i2` |
| f2.r01 | Code Lock | Mirror Cipher Gate | Open the terminal and write the unlock program. Code: `unlock(pings)` (count_up_nodes). | `dive/campus_mirror/code/i2` |
| f2.r02 | Trial | Afterhours Trial of Focus | Cross the hall without being tagged. | `dive/campus_mirror/trial/i2` |
| f2.r03 | Mob Arena | Mirror Hold | Hold the point for 75 seconds. | `dive/campus_mirror/arena/i3` |
| f2.r04 | Boss Gate | Inverted Boss Gate | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: The Grade Engine (Lv 23, 3 phases). | `dive/campus_mirror/boss/i3` |
| f2.r05 | Puzzle | Mirror Beam Room | Turn 5 mirrors so the beam reaches the crystal. | `dive/campus_mirror/puzzle/i2` |
| f2.r06 | Hidden Room | Glitch Hidden Cache | Find the way in, then open the cache. | `dive/campus_mirror/hidden/i2` |

## Files
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-933102049-mirrored-restless-clock/world.json`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-933102049-mirrored-restless-clock/maps/floor_1.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-933102049-mirrored-restless-clock/maps/floor_2.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-933102049-mirrored-restless-clock/maps/world_card.png`
