# 06 · Laundromat Block Barks + Short PC UI Copy

**Status: complete draft (v2, Dec 5, 2026).** Read **section P** (at the bottom) first: it is a playable "day on the block" that shows when each bark pool fires, how flags swap the lines, a suggested walk for Gamer Grok, and an outcome ledger. Sections A–K are the line library and are unchanged. For Issac to review. Nothing here is in the build.

**Remaining open questions (short list; the long list is below):**
1. **Placeholder names:** Dot\*, Rex\*, Theo\*, Gus\*, Ottilie\*, June\*, Rafa\*, Kip\*, and the laundromat name **"Suds & Duds\*"** (new). Issac can trim later.
2. **Two Wrens:** this file uses no Wren lines so it doesn't make the C09 name clash worse.
3. **Gerald vs. Percival:** Theo names the pigeon king Gerald (section B); file 09 has Percival. Keep both for now as a running gag (Theo can be wrong), or pick one later.
4. **Rain routine:** Mara's rain barks fire only when her own schedule already puts her in the laundromat (no-seek rule).


**Tone:** Fable-style town chatter. Everyone has a tiny epic going on, and nobody's in a hurry. Barks are short (under about 12 words when possible) so they fit `main.say()` captions. PG-13.
**Format:** `npc_roster.gd` / `town_roster.gd` use `[minute, spot, line]` per schedule entry, and those lines are already in the build. Everything below is **extra** pool lines, keyed by context, for a future random-bark system. Nothing here changes anyone's schedule. Barks never point an NPC at Jules (Habits guardrail).
**Context keys used:** `rain`, `night` (after 21:00), `morning`, `after:couch_sit`, `after:couch_wrestle`, `after:punch_up`, `after:walk_away`, `after:pile_on`, `after:rode_last_bus`, `after:essay_strong`, `last_bus_gone`.

## Open canon questions and conflicts (read first)

1. **Placeholder names.** Names marked \* are build placeholders: Dot\*, Rex\*, Theo\*, Gus\*, Ottilie\*, June\*, Rafa\*, Kip\*. One more is **[NEW]**: the laundromat's name, **"Suds & Duds\*"**. The build's sign only says LAUNDRY, and the town has "LAUNDRY TOO (Dot's cousin)".
2. **Two Wrens.** `town_roster.gd` has **"Wren\* (first-year)"**. The Arrival chapter's true villain is **Wren Calder** (C09, pending). This file uses no Wren lines so it doesn't make the clash worse. Rename one of them.
3. **Rain routine.** The design doc says Mara eats in the laundromat when it rains. Her rain barks below fire only when her own schedule puts her there.
4. **Darkness guide.** It's a bark file, so it's mostly comedy. Each faction-reaction pool has one quieter line, so consequences show up in ordinary moments. No joke is stacked on top of those lines.

---

## A. Dot\* (laundry attendant, 07:00–21:00)
Existing build lines: "Dryer 4 eats quarters. Don't fight it. It wins." / "Somebody washed a red hoodie with whites again." / "You're the kid upstairs? Keep the couch noise down." / "Folding is meditation. Don't tell anyone."

| context | lines |
|---|---|
| any | "Machine six is haunted. Friendly haunted. It folds the socks." / "Lost and found's mostly single socks. Their partners are out there. Somewhere." / "I've seen things in this laundromat. Glitter. So much glitter." / "Detergent's on the shelf. The good kind's behind the counter. Ask nice." |
| morning | "Early bird gets the dry dryer." / "Coffee's for me. The machines run on quarters and spite." |
| rain | "Rain day. Everybody's here. It's basically a party with lint." / "Mara's in the corner. Let her eat. She earned it." |
| after:couch_sit | "Your couch is on my landing. It's growing on me. Like mold." |
| after:couch_wrestle | "Heard the couch go up. Whole building heard it. Sounded like a war." |
| after:punch_up | "Heard you stood up to that steps kid. Free dryer. Just this once." |
| after:pile_on | "...Use machine six. It's out of order. For you." / *(quiet)* "Pip's mom does her wash here. Thursdays." |
| after:rode_last_bus | "Night owl, huh? The last bus regulars all smell like coffee and fryer oil." |

## B. Theo\* (upstairs, 3A; on the landing at night, wherever his schedule says in the day)
Existing: "Arcade opens at nine. High score or bust." / "Noodle bar lunch special…" / "Soda? I keep a cooler on the landing for emergencies." / "People-watching. Mara's the only one who waves back." / "Night shift on the landing. Best view of the last bus."

