# 02 · Mara at the Cafe Counter (Familiar tier, lunch, last bus)

**Status: complete draft (v2, Dec 4, 2026).** Read **section P** (the playable script, at the bottom) first: it runs the counter scene in beat order with choice branches, outcomes and a hand-off to the next scene. Sections A–J are the line library it draws from and are unchanged. For Issac to review. Nothing here is in the build.

**Remaining open questions (short list; the long list is below):**
1. **[C17] Mara's personality:** Take A "Coach" is in the script, Take B "Keeper" swaps are in section H. Both stay live.
2. **Where Mara works:** "the cafe" and "the counter" are used so the scene fits the Union counter or the cafe. Issac needs to pick.
3. **Her hours** (Tue–Sat with close vs. CampusOS vs. the build) and **the last bus time** (23:45 vs. the CSV's 23:50).
4. **[C09] The smug customer** stays a generic donor's kid, not tied to any villain.
5. **New placeholders:** Benji\*, "Hephaestus", the Oracle Muffin, Mara's grandpa (the bus driver), and the missing-nameplate mug "ELLIE\*".
6. **Engine asks in section P** (a latte-bet exchange, a counter topic menu, a Rafa line): **[NEW, needs Issac OK]**, Gamer Grok's call.


**Tone:** Fable-style banter (TEAM_BOARD). Mara is the warm, bossy center of the block. Jokes land on the smug, never on the tired. PG-13.
**Design doc beats:** 2 (first lab and the coffee regular: be decent, dismissive or pushy with service staff), the Habits tiers, lunch after workshop (fixed-clock rule), and the last-bus ride on her schedule.
**Engine hooks it maps to (read-only reference):** `beats.gd` `_open_counter()`, `_counter_choice()`, `_mara_chat()`, `_offer_lunch()`, `_lunch_tick()`, `_ride_tick()`. State it reads: `state.tier("Mara")` (Scripted / Familiar / Adaptive), `r["usual"]`, `r["rapport"]`, `state.withdrawn("Mara", t)`, `latte_bet`, `railing`, `heard_bus_detail`, `workshops`, `free_drink`. CampusOS `habits.py` uses tones `kind / teasing / curt / cruel` plus `pushy`. This draft tags lines with those names.

## Open canon questions and conflicts (read first)

1. **Where does Mara work?** The design doc says three different things:
   - "Student Union coffee counter" (Habits section; the Arrival chapter and CampusOS `habits.py` agree)
   - "Mara's cafe" on the laundromat block (MVP scope; the build's **Cafe Row** agrees)
   - "the diner" (Time and pacing)

   This draft says **"the cafe"** and **"the counter"** and never names the building, so it fits either. Issac needs to pick one.
2. **Mara's hours.** They don't match anywhere:
   - Design doc: Tue–Sat, including close.
   - CampusOS: 13:00–21:00, with the last bus at 21:20–21:50.
   - Godot build: opens 06:30, stays on until 23:15, every day.
   - The last bus is **23:45** in the build and the tone bible, but the ridership CSV says **23:50**.

   Lines here assume Tue–Sat, she closes, and the last bus is 23:45. Gus\*'s line "Last bus leaves Cafe Row 23:45" already matches that.
3. **Familiar-tier memory.** Per the design doc, she remembers his name, his usual order and his tone. Nothing here gives her knowledge she couldn't get at the counter. Anything she knows about the railing, she saw through the cafe window or heard from regulars, and her lines say so.
4. **Running gags** (each **[NEW, needs Issac OK]**):
   - She calls the espresso machine **"Hephaestus"**.
   - The mystery muffin is **"the Oracle Muffin"**.
   - A tip jar labeled **"TIPS → LAST BUS FUND"** already exists as a prop in `block_extras.gd`, and she references it.
5. **A new barista, "Benji\*".** He's a placeholder **[NEW]**. He exists so the service-staff morality seed can target someone with less power than Mara.
6. **[C17 pending] Mara's personality.** Issac hasn't decided yet (`story_canon_conflicts.md` C17). Personality-dependent lines are tagged **[C17]**. The tables use **Take A, "Coach"** (bossy, quick, teasing). **Section H** has **Take B, "Keeper"** (quiet, observant and practically helpful; **game Mara is her own person**, sharing only a first name with the book's Mara, so no book traits). Morality outcomes and flags are the same in both takes.
7. **[C09 pending] Villains.** The "smug customer" is a generic rich-kid type. He is **not** Cassian or anyone from the Harbor Charter, and no named villain is locked in here.
8. **Darkness guide.** Mara can be the "witness" (darkness guide hook 6) in later confession scenes. Nothing here sets that up yet beyond the last-bus quiet. When it happens: no music, no reward pop-up, and no joke on top.

## Speaker tags
`MARA`, `JULES`, `BENJI*` (new barista, nervous), `CUSTOMER (smug)` (a generic donor's kid, unnamed; **[C09 pending]**, not tied to any named villain or crew), `RAFA*` (Cafe Row regular, from `town_roster.gd`).

---

## A. Greetings by tier

| tier / state | id | line |
|---|---|---|
| Scripted, first visit | mc_g_s1 [C17] | "Welcome to the cafe. Menu's on the board, opinions are free." |
| Scripted, 2nd visit | mc_g_s2 | "You again. Okay. I've seen you. That's step one." |
| Scripted, after the couch sit | mc_g_s3 | "Couch sitter! What can I get you?" |
| Familiar | mc_g_f1 | "Jules! The usual?" *(build)* |
| Familiar | mc_g_f2 [C17] | "There he is. Hephaestus is warmed up. He's been asking about you. He hasn't, he's a machine." |
| Familiar | mc_g_f3 | "Look who survived the stairs. Usual?" |
| Familiar, morning | mc_g_f4 [C17] | "Morning, Jules. You look like a man who lost a fight with an alarm clock." |
| Familiar, after a 'kind' streak (3 or more) | mc_g_f5 [C17] | "My favorite customer. Don't tell Rafa." / RAFA* *(from a table)*: "I heard that." |
| Familiar, after a 'curt' streak | mc_g_f6 | "Jules. Usual." *(flat; no joke. The player should notice.)* |
| Familiar, after he paid the bet | mc_g_f7 [C17] | "A man who pays his couch debts. My favorite kind of man. Low bar, but you cleared it." |
| Withdrawn (boundary) | mc_g_w1 | "Not today. ...I'm still working, just not for you." *(build)* |
| Withdrawn | mc_g_w2 | "Benji can take your order." *(she turns to the machine)* |
| Caution (after a withdrawal) | mc_g_c1 | "Hey. ...What can I get you." *(polite, no banter, no usual)* |

## B. Order lines (after `_counter_choice`)

| item | line(s), one picked at random |
|---|---|
| latte | "One latte. Hephaestus forges it with love and steam." / "Latte. Classic. Like a sword. A warm, foamy sword." |
| tea | "Tea. A man of patience. Or a man out of money." / "Tea. Very wise. Very Athena of you." |
| Oracle Muffin | "The Oracle Muffin. Nobody chooses it. *It* chooses *you*." / "Today's prophecy is... blueberry. Probably. The Oracle is vague." / "Could be banana. Could be zucchini. The Oracle doesn't do refunds." |
| usual (Familiar) | "Your usual. I didn't even have to ask. That's what Familiar means, Jules. I *know* things." |
| repeat order, same shift | "Again? Caffeine's not a personality." *(build)* / "Second one? Okay, but if you start vibrating, you're sitting outside." |
| free drink (`free_drink` after the punch-up) | "This one's on the house. People saw the railing thing. Good people." |
| short on money | "You're $N short. Tab's not a thing yet." *(build)* / "Put it on your tab? Cute. We don't have tabs. We have *me*." |

## C. Small talk (`_mara_chat`, one per shift, picked by priority)

1. `railing == "punch_up"`: "That thing with the bag on the railing? I saw it from the window. Good people noticed." / "Pip came in after. Ordered a hot chocolate and told the whole line you were a knight. I'm paraphrasing. He said 'kind of a knight.'"
2. `railing == "walk_away"`: "Saw you walk past the railing thing." *(beat)* "It's fine. Not everybody's a knight every day." *(she doesn't push it. Only once.)*
3. `heard_bus_detail`: "Told you. We ride it. Count us." *(build)*
4. `workshops > 0`: "How's the essay? Workshop lets out at eleven sharp, so... lunch?" *(build)*
5. Default pool (no repeats until it runs out):
   - "Lunch is at noon. Workshop people always make it. Eleven sharp, every time." *(build)*
   - "Rafa's been 'almost done' with that crossword since Tuesday. Tuesday of *last* year."
   - "The dean came in once. Ordered a 'deconstructed latte.' I gave him the milk and the beans separately. He tipped a mint."
   - "See the jar? 'Last Bus Fund.' Joke started as a joke. Now it's forty dollars and a bus token from 1994."
   - "If Hephaestus makes the clanky noise, don't make eye contact. He's sensitive."
   - "Half this block is people who were 'just passing through.' I was passing through. That was five years ago."

---

## D. Service-staff morality seed (design doc beat 2)

**Trigger:** first or second visit, during a rush. Benji\* (new, nervous) gets an order wrong. The player gets one choice. CampusOS tone mapping is in brackets.

Setup:
- BENJI*: "One oat-milk-half-caf-extra-hot-no-foam-wait-yes-foam... oh no."
- BENJI*: *(sets down the wrong drink)* "I am so sorry. That's... that's a tea. I don't know how that happened. I've never made tea."

Prompt: `Benji handed you the wrong drink. The line's watching.`

1. **Decent** `[kind]`: "No worries. Honestly, tea's probably better for me."
2. **Dismissive** `[curt]`: *(take it without looking up)* "Whatever. Fine."
3. **Pushy** `[cruel]` / `pushy`: "Are you serious? Get a manager. Get *her*."
4. *(Familiar only)* **Teasing** `[teasing]`: "Benji. My guy. This tea is a *mystery*. I'm into it."

| choice | reaction lines | effect |
|---|---|---|
| Decent | BENJI*: "Oh, thank the gods." / MARA *(passing)*: "See, Benji? Not everyone's a dragon." / MARA *(to Jules, quieter)*: "Thanks. First week's a coliseum." | Mara rapport +1. Service staff faction: `up`, `private`. Benji\* remembers. Later: "The tea guy! Hi tea guy!" |
| Dismissive | BENJI*: "...Right. Sorry." / MARA *(notices, says nothing, and wipes the counter a little harder)* | No rapport change. The tone vector gets marked `curt`. Three curt marks bring the flat greeting `mc_g_f6`. |
| Pushy | MARA *(steps between them, calm)*: "He's new. You'll get your drink. You won't get to talk to him like that." / MARA: "Next customer." *(If he keeps pushing, play `mc_g_w1`, and the boundary goes to withdrawn for 1 in-game day.)* | Mara rapport −2. Boundary goes to `caution`. Service staff faction: `down`, `public`. Benji\*: "...He's scary." |
| Teasing (Familiar) | BENJI*: *(laughs, relieved)* "It's... it's Earl Grey. I think. It might be Earl Something." / MARA: "Earl Somebody. Perfect. Drink it, Jules, it's an honor." | Mara rapport +1 (shared joke). |

**Second seed: the smug customer** (any tier, after the first seed has resolved; it punches up)
- CUSTOMER (smug): *(snaps fingers)* "Hi, yes, sweetheart, I asked for *seven* pumps of vanilla. This is clearly six."
- CUSTOMER (smug): "Do you know who my father donated a sign to?"

Prompt: `Someone's snapping at Mara.`
1. **Punch up (words, no fight)** `[kind]`: "Counting pumps is a lot of math for someone who can't count to 'please.'"
2. **Stay out of it**: *(sip your drink)*
3. **Laugh along with him** `[cruel]`: "Ha. Seven pumps, Mara. Come on."

| choice | reaction |
|---|---|
| Punch up | CUSTOMER: "Excuse me?" / RAFA* *(from his crossword)*: "Ohhh." / MARA *(deadpan, sliding the cup over)*: "Seven pumps. On the house. Have a *blessed* day." *(after he storms off, quietly to Jules)* "You didn't have to do that." *(beat)* "...Do it again sometime." Effect: Mara rapport +1, service staff `up`, `public`. |
| Stay out | MARA handles it alone: "Seven pumps. Enjoy." *(after)* "Some days the dragons come in pairs." Effect: none. |
| Laugh along | MARA *(after he leaves, not looking at Jules)*: "Huh." *(beat)* "Okay." Effect: rapport −2, boundary goes to `caution`, service staff `down`, `public`. |

**What Mara will never do** (Habits guardrail, kept from the design doc): leave the counter to find Jules, walk him home, or turn up at his place. If Jules is pushy after she says she's busy:
- JULES *(pushy option)*: "Come on, you can take five. Come hang out."
- MARA: "I'm on shift. I'm on shift until close. That's the answer." *(if he asks again, she withdraws: `mc_g_w1`)*
- There's no "follow her off shift" option. **Don't add one.**

---

## E. Lunch after workshop (`_lunch_tick`, lingerable)

**Offer** (`_offer_lunch`): `Mara's on lunch at the window table.` → `Sit and have lunch with Mara` / `Just say hi`

**Opening**
- If `workshop_day == today`: MARA: "Workshop out at eleven sharp, right? See? Fixed clock. You still made lunch." *(build)*
- Otherwise: MARA: "Sit. The essay can wait ten minutes." *(build schedule line)*

**Lunch pool** (one line every 6–20 seconds, no repeats; the build already has the first two)
- MARA: "Half this block is people who were 'just passing through.'"
- MARA: "The dean wants a four-year sign. I want a bus at midnight. We'll see who wins."
- MARA: "You eat like a raccoon. A polite raccoon. But a raccoon."
- JULES: "I'm efficient."
- MARA: "You have mustard on your *elbow*, Jules."
- MARA: "What are you writing about, anyway? ...The bus? *My* bus?" *(if the essay has started)* "Good. Somebody should."
- MARA: "If you need a quote, here's one: 'Closers are people too.' Put my name on it. Spell it right."
- MARA [C17]: "My grandpa drove a bus here. Back when this was a community college with a gravel lot." *(quiet beat)* "He said you can tell what a town thinks of you by whether the last bus waits." **[NEW: Mara's grandpa, needs Issac OK]**
- JULES: *(Nobody's rushing you. Stay as long as you like.)* *(build hint line)*

**Familiar-only lunch lines**
- MARA: "You know you're the only customer who's ever asked how *my* day was?" *(only if `kind` count ≥ 3)* "...It was fine. Thanks for asking."
- MARA: "Benji asked if you were my brother. I said no, he's just a regular who won't leave." *(beat)* "Compliment."

**End of her lunch** (her schedule, not the player's): MARA: "Back on bar! Stay as long as you want, the table's yours." *(build)* / ALT: "Duty calls. Hephaestus gets lonely. Table's yours, raccoon."

---

## F. The last bus ride (her routine; Jules is only there because he showed up)

**At the stop, 23:15–23:45** (Mara is there only on her shift days; no line points her at Jules)
- MARA: "Closers ride the last bus. Every night. Count us." *(build)*
- MARA *(Familiar, seeing Jules at the stop)*: "Look at you. A night creature."
- MARA *(Familiar, if the essay has started)*: "Field research? On *my* bus? Bring snacks next time, investigator."
- MARA *(Scripted)*: "Last bus. Gus doesn't wait, so don't make him."

**On the bus** (build pool kept, with additions inserted; one line every 6–15 seconds; `heard_bus_detail` is set after line F2)
| id | speaker | line |
|---|---|---|
| F1 | MARA | "Every night. Me, the dish guy, two nurses off the clinic shift." *(build)* |
| F2 | MARA | "See the rider counter by the door? Dead for weeks. Beeps, then nothing." *(build; sets `heard_bus_detail`)* |
| F2a | JULES | "So it counts zero." |
| F2b | MARA | "It counts zero *with confidence*. Like the dean." |
| F3 | MARA | "Driver keeps a clipboard tally. Nobody ever asks for it." *(build)* |
| F4 | MARA | "So when the dean says 'empty'... he means 'not counted.'" *(build)* |
| F5 | MARA | "...You can just ride. I like the quiet part." *(build)* |
| F6 | MARA | *(window reflection, town lights sliding by)* "This is my favorite part of the day. Nobody needs anything from me for eleven minutes." |
| F7 | JULES | "Want me to stop talking?" |
| F8 | MARA | "You weren't talking." *(beat)* "Keep doing that." |
| F9 | *(silence; then she points)* | "Old video store. Get off there if you ever forget your stop. Everybody does." |

**If Jules gets off before her stop:** MARA: "Night, Jules. Don't be late tomorrow, Hephaestus notices." *(she stays on; she does not get off with him)*

**If Jules rides past his stop and stays on the loop:** MARA: "Your stop was back there." / JULES: "I know." / MARA: *(small smile, looks back out the window)* *(no more lines; the ride stays lingerable until the depot)*

---

## G. Reputation and Habits reactions (Familiar or higher, at the counter)

| condition | line |
|---|---|
| `railing == "pile_on"` and the boundary has expired (caution) | "I saw the railing thing through the window." *(beat)* "I'll make your coffee. I'm not going to pretend I didn't see it." |
| Punched up in public, and kind at the counter | "People keep telling me stories about you. Weirdly, all good ones. Are you paying them?" |
| Kind at the counter, cruel on the quad | "You're sweet in here. I hear you're different out there." *(design doc: public cruelty and private kindness don't cancel)* |
| Paid off the latte bet | "Debt settled. You may now sit on my end of the couch. Figuratively. The couch is not mine." |
| Rode the last bus three or more times | "Gus asked if you're 'the new regular.' That's basically knighthood on that bus." |

---

## H. [C17 pending] Mara, Take B ("Keeper") alternates

If Issac picks the quieter Mara, swap these in. Same triggers, same flags. Lines not listed here work in both takes.

| replaces | Take B line |
|---|---|
| mc_g_s1 | "Hi. Take your time. The board's honest, mostly." |
| mc_g_f2 | "Jules." *(already reaching for his cup)* |
| mc_g_f4 | *(sets his usual cup on the counter before he reaches it)* "Morning." |
| mc_g_f5 | "You're easy to make coffee for. That's rare." |
| mc_g_f7 | "Debt's paid. I like people who remember." |
| Oracle Muffin | "Today's muffin is a surprise. To me too. June baked it." |
| Decent reaction to Benji | *(she squeezes Benji's shoulder on her way past, then says to Jules)* "Thank you." *(nothing more)* |
| Pushy reaction | *(she steps in front of Benji)* "He's new. You can wait, or you can go." |
| Smug customer, punch-up | *(she hands over the cup without a word; once he's gone, she slides Jules a cookie)* "For the road." |
| Lunch "You eat like a raccoon..." | *(she slides the napkin dispenser over to his side without comment)* |
| F2b "It counts zero with confidence" | "It counts zero. Nobody checks it." *(beat)* "Nobody checks us either." |
| F6 | *(she says nothing for a long while, then)* "This is the only part of the day nobody needs anything from me." |

---

## I. Optional addition from file 07 (Izack campaign mining): regulars and menu bits `[NEW, needs Issac OK]`
Appended only. Mara is deliberately left out so **C17 stays untouched**. These lines are Rafa\*, Benji\* and menu text. Hook refs are to `07_izack_campaign_mining.md`.

**Rafa\* (crossword), table banter (hook H8, petty titles)**
- RAFA\*: "Seven across: 'Self-appointed ruler, five letters.' ...Hm. Tanner."
- RAFA\*: "I'd call myself Petty Lord of the Corner Table, but the title is taken. By me. Since Tuesday."

**Benji\* (nervous barista), a bit about loving the menu board (hook H17, over-planner)**
- BENJI\*: "I made a checklist for today. One: don't drop anything. Two: ...Okay, that's the whole list."
- BENJI\*: "Do you have a plan for the day? I always ask, because I never do."

**Menu board joke (hook H5, stubborn equipment, applied to food)**
- "OAT MILK: does not wish to be steamed. Wishes to be understood. (Ask us.)"

---

## J. Optional addition from file 08 (*Six Tongues* mining): the mug on the hook `[NEW, needs Issac OK]`
Appended only. Hook ref T9 is to `08_six_tongues_mining.md`. Nobody died: someone **retired** and the paperwork never noticed (Theme A, gently). **No Mara personality lines (C17 untouched)**, no villain (C09 untouched).

**Union kitchen corkboard (examine; one quiet beat, no joke on top)**
- *Examine photo frame:* A "Staff of the Month" frame with the nameplate peeled off.
- *Examine hook:* A mug marked "ELLIE\*" hangs alone on a hook. The roster below it has no line for her leaving.
- DOT\* *(if Jules asks)*: "Nobody wrote it down. So I wrote it on the whiteboard. It's still there."
- Optional follow-up *(if Jules adds a line to the whiteboard)*: *Toast:* `Noted. Some things should be.`

---

## P. THE PLAYABLE SCRIPT (complete draft) `[NEW, needs Issac OK]` where marked

**How to read this:** the counter scene in play order. Existing lines are referenced by **section and id** (A–J above) so nothing is duplicated. New connective lines have ids like `mcp_xx`. *(build)* marks lines already in the build. Take A "Coach" is used in the script; short Take B swaps are in brackets and in section H. **C17 and C09 stay open**, the smug customer is generic, and there is no named villain. Mara **never leaves the counter to find Jules** (Habits guardrail): every Mara moment below happens at her post, on her lunch, or on her own bus ride.

**When this plays:** Day 2, the first Tue–Sat after moving day. Mara is **Scripted** tier unless the save says otherwise. The scene reads `latte_bet` from file 01, and later `railing` from file 03. It can be revisited every shift. Each beat marks whether it fires **once** or **every visit**.

### P0. Beat map

| # | Beat | Fires | Text | Flags and state |
|---|---|---|---|---|
| 1 | Walk in (the room) | every visit | P1 | none |
| 2 | Greeting | every visit | section A | none |
| 3 | The latte bet | once (first visit) | P2 | `latte_bet` |
| 4 | The order | every visit | section B | `free_drink`, tab |
| 5 | Benji's wrong drink | once (visit 1 or 2) | P3 (from section D) | rapport, service-staff faction, tone |
| 6 | Counter talk (topic menu) | once per shift for rapport | P4 | `qualify(Mara, kind, shift)` |
| 7 | The smug customer | once (after beat 5) | P5 (from section D) | rapport, faction |
| 8 | Lunch after workshop | optional, on schedule | P6 (from section E) | `quoted_mara` **[NEW]**, rapport |
| 9 | Leaving, and the hand-off | every visit | P7 | none |

### P1. Beat 1: Walk in (ambient; examine anything in any order)

*Staging:* a bell on the door. Smell of burnt sugar. The counter has one machine, one tip jar, and Benji\* behind the register looking at the menu like it might bite.

| object | line |
|---|---|
| Door bell | *(ding)* |
| Menu board | OAT MILK: does not wish to be steamed. Wishes to be understood. (Ask us.) *(file 07, H5)* |
| Espresso machine | *Examine:* A chrome beast with two gauges and a dent. A strip of tape on the side reads "HEPHAESTUS." **[NEW, C17-neutral]** |
| Tip jar | *Examine:* "TIPS → LAST BUS FUND." Forty dollars and a bus token from 1994. *(`block_extras.gd` prop)* |
| Crossword table | RAFA\*: "Seven across: 'Self-appointed ruler, five letters.' ...Hm. Tanner." *(only if Jules has met Tanner\*; otherwise skip to RAFA\*: "Four down. Nine letters. 'Almost finished.' ...No, that's not it.")* |
| Pickup shelf corkboard (T9) | *Examine photo frame:* A "Staff of the Month" frame with the nameplate peeled off. / *Examine hook:* A mug marked "ELLIE\*" hangs alone on a hook. The roster below it has no line for her leaving. *(one quiet beat; no joke on top)* |

### P2. Beats 2–3: Greeting and the latte bet

**Greeting:** use section A. Scripted, first visit: `mc_g_s1` *(Take B: "Hi. Take your time. The board's honest, mostly.")*. After the couch sit, `mc_g_s3` is the extra line.

**Beat 3, the bet (once, on the first visit; also fires on visit 2 if skipped):**

**Branch 3A: `latte_bet == "jules_owes"` (Jules sat on the couch)**

| id | speaker | line |
|---|---|---|
| mcp_01 | MARA | "Couch sitter! You owe me a latte. I'm patient. Mostly." *(the section D callback)* |

Prompt: `Mara's waiting. Hephaestus is warmed up.`

| # | Option | Tone | Result |
|---|---|---|---|
| 1 | `Pay up: "One latte. I'm a man of my word and my wallet."` | kind | `latte_bet="settled"`. MARA: "A man who pays his couch debts. Low bar, but you cleared it." *(Take B: "Debt's paid. I like people who remember.")* Rapport +1. |
| 2 | `Stall: "Does the couch count as a down payment?"` | teasing (light; marks no `curt`) | MARA: "The couch is not legal tender. The couch is a *hazard*." Bet stays open. No change. |
| 3 | `Pay, and tip: "Put the change in the Last Bus Fund."` | kind | As option 1, plus MARA: *(drops it in; the token clinks)* "Fund's up to forty-one dollars. You're a patron. Say it with me: patron." JULES: "...Patron." Rapport +1. Sets `tipped_fund` **[NEW]**, available for Gus\* to mention in file 04. |

**Branch 3B: `latte_bet == "mara_owes"` (Jules wrestled the couch up)**

| id | speaker | line |
|---|---|---|
| mcp_02 | MARA | "The couch champion returns. Bet's a bet." *(section D)* *(she slides a latte across before he asks)* |

| # | Option | Tone | Result |
|---|---|---|---|
| 1 | `Accept: "I'll take that champion's latte."` | kind | `latte_bet="settled"`. `free_drink` is **not** consumed by this (it belongs to the railing). MARA: "Hephaestus made it with *spite*. The good kind." Rapport +1. |
| 2 | `Decline: "Keep it. Put it toward the Last Bus Fund."` | kind | MARA: *(a long beat)* "...You're a weird one, Jules." *(then, softer)* "Okay. The fund thanks you." Rapport +1. Sets `tipped_fund`. |
| 3 | `Gloat: "Say it again, but louder."` | teasing (Familiar only; at Scripted the option is hidden) | MARA: "You're pushing it, champ." *(Take B: "Drink your coffee.")* No change. |

**What neither branch does:** it never lets Mara leave her post, and neither bet ending changes how she greets him tomorrow beyond the section A tier table.

### P3. Beat 5: Benji's wrong drink (once)

*Trigger:* visit 1 or 2, during a rush (three NPCs in line). Section D has the setup, the four options and the reactions. This is the assembled sequence.

1. **Setup:** BENJI\*: "One oat-milk-half-caf-extra-hot-no-foam-wait-yes-foam... oh no." Then he sets down a tea: "I am so sorry. That's... that's a tea. I don't know how that happened. I've never made tea."
2. **Prompt:** `Benji handed you the wrong drink. The line's watching.` **Options:** Decent, Dismissive, Pushy, and (Familiar only) Teasing.
3. **Outcomes:** the section D table verbatim, plus this **aftermath beat** for each, so no branch ends in silence **[NEW]**:

| option | aftermath (10–20 seconds later, still at the counter) |
|---|---|
| Decent | BENJI\* *(under his breath, to the tea)*: "You and me, buddy." / MARA *(refilling the cups, no look)*: "Don't let it go to your head." *(Take B: she says nothing, sets a cookie by his saucer.)* **Effect:** Benji\* is friendly for the rest of the game. |
| Dismissive | BENJI\* *(to the customer behind Jules)*: "Next?" *(He's quieter for the rest of the shift.)* No flag beyond the `curt` mark. |
| Pushy | MARA *(to the whole line)*: "He's new. We were all new." *(Beat. The room stays quiet for four seconds. This is the quiet beat. No joke.)* Then the line moves. If Jules pushes again, `mc_g_w1`. |
| Teasing | BENJI\*: "Do you always do this? Turn mistakes into a *bit*?" JULES: "Only the good ones." MARA: "He means it as a compliment, Benji. He's bad at those." |

**Why no joke after the Pushy beat:** darkness guide, "one quiet beat." The scene gives the player a second to hear what that sounded like.

### P4. Beat 6: Counter talk (the topic menu) **[NEW]**

After the order, if the line is short, Jules can linger. Prompt: `Mara's wiping the counter. The line is short.` Four slots, used topics drop off, one rapport tick per shift whichever topic is picked. **If the `railing` flag is set, that priority line from section C plays first** and takes one of the slots.

| # | Topic | Script | Effect |
|---|---|---|---|
| 1 | `Ask about the Last Bus Fund` | JULES: "Forty dollars is a real fund?" / MARA: "It started as a joke. Now it's a fund. Gus counts it every month and calls it a rounding error." / JULES: "What's the goal?" / MARA: "A bus that doesn't get cut. The dean says it's 'under review'. I say 'under *my* eye.'" | seeds the essay; no flag |
| 2 | `Ask about the machine` | JULES: "Why Hephaestus?" / MARA: "Smith god. Fixes everything but the steam wand." / JULES: "And the milk jug?" / MARA: "Hera. She's always cold." / JULES: "...She's *always* cold?" / MARA: "She's a milk jug, Jules." *(Take B: MARA: "June named him. I never changed it.")* | none |
| 3 | `Ask about the crossword guy` | RAFA\*: "I'm right here." / MARA: "He's here every Tuesday, and every Tuesday he's 'almost done.'" / RAFA\*: "It's a *marathon*." / MARA: "It's a crossword." | none |
| 4 | `Just stay a minute` | Nobody's timing you. Mara hums while she wipes. *(She does not talk; this is the quiet slot. One line from the section C default pool fires after 20 seconds: "Half this block is people who were 'just passing through.'")* | rapport tick |
| *(Familiar)* | `Show her a gesture` | See `09_first_playable_banter.md`, section **C4** (Mara's gesture judge lines) for Mara's judge lines ("Dramatic Bow: 9/10"). | uses the wheel |

**Exit from the topic menu:** the player leaves the counter any time. There's no forced end.

### P5. Beat 7: The smug customer (once, after beat 5 resolves)

1. **Setup:** CUSTOMER (smug): *(snaps fingers)* "Hi, yes, sweetheart, I asked for *seven* pumps of vanilla. This is clearly six." / "Do you know who my father donated a sign to?"
2. **Prompt:** `Someone's snapping at Mara.` **Options:** Punch up (words), Stay out of it, Laugh along.
3. **Outcomes:** section D table verbatim, plus the **aftermath**:

| option | aftermath |
|---|---|
| Punch up | RAFA\*: *(not looking up from the crossword)* "Eleven across: 'A thing to be on the right side of.' ...History." / BENJI\*: *(whispering)* "Did you see his *face*?" Mara's line from section D ("Seven pumps. On the house. Have a *blessed* day.") plays first. |
| Stay out | The customer leaves. Benji\*: *(small)* "That was scary." MARA: "That was Tuesday." *(Take B: she hands Benji a cup of water without a word.)* |
| Laugh along | The room goes quiet for three seconds. BENJI\* looks at the floor. This is the quiet beat. No joke. Then the line moves. *(boundary: caution, per section D)* |

**C09 note:** the customer never gets a name and is never "someone's henchman." He's a rude guy with a sign for a dad.

### P6. Beat 8: Lunch after workshop (optional; on her schedule)

*Offer:* `Mara's on lunch at the window table.` → `Sit and have lunch with Mara` / `Just say hi`. If he just says hi: MARA: "Okay. Hi. Come sit when you're ready." *(no pressure, no loss)*.

**Opening:** section E (the `workshop_day` line or "Sit. The essay can wait ten minutes.").

**Lunch topic menu** (four slots; used topics drop off; `[E]` always gets up):

| # | Topic | Script | Effect |
|---|---|---|---|
| 1 | `Tell me about the last bus` | MARA: "Closers ride it. The dish guy, two nurses off the clinic shift, me on my nights. Count us." / JULES: "Can I quote you?" / MARA: "Put my name on it. Spell it right." / *(Take B: "You can. Just don't make me sound like a speech.")* | `quoted_mara = true` **[NEW, used in file 04]**. Rapport +1. |
| 2 | `Your grandpa drove a bus?` **[NEW, C17]** | MARA: "Back when this was a community college with a gravel lot." *(beat)* "He said you can tell what a town thinks of you by whether the last bus waits." *(Quiet beat. Nothing follows it.)* | Rapport +1. Seeds Gus\*. |
| 3 | `What's in the Oracle Muffin, really?` | MARA: "I'm not allowed to say. June bakes it. June says 'tradition.' I say 'blueberry, probably.'" / JULES: "That's not an answer." / MARA: "It's the Oracle. It's never an answer." | none |
| 4 | `Just eat` | The section E lunch pool fires. Mara's raccoon line, the mustard-on-your-elbow line, and one from section E's Familiar-only list if the tier allows. *(Take B: she slides the napkins over.)* | rapport tick |

**End of lunch:** her schedule, not the player's. MARA: "Back on bar! Stay as long as you want, the table's yours." *(build)* / ALT: "Duty calls. Hephaestus gets lonely. Table's yours, raccoon."

### P7. Beat 9: Leaving, and the hand-off

Jules can leave through the door at any time. Exit lines depend on the day's outcomes (pick the highest-priority row):

| priority | condition | MARA's line |
|---|---|---|
| 1 | The boundary is `withdrawn` | *(nothing; she's at the machine)* |
| 2 | He was pushy, or laughed along | "See you tomorrow." *(flat; polite; no banter)* |
| 3 | He was decent to Benji\* or punched up | "Come back, Jules. Benji will make you tea on purpose." *(Take B: "Come back.")* |
| 4 | He stayed to talk or ate lunch | "Good lunch. Don't tell Rafa I like you." / RAFA\*: "I heard that." |
| 5 | Default | "Night, Jules. Don't be late, Hephaestus notices." *(only if it's evening)* / "Later, Jules." |

**Hand-off lines** (no forced route; these are just what's next):
- **First lab:** if he hasn't unlocked the parser, a bulletin card on the counter reads *"CS 101: Does the last bus run empty? Open your PC."* → `05_intro_python_lab_pc.md`.
- **Last bus:** if it's 23:00 or later: *Cafe Row clock: 23:15. The last bus leaves in half an hour.* This does **not** tell Jules to go. It's the street's clock. If he shows up at the stop, Mara is there only if it's her shift: `04_last_bus_essay.md`.
- **Essay:** if he has the first lab done, a bulletin card says *"Writing Workshop, 10:00 sharp. Tomorrow."* The workshop in file 04 follows.

### P8. Outcome ledger

| moment | Mara rapport | Boundary | Service staff | New flags |
|---|---|---|---|---|
| Pay the bet | +1 | none | none | `latte_bet="settled"` |
| Pay and tip the fund | +1 | none | none | `latte_bet="settled"`, `tipped_fund` **[NEW]** |
| Benji, Decent | +1 | none | `up`, private | Benji\* friendly |
| Benji, Pushy | −2 | `caution` | `down`, public | Benji\* afraid |
| Smug customer, Punch up | +1 | none | `up`, public | none |
| Smug customer, Laugh along | −2 | `caution` | `down`, public | none |
| Lunch: quote me | +1 | none | none | `quoted_mara` **[NEW]** |
| Lunch: grandpa | +1 | none | none | none |

**Never can:** (1) Mara follows Jules out of the cafe, (2) she turns up at his place, (3) she makes the player stay. All three are blocked in the script, on purpose.

### P9. What this scene teaches the player
- **Small kindness is cheap and noticed.** Benji\*'s tea is the whole lesson.
- **You can say no to a joke.** Staying out is allowed and has no punishment.
- **The cafe never closes on you.** Every topic ends when you want it to.
