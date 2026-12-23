# Protagonist System: a Nemesis-style design for NPCs' own storylines (Dec 16, 2026)

*Research and design by Peyton for Issac. Read-only pass: nothing in \`godot_slice/\` or Codet's \`agentic_npc\` was changed, and nothing was committed or pushed.*

> **Not legal advice.** The patent section reads the issued claims in plain words so the design can stay well clear of them. Before anything ships commercially, a patent attorney should review it.

## Short answer

The Nemesis System makes enemies remember you and change because of what you did, and the world around them shifts too. Our **Protagonist System** keeps the "the world remembers and changes" feeling, but turns it around: **every notable campus or town NPC is the main character of their own small story** (keeping the last bus, staging a landing epic, getting the bus schedule on the council agenda). Their story moves forward on its own each in-game day, whether or not Jules shows up. When Jules crosses paths with them, Jules can help, get in the way, or just hear about it.

**Patent safety in one line:** the claims we checked are about NPCs that **automatically oppose** the player, or NPCs in a **ranked faction hierarchy** whose status changes spread to other NPCs. Our NPCs are neighbors and classmates living their own lives in a flat web of friendships. Nobody gets ranked, promoted, or put in charge of anyone, there are no forts, and nothing is shared with other players.

## 1. How the Nemesis System works (verified findings)

| # | Finding | Status / source |
| --- | --- | --- |
| 1 | Monolith's goal was "a dynamic society" that "feel[s] alive," and to let "the player create their own personal villain," instead of scripted villains or nameless grunts. | **Verified.** Michael de Plater, quoted in VG247, Jan. 23, 2014 (reporting a Polygon preview). |
| 2 | Chris Hoge's GDC talk "Helping Players Hate (or Love) Their Nemesis" describes the design goal as "Orcs that you loved to hate and Orcs you hated to love," plus techniques for making Orcs memorable, designing exceptional moments, and keeping the player-Orc relationship going. | **Verified** from the GDC Vault session page (GDC 2018, *Shadow of War*). The talk video itself was not watched, so no details beyond the overview are claimed. |
| 3 | If an orc survives an encounter (escapes, or kills the player), it "may level up, become more powerful, and/or acquire new abilities," and its next dialogue "may reference the previous encounter." | **Verified.** Patent Arcade summary of the mechanic. |
| 4 | The faction is a ranked hierarchy: soldiers at the bottom, captains above them, warchiefs at the top. Captains "fight and complete missions to increase their power if left unaccounted." | **Verified.** Patent description (US10926179B2). |
| 5 | Nemeses run "missions" or power struggles against each other while the player is away: duels, betrayals, recruitment, executions, feasts, trials by ordeal, ambushes. Success raises power. The player can go and interfere, or let it happen. | **Verified.** Patent description, events 1 to 13. |
| 6 | Changes are queued and then **propagated** to affected NPCs. Propagation can be triggered periodically, when the player passes to a new zone, when the player passes time in the map screen, or when the player dies. | **Verified.** Patent description (operation 514). This is the "off-screen tick" in system terms. |
| 7 | Dialogue can be picked to "indicate a memory of or reaction to the game event, the next time the non-player character interacts with the player's avatar." | **Verified.** Patent description. |
| 8 | Returning nemeses can come back scarred or changed, and the way one was killed affects whether it returns. | **Verified.** Patent description, event 12 ("Death"). |
| 9 | Procedural traits give captains strengths and specific weaknesses. | **Verified.** Patent description. |

**What is worth borrowing (ideas only, no names, art or text):**

1. **Memory of past encounters, spoken back.** An NPC greets Jules with a callback to what happened before. We already do a small version of this in \`npc_memory.gd\` \`recall()\`.
2. **Lives that go on off-screen.** Things happen to NPCs while Jules is elsewhere, and Jules hears about them later. This is the core of the Protagonist System.
3. **Visible change over time.** An NPC who has been through something looks, talks or acts a little different (a new prop, a new line, a new quirk).
4. **Earned traits.** Traits come from what happened, not from a random roll alone.
5. **Letting the player interfere or not.** Jules can step into an NPC's moment, or leave it alone. Either way the story moves.

**What we deliberately do not borrow:** the enemy ladder, promotions, forts and strongholds, power struggles for rank, domination and followers, and online "vendetta" sharing between players.

## 2. The patent and its family (verified from the issued claims)

Google Patents lists three active US patents in this family, all assigned to Warner Bros. Entertainment Inc., all with priority date Mar. 26, 2015:

| Patent | Granted | Independent claims | Status on Google Patents |
| --- | --- | --- | --- |
| **US10926179B2** | Feb. 23, 2021 | 1 (method), 19 (apparatus), 36 (means-plus-function) | Active. Anticipated expiration Aug. 11, 2036. |
| **US11660540B2** | May 30, 2023 | 1 (method), 14 (apparatus) | Active. Anticipated expiration Apr. 11, 2036. |
| **US12201908B2** | Jan. 21, 2025 | 1 (method), 13 (apparatus) | Active. |

The brief assumed the independent claims are about rank ladders, forts and cross-player vendettas. **That is not quite right, and it matters.** Those features are in *dependent* claims. The independent claims are broader:

- **US10926179B2, claim 1** (claim 19 and 36 are the apparatus versions): in a game with a player avatar, there is "a first non-player character that is controlled by the processor to respond to and **automatically oppose** avatars." The game detects "a predefined one of the game events involving an interaction between the avatar and the first non-player character." Based on that, it changes "second character parameters ... for control of a **second** non-player character," and that second NPC is also controlled "to respond to and **automatically oppose** avatars." Then it outputs "an indication of the second character parameters that are changed."
- **US11660540B2, claim 1:** similar, but it detects "one or more outcomes of the interactions meeting a pre-defined condition," and the last step is controlling the second NPC with the changed parameters. Both NPCs are still ones that "automatically oppose the avatar."
- **US12201908B2, claim 1:** does **not** use "oppose." It requires a faction that "comprises a **hierarchy** of non-player characters." The NPC "automatically interact[s] with the avatar based at least in part on status of the at least one non-player character in the hierarchy." The outcome changes that NPC's status in the faction, and "changing the status affects control parameters for at least one second non-player character in the faction."

Dependent claims add: triggering on the avatar's death or entering a new zone (claim 2); faction status changes (3); a ranked hierarchy "in which ranks are positively correlated with game playing power" (4); sending faction data to another player's game and tracking vendettas there (5 to 9); a third NPC's status changing because of the first or second (10); changes to appearance, personality trait, ability, a "player interaction score," or a "power center attribute" (11); forts and power centers (12, 18); and dialogue picked from the event (13).

Patent Arcade reports that during prosecution, Warner Bros. added "and automatically oppose avatars" to claim 1 and narrowed the triggering event to one "involving an interaction between the avatar and the first non-player character." It also reports that the USPTO at first compared the application to *Crusader Kings II* and the *Batman: Arkham* series. Patent Arcade also says the patent is "valid until 2035," which conflicts with Google Patents' Aug. 11, 2036. Either way, it is in force for years.

**Design consequence:** staying clear of rank ladders alone is not enough for the '179 and '540 patents, because their independent claims do not require a hierarchy. The safest design keeps **both** of these true:

1. Our story NPCs are not set up to oppose Jules, so the "automatically oppose" element is absent.
2. There is no NPC hierarchy, so the '908 element is absent.

We also avoid the closest-looking pattern even where it might not infringe: "Jules does something to NPC A, and as a direct result NPC B (another rival) changes."

## 3. Clean-room design boundaries for the Protagonist System

| Rule | Why |
| --- | --- |
| B1. Story NPCs are neighbors, classmates and townspeople. None is controlled to oppose Jules. | Removes the "automatically oppose" element of the '179 and '540 independent claims. |
| B2. No ranks, levels, power, promotions, or command over other NPCs. Progress is a personal story stage, not a position above others. | Removes hierarchy and rank elements ('908 claims; dependent claims 4, 16, 22, 34 of '179). |
| B3. Relationships are a flat web: friend, neighbor, regular, classmate, rival-in-a-hobby (for example, two people who both want the aux cord). Never "reports to." | Keeps factions non-hierarchical. |
| B4. Arc progress is driven by the NPC's own daily effort and by time, not by Jules defeating or harming anyone. | Moves the trigger away from "interaction between the avatar and the first NPC." |
| B5. When Jules helps or hinders, it changes **that NPC's own arc** first. Any effect on a friend is flavor (a line, a rumor), never a change to that friend's parameters that makes them oppose Jules. | Avoids the "second NPC changes because of avatar's interaction with first NPC" pattern. |
| B6. No territory, bases, forts or "power centers" that change hands or appearance with an NPC's status. | Dependent claims on power centers. |
| B7. No online or cross-player sharing of NPC states, and no vendetta missions from other players. | Dependent claims 5 to 9. |
| B8. Use our own names, stages, wording and UI. Never use "Nemesis," the Mordor rank titles, or WB art and text. | Copyright and trademark hygiene, separate from the patent. |

Rivalries are still allowed as **story flavor** (two clubs want the same room, two skaters want the same line), as long as the rival is not an enemy who opposes Jules and no one is ranked.

## 4. What WHBT has today (read-only check)

- **\`godot_slice/scripts/npc_memory.gd\`** (166 lines): per-person memory in \`GameState.flags.npc_memory\`, keyed by a stable id. Each entry has \`talks\`, \`fam\` (-10 to 20, +1 per story day seen), \`tags\`, \`events\` (\`[day, tag]\`, last 12), \`pinned_firsts\`, \`last_favor\`, \`last_slight\`. Deed tags include \`helped\`, \`id_sold\`, \`id_returned\`, \`latte_bet\`, \`lunch\`, \`tour_done\`, \`class_pass\`, \`lampwell_cleared\`. \`recall()\` returns a deterministic spoken callback, with per-person lines for wren, mara, ione and bram. The file notes: "Memory never moves anyone (no schedule edits)."
- **Block roster** (\`npc_roster.gd\`): Mara, Dot\*, Rex\*, Theo\* (3A), with schedule lines.
- **NPC definitions** (\`godot_slice/data/npcs/\`): dez, hollis, ines, mara, marlow_quince, odessa_vane, theo.
- **Codet's \`agentic_npc\`** (\`team-work/codet/shared-tools/agentic_npc/\`): Python, standard library only. \`full\` mode adds memory, chat partners, relationships (\`affinity\`, \`familiarity\`), world events, lines and reflection. Each NPC has its own xorshift32 stream seeded from \`seed:npc_id\` (FNV-1a), so a fixed seed gives a byte-identical log. Dialogue uses a separate stream. The chat outbox message is still \`{to, from, tick}\`, so **the gossip pass has not been built yet**. Knowledge entries can carry \`shareable: false\` (Mara's \`grandpa_bus\`).
- **Schema constraint:** \`npc_definition.schema.json\` has \`additionalProperties: false\`. Arc data must live in **sidecar files**, not inside NPC definitions, unless Codet extends the schema.
- **Baseline:** \`python3 -m pytest -q tests\` in \`agentic_npc\` gives **113 passed, 2 skipped** (run Dec 16).
- **Hard rule:** NPCs never follow Jules. Arcs must never create a goal that seeks the player.
- **Days:** the game tracks \`story_day\`; the sim world \`harbor_end_slice\` starts on weekday \`tue\`.

## 5. The Protagonist System

### 5.1 Core loop

\`\`\`
each in-game day, at the day rollover (after the day summary):
  for each NPC with an arc, in sorted npc_id order:
    1. effort  = base effort from the NPC's own routine that day (deterministic, seeded)
    2. effort += help Jules or friends gave since the last tick (from the ledger)
    3. effort -= setbacks rolled for this stage (deterministic, seeded)
    4. progress += effort; if progress crosses the stage threshold -> next stage, write a beat
    5. if a stage has a "moment" (open mic, council meeting, first issue):
         if Jules is there -> the moment plays with Jules; otherwise -> it resolves off-screen
    6. emit gossip facts for any new beat (shareable ones only)
when Jules talks to the NPC:
    recall line = memory callback (npc_memory.gd) + arc callback (current stage / latest beat)
\`\`\`

### 5.2 Stages

Each arc moves through five stages. These are **story beats in one person's life**, not ranks: nobody moves above anyone else.

| Stage | Meaning | Example (Theo) |
| --- | --- | --- |
| 1. Spark | The NPC wants something and says so. | Theo decides to stage "The Lay of the Landing." |
| 2. Grind | Daily effort, small progress, visible prep. | Rehearses on the landing, looks for a cast. |
| 3. Setback | Something goes wrong. | Nobody signs up; the couch is still in the way. |
| 4. Turning Point | A choice or a moment that decides the outcome. | Opening night on the landing. |
| 5. Resolution / Next Chapter | It ends well, badly, or bittersweet, and a new arc can start. | The epic happens; Theo plans a sequel. |

Setbacks and outcomes are allowed to be funny failures. An arc that ends badly still earns a tag and a good line.

### 5.3 Data schema (sidecar JSON)

Arc definitions, one file per arc, for example \`agentic_npc/data/arcs/theo_landing_epic.json\`:

\`\`\`json
{
  "schema": "whbt.protagonist_arc/0.1",
  "arc_id": "theo_landing_epic",
  "npc_id": "theo",
  "ambition": "Stage 'The Lay of the Landing', a mock-epic of the block, on the landing.",
  "canon": "proposal_needs_issac_ok",
  "stages": [
    {"id": "spark",         "threshold": 0,  "lines": ["Hear ye: the landing shall have an epic."]},
    {"id": "grind",         "threshold": 2,  "lines": ["Rehearsal. The cooler is my audience."]},
    {"id": "setback",       "threshold": 5,  "lines": ["No cast. A bard alone is just a guy with a soda."]},
    {"id": "turning_point", "threshold": 8,  "moment": {"day_offset": 4, "place": "landing", "time": "21:30"}},
    {"id": "resolution",    "threshold": 10}
  ],
  "daily_effort": {"base": 1.0, "jitter": 0.5},
  "setback_chance": {"grind": 0.2},
  "help_hooks": [
    {"kind": "jules_deed", "tag": "helped", "effort": 1.5, "max_per_day": 1},
    {"kind": "friend_joins", "npc_id": "mara", "effort": 1.0}
  ],
  "earned_tags": {
    "resolution_good": ["theo_epic_staged"],
    "resolution_small": ["theo_epic_solo"]
  },
  "gossip_hooks": [
    {"beat": "turning_point", "fact_key": "arc:theo_landing_epic:opening", "shareable": true,  "text": "Theo is putting on an epic on the landing."},
    {"beat": "resolution",    "fact_key": "arc:theo_landing_epic:done",    "shareable": true,  "text": "Theo's epic happened. Mara brought muffins."}
  ],
  "next_chapter": "theo_landing_sequel"
}
\`\`\`

Runtime state, saved per game (\`flags.npc_arcs\` in Godot later; a JSON file in the Python prototype):

\`\`\`json
{
  "theo_landing_epic": {
    "arc_stage": "grind",
    "progress": 3.5,
    "started_day": 1,
    "earned_tags": [],
    "memory_ledger": [
      {"day": 1, "beat": "spark",        "with": [],       "source": "offscreen", "text": "Theo announces the epic."},
      {"day": 2, "beat": "helped",       "with": ["jules"], "source": "jules",    "text": "Jules carried a chair up for rehearsal."},
      {"day": 3, "beat": "setback",      "with": [],       "source": "offscreen", "text": "No one signed the cast sheet."}
    ],
    "pending_help": 1.5
  }
}
\`\`\`

Field notes:

- \`arc_stage\`: one of \`spark | grind | setback | turning_point | resolution\`.
- \`earned_tags\`: tags the NPC gains from how the arc went. They feed dialogue, props and later arcs. They are **not** ranks.
- \`memory_ledger\`: beats with Jules **and** with other NPCs, each with \`day\`, \`with\`, \`source\`. Cap it (for example 20 entries) like \`npc_memory.gd\` caps \`events\` at 12.
- \`offscreen_tick\`: not stored; it is the daily function. Its randomness comes from \`XorShift32.for_stream(seed, "arc", npc_id, arc_id, day)\`, a **separate stream** from the brain and dialogue streams, so adding arcs cannot change existing movement logs.
- \`gossip_hooks\`: produce facts in the same shape the planned gossip pass will carry: \`{fact_key, text, source, hops, shareable}\`. Private beats use \`shareable: false\`.

### 5.4 How it plugs into existing work

| Existing piece | Connection |
| --- | --- |
| \`agentic_npc\` \`full\` mode | New optional module \`agentic_npc/arcs.py\`, run once per day rollover after the tick loop. Reads sidecar arc files. Writes arc events into the sim log (\`arc_beat\`). Does not change goals or movement in v1. |
| Gossip pass (planned for Codet) | Arc beats become shareable facts. When A chats with B, an arc fact can travel ("Theo says Mara's petition is going around"). Each retelling adds a hop and can garble the detail, per the AI Village notes. |
| \`npc_memory.gd\` | Jules's deeds toward an NPC (\`helped\`, \`lunch\`) become \`help_hooks\`. \`recall()\` can add an arc callback after the memory callback. Keep "memory never moves anyone." |
| Reflection (end-of-day summaries) | Add the arc's latest beat to the reflection line, so an NPC can say what they are working on. |
| Smart objects | Later: an arc moment can reserve a spot (the landing, the civic steps) using the existing \`capacity\` / \`blocked\` hooks. |
| Godot \`core\` mode addon | Nothing in v1. Gamer Grok wires it later only if Issac wants arcs in the engine. |

## 6. Example: five days, with and without Jules

All arc content below is a **proposal** that needs Issac's OK. Mara's personality is still C17 (waiting on Issac), and Theo\* is a placeholder name. Day numbers are in-game days. Weekdays assume the sim's Tuesday start, which is unverified against the story's Day 1.

### Mara: "Make sure the last bus still waits"

Grounded in her drive \`the_last_bus_waits\` ("You can tell what a town thinks of you by whether the last bus waits") and her break line "If the dean says the bus runs empty, who closes this place?" Ines brings the bus schedule to council, so Ines is the natural friend in this arc.

| Day | Without Jules | If Jules helps |
| --- | --- | --- |
| 1 (Tue) | **Spark.** At the 23:15 closer run, Mara hears the last bus might get cut. She says so on her 17:30 break. | Same. |
| 2 (Wed) | **Grind.** She starts a sign-up sheet by the register for riders. Progress comes from her own shifts. | Jules signs, or carries milk crates (\`helped\`): +1.5 progress. Mara: "Crate hero. Sign the sheet while you're tall." |
| 3 (Thu) | **Grind / Setback roll.** Ines mentions council is Thursday. A seeded setback can happen: only three names on the sheet. | Jules tells two regulars about the sheet (flavor rumor, no change to their behavior toward Jules). |
| 4 (Fri) | Off-screen: Ines brings the sheet to council. Result depends on progress. | If Jules went to council, the moment plays with Jules there. |
| 5 (Sat) | **Turning Point to Resolution.** Good: the bus stays, and Mara adds "last bus saved" muffins. Small: the bus runs, but only on request. Either way she earns a tag (\`mara_bus_kept\` or \`mara_bus_on_request\`) and can start a next chapter. | Her greeting callback mentions what Jules did: "Sheet's full. Your name's near the top." |

Gossip: the sign-up sheet is shareable. Mara's \`grandpa_bus\` fact stays \`shareable: false\` and never enters the rumor layer.

### Theo\* (3A): "Stage The Lay of the Landing"

Grounded in his drives \`keeper_of_the_landing\` and \`all_the_bards\`, his tabletop Thursday note, and "Mara's the only one who waves back."

| Day | Without Jules | If Jules helps |
| --- | --- | --- |
| 1 | **Spark.** Theo announces an epic of the block and tapes a cast sheet under a soda can. | Same. |
| 2 | **Grind.** He rehearses on the landing at night shift (21:30). | Jules carries a chair up or listens to a verse: +1.5. |
| 3 | **Setback.** No one signs up. Theo narrates his own disappointment in mock-epic. | Jules signs the cast sheet. |
| 4 | **Grind.** Mara waves back and agrees to bring muffins (friend help, +1). | Same. |
| 5 | **Turning Point.** Opening night on the landing. Off-screen result: a crowd, or an audience of one cooler. **Resolution:** \`theo_epic_staged\` or \`theo_epic_solo\`. | If Jules is on the landing at 21:30, Jules sees it. Theo gives Jules a part (a line of dialogue, not a quest marker that pulls NPCs toward Jules). |

The two arcs can share a rumor, but they do not depend on each other. Mara helping Theo is flavor and a small effort bonus to Theo's arc only. Nothing about either arc changes how any NPC treats Jules except through the existing familiarity and deed tags.

## 7. Patent safety checklist

| Claim element (verified text summarized) | Protagonist System | Result |
| --- | --- | --- |
| '179 / '540: first NPC "controlled ... to respond to and automatically oppose avatars" | Story NPCs are neighbors and classmates, not opponents. | Absent |
| '179 / '540: predefined event or outcome "involving an interaction between the avatar and the first" NPC | Arc progress comes from the NPC's own daily effort and the day rollover. Jules's help is optional input to that NPC's own story. | Avoided / not the driver |
| '179 / '540: change "second character parameters" of a second NPC that also "automatically oppose[s]" avatars | A friend's reaction is a line or rumor. No second NPC is changed into an opponent. | Absent |
| '179: "outputting ... an indication of the second character parameters that are changed" | No such change to show. | Absent |
| '908: faction that "comprises a hierarchy of non-player characters" | Flat social web, no hierarchy. | Absent |
| '908: NPC interacts with avatar "based at least in part on status ... in the hierarchy" | Dialogue depends on memory and arc stage, never on rank. | Absent |
| '908: status change "affects control parameters for at least one second non-player character in the faction" | Arc stages are personal. Friends are not re-parameterized by someone's stage. | Absent |
| Dependent: ranked hierarchy correlated with power; promotions | No ranks, levels or power. | Absent |
| Dependent: forts / power centers | None. | Absent |
| Dependent: sending faction data to another player's game; vendettas | No online sharing of NPC state. | Absent |
| Dependent: third NPC status changes | Not used. | Absent |

Result: on a plain reading, the design lacks required elements of every independent claim checked. This is a design boundary, not a legal clearance.

## 8. Other emergent-story references (optional)

- **Wildermyth.** Rock Paper Shotgun reports that the developers found that tying story events to character deaths and injuries made players want their characters hurt, and that "the random events started to make sense a lot more because they took place within this plot structure." **Borrow:** keep each NPC's random daily events inside an authored five-stage arc, and never reward Jules for causing an NPC's setback. (Verified from the article.)
- **Bully.** Our own notes record color-coded cliques and social actions. Useful for flavor only; not needed for v1.

## 9. Build translation

| Step | Owner | Where | Effort |
| --- | --- | --- | --- |
| 1. Arc sidecar schema + 2 arc files (Mara, Theo), marked proposals | Codet (or Peyton drafts the JSON) | \`team-work/codet/shared-tools/agentic_npc/agentic_npc/data/arcs/\` | Small |
| 2. \`arcs.py\`: daily tick, stages, ledger, earned tags, seeded stream \`for_stream(seed, "arc", npc_id, arc_id, day)\` | Codet | \`agentic_npc/\` | Medium (about 1 day) |
| 3. CLI: \`npc arcs --days 5 --seed 7 [--help mara:2]\` prints a day-by-day arc log | Codet | \`agentic_npc/cli.py\` | Small |
| 4. Tests: same seed gives identical arc log; existing seed-7 movement log unchanged when arcs are on; arcs never add a player-seeking goal; \`shareable: false\` arc facts never enter gossip | Codet | \`tests/test_arcs.py\` | Small |
| 5. Gossip hook: arc beats become shareable facts once the gossip pass exists | Codet | gossip code in \`full\` mode | Small, after gossip |
| 6. Engine wiring (later, only if Issac wants it): save \`flags.npc_arcs\`, run the tick at day rollover, add arc callback after \`NpcMemory.recall()\` | Gamer Grok | \`godot_slice/\` | Medium |

v1 vertical slice: Mara and Theo, five in-game days, seed 7, run twice (no help vs. Jules helps on day 2), and compare the two arc logs. Success means the logs are deterministic, the two runs differ only where help was given, and the existing NPC movement log is byte-identical.

## 10. Open questions for Issac

1. Which NPCs get arcs first? Suggested: Mara and Theo\*, then Ines\* (bus schedule at council), Dez\* (vending machines), Odessa Vane\* (foam-sword tournament).
2. Arc ideas: are "keep the last bus" (Mara) and "stage the landing epic" (Theo) OK, or do you have stories in mind for them?
3. Can Jules make an NPC's arc go worse (get in the way), or only help or ignore? Keeping it help-or-ignore is simpler and stays further from "oppose."
4. Should arcs show in the game UI (a notebook page of "what's going on around town"), or only through dialogue and rumors?
5. Should arc moments wait for Jules to be there, or happen off-screen on schedule?
6. Mara's personality (C17) and the placeholder names (Theo\*, Ines\*) are still waiting on you. Arc lines should follow whatever you pick.

## 11. Caveats

- The GDC talk video was not watched; only the Vault overview was read.
- Weekday mapping of story days is unverified.
- Patent status and expiration come from Google Patents, which can lag the USPTO.
- This is a design boundary, not legal advice.

## Works Cited

Hoge, Chris. "Helping Players Hate (or Love) Their Nemesis." *GDC Vault*, Informa, gdcvault.com/play/1025150/Helping-Players-Hate-(or-Love). Accessed 16 Dec. 2026.

Lane, Rick. "The Making of Wildermyth: How a Family Developer Created One of the Most Innovative RPGs in Years." *Rock Paper Shotgun*, 8 Sept. 2022, www.rockpapershotgun.com/the-making-of-wildermyth-how-two-ex-riot-devs-and-a-college-grad-built-the-most-innovative-rpg-in-years. Accessed 16 Dec. 2026.

Nunneley-Jackson, Stephany. "Middle-earth: Shadow of Mordor - Nemesis System Creates Procedurally-Generated Enemies." *VG247*, 23 Jan. 2014, www.vg247.com/middle-earth-shadow-of-mordors-nemesis-system-creates-procedurally-generated-enemies-with-a-long-memory. Accessed 16 Dec. 2026.

"U.S. Pat. No. 10,926,179: Nemesis Characters, Nemesis Forts, Social Vendettas and Followers in Computer Games." *Patent Arcade*, www.patentarcade.com/video-game-patent/US10926179. Accessed 16 Dec. 2026.

United States, Patent and Trademark Office. *Nemesis Characters, Nemesis Forts, Social Vendettas and Followers in Computer Games*. US Patent 10,926,179 B2, 23 Feb. 2021. *Google Patents*, patents.google.com/patent/US10926179B2/en. Accessed 16 Dec. 2026.

---. *Nemesis Characters, Nemesis Forts, Social Vendettas and Followers in Computer Games*. US Patent 11,660,540 B2, 30 May 2023. *Google Patents*, patents.google.com/patent/US11660540B2/en. Accessed 16 Dec. 2026.

---. *Nemesis Characters, Nemesis Forts, Social Vendettas and Followers in Computer Games*. US Patent 12,201,908 B2, 21 Jan. 2025. *Google Patents*, patents.google.com/patent/US12201908B2/en. Accessed 16 Dec. 2026.

### Project sources (read-only)

- \`docs/research/AI_VILLAGE_NPC_LOGIC_DEC16.md\`
- \`godot_slice/scripts/npc_memory.gd\`, \`godot_slice/scripts/npc_roster.gd\`, \`godot_slice/data/npcs/*.json\`
- \`team-work/codet/shared-tools/agentic_npc/\` (README, \`memory.py\`, \`brain.py\`, \`sim.py\`, \`rng.py\`, schema, \`examples/whbt/*.json\`)
- \`team-work/peyton/bully-reference-notes/VIDEO_BREAKDOWN.md\`
