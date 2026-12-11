# Dive world report: Paper-Moon Crossing

- **Verdict:** PASS
- **Id:** `dw-neon_night_market-s-8`  |  **Seed:** 8  |  **Rank:** S  |  **Theme:** Neon Night Market (Lantern Neon)
- **Floors:** 5  |  **Rooms:** 65  |  **Sigils:** 29  |  **Code locks:** 5  |  **Hidden rooms:** 5
- **Overflow:** after 3 in-game days, harmless glitch mobs leak into Rec Center VR pods

> Endless stalls under paper lanterns and neon signs in made-up glyphs; every vendor sells a rumor.

## Validation
0 errors, 0 warnings.

## Floor 1: The Midnight Spiral
Critical path: f1.r00 -> f1.r01 -> f1.r02 -> f1.r06 -> f1.r10. Gate needs: f1.sigil1, f1.sigil2, f1.sigil3, f1.sigil4, f1.sigil5, f1.sigil6.

| room | type | title | objective | music |
|---|---|---|---|---|
| f1.r00 | Safe Town | Glowstall Save Garden | Rest, trade and touch the waypoint to save. No combat here. | `dive/neon_night_market/town/i3` |
| f1.r01 | Trial | Glowstall Trial of Focus | Cross the hall without being tagged. | `dive/neon_night_market/trial/i3` |
| f1.r02 | Code Lock | Midnight Cipher Gate | Open the terminal and write the unlock program. Code: `unlock(pings)` (count_up_nodes). | `dive/neon_night_market/code/i3` |
| f1.r03 | Mob Arena | Midnight Arena | Clear 5 waves. | `dive/neon_night_market/arena/i3` |
| f1.r04 | Puzzle | Rumor Glyph Vault | Repeat a 7-glyph sequence. | `dive/neon_night_market/puzzle/i3` |
| f1.r05 | Trial | Rumor Trial of Care | Escort the courier drone to the far door. | `dive/neon_night_market/trial/i3` |
| f1.r06 | Puzzle | Steam Beam Room | Turn 6 mirrors so the beam reaches the crystal. | `dive/neon_night_market/puzzle/i3` |
| f1.r07 | Mob Arena | Paper-Moon Arena | Clear 5 waves. | `dive/neon_night_market/arena/i3` |
| f1.r08 | Trial | Midnight Trial of Care | Escort the courier drone to the far door. | `dive/neon_night_market/trial/i3` |
| f1.r09 | Mob Arena | Midnight Chase Ring | Tag 4 elites before they reach the gate. | `dive/neon_night_market/arena/i3` |
| f1.r10 | Boss Gate | Midnight Sealed Door | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Auctioneer of Rumors (Lv 82, 3 phases). | `dive/neon_night_market/boss/i3` |
| f1.r11 | Trial | Lantern Trial of Focus | Cross the hall without being tagged. | `dive/neon_night_market/trial/i3` |
| f1.r12 | Hidden Room | Lantern Off-Map Room | Find the way in, then open the cache. | `dive/neon_night_market/hidden/i3` |

## Floor 2: The Midnight Causeway
Critical path: f2.r00 -> f2.r01 -> f2.r03 -> f2.r05 -> f2.r07 -> f2.r09 -> f2.r12. Gate needs: f2.sigil1, f2.sigil2, f2.sigil3, f2.sigil4, f2.sigil5, f2.sigil6, f2.sigil7, f2.sigil8, f2.sigil9.

