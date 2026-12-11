# Dive world report: Ironbloom Yard

- **Verdict:** PASS
- **Id:** `dw-cyber_ruin-b-11`  |  **Seed:** 11  |  **Rank:** B  |  **Theme:** Cyber Ruin (Rust & Signal)
- **Floors:** 3  |  **Rooms:** 26  |  **Sigils:** 10  |  **Code locks:** 3  |  **Hidden rooms:** 3
- **Overflow:** after 5 in-game days, harmless glitch mobs leak into Harbor State quad

> Collapsed server towers overgrown with cable vines; dead billboards flicker back to life as you pass.

## Validation
0 errors, 0 warnings.

## Floor 1: The Dead-Channel Crossing
Critical path: f1.r00 -> f1.r02 -> f1.r03 -> f1.r04. Gate needs: f1.sigil1, f1.sigil2, f1.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f1.r00 | Safe Town | Rustline Rest Plaza | Rest, trade and touch the waypoint to save. No combat here. | `dive/cyber_ruin/town/i2` |
| f1.r01 | Trial | Ironbloom Trial of Focus | Cross the hall without being tagged. | `dive/cyber_ruin/trial/i2` |
| f1.r02 | Code Lock | Dead-Channel Terminal Door | Open the terminal and write the unlock program. Code: `unlock(pings)` (count_up_nodes). | `dive/cyber_ruin/code/i2` |
| f1.r03 | Mob Arena | Dead-Channel Chase Ring | Tag 3 elites before they reach the gate. | `dive/cyber_ruin/arena/i3` |
| f1.r04 | Boss Gate | Ironbloom Boss Gate | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Archivist of Rust (Lv 37, 2 phases). | `dive/cyber_ruin/boss/i3` |
| f1.r05 | Puzzle | Dead-Channel Beam Room | Turn 6 mirrors so the beam reaches the crystal. | `dive/cyber_ruin/puzzle/i2` |
| f1.r06 | Puzzle | Ironbloom Glyph Vault | Repeat a 6-glyph sequence. | `dive/cyber_ruin/puzzle/i2` |
| f1.r07 | Hidden Room | Ironbloom Off-Map Room | Find the way in, then open the cache. | `dive/cyber_ruin/hidden/i2` |

## Floor 2: The Cablewood Crossing
Critical path: f2.r00 -> f2.r01 -> f2.r04 -> f2.r06 -> f2.r07. Gate needs: f2.sigil1, f2.sigil2, f2.sigil3.

| room | type | title | objective | music |
|---|---|---|---|---|
| f2.r00 | Safe Town | Static Waypoint | Rest, trade and touch the waypoint to save. No combat here. | `dive/cyber_ruin/town/i2` |
| f2.r01 | Trial | Dead-Channel Trial of Focus | Cross the hall without being tagged. | `dive/cyber_ruin/trial/i2` |
| f2.r02 | Mob Arena | Static Arena | Clear 4 waves. | `dive/cyber_ruin/arena/i3` |
| f2.r03 | Puzzle | Ironbloom Glyph Vault | Repeat a 6-glyph sequence. | `dive/cyber_ruin/puzzle/i2` |
| f2.r04 | Code Lock | Ironbloom Patch Room | Open the terminal and write the unlock program. Code: `unlock(signals)` (max_signal). | `dive/cyber_ruin/code/i2` |
| f2.r05 | Hidden Room | Dead-Channel Secret Nook | Find the way in, then open the cache. | `dive/cyber_ruin/hidden/i2` |
| f2.r06 | Puzzle | Ironbloom Beam Room | Turn 6 mirrors so the beam reaches the crystal. | `dive/cyber_ruin/puzzle/i2` |
| f2.r07 | Boss Gate | Dead-Channel Guardian Hall | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Archivist of Rust (Lv 38, 2 phases). | `dive/cyber_ruin/boss/i3` |

## Floor 3: The Static Halls
Critical path: f3.r00 -> f3.r01 -> f3.r06 -> f3.r07. Gate needs: f3.sigil1, f3.sigil2, f3.sigil3, f3.sigil4.

| room | type | title | objective | music |
|---|---|---|---|---|
| f3.r00 | Safe Town | Ironbloom Lantern Square | Rest, trade and touch the waypoint to save. No combat here. | `dive/cyber_ruin/town/i2` |
| f3.r01 | Code Lock | Ironbloom Locked Relay | Open the terminal and write the unlock program. Code: `unlock(glyphs)` (reverse_glyphs). | `dive/cyber_ruin/code/i2` |
| f3.r02 | Trial | Low-Signal Trial of Care | Escort the courier drone to the far door. | `dive/cyber_ruin/trial/i2` |
| f3.r03 | Mob Arena | Static Hold | Hold the point for 75 seconds. | `dive/cyber_ruin/arena/i3` |
| f3.r04 | Puzzle | Low-Signal Scale Hall | Balance the scales using 5 weights. | `dive/cyber_ruin/puzzle/i2` |
| f3.r05 | Puzzle | Rustline Plate Court | Step on 5 plates in the order the lights show. | `dive/cyber_ruin/puzzle/i2` |
| f3.r06 | Trial | Cablewood Trial of Speed | Reach the bell in 47 seconds. | `dive/cyber_ruin/trial/i2` |
| f3.r07 | Boss Gate | Rustline Crown Room | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Archivist of Rust (Lv 39, 3 phases). | `dive/cyber_ruin/boss/i3` |
| f3.r08 | Mob Arena | Rustline Hold | Hold the point for 75 seconds. | `dive/cyber_ruin/arena/i3` |
| f3.r09 | Hidden Room | Dead-Channel Hidden Cache | Find the way in, then open the cache. | `dive/cyber_ruin/hidden/i2` |

## Files
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-cyber_ruin-b-11/world.json`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-cyber_ruin-b-11/maps/floor_1.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-cyber_ruin-b-11/maps/floor_2.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-cyber_ruin-b-11/maps/floor_3.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-cyber_ruin-b-11/maps/world_card.png`
