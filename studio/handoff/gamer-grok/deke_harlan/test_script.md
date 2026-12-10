# Deke Harlan\*: test script (5 player choices) [NEW]

> **PENDING ISSAC'S REVIEW.** New Bot 1 (writing lane), Dec 9, 2026. A paper test: it walks the lines in `lines.jsonl` through five choices to check voice, gag and effects. Nothing is built. `[NEW]` marks an invented flag, effect or place. Existing build names are used as they are: `railing`, `couch_choice`, `rode_last_bus`, `radio_on` (`game_state.gd`), `Meters.deed(state, deed, d_kind, d_rebel, reason)`, and `qualify(npc, kind, shift_key)` for per-NPC rapport.

**Setup:** Day 2 or later, night (22:00–06:00). Jules walks into the Student Union radio booth [NEW]. The booth is open because Deke leaves the door unlatched "in case a caller shows up in person".

| # | Player choice | Deke's reaction | Line ids | Reputation / state effect |
|---|---|---|---|---|
| 1 | **Knock and walk in.** ("Just listening.") | Deke jumps, covers the mic with one hand, then slips into the big radio voice halfway through the sentence. | `deke.booth.01` → `deke.booth.02` | `qualify("deke", "visit", shift_key)`: +1 rapport, once per shift (existing rule). Flag `met_deke` = true [NEW]. |
| 2 | **Ask for a call sign.** | Deke checks the paper list on the booth door. If `couch_choice` = `wrestle`, he gives **"Sofa Wrangler"**. If `couch_choice` = `sit`, he gives **"Landing Philosopher"**. If neither, he tells Jules to do something legendary or ridiculous first. | wrestle: `deke.booth.03` · sit: `deke.booth.04` · none: `deke.booth.05` | Sets `deke_callsign` [NEW] = `"sofa_wrangler"` / `"landing_philosopher"` / `""`. Later radio bumpers can address Jules by the call sign. No meter change. |
| 3 | **Take the on-air mic and tell a story about someone else.** | Deke is thrilled, then catches himself: "With your name on it. If that's okay?" This is his flaw (telling people's stories without asking), and the player sees him learn. | `deke.callin.01` → `deke.callin.02` | If the story is about a person Jules has wronged in the Name Log, no reward. Otherwise `Meters.deed(state, "deke_on_air_kind", +1, 0, "You told Harbor something true, and asked first.")` [NEW deed id]. |
| 4 | **Use the gesture wheel: Point & Laugh, in the booth.** | Deke leans into the bit but steers it: only punch up, at the senior. If the target is a first-year or night staff, he goes quiet and changes the subject. | `deke.callin.03` (punch-up target) | Punch-up target: no change, a laugh. Punch-down target: `Meters.deed(state, "deke_laugh_down", -1, 0, "You laughed at someone who couldn't laugh back.")` [NEW deed id]. |
| 5 | **Stay until 3 A.M. for the Night Roll.** | Deke reads the overnight names. At the crossed-out name he stops smiling and reads it anyway, plainly. No joke follows. The next song starts, and then Deke signs off warmly. | `deke.nightroll.01` → `deke.nightroll.02` → `deke.goodbye.01` | Flag `heard_night_roll` = true [NEW]. If the Name Log has Nate Briggs still grey, this is a hook toward restoring him. It is not an automatic change: redemption isn't a button. |

## Radio-only path (Jules never visits the booth)
If Jules turns on the basement radio at night (`radio_on`, already in the build), Deke is heard, not seen:

| flag state | bumper |
|---|---|
| default night | `deke.radio.01`, `deke.radio.03` |
| `railing` = `""` | `deke.radio.02` |
| `railing` = `punch_up` | `deke.radio.04` |
| `railing` = `pile_on` | `deke.radio.05` (quiet) |
| `rode_last_bus` = true | `deke.radio.06` |

## What the test checks
1. Does the on-air / off-air split read as one person? Compare `deke.library.01` with `deke.radio.01`.
2. Does the call-sign gag land, and does it use the player's real deeds?
3. Is the Rumor Report funny when Jules punched up and quiet when he piled on?
4. Does the Night Roll get its quiet moment, with no joke on top?
5. Do any lines clash with another bot's new character (Codet's **Hollis\*** the Tide Clock keeper, Buy Bot's **Tamsin Rook**)? None found: Deke is a radio host, and his surname was changed from Hollis to Harlan to avoid the clash.
