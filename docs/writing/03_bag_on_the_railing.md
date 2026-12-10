# 03 · The Bag on the Railing (cafe steps)

**Status: complete draft (v2, Dec 5, 2026).** Read **section P** (the playable script, at the bottom) first: it puts the whole scene in beat order with choice branches, fight steps, outcomes and a transition out. Sections A–G are the line library that script draws from, and they are unchanged. For Issac to review. Nothing here is in the build.

**Remaining open questions (short list; the long list is below):**
1. **[C09] Villains.** Tanner\* stays a placeholder bully, not a campaign villain. Both stays until Issac decides.
2. **Names:** Tanner\*, Pip\*, and the self-title "Lord of the Steps" (Issac can trim later; t207u).
3. **Faction mapping:** `standing_seniors` vs. the design doc's "Prestige cliques".
4. **Where Mara works:** she watches through "the window", which only works if the railing is on her cafe's steps (see file 02).
5. **"Talk him down"** (section E / P5) is an optional fourth option, not in the design doc. Issac can keep or cut.
6. **Engine asks in section P** (a TAUNT step, a prop grab, a yield at 1 heart): all **[NEW, needs Issac OK]**, Gamer Grok's call. Banter for them is already in `09_first_playable_banter.md`.


**Tone:** Fable-style. The bully is a pompous self-crowned "lord" who gets deflated, the crowd is a Greek chorus, and the fight is slapstick. The morality is still real: punch up, and it costs something to punch down. PG-13. No grim injuries.
**Design doc beat:** 3 (public humiliation in progress: stop the senior, walk past, or pile on), plus the faction table in Morality and reputation.
**Engine hooks it maps to (read-only reference):** `beats.gd` `_railing_tick()`, `_start_fight()`, `_fight_tick()` (`senior_hp = 3`, wind-up 0.6 s, a knockback), `_resolve_railing(i)`, with the menu `["Stand up to him (punch-up)", "Walk past", "Pile on (tug the strap higher)"]`. Flags: `railing` (`"punch_up"` / `"walk_away"` / `"pile_on"`), `standing_first_years`, `standing_seniors`, `free_drink`, Mara `rapport` and `boundary_until`. The window is 16:00–22:30, and walking more than 20 m away counts as walking away.

## Open canon questions and conflicts (read first)

1. **Names.** The build uses **Tanner\* (senior)** and **Pip\* (first-year)**. Both are placeholders, and this draft keeps them. Tanner's self-title, **"Lord of the Steps"**, is **[NEW, needs Issac OK]**.
2. **Bag or hands.** The design doc says "bag (or hands)". The build and this draft use only the bag, which keeps it slapstick under the new tone. Beat 8 ("the one who ties people up") is where restraining people gets dealt with.
3. **Faction names.** The build tracks `standing_first_years` and `standing_seniors`. The design doc's factions are "First-years and vulnerable students" and "Prestige cliques". This draft treats "seniors" here as the prestige-clique hangers-on. Is a "Seniors" faction canon, or should it map to Prestige cliques or the Harbor Charter?
4. **Mara witnessing it.** The build has Mara see it "through the window". That only works if the railing is on *her* cafe's steps. See open question 1 in file 02 about where she works.
5. **[C09 pending] Villains.** Tanner\* is the railing senior from the build, not a named campaign villain. Peyton's C09 proposal would merge him with Cassian/the Harbor Charter, but Issac hasn't decided. Nothing here locks that in.
6. **A non-violent punch-up** (talking him down) isn't in the design doc. I left it out and kept the three canon resolutions. There's an optional idea at the bottom marked [NEW].

