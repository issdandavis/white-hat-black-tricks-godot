> Note (Peyton, Dec 4, 2026, 3:35 PM PT): changed "gym basement" to "frat house basement" in one line, because Issac decided C05: Jules's dorm is the basement under the frat house.

# 01 · Moving Day: The Couch on the Landing

**Status: complete draft (v2, Dec 4, 2026).** Read **section P** (the playable script, at the bottom) first: it puts the whole scene in beat order with choice branches, outcomes and a transition out. Sections A–G are the line library that script draws from, and they are unchanged. For Issac to review. Nothing here is in the build.

**Remaining open questions (short list; the long list is below):**
1. **[C17] Mara's personality:** Take A "Coach" is in the script, and Take B "Keeper" swaps are in section E. Both stay live.
2. **Why Mara is on the landing:** the script says it's her night-off laundry. OK, or should something else explain it?
3. **Theo\* as a name and as "bard of the landing":** placeholder, needs a yes.
4. **Dorm or frat-house basement:** C05 is decided (the basement under the frat house). C12 is still open, so lines say "the dorm".
5. **Engine asks in section P** (an off-ramp from wrestling, a message after the helmet, the unpacking beat): all **[NEW, needs Issac OK]** and Gamer Grok's call.
6. **Who crashes on the couch a year later?** Section D still needs a named friend.

**Tone:** Fable-style (TEAM_BOARD, Dec 4). Playful, a little ridiculous, banter-heavy, Greek-myth, knight and sci-fi riffs. PG-13. The quiet moments still land.
**Design doc beat:** 10 (Moving day), which is also the slice's opening scene.
**Engine hooks it maps to (read-only reference):** `beats.gd` `start_couch_choice()`, `_couch_decided()`, `_wrestle_tick()`, `_hang_landing_tick()`, plus the `landing_sit` re-sit. Flags already used: `couch_choice` (`""` / `"wrestle"` / `"sit"`), `latte_bet` (`"jules_owes"` / `"mara_owes"` / `"settled"`), `athletic`.

## Open canon questions and conflicts (read first)

1. **Why is Mara on the landing?** The Habits rule says NPCs never seek Jules out. The build gives her a Day 1 schedule override to "landing". This draft makes it her *own* routine: she's doing her laundry downstairs, and the design doc already says she spends time in the laundromat when it rains. **[NEW, needs Issac OK]:** "Mara does her laundry here on her night off."
2. **Who's throwing out the couch?** The design doc says the university is getting rid of a couch stamped *Property of Harbor Community College*. The build's sign says "Harbor State surplus". This draft uses both: the sign says State, and the stamp says Community College. That's the joke.
3. **The neighbor's name.** The build uses the placeholder **Theo\* (3A)**, and this draft keeps it. His personality (self-appointed "Keeper of the Landing", a would-be bard who narrates the block like an epic poem) is **[NEW, needs Issac OK]**.
4. **Where Jules lived before.** The design doc says he moves out of a **dorm**. The old Arrival chapters and the TEAM_BOARD art task say his first room is a **gym basement** (now: the basement under the frat house, decided by Issac, C05). Lines here say "the dorm" and avoid naming it, so either version works. Issac needs to pick one.
5. **The build intro already has lines** (`intro.gd`, for example "It's hideous. ...It's perfect." and "Bet you a latte."). This draft keeps those beats and adds new material around them. It doesn't replace them. If Gamer Grok swaps any line, the swap is noted with **ALT**.
6. **Tone change.** The design doc asks for "Conker-style adult edge". TEAM_BOARD (Issac, Dec 4) replaces that with Fable-style humor. This draft follows TEAM_BOARD, plus `docs/research/darkness_tone_guide.md`: any dark beat is about consequences, gets one quiet moment, and never has a joke on top of it.
7. **[C17 pending] Mara's personality.** Issac hasn't decided yet (`story_canon_conflicts.md` C17, lore bible question 1). Lines that depend on her personality are tagged **[C17]**, and section E gives two takes:
   - **Take A, "Coach"** (used in the tables): bossy, loud, warm.
   - **Take B, "Keeper"**: quieter. She notices small things and helps without announcing it. **Game Mara is her own person** (Issac, 4 Dec): she shares only a first name with the book's Mara, so Take B uses no book traits (no lamp, no bread, no shared history).

   Neutral lines work for either take.

## Cast

| Speaker tag | Who | Voice |
|---|---|---|
| `JULES` | Player | Dry, quick, a little cocky. Underreacts to chaos. |
| `MARA` | Cafe regular, off shift | **[C17 pending]** Take A: bossy, warm, narrates couch physics like a sports coach. Take B: quiet, dry, practical, steadies the couch without being asked. See section E. |
| `THEO*` | Upstairs neighbor, 3A | Has lived here forever. Speaks in mock-epic. Keeps a cooler of sodas on the landing "for emergencies". |