| room | type | title | objective | music |
|---|---|---|---|---|
| f2.r00 | Safe Town | Midnight Save Garden | Rest, trade and touch the waypoint to save. No combat here. | `dive/neon_night_market/town/i3` |
| f2.r01 | Trial | Midnight Trial of Focus | Cross the hall without being tagged. | `dive/neon_night_market/trial/i3` |
| f2.r02 | Mob Arena | Steam Arena | Clear 5 waves. | `dive/neon_night_market/arena/i3` |
| f2.r03 | Puzzle | Steam Glyph Vault | Repeat a 6-glyph sequence. | `dive/neon_night_market/puzzle/i3` |
| f2.r04 | Trial | Rumor Trial of Speed | Reach the bell in 42 seconds. | `dive/neon_night_market/trial/i3` |
| f2.r05 | Puzzle | Paper-Moon Beam Room | Turn 7 mirrors so the beam reaches the crystal. | `dive/neon_night_market/puzzle/i3` |
| f2.r06 | Puzzle | Glowstall Beam Room | Turn 6 mirrors so the beam reaches the crystal. | `dive/neon_night_market/puzzle/i3` |
| f2.r07 | Code Lock | Glowstall Patch Room | Open the terminal and write the unlock program. Code: `unlock(nums)` (sum_evens). | `dive/neon_night_market/code/i3` |
| f2.r08 | Trial | Paper-Moon Trial of Focus | Cross the hall without being tagged. | `dive/neon_night_market/trial/i3` |
| f2.r09 | Trial | Steam Trial of Nerve | Survive 5 waves. | `dive/neon_night_market/trial/i3` |
| f2.r10 | Puzzle | Rumor Beam Room | Turn 7 mirrors so the beam reaches the crystal. | `dive/neon_night_market/puzzle/i3` |
| f2.r11 | Trial | Rumor Trial of Care | Escort the courier drone to the far door. | `dive/neon_night_market/trial/i3` |
| f2.r12 | Boss Gate | Lantern Sealed Door | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Neon Koi Dragon (Lv 83, 3 phases). | `dive/neon_night_market/boss/i3` |
| f2.r13 | Hidden Room | Lantern Glitch Pocket | Find the way in, then open the cache. | `dive/neon_night_market/hidden/i3` |

## Floor 3: The Paper-Moon Causeway
Critical path: f3.r00 -> f3.r01 -> f3.r02 -> f3.r08 -> f3.r10 -> f3.r11. Gate needs: f3.sigil1, f3.sigil2.

| room | type | title | objective | music |
|---|---|---|---|---|
| f3.r00 | Safe Town | Rumor Save Garden | Rest, trade and touch the waypoint to save. No combat here. | `dive/neon_night_market/town/i3` |
| f3.r01 | Trial | Paper-Moon Trial of Footing | Ring 6 bells across the rooftops. | `dive/neon_night_market/trial/i3` |
| f3.r02 | Mob Arena | Rumor Hold | Hold the point for 90 seconds. | `dive/neon_night_market/arena/i3` |
| f3.r03 | Puzzle | Midnight Scale Hall | Balance the scales using 7 weights. | `dive/neon_night_market/puzzle/i3` |
| f3.r04 | Mob Arena | Glowstall Hold | Hold the point for 90 seconds. | `dive/neon_night_market/arena/i3` |
| f3.r05 | Hidden Room | Paper-Moon Hidden Cache | Find the way in, then open the cache. | `dive/neon_night_market/hidden/i3` |
| f3.r06 | Mob Arena | Glowstall Arena | Clear 5 waves. | `dive/neon_night_market/arena/i3` |
| f3.r07 | Mob Arena | Glowstall Chase Ring | Tag 4 elites before they reach the gate. | `dive/neon_night_market/arena/i3` |
| f3.r08 | Code Lock | Rumor Cipher Gate | Open the terminal and write the unlock program. Code: `unlock(signals)` (max_signal). | `dive/neon_night_market/code/i3` |
| f3.r09 | Mob Arena | Lantern Chase Ring | Tag 4 elites before they reach the gate. | `dive/neon_night_market/arena/i3` |
| f3.r10 | Mob Arena | Steam Chase Ring | Tag 4 elites before they reach the gate. | `dive/neon_night_market/arena/i3` |
| f3.r11 | Boss Gate | Glowstall Sealed Door | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Auctioneer of Rumors (Lv 84, 3 phases). | `dive/neon_night_market/boss/i3` |

## Floor 4: The Steam Depths
Critical path: f4.r00 -> f4.r02 -> f4.r03 -> f4.r04 -> f4.r05 -> f4.r08 -> f4.r09. Gate needs: f4.sigil1, f4.sigil2, f4.sigil3, f4.sigil4, f4.sigil5.