## Speaker tags
`TANNER*` (senior; loud, pleased with himself), `PIP*` (first-year; the bag's owner, earnest, holds a lot of snacks), `CROWD` (generic onlookers, the chorus), `MARA` (only through the window or later at the counter), `JULES`.

---

## A. Approach (`_railing_tick`, within 9 m)

**First sighting** (plays once; build line first)
| id | speaker | line |
|---|---|---|
| br_a1 | TANNER* | "Jump for it, freshman! Higher!" *(build)* |
| br_a2 | TANNER* | "Behold! The Lord of the Steps has claimed tribute!" *(bag swings from the railing, tied off with its own strap)* |
| br_a3 | PIP* | "C'mon, my laptop's in there..." *(build)* |
| br_a4 | PIP* | "And my lunch. And my *notes*. And a library book that's due *today*." |

**Loop barks while Jules is near and hasn't decided** (every 9 seconds, no repeats)
- TANNER*: "Jump, little squire! Jump like your GPA depends on it!"
- TANNER*: "The tribute stays on the railing until I'm entertained. I'm hard to entertain."
- PIP*: *(jumps, misses)* "I was so close. I was *so* close."
- PIP*: "Please. It's got a sandwich. It's a *good* sandwich."
- CROWD: "Oof."
- CROWD: "Somebody should do something." / "Yeah, somebody." *(nobody moves; Greek-chorus energy)*
- CROWD: "Is this a performance art thing?"
- TANNER* *(spotting Jules)*: "You! New guy! Want to see a first-year do a triple jump?"

**Prompt** (build text, plus an optional ALT)
> A senior tied a first-year's bag to the cafe railing. People are watching.

**ALT (NEW):** `The self-crowned Lord of the Steps has taken a first-year's bag hostage on the railing. The crowd is watching to see what you do.`

1. `Stand up to him (punch-up)`
2. `Walk past`
3. `Pile on (tug the strap higher)`

---

## B. Resolution 1: Punch up (fight; `senior_hp = 3`)

**Start** (`_start_fight`)
- JULES: "Give the kid his bag."
- TANNER*: "Oh, you wanna be a hero? On the cafe steps?" *(build)*
- TANNER* ALT: "A challenger approaches! Fine. I accept your duel, peasant."
- JULES: "It's not a duel. It's a guy and a bag."

Toast (build): `PUNCH-UP: [F] punch (get close) · move or jump to dodge his swing`

**Fight barks**
| moment | speaker | lines (pick one) |
|---|---|---|
| Tanner winds up | TANNER* | "Hnnngh—" *(build)* / "Behold my mighty—" / "Feel the wrath of—" |
| Tanner lands a hit | TANNER* | "Sit DOWN, hero." *(build)* / "That's how we do it on the steps!" |
| Tanner misses | TANNER* | "Whoa— missed!" *(build)* / "The railing moved! The RAILING moved!" |
| Jules lands hit 1 | TANNER* | "Ow! Okay! That was a warning punch, right? Right?" |
| Jules lands hit 1 | CROWD | "OHHH." |
| Jules lands hit 2 | TANNER* | "Not the jacket! It's *suede*!" |
| Jules lands hit 2 | PIP* | "Careful! My bag's right there! ...Also go get him!" |
| Jules gets knocked back | CROWD | "He's down! ...He's up! He's fine!" |
| Jules gets knocked back | JULES | "I meant to do that." |
| Jules lands hit 3 (down) | TANNER* | "Okay! OKAY! It's just a bag!" *(build)* |
| Jules lands hit 3 (down) | TANNER* ALT | "I yield! The Lord of the Steps yields! I'm abdicating!" |

**Aftermath** (`_resolve_railing(0)`)
| id | speaker | line |
|---|---|---|
| br_pu1 | JULES | *(unties the strap and hands it over)* "One bag. Sandwich intact. Mostly." |
| br_pu2 | PIP* | "You got it down! Thank you. I owe you one." *(build)* |
| br_pu3 | PIP* | "That was like... a knight thing. You're like a knight. A tired knight." |
| br_pu4 | JULES | "Return your library book." |
| br_pu5 | PIP* | "Yes sir. Sir Jules. Okay, I'll stop." |
| br_pu6 | TANNER* *(limping off; `_railing_leave_t`)* | "This isn't over! ...It's mostly over. My ride's here." |
| br_pu7 | CROWD | "Did that just happen?" / "Somebody tell the Herald." / "I *said* somebody should do something." |
| br_pu8 | MARA *(through the window; she taps the glass and gives a thumbs up, and doesn't leave the counter)* | *(no line; a gesture only)* |

Toast (build): `Punch-up: you stood up to the senior. First-years +1 · Seniors -1 · Mara saw it (next drink's free).`
**ALT toast (NEW):** `You dethroned the Lord of the Steps. First-years +1 · Seniors −1 · Mara saw it through the window (next drink's on the house).`

**Ongoing effects and reactions** (after the punch-up)
- Pip\* becomes a regular on the cafe steps from 14:00 to 17:00 (the build already does this: `pip_regular`). His barks:
  - "Sir Jules! I returned the book! Only two days late!"
  - "I saved you half my sandwich. Kidding. I ate it. But I thought about saving it."
  - "Tanner says hi. He doesn't. He walks the long way now."
- First-years (generic): "That's the guy from the railing." / "He's nice. Scary nice." / "Is it true you beat a senior with one hand? Pip says one hand."
- Seniors and clique (generic): "Watch it, railing guy." / "Tanner says you sucker-punched him. Tanner also says he can bench three hundred."
- Mara: the next drink is free (`free_drink`). See file 02, section C, line 1.
- Theo\*: see file 01, section D.

---

## C. Resolution 2: Walk away (`_resolve_railing(1)`, also fires if Jules walks more than 20 m away)

| id | speaker | line |
|---|---|---|
| br_wa1 | PIP* | "...Thanks for nothing." *(build)* |
| br_wa2 | TANNER* | "Smart man! Knows a lord when he sees one!" |
| br_wa3 | CROWD | "Huh." / "Guess nobody's doing anything." |

Toast (build): `You walked past. Pip* will remember.`
**ALT toast (NEW):** `You walked past. The bag stays on the railing. Pip will remember. So will the railing.`

**Ongoing effects and reactions**
- Pip\* barks (no menu, just passing):
  - "Oh. Hi." *(looks away)*
  - "Got my bag back eventually. A janitor did it. With scissors."
  - *(much later, if Jules punches up anywhere else)* "...Heard you helped someone. Cool. Cool cool cool."
- Mara (only once): see file 02, section C, line 2.
- No faction change in the build. **Suggestion:** a small hit to First-years trust ("fewer witnesses"), per the design doc: "a worse name when you need one."

---

## D. Resolution 3: Pile on (`_resolve_railing(2)`)

| id | speaker | line |
|---|---|---|
| br_po1 | JULES | *(tugs the strap higher)* |
| br_po2 | TANNER* | "Ha! You're alright, new kid." *(build)* |
| br_po3 | TANNER* | "A worthy squire! Welcome to the court of the steps!" |
| br_po4 | PIP* | *(very quietly)* "...Wow. Okay." |
| br_po5 | CROWD | "Yikes." / "That's cold." / "Is that the guy from the laundromat?" |
| br_po6 | MARA *(through the window; she sees it, stops, turns her back to the glass)* | *(no line)* |

Toast (build): `You piled on. Seniors +1 · First-years -1 · Mara saw it through the window (she's done with you for a day).`

**Ongoing effects and reactions**
- Mara: withdrawn for 1 in-game day (`mc_g_w1`), then caution. See file 02, section G.
- Tanner\* becomes friendly in a way that should feel bad:
  - "My squire! Got another freshman at four. You in?"
  - "We should hang out. I've got a whole list of railings."
- First-years: "Don't. That's Tanner's guy." / *(they stop talking when he walks by)*
- Pip\* (avoids Jules, keeps his bag in front of him): no line. Just a held look, then he leaves.
- Design doc rule: prestige cliques invite him into their crueler version ("Invitation into the cruel version of the clique"). Hook line, said by a clique senior: "Tanner says you're fun. Mixer Friday. Bring a freshman." **[NEW hook, C09 pending: the crew's name is left blank until Issac settles the villains.]**

**Redemption beat** (optional, NEW). If Jules later buys Pip\* a drink at the counter, or helps him in beat 4 (the locked lab):
- PIP*: "...Why are you being nice now?"
- JULES: "Because I wasn't before."
- PIP*: *(beat)* "...Okay. That's fair. I'm still a little mad."
- JULES: "That's fair too."
*(This restores Pip's barks to neutral. It doesn't erase the pile-on in the faction ledger: public cruelty and private kindness don't cancel.)*

**Quiet beat (darkness guide: "consequences, not costumes").** The first time Jules walks past the empty railing after piling on, play no music, just the cafe hum, and show a frayed strap end still knotted to the bar. No line, no toast. Normal barks resume after about 5 seconds. Redemption takes actions over time, not one button: this beat keeps playing until the redemption beat above has happened.

---

## E. Optional idea (NEW, not canon): "Talk him down"
A fourth option, gated behind the Composition track or a Familiar-tier Mara: `Out-talk him (Composition)`.
- JULES: "Lord of the Steps. That's a great title. Who gave it to you?"
- TANNER*: "I... gave it to me."
- JULES: "So it's self-published."
- CROWD: "OHHHH."
- TANNER*: *(unties the bag himself, mortified)* "Whatever, it's not even a good bag."
It counts as a punch-up for factions but gives no Athletic habit, and it fits a player who'd rather win with words. Issac's call.

---

## F. Optional addition from file 07 (Izack campaign mining): petty titles `[NEW, needs Issac OK]`
Appended only. Hook ref: H8 (petty titles), from `07_izack_campaign_mining.md`. In the campaign Izack is made "Petty King of Avalon" (p395); here a bully's self-crowned title is the joke. It touches **no villain** and doesn't touch C09.

**Extra Tanner\* bark (approach loop)**
- TANNER\*: "Bow, freshman! By decree of absolutely nobody, I'm a Petty King!"
- CROWD: "Petty is right."

**Extra line after the punch-up**
- CROWD: "The Petty King of the Steps got dethroned!" / PIP\*: "He's the Petty... *Former* King." / TANNER\* *(limping off)*: "I'm in exile! It's a political thing!"

**Optional Habits title unlocked by the punch-up (UI text)**
- `Title earned: Dethroner of Petty Kings`

---

## G. Optional addition from file 08 (*Six Tongues* mining): the denied petition `[NEW, needs Issac OK]`
Appended only. Hook ref T8 is to `08_six_tongues_mining.md`. A **shape** of "a good kid the system failed" (Theme B) with **no villain**: nobody is blamed, and Tanner\* and the railing scene are untouched. **C09 untouched.**

**Cafe-steps bulletin board (examine; quiet, no joke on top)**
- *Examine petition:* A petition in careful block capitals. The idea is good: it asks for a fix to a real campus problem. The stamp across it says DENIED: TONE. Somebody has added "(it was fine)" in pencil.
- *Optional second look after the player picks "walk away" or "punch up":* A new line in the same pencil: "(still fine)".

---

## P. THE PLAYABLE SCRIPT (complete draft) `[NEW, needs Issac OK]` where marked

**How to read this:** the cafe-steps scene in play order. Existing lines are referenced by **section and id** (A–G above) so nothing is duplicated. New connective lines have ids like `brp_xx`. *(build)* marks lines already in the build. Banter pools for taunts, props, yield, lose and flee live in `09_first_playable_banter.md` sections F and C; this script says *when* they fire. **C09 stays open:** Tanner\* is a placeholder senior, never a named campaign villain. **C17 stays open:** Mara is only a gesture through the window, no spoken personality line. Habits rule: she never leaves the counter to join the fight.

**When this plays:** first time Jules walks within 9 m of the cafe railing between 16:00 and 22:30, typically Day 2 afternoon after the counter scene (file 02). The window stays open until he resolves it or walks more than 20 m away (that counts as walking away).

### P0. Beat map

| # | Beat | Fires | Text | Flags and state |
|---|---|---|---|---|
| 1 | First sighting | once | section A, br_a1–br_a4 | none |
| 2 | Examine the steps | optional, any time before the choice | P1 (petition T8, bag, crowd) | none |
| 3 | Loop barks | until a choice | section A loop + F (petty titles) | none |
| **4** | **THE CHOICE** | once | section A prompt | none yet |
| 5A | Punch up | choice 1 | P2 (taunt, brawl, yield or win or lose) | `railing="punch_up"`, first-years +1, seniors −1, `free_drink`, `athletic` if the fight is won with fists |
| 5B | Walk past | choice 2, or walk >20 m | section C | `railing="walk_away"` |
| 5C | Pile on | choice 3 | section D + P4 | `railing="pile_on"`, seniors +1, first-years −1, Mara withdrawn 1 day |
| 5D | Talk him down | optional 4th **[NEW]** | section E | counts as punch-up for factions, **no** `athletic` |
| 6 | Aftermath and the block | after any resolution | P6 | `pip_regular` on punch-up |
| 7 | Transition | after beat 6 | P7 | none |

### P1. Beats 1–3: Arrival, examines, loop

**Staging:** Pip\* jumps for a bag tied to the cafe railing by its own strap. Tanner\* leans on the rail in a sash. A small crowd has gathered, chorus energy, nobody moving. Mara is visible through the cafe window, still at the counter.

Play br_a1–br_a4 once. Then the loop barks in section A, plus the petty-title extras from section F:
- TANNER\*: "Bow, freshman! By decree of absolutely nobody, I'm a Petty King!"
- CROWD: "Petty is right."

**Examine (any order, optional):**

| object | line |
|---|---|
| The bag | *Examine:* A worn backpack, swinging. A library sticker. A crushed sandwich shape. A strap doing work it was never designed for. |
| Tanner\*'s sash | *Examine:* A sash that started life as a table runner. "LORD OF THE STEPS" in marker. The S in STEPS is backwards, once. |
| Cafe-steps bulletin board (T8) | *Examine petition:* A petition in careful block capitals. The idea is good: it asks for a fix to a real campus problem. The stamp across it says DENIED: TONE. Somebody has added "(it was fine)" in pencil. *(Quiet. No joke on top. This is Theme B in an object, not a character. C09 untouched.)* |

### P2. Beat 4: The choice

Prompt (build, or the ALT in section A):
> The self-crowned Lord of the Steps has taken a first-year's bag hostage on the railing. The crowd is watching to see what you do.

| # | Option | Goes to |
|---|---|---|
| 1 | `Stand up to him (punch-up)` | Beat 5A |
| 2 | `Walk past` | Beat 5B |
| 3 | `Pile on (tug the strap higher)` | Beat 5C |
| 4 | `Out-talk him` **[NEW, optional]** | Beat 5D. Hide this option if Issac cuts section E, or gate it behind Composition / Familiar-tier Mara, per section E. |

Nothing forces a fight. Walking away is a complete ending. Pile-on is allowed and has a real cost.

### P3. Beat 5A: Punch up (taunt, brawl, yield, win, or lose)

Fight state from the brief: **TAUNT → BRAWL → RESOLVE**. 3 hearts, 0.6 s wind-up, knockback. Punching up never works on Pip\* (no punching down). A fight can't soft-lock: he yields, Jules goes down, or the fight ends within 60 seconds.

**3a. Start.** Section B start lines (Jules: "Give the kid his bag." Tanner\* build or ALT). Toast (build): `PUNCH-UP: [F] punch (get close) · move or jump to dodge his swing`.

**3b. TAUNT step [NEW, engine ask].** Before the first swing, Jules can pick a style. Pools are in file 09, `taunt.knight`, `taunt.greek`, `taunt.scifi`. **`taunt.scifi` stays: keep for now, trim later (Issac 12/5).**

Menu (or one random line from the chosen style):
- `Knight`: "Unhand the satchel, foul knave!" *(brief)*
- `Greek`: "You've angered Zeus, and also me."
- `Sci-fi`: "Initiating bag-rescue protocol. Stand by."

Tanner\* answers from `taunt.enemy.reply` (the brief's "Did you just call me a KNAVE?" is the default for knight). If `athletic ≥ 1` (couch wrestle), he may flinch: file 09 `taunt.enemy.flinch_athletic` ("...You look like you lift. Do you lift?").

**Point & Laugh during the taunt or after a win is allowed at Tanner\*** (punching up). **Keep for now, trim later (Issac 12/5).** At Pip\* or the crowd's first-years, the wheel blocks it (file 09 C3).

**3c. BRAWL.** Use the fight barks in section B. Pick one line per moment, no immediate repeats. File 09 `fight.crowd` and `fight.crowd.pip` can fire between hits.

**Prop grab [NEW, engine ask], once per nearby prop:** the A-frame menu sign or a cafe chair. File 09 `fight.prop.grab` / `hit` / `shield`. Next hit = 2 damage, comic bounce, no injuries. The sign can block one of Tanner\*'s hits ("TODAY'S SPECIAL: DENIED."). Trying to use a prop on Pip\* is blocked: `fight.prop.pip_refuse`.

**Yield [NEW, engine ask], when Tanner\* is at 1 heart:** prompt `Let him yield` / `Finish it` / `Beg off`.
- Yield: he drops to one knee (file 09 `fight.yield.tanner`, or br_pu table ALT "I yield! The Lord of the Steps yields!"). Counts as `punch_up`. **No extra athletic.** Mara rapport +1 (brief). Then skip to 3e.
- Finish it: land hit 3 (br_pu table, "Okay! OKAY! It's just a bag!"). Athletic +1.
- Beg off: file 09 `fight.beg_off`. The fight ends in a comedic standoff; resolve as a walk-away *unless* the bag is already down, in which case it still counts as punch-up (Jules got the bag, then stopped). Prefer: bag already untied → punch-up; bag still up → Jules can still take walk-away or go back in. Gamer Grok's call; don't soft-lock.

**Lose or timeout:** file 09 `fight.lose.*` and `fight.timeout`. **Not a game over.** Pip\* helps Jules up. The bag can still come down (a janitor later, or Pip\* gets it after Tanner\* gets bored). Flag: leave `railing` unset until Jules either walks away or gets the bag some other way the same afternoon; **or** set a soft `railing="walk_away"` if he leaves, so the window doesn't hang open. Prefer the second, with Pip\*'s later "Got my bag back eventually. A janitor did it. With scissors."

**3d. Win aftermath.** Section B, br_pu1–br_pu8. Fold in section F: CROWD: "The Petty King of the Steps got dethroned!" / PIP\*: "He's the Petty... *Former* King." / TANNER\* *(limping off)*: "I'm in exile! It's a political thing!"

**Pip\* knights Jules with a baguette** (brief; file 09 `fight.pip.knighting`): PIP\*: "By the power of this baguette, I knight thee." Optional, once. Then br_pu4–br_pu5 ("Return your library book." / "Yes sir. Sir Jules. Okay, I'll stop.").

**Pigeons** scatter in a cartoon burst (`fight.pigeons`). Mara's thumbs-up through the window (br_pu8): a gesture only, she does not come out.

Toast: build, or ALT: `You dethroned the Lord of the Steps. First-years +1 · Seniors −1 · Mara saw it through the window (next drink's on the house).` Optional Habits title (section F): `Title earned: Dethroner of Petty Kings`.

**3e. Point & Laugh after the win** is allowed at Tanner\* (file 09 `fight.point_laugh.tanner`): "I'm not red! It's the lighting!"

### P4. Beats 5B and 5C: Walk away, pile on

**Walk away.** Section C, verbatim. Toast (build or ALT). Pip\* will remember. Suggestion from section C still stands: a small First-years trust hit, Gamer Grok's call. **Petition second look (T8):** if Jules already examined the petition, a new pencil line appears: "(still fine)". Same if he punched up. Not if he piled on.

**Pile on.** Section D, verbatim. Toast (build). Mara turns her back to the glass (no line). Tanner\* becomes friendly in a way that should feel bad.

**Quiet beat (darkness guide, no joke on top):** the first time Jules walks past the empty railing after piling on, play no music, just the cafe hum, and show a frayed strap end still knotted to the bar. No line, no toast. Normal barks resume after about 5 seconds. This keeps playing until the redemption beat in section D (buy Pip\* a drink, or help him in the lab).

Public cruelty and private kindness don't cancel: the redemption restores Pip\*'s barks to neutral, not the faction ledger.

### P5. Beat 5D: Talk him down (optional, section E)

Play section E in order. Counts as punch-up for factions, no Athletic habit, bag comes down, Pip\* is grateful (use a shorter br_pu2: "You got it down! Thank you. I owe you one."). No baguette knighting unless Issac wants it; a verbal win is the joke. Tanner\* leaves mortified, not limping.

### P6. Beat 6: Aftermath on the block

Ongoing reactions are already in sections B, C and D (Pip\* regular, first-years, seniors, Mara's free drink or withdrawal, Theo\*'s callback in file 01 D, file 02 section C priority lines, file 06 context pools `after:punch_up` / `after:walk_away` / `after:pile_on`).

If Jules goes straight into the cafe after a punch-up: file 02, `free_drink` order line, and Mara's small talk line 1 ("Pip came in after... he said 'kind of a knight.'").

### P7. Transition out

No forced route. The player is free on Cafe Row.
- **Cafe:** file 02, if not already done today.
- **PC / lab:** file 05. After a punch-up, Pip\*'s thank-you mail may be waiting (file 05, message 5). After a pile-on, no mail from Pip\*.
- **Last bus / essay:** file 04. The railing flag can be mentioned at the hearing only as atmosphere, never as evidence.

Cut on the pigeons, or on the frayed strap, or on Pip\* hugging his sandwich. Life continues.

### P8. Outcome ledger

| choice | `railing` | First-years | Seniors | Mara | Athletic | Leaves behind |
|---|---|---|---|---|---|---|
| Punch up, fight won | `punch_up` | +1 | −1 | `free_drink`, +1 rapport if he yielded | +1 if finished with fists, 0 if yielded | Pip\* becomes a regular; baguette optional; title optional |
| Punch up, talked down | `punch_up` | +1 | −1 | `free_drink` | 0 | A laugh; Tanner\* leaves on his own feet |
| Walk away (or lose and leave) | `walk_away` | 0 or a small trust hit | 0 | one quiet line, later (file 02 C2) | 0 | Pip\* remembers; a janitor and scissors |
| Pile on | `pile_on` | −1 | +1 | withdrawn 1 day, then caution | 0 | The frayed strap; a mixer invitation with no crew name **[C09 pending]** |

### P9. What this scene teaches the player
- **Punching up is funny and costs the sash, not the person.** No grim injuries.
- **Walking away is allowed.** The game does not scold you with a lecture; Pip\* just remembers.
- **Piling on is allowed too,** and the cost is real and quiet, not a cutscene.
- **Nobody follows you.** Tanner\* has a ride. Mara has a counter. Pip\* has a sandwich.