---

## A. Arrival and the jam (scripted lead-in; extends `intro.gd`)

| id | speaker | line | note |
|---|---|---|---|
| md_arr_01 | BUS DRIVER | "Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'" | already in build |
| md_arr_02 | JULES | "Bye, dorm. Hello, apartment above a laundromat." | already in build |
| md_arr_03 | JULES | *(reads the FREE sign)* "'Free if you can get it upstairs.' That's not a sign. That's a quest." | NEW |
| md_arr_04 | JULES | *(sees the stamp)* "'Property of Harbor Community College.' It's older than the university. It's a relic." | NEW |
| md_arr_05 | JULES | "It's hideous. ...It's perfect." | already in build |
| md_arr_06 | MARA | *(from the laundromat door, holding a basket)* "You're the new kid above the laundromat? That couch is NOT making it up those stairs." | build line + basket staging |
| md_arr_07 | JULES | "Bet you a latte." | already in build |
| md_arr_08 | MARA [C17] | "Oh, you're on. I'll even spot you. I've got forty minutes on the dryer." | NEW, sets up her own reason to be here |
| md_arr_09 | MARA | "Pivot. PIVOT!" | already in build |
| md_arr_10 | JULES | "Why is it heavier going UP?" | already in build |
| md_arr_11 | MARA [C17] | "Gravity's a tenured professor. It doesn't have to explain itself." | NEW |
| md_arr_12 | JULES | "...It's stuck." | already in build |
| md_arr_13 | MARA | "It's not stuck. It lives here now." | already in build |
| md_arr_14 | MARA [C17] | *(flops onto one end)* "Honestly? Great couch." | already in build |
| md_arr_15 | THEO* | *(door upstairs creaks; he appears holding two sodas like trophies)* "Halt! Who disturbs the landing?" | NEW, ALT for "Couch jammed on the landing. Classic move-in." |
| md_arr_16 | THEO* | "Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all." | NEW |
| md_arr_17 | THEO* | "Theo. 3A. I come bearing ambrosia." *(holds out a soda)* "It's cream soda. The gods were flexible." | NEW, ALT for "I'm right upstairs. Soda?" |
| md_arr_18 | MARA | "Take the soda, new kid. You owe me a latte." | already in build |

**Choice prompt** (`_ask("couch", …)`, max 4 options in `choice_menu.gd`):

> The couch is wedged on the landing like a sword in a stone. Mara has claimed one end. Theo is holding out a soda.

1. `Keep wrestling the couch` → `couch_choice = "wrestle"`, `latte_bet = "mara_owes"` on success
2. `Sit and meet him` → `couch_choice = "sit"`, `latte_bet = "jules_owes"`
3. *(optional, NEW, needs Issac OK)* `Ask Theo to grab the other end` → plays C3, then returns to choices 1 and 2. It doesn't skip the decision.

---

## B. Branch 1: Keep wrestling (`mode = "wrestle"`)

The build has a push meter (`wrestle` goes from 0 to 1 and slowly drains). Barks below fire when the meter crosses a threshold or drains.

**Start**
| id | speaker | line |
|---|---|---|
| md_wr_00 | MARA | "Okay, okay, I'm up. On three. ...THREE!" *(already in build)* |
| md_wr_01 | THEO* | "And so the hero chose the hard way. As heroes, tragically, do." |
| md_wr_02 | JULES | "You could help." |
| md_wr_03 | THEO* | "I am helping. I'm the chorus." |

**Meter at 25 / 50 / 75 percent** (one line per threshold, picked at random from its row)
| threshold | speaker | lines |
|---|---|---|
| 0.25 | MARA | "It moved! It moved an inch! I'm counting that." / "Lift with your legs, not your pride." |
| 0.25 | THEO* | "Sisyphus did this with a rock. He'd have killed for armrests." |
| 0.50 | MARA | "Tilt it. No, the OTHER tilt. The good tilt." / "You're doing great. The couch is doing better." |
| 0.50 | THEO* | "The landing shudders! The couch reconsiders its life choices!" |
| 0.50 | JULES | "Why does it have a corner on every side?" |
| 0.75 | MARA | "Almost! It's thinking about it! Talk to it nicely!" |
| 0.75 | JULES | *(to the couch)* "You're a very good couch. Please go upstairs." |
| 0.75 | THEO* | "Sing, O Muse, of the couch that would not climb..." |

**Meter draining** (no push for 3 seconds; at most once every 8 seconds)
| speaker | lines |
|---|---|
| MARA | "Don't let it win. It can smell fear." |
| THEO* | "The couch regains ground. It has the high ground. Literally." |
| JULES | "I'm resting. Strategically." |
| MARA | "Your strategy looks a lot like standing there." |