| context | lines |
|---|---|
| any | "Today's epic: I found a quarter. Tomorrow: who knows." / "The pigeons on the sign have a king. I've named him Gerald." / "The arcade claw machine owes me nine dollars and a dignity." |
| night | "Here comes the great steel beast. Every night. Never gets old." / "Shh. You can hear the river from up here. And dryer four." |
| last_bus_gone | "She's gone. Till six-ten. Then the cycle begins anew." |
| after:essay_strong | "You saved the beast! The bards will sing of it. I'm the bards." |

## C. Rex\* (jogger, mornings and evenings)
Existing: "Can't talk. Personal best." / "Stretching. Want to race to the bus stop? ...Kidding."

| context | lines |
|---|---|
| any | "Pheidippides ran twenty-six miles. I'm doing three. Respect the three." / "On your left! Also your right! I'm very fast!" / "Can't stop. If I stop, I'll remember my homework." |
| rain | "Rain's just free cardio water." |
| after:punch_up | "Railing guy! Nice hook. Bad footwork. Come run sometime." |

## D. Gus\* (bus driver; at the stop and on the bus)
Existing: "Clipboard tally, every run. The counter? Decorative." / "Last bus leaves Cafe Row 23:45, rain or shine."

| context | lines |
|---|---|
| boarding | "Exact change or a smile. Change preferred." / "Sit anywhere. Not the back left. Back left is mine in spirit." / "Hold on. I take corners like a chariot race." |
| night | "Last run. Nobody's late on my bus. Late people are just early for tomorrow." |
| after:rode_last_bus (2 or more) | "Evening, regular." *(that's all he says. It's high praise.)* |
| after:essay_strong | "Saw the vote." *(taps the clipboard)* "Twenty-two years. Somebody counted." *(quiet; no joke after it)* |
| last_bus_gone (at the depot) | "Bus is asleep. Don't wake her." |

## E. Ottilie\* (retired, porch)
Existing: "Morning! I count the buses from this porch. Tell the dean I said so."

| context | lines |
|---|---|
| any | "In my day this was all video stores. And we liked it." / "I've outlived three deans. I'll outlive this one. I eat a lot of fiber." / "The new sign? Shiny. Like a tooth on a goat." |
| after:essay_strong | "I TOLD them. From this PORCH. Did they listen? They listened to YOU. Fine. Good." |

## F. Rafa\* (Cafe Row regular)
| context | lines |
|---|---|
| any | "Seven across: 'Greek hero, four letters, weak heel.' ...Steve?" / "Night classes, day job. Sleep is a rumor." |
| after:punch_up | "That was very Achilles of you. Minus the heel thing. Hopefully." |
| after:pile_on | "Hm." *(goes back to the crossword)* |

