# Chapter 1 / Section 06 — Frat House Basement Dorm

Jules hacked the housing board for the biggest room on the list. The assignment is a **decommissioned basement dorm under the frat house** — not a normally allocated dorm. It was for Greek life, then taken offline. That is why it is huge, and why housing will not let a single student keep it without standing up a new frat (or colony) by a short deadline.

This is the Saints Row 2 start, with a cyber-college hook: a dump, but *his* dump, and bigger than expected. The "start a frat to keep it" rule is what forces Jules to socialize.

This file is the **location packet** for the basement (greybox, hook, cleanup), not the first time Jules walks in. In play, the official side-yard door stays closed through Sections 04–08. Jules enters through the **old coal chute** in Section 09, finds the fight club in Section 10, and only after the chief reveal in Section 11 do cleanup and the frat hook resume as gameplay. The dump-and-hook language below still stands; the first look at the huge dump is now the drop-in onto a ring.

> **Change note (Dec 4, 2026):** The greybox plan was swapped from 22.0 × 16.0 m (gym-scale) to the 13.5 × 10.5 m frat-house basement (Issac / Chief of Staff go-ahead). The previous plan is saved beside this file as `06_Gym_Basement_Dorm.22x16_backup.md` (and `06_Gym_Basement_Dorm.md.bak-2026-12-04d`). To reverse: copy `06_Gym_Basement_Dorm.22x16_backup.md` over this file. Diagram: `docs/research/look_refs/frat_basement_plan_v2.svg`. The `L_GymBasement` resize in the slice waits on C01; see `docs/research/safe_fixes_for_gamer_grok.md`.

## Beat 06.1 — The official door (locked in Chapter 1 play)

- The path from the curb leads to a **side-yard stair down**, not the frat's front door. A barred door still has a faded frat-letter outline.
- In Chapter 1, this door is locked, chained, or watched by the club. The Charter can use it later as an insult (Section 11). Jules does not sneak in this way.
- Interior stair down exists in the greybox for that later entrance and for sound. Ceiling drops. Pipes. Optional frat-party thumps above.
- The water cutscene ("Wait, why's the water off, let me just…") fires the first time Jules, as owner, reaches the utility alcove or bathroom after Section 11, if the bonus tier allows it. Otherwise the shower is a night-2 cleanup task.

## Beat 06.2 — The dump reveal (now the drop-in)

- Third-person or a short locked cinematic as Jules drops in from the coal chute (Section 10.1), not as a quiet walk down the side-yard stair.
- It is messy: left furniture, milk crates, a stained sofa, old banners, dust, a mattress askew in the alcove. It is also clearly larger than a standard double.
- Tone: dismay, then possession, complicated by the ring. "It's a dump. It's *my* dump." — and tonight it is also a fight club.
- Optional cracked-mirror or phone-flashlight glance at the seeded face, not a third debut.

## Beat 06.3 — Start a frat to keep it

- After the chief reveal (Section 11), a housing notice, an RA visit, or a HarborNet message can land (or re-land) the hook: this space is still not a legal single student room. Even a "faculty chief" is expected to stand up a student organization / frat colony by a first-month deadline, with a minimum number of members. Amari, Holland, and Ski make that suddenly plausible.
- That is the socializing force. Jules came for the most private palatial setup and got a membership problem — and a club — instead.
- The former chapter room is the obvious clubhouse, once it is cleaned.

## Beat 06.4 — Cleanup tasks

A short task list, visible as a diegetic checklist or a phone note:

1. Clear trash and busted furniture from the main hall.
2. Sweep / mop the sticky floor.
3. Restore power to half the lights (breaker in Utility).
4. Water and shower — already done if the bonus tier is ShowerNightOne or better; otherwise a night-2 task.
5. Make the sleeping alcove livable (mattress, lamp).
6. Unlock and clear the chapter room (needed to found the frat).
7. Place bonus items: magazine lockbox, gecko egg lockbox, or the pet gecko, depending on the prologue score.

Tasks can be done in any order except 6 depending on 1–3 as the designer prefers. They open after Section 11, and can be interrupted and resumed during free roam.

## Greybox layout

Overall footprint: **13.5 m east–west × 10.5 m north–south**. Typical ceiling **2.13 m**, dropping to **1.93 m** under the beam across the main room (frat house joists above). No columns. Unreal units: 1 m = 100 uu. Origins are the southwest corner of each zone. Two leftover strips from the diagram are listed so the greybox tiles without gaps.

### Zones (meters)