**Success** (`wrestle >= 1.0`)
| id | speaker | line |
|---|---|---|
| md_wr_win1 | MARA | "It's IN. ...Fine. I owe you a latte." *(build line; ALT ending below)* |
| md_wr_win2 | THEO* | "It is done. Let the bards record that a stranger out-stubborned the landing." |
| md_wr_win3 | JULES | "Are you the bards?" |
| md_wr_win4 | THEO* | "I'm all the bards. It's a small building." |
| md_wr_win5 | MARA | "Dryer's buzzing. Bet's a bet. Come by the counter and collect, champ." *(her routine ends the scene, not the player)* |

Toast (build): `Couch: wrestled upstairs. Athletic habit +1. Mara owes you a latte.`
**ALT toast (NEW):** `Couch: upstairs. Athletic +1. Mara owes you a latte. Theo owes you an epic poem (he says).`

**Post-win idle in the apartment** (Jules is alone; optional mutters the first time he sits on the couch inside)
- JULES: "Worth it."
- JULES: *(sinks lower)* "It's eating me. ...Still worth it."
- JULES: "You and me, couch. Two relics who don't fit on the new sign."

---

## C. Branch 2: Sit and meet him (`mode = "hang_landing"`, lingerable)

**Rules carried over from the build:** the game never ends this scene for you. `[E]` gets up at any time. Mara leaves because of her own routine (the dryer and then her evening), never because of a timer on the player. Theo stays because his schedule has him on the landing at night anyway.