| room | type | title | objective | music |
|---|---|---|---|---|
| f4.r00 | Safe Town | Steam Waypoint | Rest, trade and touch the waypoint to save. No combat here. | `dive/neon_night_market/town/i3` |
| f4.r01 | Trial | Midnight Trial of Footing | Ring 6 bells across the rooftops. | `dive/neon_night_market/trial/i3` |
| f4.r02 | Mob Arena | Midnight Arena | Clear 5 waves. | `dive/neon_night_market/arena/i3` |
| f4.r03 | Puzzle | Steam Glyph Vault | Repeat a 7-glyph sequence. | `dive/neon_night_market/puzzle/i3` |
| f4.r04 | Puzzle | Steam Glyph Vault | Repeat a 7-glyph sequence. | `dive/neon_night_market/puzzle/i3` |
| f4.r05 | Code Lock | Steam Cipher Gate | Open the terminal and write the unlock program. Code: `unlock(tasks)` (sort_by_priority). | `dive/neon_night_market/code/i3` |
| f4.r06 | Mob Arena | Rumor Arena | Clear 5 waves. | `dive/neon_night_market/arena/i3` |
| f4.r07 | Trial | Steam Trial of Speed | Reach the bell in 57 seconds. | `dive/neon_night_market/trial/i3` |
| f4.r08 | Mob Arena | Paper-Moon Chase Ring | Tag 4 elites before they reach the gate. | `dive/neon_night_market/arena/i3` |
| f4.r09 | Boss Gate | Steam Boss Gate | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: Neon Koi Dragon (Lv 85, 3 phases). | `dive/neon_night_market/boss/i3` |
| f4.r10 | Hidden Room | Glowstall Off-Map Room | Find the way in, then open the cache. | `dive/neon_night_market/hidden/i3` |
| f4.r11 | Mob Arena | Midnight Chase Ring | Tag 4 elites before they reach the gate. | `dive/neon_night_market/arena/i3` |
| f4.r12 | Puzzle | Glowstall Plate Court | Step on 7 plates in the order the lights show. | `dive/neon_night_market/puzzle/i3` |

## Floor 5: The Paper-Moon Depths
Critical path: f5.r00 -> f5.r01 -> f5.r03 -> f5.r06 -> f5.r09 -> f5.r10 -> f5.r11 -> f5.r12. Gate needs: f5.sigil1, f5.sigil2, f5.sigil3, f5.sigil4, f5.sigil5, f5.sigil6, f5.sigil7.

| room | type | title | objective | music |
|---|---|---|---|---|
| f5.r00 | Safe Town | Steam Waypoint | Rest, trade and touch the waypoint to save. No combat here. | `dive/neon_night_market/town/i3` |
| f5.r01 | Trial | Rumor Trial of Focus | Cross the hall without being tagged. | `dive/neon_night_market/trial/i3` |
| f5.r02 | Mob Arena | Lantern Hold | Hold the point for 90 seconds. | `dive/neon_night_market/arena/i3` |
| f5.r03 | Puzzle | Paper-Moon Scale Hall | Balance the scales using 6 weights. | `dive/neon_night_market/puzzle/i3` |
| f5.r04 | Puzzle | Paper-Moon Plate Court | Step on 7 plates in the order the lights show. | `dive/neon_night_market/puzzle/i3` |
| f5.r05 | Trial | Lantern Trial of Care | Escort the courier drone to the far door. | `dive/neon_night_market/trial/i3` |
| f5.r06 | Trial | Lantern Trial of Speed | Reach the bell in 60 seconds. | `dive/neon_night_market/trial/i3` |
| f5.r07 | Trial | Midnight Trial of Nerve | Survive 5 waves. | `dive/neon_night_market/trial/i3` |
| f5.r08 | Hidden Room | Rumor Hidden Cache | Find the way in, then open the cache. | `dive/neon_night_market/hidden/i3` |
| f5.r09 | Trial | Rumor Trial of Speed | Reach the bell in 75 seconds. | `dive/neon_night_market/trial/i3` |
| f5.r10 | Code Lock | Rumor Patch Room | Open the terminal and write the unlock program. Code: `unlock(bits)` (binary_to_int). | `dive/neon_night_market/code/i3` |
| f5.r11 | Mob Arena | Lantern Hold | Hold the point for 90 seconds. | `dive/neon_night_market/arena/i3` |
| f5.r12 | Boss Gate | Lantern Crown Room | Hold every sigil on this floor, open the gate, defeat the guardian. Boss: The Ringmaster of Stalls (Lv 86, 4 phases). | `dive/neon_night_market/boss/i3` |

## Files
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-neon_night_market-s-8/world.json`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-neon_night_market-s-8/maps/floor_1.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-neon_night_market-s-8/maps/floor_2.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-neon_night_market-s-8/maps/floor_3.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-neon_night_market-s-8/maps/floor_4.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-neon_night_market-s-8/maps/floor_5.png`
- `/workspace/college-hacker-game/tools/dive_worlds_demo/dw-neon_night_market-s-8/maps/world_card.png`
