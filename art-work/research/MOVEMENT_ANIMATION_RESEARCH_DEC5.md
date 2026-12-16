# Movement and animation research (Dec 5, 2026, Graphy 2)

For *White Hat, Black Tricks*. Fun and Fable-style humor come first; realism is the tie-breaker. Each fact has a numbered source in the Works Cited at the bottom. **Our own estimates are marked (est.).**

## 1. What the reference games actually do

**Fable II: one button does many things.**
- All melee is on one button (X). Tapping in rhythm, holding to block, holding longer to charge a flourish, and a well-timed press for a counter each give a different move (Arendt [1]; Siliconera [2]).
- The same button also acts on whatever is nearby. Standing next to bottles throws them, and being close to an enemy slams him into a wall (Siliconera [2]).
- Molyneux later clarified that there is one button per verb: swords, guns and magic (Kikizo [3]).
- **Takeaway:** one context button (E / pad X), and the closest valid thing decides what happens.

**Fable II: Expressions are the comedy engine.**
- The Expressions list includes Fart, Belch, Chicken, Point & Laugh, Victory Arm Pump, Heroic Pose and Sock Puppet. Villagers react to them (StrategyWiki [4]).
- **Takeaway:** our gesture wheel already copies this (Thumbs Up, Point & Laugh, Victory Pose, Heroic Salute, Dramatic Bow, Shrug, Fart). It needs real body clips. Today the gestures are a few code bone turns.

**Bully (Scholarship Edition): walk, then a sprint button.**
- On foot, the stick moves Jimmy and Sprint is its own button: A on Xbox 360 (manual [6]), Left Alt on PC (Rockstar Support [5]).
- The skateboard is described as "fast travel and vehicle hitching" (manual [6]).
- **Takeaway:**
  - A dedicated sprint input is the series' answer to "walking feels slow".
  - The skateboard is the long-distance option. We already have it (Q / pad B).

**Mirror's Edge: momentum, plus Up and Down instead of a jump button.**
- Faith moves with two buttons, "up and down". Up jumps, vaults, wall-runs and climbs. Down crouches, slides and rolls on landing (Kuchera [7]; StrategyWiki [9]).
- Momentum sets how far she jumps, how long she wall-runs and how far she slides (GamesRadar guide [8]).
- There is a quick 180° turn button (RB / Q) [8][9].
- "Runner Vision" paints usable objects red [7]. The whole game is seen through Faith's eyes [7].
- **Takeaways:**
  1. Our Jump (Space / A) already acts as an "Up action": `try_parkour` vaults or mantles when there is something to climb.
  2. Make the vault depend on speed, which it already does above 4.5 m/s (`player.gd:270–291`). Give it a real clip (now built: `vault`).
  3. Consider a "Down action" (C / pad B, or R3 when not on the board) for a slide, a duck, or a comedy pratfall.

**GTA IV: Euphoria.**
- Niko's stance adjusts to the slope, he takes steps one at a time, he pushes doors open while moving, and long falls end in an automatic roll (IGN [10]).
- Euphoria simulates the body's physics and muscles and synthesizes the motion at runtime (Wikipedia [11]).
- **Takeaway:** we can't license Euphoria, since NaturalMotion stopped licensing it in 2017 [11]. The cheap parts we can copy are:
  - foot IK on slopes and steps (Godot 4.6+ `TwoBoneIK3D` [14][15]);
  - a hand-on-door push;
  - a physics "bail" tumble. We already have a code-driven tumble (`player.gd:588–606`).

**GTA V: blends, not confirmed motion matching.**
- GTA V and RDR2 run on RAGE with Euphoria built in (Wikipedia [11]).
- We found **no Rockstar source** saying GTA V used motion matching. Treat "GTA V = motion matching" as unconfirmed.
- Motion matching was presented by Simon Clavet at GDC 2016 for Ubisoft's *For Honor* [12][13]. The idea is to search a large mocap library every few frames for the pose and trajectory that best match what the stick asks for.
- His history slide lists the classic stack: state machines, then blend trees, then bone masks, then parametric (speed/angle) blends [13].
- **Takeaway:** with roughly 20 clips per character, a speed-matched state machine with short crossfades is the right size for us (est.). Motion matching needs hours of mocap.

**The Sims 2 (console): direct control.**
- The console version added direct control for the first time: a third-person view behind a Sim that you steer yourself (IGN [16]).
- Our controller is modeled on this (`player.gd`: camera-relative movement).

## 2. Real human numbers

| What | Value | Source |
|---|---|---|
| Usual outdoor walking speed (adults) | 1.31 m/s (medium 1.47, fast 1.72, slow 0.82) | Murtagh et al. meta-analysis, 14,015 people [17] |
| Walk-to-run switch (preferred transition speed) | about 1.9–2.1 m/s; 2.06 m/s in Hreljac's 20 adults | [18][19] |
| Walking cadence | about 100–120 steps/min (est., consistent with 1.3–1.5 m/s and 0.65–0.75 m steps) | (est.) |
| Easy run / jog | 2.5–3.5 m/s, 150–170 steps/min (est.) | (est.) |
| Recreational sprint | 6–8 m/s, 180–220 steps/min (est.) | (est.) |
| Our clips (Jules) | walk 0.85, brisk walk 1.48, jog 3.33, run 3.77, fast run 4.13 m/s | measured, `clip_speeds.json` |

**What this means for the build:**
- The game's `WALK := 2.4` m/s (`player.gd:9`) is faster than a person walks before they break into a run (about 2.0 m/s [18][19]).
- No walking clip can match 2.4 m/s without looking like a speed-walker. That is the root cause of the foot sliding (see the proposal).