## G. Generic townsfolk (any NPC with no named pool)
| context | lines |
|---|---|
| any | "Is it 'the university' or 'the community college'? I say 'the college.' Safe." / "Bus was on time yesterday. Weird. Suspicious." / "The gulls stole my fries again. They're organized now." / "Get off where the video store used to be. That's how everyone gives directions." |
| rain | "Harbor rain. Comes sideways. Personally." / "Laundromat's the only dry place with free entertainment." |
| night | "Cafe's lights are still on. Mara's closing." / "Last bus soon. Don't miss it. Gus doesn't wait." |
| after:punch_up | "That's the railing guy." / "He's like a knight. A short-notice knight." |
| after:walk_away | *(they don't comment; it isn't notable. That's the point)* |
| after:pile_on | "That's the guy who helped Tanner." / *(conversation stops when he walks by)* / *(quiet)* "My brother's a first-year." |

---

## H. Object text (examine prompts on the block)
| object | text |
|---|---|
| Dryer 4 | "Dryer 4. Eats quarters. Has a sticker: 'I WIN.'" |
| Lost and found box | "37 single socks, a retainer, and a medieval-looking key. Nobody's claimed the key." |
| Tip jar at the cafe | "TIPS → LAST BUS FUND. Current total: some coins and a bus token from 1994." |
| New university sign | "HARBOR STATE UNIVERSITY. Gold leaf. Someone has stuck a COMMUNITY COLLEGE sticker on the back." |
| Couch stamp | "PROPERTY OF HARBOR COMMUNITY COLLEGE. Do not remove. (It won't.)" |
| Bus timetable | Build: "Next bus HH:MM · LAST BUS 23:45 (after that, it's gone)" · alt after it's gone: "The last bus left at 23:45. It's gone. Next bus 06:10." *(build)* |
| Bulletin board | "LOST: MY WILL TO STUDY. Reward: snacks." *(existing prop)* + NEW: "WANTED: Second for chess, any skill level. Must not flip the board. — O." |

---

## I. Short PC UI copy (CampusOS)

Keep it short. Every label is under about 24 characters where possible.

| element | copy |
|---|---|
| Window title | `CampusOS · Jules's PC · SANDBOX` (short form of the build's title) |
| Input placeholder | `type a command (try: help)` *(build)* |
| Prompt | `jules@harbor:~$` *(build)* |
| Help header (NEW) | `What this box can do:` |
| Lab button or tab | `Lab 1 · The Last Bus` |
| Editor label | `last_bus_lab.py — edit, then type submit` *(build)* |
| Workshop editor label | `essay_draft.txt — clock is FIXED, take your time · type done` *(build, shortened)* |
| Workshop closed | `Workshop runs 10:00–11:00. It's HH:MM now.` |
| Workshop done | `Workshop over at 11:00 sharp. Lunch with Mara at 12:00. You've got time.` |
| Saved | `Saved. The Oracle remembers.` |
| Tool unlocked toast | `Tool unlocked: transit log parser` |
| New mail toast | `New message · HarborNet` |
| Empty mail | `No new messages. Even the dean is quiet. Suspicious.` |
| Offline | build text (keep it plain; it gives real fix steps) |
| Close hint | `[Esc] close` |
| Sleep prompt | `Sleep until 07:00? (The game saves.)` *(build)* |
| Sleep done | `Slept until 07:00. Game saved.` *(build)* · alt: `Slept like a hero after a quest. 07:00. Saved.` |
| Get-up hint (hangouts) | `[E] get up (whenever you want)` *(build; keep it. It's the "nobody's rushing you" promise)* |
| Last bus caught | `You caught the LAST BUS. Ride as long as you like.` *(build)* |
| Last bus missed | `The last bus just left. It's gone until 06:10.` *(build)* · alt: `The last bus sails off without you. Next one 06:10.` |
| Mara withdrawn hint (NEW) | `Mara's still working. Just not for you, today.` |

---

## J. Optional addition from file 07 (Izack campaign mining): extra barks and UI strings `[NEW, needs Issac OK]`
Appended only. Hook refs are to `07_izack_campaign_mining.md`. No Mara and no named villain, so **C17 and C09 stay untouched**.

**Theo\* (hook H1, tabletop night)**
| context | lines |
|---|---|
| any | "Tabletop's Thursday. Bring dice. Or hope. Dice are easier." / "In my campaign the dragon owns a laundromat. It's a long story. It's a short dryer." |

**Moss\* (salvage; hook H7, "Another one?")**
| context | lines |
|---|---|
| any | "Another one? Last month it was a toaster. Fine. Bring it in." / "I don't sell things. I introduce things to their next life." |

**Clayborn\* (a busker on the plaza; hook H4)**
| context | lines |
|---|---|
| any | "I'm still learning the second verse. The first one was easy." / "Thank you. I wasn't sure it was good. I'm never sure. That's how you get better." |
| after the player listens a long while | *(quiet)* "Most people don't stay for the second verse." |

**Ines\* (librarian; hook H11, closed stacks)**
- "The closed stacks are closed for a reason. ...I forget the reason. I wrote it down. Somewhere."

**Gus\* (bus driver; hook H10, the 17-minute heartbeat)**
- "That sign by the shelter flickers every seventeen minutes. I clock it. Don't tell the dean."

**Generic bark (any NPC; hook H8, petty titles)**
- "I'm the Petty Duke of this bench. Rank doesn't get smaller than that."

**Short UI strings**
| element | copy |
|---|---|
| Habits title | `Petty Lord of the Landing` (earned after the couch sit) |
| Inventory sulk (hook H5) | `Hoodie: Does not wish to be equipped. Wishes to be understood.` |
| Phone notes page (hook H17) | `To do: improve self. To do: find shovel.` |

---

## K. Optional addition from file 08 (*Six Tongues* mining): busker, wait-costs, raven, Lantern Night `[NEW, needs Issac OK]`
Appended only. Hook refs T5, T6, T12, T15 are to `08_six_tongues_mining.md`. Ambient only: **nobody seeks or follows Jules** (Habits guardrail). No Mara and no named villain (**C17 and C09 untouched**).

**T5: the busker at the bus stop (short, kind, one or two words; he plays an instrument "somewhere between a cello and a theorem")**
- BUSKER: "Bus late. Song early."
- BUSKER *(before rain)*: "Outside." *(He nods at the sky.)*
- BUSKER *(lamp post flickers)*: "Anchor tired." *(He tunes it. It hums.)*

**T6: wait-cost barks (laundromat)**
- DOT\*: "Every place has a wait-cost. This one's mostly lint."
- THEO\*: "The couch cost me forty minutes. The stairs said they'd take the rest."
- *Examine Dryer 4:* A sticker reads "Cost: forty-one minutes of your attention."

**T12: the raven on the sign (bark and examine)**
- *Examine sign:* A raven wearing a gummed paper graduation cap. It has not been asked to leave.
- DOT\*: "She's been there since finals. Nobody asked her to graduate, and nobody asked her to leave."

**T15: Lantern Night (flyer and bark, cozy, end of term)**
- FLYER: "LANTERN NIGHT · Walk the footpaths · Say your name at the gate · Paths update their records"
- RA\* *(bark)*: "It's maintenance with candles. All the good events are."

---

## P. THE PLAYABLE SCRIPT (complete draft) `[NEW, needs Issac OK]` where marked

**How to read this:** this file is not a single cutscene. Section P is a **playable day on the block**: when each pool fires, a suggested walk for Gamer Grok, how flags swap the lines, and an outcome ledger. Existing pools are referenced by **section** (A–K above). New connective examines and a couple of day-structure lines have ids like `lbp_xx`. **Habits guardrail:** barks never point an NPC at Jules, and nobody seeks or follows him. **C17 / C09:** no Mara personality lines in the hook folds; no Wren lines; no named villain.

**When this plays:** always, from Day 1 evening onward, underneath the scripted scenes (files 01–05). The build's scheduled lines in `town_roster.gd` stay as they are. Everything here is **extra** context-keyed pool text for a future random-bark system.

### P0. Beat map (a day on Cafe Row / the laundromat block)

| # | Beat | When | Pools that can fire | Notes |
|---|---|---|---|---|
| 1 | Morning | 07:00–11:00 | A Dot\* morning, C Rex\*, E Ottilie\*, G generic | Dryer 4, porch, jogger |
| 2 | Midday | 11:00–16:00 | A any, F Rafa\*, H examines | After workshop: lunch is file 02, not these barks |
| 3 | Afternoon / railing window | 16:00–22:30 | G after:punch_up / walk_away / pile_on, plus named NPCs | Only after file 03 is resolved |
| 4 | Evening landing | 21:00+ | B Theo\* night, G night, D Gus\* at the stop | Last bus 23:45 |
| 5 | After the last bus | 23:45+ | B `last_bus_gone`, D depot, G night | Theo\*'s lighthouse line |
| 6 | Weather / flags | anytime the context is true | `rain`, `after:couch_*`, `after:rode_last_bus`, `after:essay_strong` | One quieter line per faction-reaction pool, no joke on top |

### P1. A suggested walk (for Gamer Grok to test, about 8–10 minutes of play)

Start at the laundromat door, morning, after moving day (file 01 is done). No forced order.

1. **Examine Dryer 4.** Section H, plus T6: a sticker reads "Cost: forty-one minutes of your attention." Dot\* may add (T6): "Every place has a wait-cost. This one's mostly lint."
2. **Examine lost and found, the university sign, the bulletin board** (section H). Fold in the Lantern Night flyer when that event is close (T15): "LANTERN NIGHT · Walk the footpaths · Say your name at the gate · Paths update their records."
3. **Look at the laundromat sign (T12).** *Examine:* A raven wearing a gummed paper graduation cap. It has not been asked to leave. DOT\*: "She's been there since finals. Nobody asked her to graduate, and nobody asked her to leave."
4. **Walk the sidewalk.** Rex\* jogs past (section C). Ottilie\* on the porch (section E). Generic townsfolk (section G).
5. **Cafe Row window.** Rafa\* and the crossword (section F; file 07 petty-title extras are fine). Tip jar (section H).
6. **Bus stop.** Gus\* if his schedule has him (section D). **Fold-in (T5):** the busker with the cello-meets-theorem, short kind lines: "Bus late. Song early." / "Outside." / "Anchor tired." Ambient only; he never seeks Jules. Clayborn\* from section J can be the same person or a second musician; if both are present, use the one-word busker at the stop and the longer Clayborn\* lines on the plaza so they don't stack.
7. **Landing, night.** Theo\* (section B). After a couch sit, he may also advertise tabletop night (section J): "Tabletop's Thursday. Bring dice. Or hope. Dice are easier." That's a seed for file 10, not a scene here.
8. **23:45.** If Jules is on the landing or at the stop, `last_bus_gone` lines. If he rides, file 02 / 04 handle the ride; the next day, `after:rode_last_bus` pools unlock.

`lbp_01` *(optional, first time Jules opens the laundromat door on Day 2)*: DOT\*: "Morning, upstairs. Quarters are in the dish. Dryer 4 still wins."

### P2. How flags swap the block (no new flags in this file)

| flag or context | what changes | quieter line (no joke after it) |
|---|---|---|
| `couch_choice=="sit"` | Dot\* after:couch_sit; Theo\* landing is a hangout | — |
| `couch_choice=="wrestle"` | Dot\* after:couch_wrestle; Theo\* on a bare landing (file 01 D) | — |
| `railing=="punch_up"` | first-years, Rex\*, Rafa\*, generic "railing guy" / "knight" lines | — |
| `railing=="walk_away"` | generic pool stays quiet on purpose | *(they don't comment; it isn't notable)* |
| `railing=="pile_on"` | Dot\* "Use machine six…"; generic conversation stops | Dot\*: "Pip's mom does her wash here. Thursdays." |
| `rode_last_bus` (2+) | Gus\*: "Evening, regular." | that's all he says |
| `essay` Strong | Theo\*, Gus\*, Ottilie\*, `after:essay_strong` | Gus\*: "Twenty-two years. Somebody counted." |
| rain | Dot\*, Rex\*, generic; Mara only if her schedule already has her here | "Mara's in the corner. Let her eat. She earned it." |

### P3. PC UI (section I), when it shows

These strings are for the same PC as file 05. Section I is the short-label set; file 05 is the lab script. Use I for buttons, placeholders, toasts and sleep prompts. Fold-in from section J if Issac keeps them (trim later, t207u):
- Habits title: `Petty Lord of the Landing` (after the couch sit)
- Inventory: `Hoodie: Does not wish to be equipped. Wishes to be understood.`
- Notes: `To do: improve self. To do: find shovel.`

Sleep, missed-bus and get-up hints stay as in the build (section I). The get-up hint, `[E] get up (whenever you want)`, is the hangout promise and should not be shortened away.

### P4. Running-gag consistency (keep for now, trim later; Issac 12/5)

- **Gerald** is Theo\*'s name for the pigeon king (section B). **Percival** is the pigeon in file 09's hangout chatter. Keep both for now: Theo can be confidently wrong, or they can be two birds. Issac can pick later.
- **The raven with the paper cap** (T12) is a raven, not a pigeon. Don't merge her with Gerald.
- **Hephaestus**, the Oracle Muffin, Suds & Duds\*, and Sir Quackalot live in other files and may be mentioned in passing here, never renamed in this draft.

### P5. Transition / what this file is *for*

This file has no single ending. It is the connective tissue between 01–05:
- After file 01, the landing and the laundromat talk back.
- After file 03, the block remembers.
- After file 04, Gus\*'s quiet clipboard line is the thank-you.
- File 10's later seeds (tabletop night, Lantern Night, the busker) are advertised here as flyers and barks, not played here.

### P6. Outcome ledger (what a tester should hear)

| if you… | you should hear, at least once |
|---|---|
| Stand in the laundromat in the morning | a Dot\* morning line, and Dryer 4's sticker |
| Examine the sign | the raven with the paper cap |
| Wait at the stop in the evening | Gus\* and/or the one-word busker |
| Sit the landing after 21:00 | a Theo\* night line; after 23:45, `last_bus_gone` |
| Walk the block after a punch-up | "railing guy" / "knight" color, never a follow |
| Walk it after a pile-on | conversation that stops; Dot\*'s Thursday line, quiet |
| Return after a Strong essay | Gus\*: "Twenty-two years. Somebody counted." |

### P7. What this file teaches the player
- **The town is alive when you are not on a quest.**
- **Consequences show up in ordinary voices,** not only in cutscenes.
- **Nobody is hunting you.** A bark is a person with their own day.