### C1. Opening (plays once)
| id | speaker | line |
|---|---|---|
| md_sit_01 | JULES | *(sits on the free end; the couch exhales dust)* "...Okay. Five minutes." *(build)* |
| md_sit_02 | MARA | "'Five minutes,' he says." *(build)* |
| md_sit_03 | THEO* | *(hands over the soda, then sits on the stairs with his own like it's a throne)* "Welcome to the landing. Population: us, and now the couch." |
| md_sit_04 | THEO* | "The couch can be the landing's now. Like a porch. A porch with a past." |
| md_sit_05 | JULES | "Is there a landing fee?" |
| md_sit_06 | THEO* | "Just stories. And you rinse your soda can. I'm not an animal." |

### C2. Topic menu (reopens after each topic; used topics drop off; 4 slots max)
Prompt: `Landing talk. Nobody's timing you.`

**Topic: "So what's with the stamp?"**
| speaker | line |
|---|---|
| JULES | "It says 'Harbor Community College.' The sign says 'University.' Which is it?" |
| THEO* | "Depends who's paying for the sign." |
| MARA | "The dean got a shiny new name. The couch kept the old one. I respect the couch." |
| THEO* | "This couch saw the old college. Finals. Breakups. One very confused raccoon." |
| JULES | "You're making up the raccoon." |
| THEO* | "I'm a bard. I'm making up *most* of it. Not the raccoon." |

**Topic: "How long have you lived here?"**
| speaker | line |
|---|---|
| THEO* | "Since this was a video store." *(echoes the build's "He's been here since this was a video store.")* |
| MARA | "He says that about everything." |
| THEO* | "Because everything *was* a video store. This whole block. It was a golden age." |
| JULES | "What happened?" |
| THEO* | "Streaming. The barbarians didn't come through the gates. They came through the Wi-Fi." |
| THEO* | "Rent was cheaper when it was a video store." *(build line)* |

**Topic: "What's there to do around here?"**
| speaker | line |
|---|---|
| THEO* | "Arcade opens at nine. Noodle bar at one. The last bus at quarter to midnight." |
| JULES | "The bus is a thing to do?" |
| THEO* | "The last bus goes by at 23:45. Best show on the block." *(build line)* |
| MARA | "He watches the bus like it's a nature documentary." |
| THEO* | "The great steel beast, migrating home. You'll see. It glows." |
| MARA | "I *ride* the great steel beast. Closers do. Every night." *(seeds the essay; no flag set here)* |

**Topic (unlocks after the two above): "You two know each other?"**
| speaker | line |
|---|---|
| MARA | "Everybody on Cafe Row knows Theo. He's like weather." |
| THEO* | "Mild with a chance of anecdotes." |
| MARA | "He tips in exact change and compliments. One of those is useful." |
| THEO* | "And she's the only person on this block who waves back." *(echoes the build's schedule line)* |
| MARA | *(beat)* "...Somebody has to." |

**Topic: "Just sit."** Closes the menu and starts the idle loop (C4). It doesn't come back while the loop plays. Pressing `[E]` near the couch later reopens the menu.

### C3. Optional: "Ask Theo to grab the other end" (NEW)
| speaker | line |
|---|---|
| JULES | "Theo. Other end. Glory awaits." |
| THEO* | "Glory, yes. My lower back, also yes. I gave that couch my youth in '09." |
| THEO* | "No, friend. Every hero has to face the landing alone. It's in the rules." |
| MARA | "There are no rules." |
| THEO* | "There are *landing* rules." |
*(returns to the main choice)*

### C4. Idle and loop lines (the lingerable part)
After the opening and topics, one line fires every 30–60 seconds, picked at random with no repeats until the pool runs out. Two pools: **Mara present** and **after Mara leaves**.

**Mara present**
- MARA: "This couch has a spring with opinions. Left cushion. Don't trust it."
- THEO*: "Hear that? Dryer four. It eats quarters. Dot says don't fight it, it wins."
- MARA: "You know you'll never get it up there now, right? It's a landing couch. It found its calling."
- JULES: "I had a plan for this evening."
- MARA: "Did the plan have a soda in it?"
- JULES: "...No."
- MARA: "Then this is better than the plan."
- THEO*: *(raising his can)* "To the couch. May it never move again."
- MARA: *(clinks)* "May it never move again."
- MARA: *(watching the street)* "Cafe's lights are still on. Somebody forgot the back sign again. Not my problem. Night off." *(beat)* "...It's a little my problem."

**Mara's exit** (fires when her laundry routine ends, after line 3 of the pool or at about 21:55 in-game, whichever comes first; she's released back to her schedule)
| speaker | line |
|---|---|
| MARA | *(dryer buzzes downstairs)* "That's me. Socks wait for no woman." |
| MARA | "You owe me a latte, new kid. Counter's open Tuesday to Saturday. I'll know if you forget." |
| THEO* | "Fare thee well, Mara of the Laundry." |
| MARA | "Never call me that again." |
| MARA | *(from the bottom of the stairs, not turning around)* "...It's a good couch, Jules." |

**After Mara leaves** (quieter; fewer jokes, longer gaps of 45–90 seconds)
- THEO*: "...You can just sit. Nobody's timing you." *(build line; keep it the first line in this pool)*
- THEO*: "First night anywhere is weird. The walls haven't learned your name yet."
- JULES: "Do walls learn names?"
- THEO*: "These ones do. Give it a week."
- THEO*: "My grandmother had a couch like this. Ugliest thing. We all fought over it when she passed."
- THEO*: *(beat)* "My cousin won. I still think about that couch." *(the quiet beat; no joke after it)*
- JULES: *(long sip)* "This is good soda."
- THEO*: "It's ninety cents. That's the secret. Joy is ninety cents."
- THEO*: *(near 23:44, if Jules is still here)* "Here she comes. The last bus." *(the bus lights sweep the stairwell)* "Every night. Like a lighthouse on wheels."
- THEO*: *(after 23:45)* "And she's gone. Till tomorrow." *(beat)* "Show's over. Stay if you want. I always do."
- THEO*: *(after 01:00, rare)* "Can't sleep either? The couch is still judging us." *(build schedule line)*

### C5. Getting up (`[E]`)
Exit line depends on how long Jules sat (real minutes in `hang_landing`):

| sat for | speaker | line |
|---|---|---|
| under 1 min | THEO* | "A brief but noble visit. The landing remembers." |
| 1–5 min | THEO* | "Couch'll be here. So will I. Not by choice, the couch is wedged." |
| 5–15 min | THEO* | "Good sit. Solid sit. That's a sit people write songs about." |
| 15 min or more | THEO* | *(half asleep)* "...Hm? Oh. Night, Jules. Rinse the can." |

Toast (build): `Couch: stays on the landing as a hangout spot. Theo* remembers you sat.`
**ALT toast (NEW):** `The couch now lives on the landing. Theo will save you a seat. (He won't. He'll be in it.)`

---

## D. Later callbacks (for the Habits system)

**Re-sitting on the landing couch** (`landing_sit`; Theo is present only if his schedule has him on the landing)
- THEO*: "Back to the throne room."
- THEO*: "You again! The couch whispered you'd return. It's a very needy couch."
- THEO* *(after the railing punch-up)*: "Heard you dethroned the Lord of the Steps. Very knightly. Very sore knuckles, probably."
- THEO* *(after the pile-on)*: "Heard about the railing." *(beat)* "Couch doesn't judge. I do a little."
- THEO* *(after riding the last bus)*: "You rode the great steel beast! How was it? Did it glow?" / JULES: "It glowed." / THEO*: "I knew it."

**If the couch went upstairs (wrestle)**
- DOT* (laundry, building lobby): "You're the kid upstairs? Keep the couch noise down." *(build line)*
- THEO* (on the bare landing): "The landing's so empty now. It echoes. I'm fine. I'm *fine*."

**Mara at the counter, about the bet** (see 02)
- `latte_bet = "jules_owes"`: "Couch sitter! You owe me a latte. I'm patient. Mostly."
- `latte_bet = "mara_owes"`: "The couch champion returns. Bet's a bet."

**One year later** (design doc: a friend crashes on the couch after a breakup; needs Issac to pick the friend)
- *(Jules comes home; the friend is asleep under the stamp. No dialogue unless Jules interacts.)*
- FRIEND *(groggy)*: "Your couch smells like a community college."
- JULES: "It's vintage."
- FRIEND: "...It's really comfy, man."
- JULES: "Yeah. Stay as long as you want."

---

## E. [C17 pending] Mara, Take B ("Keeper") alternates

Swap these in if Issac picks the quieter Take B Mara. Each one keeps the same trigger and flag as its Take A line.

| replaces | Take B line |
|---|---|
| md_arr_06 | *(sets her basket down, looks at the couch, looks at the stairs)* "That's not going up those stairs." |
| md_arr_08 | "I'll hold the bottom. My dryer's got forty minutes anyway." |
| md_arr_09 | *(calm)* "Turn it. Other way. There." |
| md_arr_11 | "It's heavier going up because you're tired. Drink some water first." *(she's already holding one out)* |
| md_arr_14 | *(sits on one end, pats the cushion)* "Sit a second. It'll still be stuck in a minute." |
| Wrestle 0.25 | "Breathe. It's a couch, not a war." |
| Wrestle 0.75 | "Easy. Easy. ...There." |
| Draining | "You stopped breathing again. Breathe, then push." |
| md_wr_win5 | "Bet's a bet. Come by the counter. And eat something tonight, you look like a coat hanger." |
| Mara's exit | *(she stacks Theo's empty can on hers to carry down)* "Dryer. Night, both of you." *(beat, from the stairs)* "Good couch, Jules." |
| Idle "Did the plan have a soda in it?" | *(she quietly sets a second soda by his foot; he hadn't finished the first)* "In case." |

In both takes the closing line, "It's a good couch", stays the quiet button on the scene.

---

## F. Optional addition from file 07 (Izack campaign mining): extra Theo banter `[NEW, needs Issac OK]`
Appended only. Nothing above was changed. These plug into the section C2 topic menu or the section C4 idle pools. **Neutral on C17:** the one Mara line works for either take. Hook refs are to `07_izack_campaign_mining.md`.

**Extra topic: "Do you play anything?"** (hook H1, tabletop night)
| speaker | line |
|---|---|
| THEO* | "Tabletop. Thursday nights, the arcade's back table. I'm the Dungeon Master." |
| JULES | "Of course you are." |
| THEO* | "It's the only way to narrate other people's lives legally." |
| THEO* | "Every turn I ask the same question. 'What would you like to do?' ...It's the best question there is." |
| JULES | "What if I don't know?" |
| THEO* | "Then you sit on the landing and find out. Same rules." |

**Extra idle lines (Mara present; neutral):**
- JULES: "I should've made a servant out of sand and water to carry this." *(hook H3)*
- THEO\*: "A... what?" JULES: "Never mind. Old dream."
- MARA: "A soda would've helped more than a servant." *(neutral)*

**Extra idle line (after Mara leaves; quiet, no joke after it):**
- JULES: "Am I... playing this right?" *(echoes Izack's p17: "am I playing this game correctly")*
- THEO\*: "Nobody is. That's the secret. Sit."

---

## G. Optional addition from file 08 (*Six Tongues* mining): two object beats `[NEW, needs Issac OK]`
Appended only. Hook refs (T12, T13) are to `08_six_tongues_mining.md`. **Neutral on C17**: no Mara line. No villain (**C09 untouched**). Ambient only, nobody seeks Jules.

**T13: the stair rail someone fixed (examine, after the couch is up, quiet, no joke on top)**
- *Examine rail:* The rail doesn't wobble anymore. Someone left the old screws in a neat row on the step, ordered by size.
- THEO\*: "I don't know who did it. I just know I've never loved a stair rail more."

**T12: the raven on the laundromat sign (window view from the landing)**
- *Examine (window):* A raven sits on the laundromat sign wearing a gummed paper graduation cap. It looks at you the way a registrar looks at a missing form.

---

## P. THE PLAYABLE SCRIPT (complete draft) `[NEW, needs Issac OK]` where marked

**How to read this:** this is the whole scene in play order. Lines that already exist in sections A–G are referenced by **id or section** (so nothing is duplicated and Gamer Grok can find the text). New connective lines carry an id like `mdp_xx`. Build lines are marked *(build)*. Hook folds are marked with their hook (**H** = file 07, **T** = file 08). No new hangout or fight systems are needed. Everything is neutral on **C17** unless tagged, and no villain appears (**C09**).

### P0. Beat map

| # | Beat | Where | What starts it | Text | Flags and state |
|---|---|---|---|---|---|
| 1 | Drop-off | Cafe Row bus stop | Intro cutscene ends | md_arr_01, md_arr_02 | none |
| 2 | The relic | Sidewalk, couch and FREE sign | Walk up to the couch | md_arr_03–05, plus P1 examine pool | none |
| 3 | A laundry basket and a bet | Laundromat door | Cutscene beat | md_arr_06–08 | none (the bet is just spoken) |
| 4 | The jam | The stairs | Cutscene beat | md_arr_09–14 | none |
| 5 | Theo arrives | Landing | Cutscene beat | md_arr_15–18 | none |
| **6** | **THE CHOICE** | Landing | `_ask("couch")` | section A prompt | sets `couch_choice` |
| 7A | Wrestle | Landing | Choice 1 | section B + P4 | `couch_choice="wrestle"`, `latte_bet="mara_owes"`, `athletic +1` |
| 7B | Sit | Landing | Choice 2 | section C + P5 | `couch_choice="sit"`, `latte_bet="jules_owes"` |
| 8 | Up the stairs | Stairwell | Wrestle done, or `[E]` from the couch | P6 | none |
| 9 | Unpacking | Jules's room | Walk to the first box | P7 | `unpacked` counter, `moved_in` **[NEW]** |
| 10 | Lights out | Jules's room | 5+ items placed, interact with the bed | P8 | `day1_done` **[NEW]** |
| T | Transition | Fade to Day 2 | End of beat 10 | P9 | none |

### P1. Beats 1–2: Drop-off and the relic

| id | speaker | line |
|---|---|---|
| md_arr_01 | BUS DRIVER | "Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'" *(build)* |
| md_arr_02 | JULES | "Bye, dorm. Hello, apartment above a laundromat." *(build)* |
| mdp_01 | JULES *(looks at his three boxes and a laundry bag on the curb)* | "Everything I own. In three boxes and a bag. It's a very small epic." **[NEW]** |
| mdp_02 | BUS DRIVER | "Last bus is 23:45, kid. I don't wait. Neither does the guy after me." **[NEW; seeds the bus]** |

Then the player can walk to the couch. These are **examine** lines; no order needed.

| object | line |
|---|---|
| FREE sign (md_arr_03) | JULES: "'Free if you can get it upstairs.' That's not a sign. That's a quest." |
| Stamp (md_arr_04) | JULES: "'Property of Harbor Community College.' It's older than the university. It's a relic." |
| Couch, first look (md_arr_05) | JULES: "It's hideous. ...It's perfect." *(build)* |
| Couch, second look **[NEW]** | *Examine:* A green couch the color of a pond with a past. Three cushions, one spring with opinions. |
| Surplus sign **[NEW]** | *Examine:* "HARBOR STATE SURPLUS. Take it. Please." Someone has crossed out "Please" and written "PLEASE" in marker. |
| Raven on the laundromat sign (T12) | *Examine:* A raven sits on the sign wearing a gummed paper graduation cap. It looks at you the way a registrar looks at a missing form. |

### P2. Beats 3–5: The bet, the jam and Theo (scripted)

Use md_arr_06 through md_arr_18 from section A in order. Staging notes for the director:
- **Mara** enters from the laundromat door with a basket, sets it down (Take B: looks at the couch, then the stairs), and takes one end. **Do not** have her cross the street to Jules. He walks up to the building. She's already at her own door (Habits rule).
- **The bet** (md_arr_07 and md_arr_08) is spoken, not stored. The flag is set at the choice.
- **Theo** appears on the landing above, holding two sodas "like trophies" (md_arr_15). His soda is cream soda. His line, "The gods were flexible" (md_arr_17), is the first laugh the scene gets after the jam.

### P3. Beat 6: The choice

> The couch is wedged on the landing like a sword in a stone. Mara has claimed one end. Theo is holding out a soda.

| # | Option | What it does |
|---|---|---|
| 1 | `Keep wrestling the couch` | Beat 7A. `couch_choice="wrestle"` |
| 2 | `Sit and meet him` | Beat 7B. `couch_choice="sit"` |
| 3 | `Ask Theo to grab the other end` **[NEW]** | Plays section C3 (Theo refuses on principle). **Returns to options 1 and 2. Does not skip the decision.** |

**Nothing here is a wrong choice.** Both are in the build. Both end with Jules inside the building and a fine story.

### P4. Beat 7A: Wrestle (about 60–90 seconds of play)

1. **Start:** md_wr_00 (Mara "On three... THREE!"), then md_wr_01 to md_wr_03 (Theo the chorus).
2. **Mash loop:** use the barks in section B at 0.25, 0.5 and 0.75, and the "draining" pool. Optional extra: at **0.5** Theo may add, once, **[NEW]** THEO\*: "The landing has a name for this. It calls it Tuesday."
3. **Off-ramp** **[NEW, engine ask]:** if the meter stays under 0.2 for 60 seconds, Mara offers the other branch without ending anything.
   - MARA: "You know you can sit, right? The couch will still be here. It's very patient." *(Take B: "Sit a second. It'll still be stuck in a minute.")*
   - Prompt: `Keep wrestling` / `Sit and meet him`. Choosing "sit" sets `couch_choice="sit"`, `latte_bet="jules_owes"`, **no** athletic bonus. This is so nobody ever feels stuck.
4. **Success** (`wrestle >= 1.0`): md_wr_win1 to md_wr_win5, then the build toast (or ALT toast).
5. **Mara's exit** is her routine, not a timer on the player. Her last line is md_wr_win5 *(Take B: the variant in section E)*.

### P5. Beat 7B: Sit and meet him (lingerable; the game never ends it for you)

1. **Opening** C1: md_sit_01 to md_sit_06.
2. **Topic menu** C2 (four slots, used topics drop off): "So what's with the stamp?", "How long have you lived here?", "What's there to do around here?", and the unlocked "You two know each other?". **Fold-in (H1):** a fifth topic, "Do you play anything?" (section F), replaces whichever topic Jules has already used first.
3. **Tabletop reveal beat (H1, [NEW]):** THEO\*: "Every turn I ask the same question. 'What would you like to do?' ...It's the best question there is." JULES: "What if I don't know?" THEO\*: "Then you sit on the landing and find out. Same rules." *(That line is also the scene's thesis. Let it breathe.)*
4. **Idle pools** C4 (Mara present, then after Mara leaves). **Fold-in:** from section F, the servant gag and the "Am I... playing this right?" line.
5. **Mara's exit:** the section C4 table. Her closing line "It's a good couch, Jules." stays in both takes.
6. **After Mara leaves:** quieter pool. Keep THEO\*'s "You can just sit. Nobody's timing you." *(build)* as the first line. The grandmother's-couch line is the quiet beat. Nothing follows it.
7. **Getting up:** `[E]` plays the C5 exit line by sit length, then the toast.
8. **Fold-in (T12):** if Jules looks out the landing window while sitting: *Examine:* The raven is still on the sign. DOT\*: "She's been there since finals. Nobody asked her to graduate, and nobody asked her to leave." *(Dot only if she's in the lobby; otherwise the examine text alone.)*

### P6. Beat 8: Up the stairs (a short walking beat, no choices)

Jules carries the three boxes and the bag up twenty-two steps. Barks, one per trip, no repeats:

| id | line |
|---|---|
| mdp_10 | THEO\* *(from the landing)*: "Twenty-two steps. I counted twice. Once in a poem." **[NEW]** |
| mdp_11 | JULES *(box one)*: "Okay. Okay. I live here." **[NEW]** |
| mdp_12 | JULES *(box two)*: "I live here and I own a lot of cables." **[NEW]** |
| mdp_13 | JULES *(the bag)*: "Bag is the heaviest. The bag has the *socks*." **[NEW]** |
| mdp_14 | THEO\* *(if the couch is in the apartment, Jules's route is longer)*: "A man with a couch and a dream." **[NEW]** |

**Fold-in (T13):** on the way up, *only after* beat 7A is finished: *Examine rail:* The rail doesn't wobble anymore. Someone left the old screws in a neat row on the step, ordered by size. THEO\*: "I don't know who did it. I just know I've never loved a stair rail more." *(Quiet. No joke after it. The player never learns who.)*

### P7. Beat 9: Unpacking (a gentle puzzle; no timer, no score)

Three boxes. Each item is picked up and placed in a glowing slot. Every placement shows a one-line toast. The brief's file is `res://data/move_boxes.json`, so I use its field names (`box`, `id`, `slot`, `flavor`). Item ids marked *(brief)* come from `first_playable_gameplay_brief.md`.

**Box 1, `desk_box`**
| id | slot | flavor |
|---|---|---|
| pavilion_laptop *(brief)* | desk_top | "Still has the dorm sticker. The sticker has seen things." |
| greek_mug *(brief)* | desk_left | "ZEUS. Mug of Thunder. Holds 12 oz of lightning." |
| desk_lamp | desk_right | "Lamp. Bends in three places, none of them on purpose." |
| python_textbook | shelf | "*Intro to Python*, used. Highlighted by someone who gave up on page 12." |
| cable_nest | drawer | "A ball of cables, none labeled. Schrödinger's charger." |

**Box 2, `bed_box`**
| id | slot | flavor |
|---|---|---|
| blanket | bed | "Warm. Smells like three different eras of laundry detergent." |
| pillow | bed | "Flat. Loyal." |
| alarm_clock | nightstand | "Set for 6:45. Has never once been obeyed." |
| plant_gary | windowsill | "Gary the plant. Alive, technically." |

**Box 3, `fun_box`** *(the one with the face)*
| id | slot | flavor |
|---|---|---|
| knight_helmet | wall_hook *or wear* | "Cardboard knight helmet. Free with a cereal box. Fits, somehow." *(wearing it is optional and harmless; see the helmet gag below)* |
| pegasus_poster | wall | "'Believe in the wings.' A horse with ambition." |
| sir_quackalot | windowsill | "A rubber duck in tiny armor. Sir Quackalot. Guards the window." |
| skateboard **(OPTIONAL KIT [NEW]: not part of the default set; waits on C15 about how much the player can change Jules, including hobbies)** | floor | "Three stickers, one squeaky wheel. Pushes left. Mostly." *(only appears if the player picked a skate hobby; otherwise the box has a **deck of cards** instead: "Missing the seven of clubs. The three of hearts is doing both jobs.")* |
| toolbox | closet | "A screwdriver, three allen keys, and a lot of hope." |

**Outcomes**
- At 5 placed items: toast `Room: starting to look lived-in.` and unlock the `[E] sleep` prompt.
- Every slot filled: `moved_in = true` and the toast `Room: moved in. The walls have started to learn your name.` **[NEW]** (Theo's line, from section C4, comes true.)
- Leaving items unplaced is fine. A single box can stay closed forever. It doesn't block `[E] sleep`.

**Helmet gag [NEW]:** if Jules wears the helmet and walks out onto the landing while Theo is there (it's his night post): THEO\*: *(stands, salutes with the soda)* "A knight! The landing has been waiting for a knight." JULES: "It's from a cereal box." THEO\*: "So was Camelot." *(Theo never comes to Jules's door to see it; the landing is his place.)*

**Optional sticky-note joke (a reaction to an item, never a duty):** placing Sir Quackalot near the laptop makes the duck "watch the screen". Nothing else. Pure Fable.

### P8. Beat 10: Lights out (quiet; no jokes on top of the last two lines)

At night, once `moved_in` or five items are placed and Jules interacts with the bed:

| id | speaker | line |
|---|---|---|
| mdp_20 | JULES | *(sits on the bed; looks around)* "Three boxes. One couch. One me." **[NEW]** |
| mdp_21 | JULES | *(if wrestle)* "Worth it." / *(if sit)* "Tomorrow I owe somebody a latte." **[NEW]** |
| mdp_22 | *(narration, one line, no portrait)* | *(23:45. The last bus's lights slide across the ceiling and go.)* |
| mdp_23 | JULES | *(quiet)* "...The walls haven't learned my name yet." |

The last line echoes Theo's "First night anywhere is weird. The walls haven't learned your name yet." Don't play it unless Jules heard that line (sit branch) **or** the `moved_in` toast showed. Otherwise use mdp_22 alone. **No music sting.**

### P9. Transition out

Fade to black. Title card, `DAY 2 · CAFE ROW`. Toast, once:
- `latte_bet == "mara_owes"`: `Couch: wrestled upstairs. Mara owes you a latte.`
- `latte_bet == "jules_owes"`: `Couch: left on the landing. You owe Mara a latte.`

Next scene: **`02_mara_cafe_counter.md`** (the counter, the bet, Benji's wrong order). The first workshop and the lab are in **05**.

### P10. Outcome ledger

| choice | `couch_choice` | `latte_bet` | Athletic | Mara rapport (via `qualify`) | Leaves behind |
|---|---|---|---|---|---|
| Wrestle and win | `wrestle` | `mara_owes` | +1 | small, kind | the couch in Jules's room; a bare landing (Theo: "It echoes. I'm *fine*.") |
| Sit | `sit` | `jules_owes` | 0 | small, kind (a visit counts once per shift) | a hangout spot; Theo remembers |
| Sit after the off-ramp | `sit` | `jules_owes` | 0 | same | nothing extra; no penalty for trying |
| Ask Theo to help, then pick 1 or 2 | as picked | as picked | as picked | none | a laugh only |

### P11. What this scene teaches the player (for Gamer Grok's tuning)
- **You can't lose.** Both branches are warm.
- **Nobody follows you.** Mara has a dryer; Theo has a landing.
- **Hanging out is not a timer.** `[E]` is always yours.
- **Details are the story.** Three boxes and a bag: that's how Jules is introduced without a monologue.