## 3. What we take for White Hat, Black Tricks (ranked by fun)

1. **One context button and one jump/"up" button.** Interact (E / X) does the nearest thing (Fable [2]). Jump (Space / A) vaults or mantles when something is there (Mirror's Edge [7]). Both already exist; they need real clips. Built today: `vault`, `jump`.
2. **Comedy beats in idle and the gesture wheel** (Fable Expressions [4]).
   - Built today: `fidget_yawn` (big yawn and stretch), `laugh` (big laugh), `talk_explain`, `talk_angry`, and Jules's `zeus_raise` with a fist on the bolt.
   - Fart and Chicken still need comedic body clips (gap).
3. **A Bully-style sprint button** [5][6] and speeds tied to the clips. Walk 1.5, jog 3.3 and sprint about 5.2 m/s, all speed-matched (proposal §3).
4. **Momentum** [8].
   - Sprint builds up over about 0.5 s (est.).
   - A sprint stop plays a skid (`run_stop`, a comedy beat).
   - Vault only above jog speed. This already exists, gated at 4.5 m/s.
5. **Foot IK on curbs and stairs** (GTA IV [10]; Godot `TwoBoneIK3D` [14][15]). Cheap, and it sells the town.

## Works Cited

1. Arendt, Susan. "Preview: *Fable 2*'s One-Button Combat." *Wired*, 13 July 2007, www.wired.com/2007/07/preview-fable-2/.
2. "Hands on *Fable 2*'s One Button Combat." *Siliconera*, 16 July 2007, www.siliconera.com/hands-on-fable-2's-one-button-combat/.
3. "Peter Molyneux Interview Sept 2008." *Kikizo*, 10 Sept. 2008, games.kikizo.com/features/peter-molyneux-interview-sep08-p5.asp.
4. "*Fable II*/Expressions." *StrategyWiki*, strategywiki.org/wiki/Fable_II/Expressions. Accessed 5 Dec. 2026.
5. "Bully: Scholarship Edition PC Keyboard and Mouse Controls." *Rockstar Games Customer Support*, updated 22 Sept. 2026, support.rockstargames.com/articles/5Xm8FqzGkG17SfLMs7UtPR.
6. *Bully: Scholarship Edition* (Xbox 360) instruction manual. Rockstar Games, 2008. Transcribed at manuals.plus/m/255f27ddbcbe1cf55902bf8f54c3fd88fde242196a6ad1b3d9fd793427222843. Accessed 5 Dec. 2026.
7. Kuchera, Ben. "GDC: First Peek at *Mirror's Edge*; Don't Look Down!" *Ars Technica*, 29 Feb. 2008, arstechnica.com/gaming/2008/02/notes-for-embargoed-mirrors-edge/.
8. "*Mirror's Edge* Guide." *GamesRadar*, dl.gamesradar.com/guides/mirrorsedgeguide.pdf. Accessed 5 Dec. 2026.
9. "*Mirror's Edge*/Controls." *StrategyWiki*, strategywiki.org/wiki/Mirror%27s_Edge/Controls. Accessed 5 Dec. 2026.
10. "*GTA IV*: NaturalMotion's Euphoria Technology." *IGN*, 24 Jan. 2008, www.ign.com/articles/2008/01/24/gta-iv-naturalmotions-euphoria-technology.
11. "Euphoria (software)." *Wikipedia*, en.wikipedia.org/wiki/Euphoria_(software). Accessed 5 Dec. 2026.
12. Clavet, Simon. "Motion Matching and The Road to Next-Gen Animation." Game Developers Conference, 2016. *GDC Vault*, www.gdcvault.com/play/1022985.
13. Cooper, Jonathan. "Motion-Matching in Ubisoft's *For Honor*." *Game Anim*, 3 May 2016, www.gameanim.com/2016/05/03/motion-matching-ubisofts-honor/.
14. "TwoBoneIK3D." *Godot Engine Documentation* (4.6), docs.godotengine.org/en/4.6/classes/class_twoboneik3d.html. Accessed 5 Dec. 2026.
15. Renew, Silc. "Inverse Kinematics Returns to Godot 4.6." *Godot Engine*, 16 Dec. 2025, godotengine.org/article/inverse-kinematics-returns-to-godot-4-6/.
16. "*The Sims 2*: Welcome to Consoles." *IGN*, 19 Apr. 2005, www.ign.com/articles/2005/04/19/the-sims-2-welcome-to-consoles.
17. Murtagh, Elaine M., et al. "Outdoor Walking Speeds of Apparently Healthy Adults: A Systematic Review and Meta-analysis." *Sports Medicine*, vol. 51, 2021, pp. 125–141, link.springer.com/article/10.1007/s40279-020-01351-3.
18. Hreljac, Alan. "Preferred and Energetically Optimal Gait Transition Speeds in Human Locomotion." *Medicine & Science in Sports & Exercise*, vol. 25, no. 10, 1993, pp. 1158–1162.
19. Rotstein, Arie, et al. "Preferred Transition Speed between Walking and Running: Effects of Training Status." *Medicine & Science in Sports & Exercise*, vol. 37, no. 11, Nov. 2005, journals.lww.com/acsm-msse/fulltext/2005/11000/preferred_transition_speed_between_walking_and.6.aspx.
20. CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu. Funded by NSF EIA-0196217. BVH conversion by Bruce Hahne (cgspeed), mirrored at github.com/una-dinosauria/cmu-mocap.
