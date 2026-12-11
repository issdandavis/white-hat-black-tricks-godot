# Dive world report: Mirror Union

- **Verdict:** PASS
- **Id:** `dw-campus_mirror-c-2026`  |  **Seed:** 2026  |  **Rank:** C  |  **Theme:** Corrupted Campus Mirror (Inverted Harbor)
- **Floors:** 2  |  **Rooms:** 17  |  **Sigils:** 6  |  **Code locks:** 2  |  **Hidden rooms:** 2
- **Overflow:** after 7 in-game days, harmless glitch mobs leak into the bus shelter on Front St

> Harbor State College reflected wrong: the quad is upside down, the library hums, the bell tower counts backwards.

## Validation
0 errors, 0 warnings.

## Floor 1: The Backwards Depths
Critical path: f1.r00 -> f1.r01 -> f1.r03 -> f1.r04 -> f1.r06 -> f1.r07. Gate needs: f1.sigil1, f1.sigil2, f1.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f1.r00 | Safe Town | Backwards Save Garden | Rest, trade and touch the waypoint to save. No combat here. | `dive/campus_mirror/town/i2` |
| f1.r01 | Trial | Static Trial of Speed | Reach the bell in 67 seconds. | `dive/campus_mirror/trial/i2` |
| f1.r02 | Mob Arena | Glitch Arena | Clear 4 waves. | `dive/campus_mirror/arena/i3` |
| f1.r03 | Puzzle | Mirror Glyph Vault | Repeat a 6-glyph sequence. | `dive/campus_mirror/puzzle/i2` |
| f1.r04 | Code Lock | Inverted Terminal Door | Open the terminal and write the unlock program. Code: `unlock(nums)` (sum_evens). | `dive/campus_mirror/code/i2` |
| f1.r05 | Mob Arena | Backwards Arena | Clear 4 waves. | `dive/campus_mirror/arena/i3` |
| f1.r06 | Puzzle | Backwards Glyph Vault | Repeat a 6-glyph sequence. | `dive/campus_mirror/puzzle/i2` |
| f1.r07 | Boss Gate | Afterhours Guardian Hall | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Overdue Librarian-Thing (Lv 22, 2 phases). | `dive/campus_mirror/boss/i3` |
| f1.r08 | Hidden Room | Backwards Glitch Pocket | Find the way in, then open the cache. | `dive/campus_mirror/hidden/i2` |

## Floor 2: The Inverted Commons
Critical path: f2.r00 -> f2.r01 -> f2.r02 -> f2.r04 -> f2.r05 -> f2.r06 -> f2.r07. Gate needs: f2.sigil1, f2.sigil2, f2.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f2.r00 | Safe Town | Backwards Rest Plaza | Rest, trade and touch the waypoint to save. No combat here. | `dive/campus_mirror/town/i2` |
| f2.r01 | Trial | Mirror Trial of Speed | Reach the bell in 60 seconds. | `dive/campus_mirror/trial/i2` |
| f2.r02 | Mob Arena | Static Chase Ring | Tag 3 elites before they reach the gate. | `dive/campus_mirror/arena/i3` |
| f2.r03 | Hidden Room | Inverted Hidden Cache | Find the way in, then open the cache. | `dive/campus_mirror/hidden/i2` |
| f2.r04 | Puzzle | Glitch Beam Room | Turn 5 mirrors so the beam reaches the crystal. | `dive/campus_mirror/puzzle/i2` |
| f2.r05 | Code Lock | Glitch Patch Room | Open the terminal and write the unlock program. Code: `unlock(signals)` (max_signal). | `dive/campus_mirror/code/i2` |
| f2.r06 | Trial | Backwards Trial of Care | Escort the courier drone to the far door. | `dive/campus_mirror/trial/i2` |
| f2.r07 | Boss Gate | Static Sealed Door | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Overdue Librarian-Thing (Lv 23, 3 phases). | `dive/campus_mirror/boss/i3` |

## world_build
- world: `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-2026/wb_world`, regions used 17, ops 337
- validate: 0 errors, 0 warnings
- preview: `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-2026/wb_preview.png`
- Godot export: `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-2026/godot_export`

## Files
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-2026/world.json`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-2026/maps/floor_1.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-2026/maps/floor_2.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-campus_mirror-c-2026/maps/world_card.png`