| Zone | Size (E–W × N–S) | Origin (SW corner, m) | Notes |
|------|------------------|-----------------------|-------|
| Stairwell / side-yard entrance | 1.1 × 3.0 | (0.0, 7.5) | Official door; locked for Jules until after 11, used by the Charter in 11 |
| Inside stair (to the frat) | 1.1 × 1.4 | (0.0, 6.1) | Locked from Jules's side; later entrance and sound |
| West hall | 1.1 × 3.6 | (0.0, 2.5) | Leftover strip between the bedroom and the inside stair |
| Utility / water / breaker | 3.0 × 3.0 | (1.1, 7.5) | Water cutscene; night-1 shower flag; furnace and sump |
| Bathroom / shower | 2.4 × 2.0 | (4.1, 8.5) | Works night 1 only with the bonus |
| Kitchenette | 3.0 × 2.0 | (6.5, 8.5) | Sink may share the water flag; leak from the frat bathroom above |
| North hall | 5.4 × 1.0 | (4.1, 7.5) | Leftover 1 m strip under the bath and kitchenette |
| Former chapter room | 4.0 × 4.0 | (9.5, 6.5) | Coal chute drop; cleanup + later frat hook |
| Main hall / common (the dump) | 8.4 × 5.0 | (1.1, 2.5) | Reveal space and fight-club ring; beam at 1.93 m (duck) |
| Sleeping alcove / bedroom | 4.0 × 2.5 | (0.0, 0.0) | Mattress, lamp; egress window on the south wall; save bed |
| Rig corner / storage | 5.5 × 2.5 | (4.0, 0.0) | Magazine, egg, or empty lockbox |
| Gym corner / workshop | 4.0 × 6.5 | (9.5, 0.0) | Later a place for Ski's board if Jules keeps it |

### ASCII plan (1 cell ≈ 1 m, south at the bottom)

```
      W                                              E
      0   1.1     4.1     6.5      9.5              13.5
N10.5 +------+---------+--------+--------+----------------+
      | OUT  | UTILITY |  BATH  | KITCH. |                |
      | STAIR| 3.0x3.0 | 2.4x2.0| 3.0x2.0|  CHAPTER ROOM  |
   8.5 | 1.1  | furnace |        | (leak  |  4.0 x 4.0     |
      | x3.0 | /sump   +--------+--------+  (coal chute   |
   7.5 |      +---------+- north hall 1m -+   at NE)      |
      | IN   |                           |                |
   6.5 | STAIR|   MAIN HALL / COMMON     +----------------+
   6.1 +------+   (the dump) 8.4 x 5.0   |                |
      | west |   beam 1.93 m (duck)      |  WORKSHOP /    |
      | hall |                           |  GYM CORNER    |
      | 1.1  |                           |  4.0 x 6.5     |
   2.5 +------+-------------+------------+  (board can    |
      | BEDROOM / ALCOVE    | RIG +      |   live here)   |
      | 4.0 x 2.5           | STORAGE    |                |
      | (mattress, lamp,    | 5.5 x 2.5  |                |
  S 0 |  egress window)     | (lockbox)  |                |
      +---------------------+------------+----------------+
```

### Mermaid relationships

```mermaid
flowchart LR
  Alley[Side-yard stair] --> Stair[Outside stair 1.1x3]
  Stair --> Hall[Main hall 8.4x5]
  Frat[Frat interior] --> InStair[Inside stair 1.1x1.4]
  InStair --> Hall
  Stair --> Utility[Utility 3x3]
  Utility --> Bath[Bath / shower 2.4x2]
  Hall --> Sleep[Bedroom 4x2.5]
  Hall --> Kitchen[Kitchenette 3x2]
  Hall --> Rig[Rig / storage 5.5x2.5]
  Hall --> Work[Workshop 4x6.5]
  Hall --> Chapter[Chapter room 4x4]
```

Greybox in-engine with Modeling Mode boxes or simple BSP-style meshes, then dress with the asset list in [07_Cutscenes_and_Assets.md](07_Cutscenes_and_Assets.md).


## Coal chute addendum (Section 09)

| Zone | Size | Notes |
|------|------|-------|
| Frat house side-yard pad | ~12 × 8 m, beside the east basement (chapter room) | Fence on all sides; no lethal fall |
| Old coal chute door | 1.2 × 1.2 m | Slides down into the chapter room, then a short drop onto the floor |
| Smoke corner | 3 × 3 m at the far end of the pad | Starting post for the scruffy gang |

The side yard is reached by an authored route around the frat house (dumpster or pipe, ledge, fence vault). It is the **playable Chapter 1 entrance**.

## Acceptance tests

- [ ] The basement plays in under a 13.5 × 10.5 m footprint; doorways are 0.9–1.0 m wide and 2.0 m high so 150–205 cm characters fit (taller characters duck the 1.93 m beam).
- [ ] The main hall reads as larger than a standard dorm the moment the camera enters.
- [ ] The playable Chapter 1 entrance is the coal chute. The side-yard stair exists but does not open for Jules before the reveal.
- [ ] The frat hook is available after the chief reveal, with Amari, Holland, and Ski as plausible first members.
- [ ] Bonus items appear in the correct nook for the prologue tier, and do not appear when the tier does not grant them.
- [ ] Cleanup tasks can be interrupted and resumed after Section 11.
