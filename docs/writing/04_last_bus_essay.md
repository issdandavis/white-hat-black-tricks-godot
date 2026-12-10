# 04 · The Last-Bus Essay: Interviews and the Hearing

**Status: complete draft (v2, Dec 5, 2026).** Read **section P** (the playable script, at the bottom) first: it runs the essay track in beat order (evidence in any order, the workshop, the Theme C temptation, the hearing, revision, and a hand-off). Sections A–H are the line library it draws from and are unchanged. For Issac to review. Nothing here is in the build.

> ## ALIGNED TO THE BUILD (Dec 5, 2026) `[needs Issac OK where marked]`
> Peyton's `docs/research/essay_hearing_spec.md` ("Hearing v2") and `hearing.gd` (v7, read only) are now the source for the hearing. This file was changed (backup `.bak-2026-12-05d`) to match:
> 1. **Venue:** the built **Student Union hearing room, with the dean presiding** (open 1:00 to 6:00 PM). The Civic Hall council room is dropped; it stays an optional later venue (Issac's call). The old CHAIR tag is now **COURT** (the voice that runs the rules and the Recess) or the **DEAN** where he presides.
> 2. **Season:** **the build says summer** ("Harbor State Summer Hearing"). The design doc and the ridership CSV say fall (Sept 1 to 28). **Season stays on Issac's open list** (index Q7). Lines here avoid naming a season except where quoting the build.
> 3. **Verdict:** counts **how many of the dean's two claims were broken** (the build's rule): 2 of 2 = **Strong** (`saved`, `bus_saved`), 1 of 2 = **Partial** (`partial`, tabled), 0 of 2 = **Weak** (`none`). `essay_position` (keep, change, replace) **no longer changes the grade**; it only changes what happens to the bus afterward (D7 variants). The Question (D3 to D5) is **Round 3** in the spec: no meter, no effect on the grade.
> 4. **Flags:** use the build's names where they exist (spec section 6.2). Mapping:
>
> | this file used (old, [NEW]) | now (build name) | note |
> |---|---|---|
> | `interviewed_driver` | **`interviewed_gus`** | asking Gus\* for his clipboard or about the closers. The clipboard card is also earned by **`rode_last_bus`** (ending a ride). |
> | `heard_bus_detail`, `rode_last_bus` | same (build) | |
> | `ran_transit` | same (build) | the `transit` tool |
> | `lab_passed` | same | new card `lab_receipt` |
> | `interviewed_dean` | same | new card `dean_unchecked` (choice 1, "Who checks the sensors?") |
> | `quoted_mara` | same ([NEW], not in the build) | new card `mara_quote`; asking first is required |
> | `named_riders` | same ([NEW]) | the optional tainted card `shift_list` (Step 2) |
> | `essay_position` | same ([NEW]); **cosmetic, not graded** | only picks the after-the-hearing variant |
> | `essay_revised` | build: `hearing_revised` | one essay revision |
> | (build only) | `hearing_attempts`, `hearing_score`, `hearing_done`, `hearing_result`, `bus_saved` | set by the build; this file does not set them |
>
> 5. **The full hearing script** (statements, press replies, laurel leaves, the Recess, hints, stamps) is `13_essay_hearing.md`. Sections D1 to D7 here are the line library for the opening, the Question round and the aftermath, and they play as written inside that shape.

**Remaining open questions (short list; the long list is below):**
1. **A simple hearing is in the build** (`hearing.gd`, v7): the Student Union hearing room, the dean presiding. This file now follows it. Civic Hall is dropped for now. OK?
2. **Season:** the build says **summer**; the design doc and CSV say fall. **Still on Issac's open list** (index Q7). Lines avoid naming one.
3. **Flags:** build names are used where they exist (`interviewed_gus`, `rode_last_bus`, `heard_bus_detail`, `ran_transit`, `hearing_revised`); still [NEW]: `quoted_mara`, `named_riders`, `essay_position` (cosmetic), `tipped_fund` (file 02).
4. **[C17] Mara's interview:** both takes are written. **[C09]** the sync-ping clue names nobody.
5. **The PROFESSOR can be Izack Thorne** (decided: same Izack as the campaign and the book, an elven warlock with dimensional storage magic; the "ordinary human namesake" option is closed, Dec 5). How much of the magic shows is up to Issac; `14_izack_office_hours.md` shows it lightly (a mug from a sleeve, chalk from nowhere).
6. **The empty stop is called Old Clinic (renamed Dec 5 [NEW, needs Issac OK]; Harbor End is the whole town, per applied C06).** It is empty "since they moved the clinic" up to the Union Steps stop, which the last bus still passes, so Mara's window line (the lit clinic) and Gus's line agree. The lab CSV still names this stop "Harbor End"; that would need the same rename later (Gamer Grok, Peyton). Invented; Issac can trim later.


**Tone:** Fable-style comedy for the interviews (pompous dean, deadpan driver, Mara). The hearing carries the darker thread from `docs/research/darkness_tone_guide.md`: **names versus erasure** (Theme A) and **the same skill that makes you good can make you wrong** (Theme C). The dark beat gets one quiet moment, with no joke on top. Then life comes back.
**Design doc sections:** "The last-bus essay", Composition ("grades how well evidence supports the claim… a revision can raise the mark"), and the core principle "Hanging out was already part of the education."
**Engine hooks it maps to (read-only reference):** `beats.gd` `workshop_start()` / `workshop_done()` (evidence words: count, clipboard, sensor, cafe row, closers, rider, manual, broken), `_ride_tick()` (`heard_bus_detail`, `rode_last_bus`), `terminal.gd` `lab` / `submit` / `transit`, `labs/last_bus_lab.py` (CHECKS `dean_avg`, `faulty_rows`, `corrected_avg_by_stop`, `busiest_stop`), and `campus_os/transit.py` (the sync-ping clue).

## Open canon questions and conflicts (read first)

1. **A simple hearing exists in the build** (`hearing.gd` v7: Student Union hearing room, the dean presiding, open 1:00 to 6:00 PM). An earlier draft of this file put the hearing in a Civic Hall council room; that is dropped. Ines\*'s line "Town council tonight. Bus schedule's on the agenda. Again." (`town_roster.gd`) can still hint at a *later* council venue.
2. **The dean and the professor have no names** in any doc. They stay `DEAN` and `PROFESSOR` here. Naming them is Issac's call.
3. **When it happens.** The build says **summer** ("Summer Hearing", an online "Summer Writing Workshop"). The design doc puts the essay in fall; the ridership CSV covers Sept 1 to 28, 2026. **Season stays on Issac's open list.** Lines here avoid naming a season.
4. **Departure time.** The build, tone bible and Gus\* say 23:45. The CSV's `depart` column says 23:50. Lines here use 23:45.
5. **Evidence numbers come from the real lab data** (`labs/data/last_bus_ridership.csv`, computed Dec 4):
   - Dean's average: **0.71** riders per stop.
   - **20** sensor failures, **all at Cafe Row**. A broken sensor logs 0.
   - Corrected average at Cafe Row: **4.04**. That's about 5–6 riders on Tue–Sat (cafe nights) and under 1 on Sun/Mon.
   - **Old Clinic stop (CSV: "Harbor End"): 0.0 every night.** Laundry Corner 1.5. Library Loop and Dorm Gate 0.5. Union Steps 0.64.

   If the data is regenerated, these lines need new numbers.
6. **Flags** (see the alignment table at the top): `interviewed_gus` (build), `interviewed_dean`, `quoted_mara` (asked her permission, [NEW]), `lab_passed` (read from the CampusOS receipt), `ran_transit` (build), `named_riders` ([NEW], section E, the Theme C temptation), `essay_position` (`keep` / `change` / `replace`; [NEW], cosmetic only), `hearing_revised` (build).
7. **[C09 pending] Villains.** The transit tool's sync-ping clue points at a later mystery. The hearing only notices it. **It doesn't name who's behind it.**
8. **[C17 pending] Mara.** Her interview has Take A (Coach) and Take B (Keeper) lines where her personality matters.

## Speaker tags
`DEAN` (presides), `PROFESSOR` (the hearing; asks the question), `GUS*` (bus driver), `MARA`, `JULES`, `COURT` (the voice that runs the rules, the leaf meter and the Recess; this was the CHAIR tag in the first draft), `OTTILIE*` (retired; counts buses from her porch; an optional public commenter).

---

## A. Interview: the Dean (optional; office hours, admin hall)

Comedy first: he's persuasive, smooth, and not a cartoon. The darkness guide says to let smart characters be persuasive about bad ideas.

| id | speaker | line |
|---|---|---|
| eb_d1 | DEAN | "Ah, a student journalist! Or essayist. Either way, a future alumnus. Future *donor*. Sit." |
| eb_d2 | DEAN | "You've seen the new sign? Harbor State *University*. Gold leaf. You can see it from the ferry." |
| eb_d3 | JULES | "I'm here about the last bus." |
| eb_d4 | DEAN | "Ah. The ghost bus." *(chuckles)* "It runs empty, Jules. The sensors say under one rider per stop. Point seven one. I have a chart." |
| eb_d5 | DEAN | *(the chart is framed)* |
| eb_d6 | JULES | "You framed the chart." |
| eb_d7 | DEAN | "Numbers are the closest thing we have to the gods. They don't lie, and they don't ask for raises." |
| eb_d8 | DEAN | "That bus costs what a lab assistant costs. Would you rather have a bus nobody rides, or a lab assistant who helps *you*?" |
| eb_d9 | JULES *(choice)* | 1. "Who checks the sensors?" 2. "Who rides it, though?" 3. "Fair point." 4. *(leave)* |

| choice | reply |
|---|---|
| Who checks the sensors? | DEAN: "Facilities. I assume. One assumes facilities." *(beat)* "Is that a gotcha? I love a gotcha. Very university." → `interviewed_dean`, gives the evidence word "sensor" |
| Who rides it? | DEAN: "According to the data? Nobody. According to anecdote? Everybody has a cousin." *(smiles)* "We don't run a college on cousins." → `interviewed_dean` |
| Fair point | DEAN: "A pragmatist! Put that on your résumé." → `interviewed_dean`. This sets no evidence. It's a trap answer, but the player can still argue Change later. |

## B. Interview: Gus\*, the bus driver (at the depot office 19:00–20:00, or on the bus)

| id | speaker | line |
|---|---|---|
| eb_g1 | GUS* | "Harbor loop. Sit anywhere." *(build)* |
| eb_g2 | JULES | "Can I ask you about the last run?" |
| eb_g3 | GUS* | "You can ask. I drive while you ask. I'm not stopping. Stopping's how you get behind." |
| eb_g4 | GUS* | "Counter by the door's been dead since spring. Beeps when you get on, then writes down nothing. Like a polite ghost." |
| eb_g5 | GUS* | "So I keep a clipboard. Tally marks. Every stop, every run. Twenty-two years. Nobody's ever asked to see it." |
| eb_g6 | JULES | "Can I see it?" |
| eb_g7 | GUS* | *(long beat, then hands it back over his shoulder without looking)* "...Huh. Look at that. Somebody asked." |
| eb_g8 | GUS* | "Cafe Row's the busy one. Five, six a night when the cafe's open. The closers, the dish guy, nurses off the clinic." |
| eb_g9 | GUS* | "Old Clinic? Nobody. Not since they moved the clinic up to Union Steps. I wave at the empty shelter. It doesn't wave back." |
| eb_g10 | JULES | "You know them? The riders?" |
| eb_g11 | GUS* | "I know their *stops*. Their names are their business." *(beat)* "Some of 'em I know anyway. You drive a road long enough, the road tells you." |
| eb_g12 | GUS* | "People call me Charon. Ferryman, takes you across, you know. I don't mind. Charon only had one route too." *(beat)* "Charon didn't have a dean, though." |

Sets `interviewed_gus`, gives the evidence words "clipboard", "manual", "Cafe Row", and the stop-level detail (the Old Clinic stop is empty). **[NEW: "since they moved the clinic" is invented to explain the empty Old Clinic stop (renamed from Harbor End). Needs Issac OK.]**

## C. Interview: Mara (at the counter during a slow hour, or on the last bus; her routine)

If Jules has already ridden with her, she already gave the core detail on the bus (`heard_bus_detail`). This scene adds **consent to be quoted** (`quoted_mara`).

| id | speaker | line |
|---|---|---|
| eb_m1 | JULES | "Can I quote you? For the essay." |
| eb_m2 | MARA [C17] | Take A: "Finally, my big break. Spell it M-A-R-A. Capital everything." / Take B: "...If it helps. Yes." |
| eb_m3 | MARA | "Here's the quote: the counter says nobody's on the bus because nobody's counting us." |
| eb_m4 | JULES | "Can I use the others? The dish guy, the nurses?" |
| eb_m5 | MARA | "Ask *them*. Don't put people in an essay just because they're on a bus." |
| eb_m6 | MARA [C17] | Take A: "I'll ask Ravi tonight. If he says yes, he'll want a better name in it. He'll say 'Lord Ravi.' Don't do it." / Take B: "I'll ask Ravi. He'll probably say yes. He likes being asked." |

Sets `quoted_mara`. **[NEW: the dish guy's name "Ravi\*" is a placeholder.]** This is the consent token from the design doc's ethics spine: no key, no entry. The same rule applies to quotes.

---

## D. The Hearing (Student Union hearing room, dean presiding; lingerable before it starts)

### D1. Before it starts (ambient, optional)
- COURT: "Item four. The last bus. Again. Please keep comments under three minutes, or under two if you're Ottilie."
- OTTILIE*: "I count the buses from my porch. Tell the dean I said so." *(build line)*
- DEAN *(to the room)*: "Friends! Neighbors! Future alumni!"
- GUS* *(back row, arms crossed, clipboard on his knee)*: *(no line; he came on his day off)*
- MARA *(only if it's her day off, per her schedule)*: *(she sits two rows back; nod only)*

### D2. Jules presents (the player's draft is summarized by `essay_position`)
- COURT: "The student. Go ahead. Breathe. Nobody bites. Ottilie bites, but rarely."

Jules's opening line depends on the position:
| position | Jules opens |
|---|---|
| keep | "I'm here to argue the last bus stays. Not because I like buses. Because the count is wrong." |
| change | "I'm here to argue the last bus changes: shorter loop, same time. The data says where people actually ride." |
| replace | "I'm here to argue we replace the last bus with something that fits the people who use it." |

### D3. The question (always asked; the professor stands up in the second row)

| id | speaker | line |
|---|---|---|
| eb_h1 | PROFESSOR | "One question, Mr. ...Jules. Just one." |
| eb_h2 | PROFESSOR | "Who did your count leave out?" |

*(Quiet beat: room tone only, about 2 seconds. Hold on Jules. No music.)*

### D4. Jules's answer, keyed to the evidence actually found
Check in priority order. Use **all** that apply, up to 3, then go to D5. This is the design doc rule: "the interview he actually did or the data gap he actually found, not a generic speech."

| evidence flag | Jules says |
|---|---|
| `lab_passed` | "The headline number is point seven one riders a stop. But twenty of those rows are a broken sensor logging zero. All twenty at Cafe Row." |
| `lab_passed` | "When you swap in the driver's hand count for the broken nights, Cafe Row averages over four. Five or six on nights the cafe's open." |
| `interviewed_gus` | "The driver's kept a clipboard tally for twenty-two years. I'm the first person who asked to see it." |
| `heard_bus_detail` or `rode_last_bus` | "I rode it. The counter beeps and records nothing. The people on that bus are real, and the machine says they're not there." |
| `quoted_mara` | "Mara, who closes the cafe, said it better: 'The counter says nobody's on the bus because nobody's counting us.' She said I could quote her." |
| `interviewed_gus` or `lab_passed` (change only) | "Old Clinic had zero riders every night for a month. That stop really is empty. Cut it, not the bus." |
| `interviewed_dean` | "The dean's chart is accurate. It's accurately measuring a broken sensor." |
| **none of the above** | "...The people who, um. Ride it? Probably?" *(This is the opinion-only path. See D6, the weak outcome.)* |

**The answer the professor is really waiting for** (plays after the evidence lines if Jules has at least one evidence flag):
- JULES: "It left out the closers. The dish guy. Two nurses off the clinic shift. People who work until the sign turns off." *(beat)* "A count that can't see people doesn't mean they're not there. It means they're not counted."

### D5. The professor responds (a quiet beat, then normal life)
| condition | line |
|---|---|
| 2 or more evidence flags | PROFESSOR: *(sits back down)* "Good. You found them by name, not by number." *(beat)* "That's the whole job." |
| exactly 1 evidence flag | PROFESSOR: "That's one source. It's a real one. Find a second, and nobody in this room can wave it away." |
| `named_riders` is true (see E) | PROFESSOR: *(quiet)* "And did the nurses say you could put their shift times in front of a council?" *(beat)* "Revise it." |

Then life comes back:
- OTTILIE*: "I could've told you all this from my porch!"
- COURT: "You *did*, Ottilie. Every month. Item five: the gulls."

### D6. The Dean's rebuttal (one line, based on the position)
| position | DEAN |
|---|---|
| keep, with evidence | "Well. Four riders. That's still a very expensive four." *(he's not wrong, and that's what makes him hard to beat)* |
| change, with evidence | "A shorter loop. Hm. Cheaper. ...I could live with cheaper." *(he likes it; it's the easiest to pass)* |
| replace, with evidence | "A shuttle? Who drives it? Who insures it? Who *pays* for it?" |
| any, no evidence | "So: feelings. Lovely. I also have feelings. Mine are on a chart." |

Jules's reply options (one choice, then the vote):
1. Keep: "Then put the four on your chart. They're more expensive to lose." *(requires `lab_passed` or `interviewed_gus`)*
2. Change: "Cut Old Clinic, keep Cafe Row. You save a stop, and nobody gets stranded." *(requires Old Clinic evidence)*
3. Replace: "A closer's shuttle from Cafe Row at 23:45, booked through the cafe. Same people, smaller van." *(stronger with `quoted_mara`; weak with nothing)*
4. "...I need to revise." → goes straight to E2.

### D7. Outcome and grade (aligned to the build: the verdict counts how many of the dean's two claims were broken)
| outcome | conditions | result text |
|---|---|---|
| **Strong** | **2 of 2 claims broken** (build `saved`; sets `bus_saved`). If the optional `shift_list` card was used (`named_riders`), the result is capped at Partial and the revise is forced (D5). | COURT: "Motion to keep the last bus pending a sensor repair. ...Carried." / Toast: `Essay: STRONG. Your claim stands on evidence you found yourself. The bus runs.` |
| **Partial** | **1 of 2 claims broken** (`partial`). **Tabled, not thrown out** (the tied-vote gag, spec section 8). One essay revision, then a second try. | COURT: "Tabled. A tie goes to the defendant. Bring the clipboard." / Toast: `Essay: PROMISING. One real source. You can revise.` |
| **Weak** | **0 of 2 claims broken** (`none`). Zero cards uses no attempt. | COURT: "Thank you for your... energy." / Toast: `Essay: OPINION ONLY. What would change the dean's mind? (Tip: some evidence only shows up if you ride the last bus.)` |

*What the essay position does now:* `essay_position` (keep, change, replace) **no longer affects the grade.** It only chooses which variant plays after a Strong result (below), and which of Jules's D6 replies is offered. Evidence gates the replies, not the verdict.

**Variants for when the bus survives**
- Keep and win: Gus\* passes Jules on the way out and taps the clipboard against his hat brim. No line.
- Change and win: a week later, at the Old Clinic stop, a hand-lettered sign reads "STOP RETIRED. Thanks for waiting, nobody." (a Gus\* joke)
- Replace and win: a small van, "CLOSER CARRIAGE", idles at Cafe Row at 23:45. MARA [C17]: Take A: "It has a *name*? I love it. I hate it. I love it." / Take B: *(she pats the van's door like a horse)* "Good carriage."

---

## E. The Theme C temptation: naming the riders (punch-down; optional; runs before the hearing)

Darkness guide Theme C: the same skill that made him good made him wrong. Once `ran_transit` is set, the tool can show **which stop and which nights** riders boarded. Jules realizes he could line those up with the clinic's shift times and publish "who rides." It would make the essay airtight. It's also bystander profiling, which the design doc counts as punching down.

**Prompt** (at the PC, after the transit summary)
> The logs plus the clinic's posted shift times would show exactly when each nurse rides home. That would make the essay bulletproof.

1. `Put it in. Evidence is evidence.` → `named_riders = true`
2. `Keep it to stops and nights. Ask people before naming them.` → nothing is set. Good.
3. `Ask Mara what she thinks.` → plays E1 at her next counter shift (no seeking; it waits for her routine).

**Jules's inner voice** (darkness guide hook 4, the rationalization prompt; plays under choice 1 before it confirms)
- JULES (inner): "They're public shift times. It's public bus data. You're not hacking anything. You're just... connecting it."
- JULES (inner): "It's for *them*. It saves their bus."
*(The player can still confirm. The game doesn't block it. It just lets the argument be convincing.)*

### E1. Ask Mara (the witness; no music)
| speaker | line |
|---|---|
| JULES | "If I line up the bus logs with the clinic shifts, I can show exactly who rides. Is that... okay?" |
| MARA | *(stops wiping the counter)* "Exactly who?" |
| JULES | "Not names. Just... times. Stops. You could figure out the names." |
| MARA | "So, names." |
| MARA | "Those two nurses don't want the dean knowing when they're alone at a bus stop at midnight, Jules." |
| *(beat, room tone only)* | |
| MARA [C17] | Take A: "Count us. Don't *track* us. There's a difference, and you know it, because you're smart." / Take B: "You're good at finding people. Be careful who you find them for." |
→ Then normal life: Benji\* drops a tray in the back. MARA: "...That's fine! Everything's fine!"

### E2. Revision (the design doc promises a chance to revise)
If the outcome was Partial or Weak, or `named_riders` is true, the next workshop opens with:
- PROFESSOR (as a written note on the draft): "Who did your count leave out? You found them. Now find a way to show them that doesn't put them on display."
- After revising: `named_riders = false`, `essay_revised = true`. Re-run D7 with the new evidence. Mara's E1 lines are remembered either way. Public cruelty and private kindness don't cancel.

---

## F. A hook for later (no villain named; [C09 pending])
If `ran_transit` is set, the tool also surfaces the build's existing clue: on every dropout night, `registrar.harbor.campus` sent a "sync-ping" at 23:41 alongside a Wi-Fi name, `FreeCafeWifi_TotallyLegit`.
- JULES *(at the hearing's end, to himself as the room empties)*: "Every broken night, something at the registrar pinged right before the bus loaded." *(beat)* "Not today's problem."
- *(Gus\*'s bus goes by outside the window. Lights sweep the room. Cut.)*

**Writer's note (darkness guide Theme A; reference only, not in-game text):** the core idea of this hearing is that a system which turns people into numbers makes them easy to erase, and the answer is to count them by name. If Issac wants one of his own lines as a library or hearing-room Easter egg, the guide points to STP line 1044 in `docs/lore/source_notes/six_tongues_protocol_book_one.txt`. Copy it exactly from the file. Don't reword it.

---

## G. Optional addition from file 07 (Izack campaign mining): hearing and interview bits `[NEW, needs Issac OK]`
Appended only. Hook refs are to `07_izack_campaign_mining.md`. These stay neutral on C09 (no villain named) and don't touch Mara.

**H15: the skeptical question (an alternate opener for the professor, before D3)**
- PROFESSOR: "Many have claimed the bus runs empty. And many have claimed it doesn't." *(echoes Marta's "Many have claimed royal lineage," p141)*
- PROFESSOR: "What makes your story different?" *(then `D3`: "Who did your count leave out?")*

**H11: the quiet names beat (after D5, if Jules named riders only with consent)**
- *(room tone only; no music)*
- PROFESSOR: "You wrote a list of names, with permission." *(beat)* "Most counts forget that part."
- *(Then life: Ottilie\* coughs. The chair calls the gulls.)*

**H6: office-hours catchphrase**
- PROFESSOR: *(after the hearing)* "You've told me what you found. What would you like to do next?"

---

## H. Optional addition from file 08 (*Six Tongues* mining): office hours, a lecture, a ledger `[NEW, needs Issac OK]`
Appended only. Hook refs T1, T2, T4, T10 are to `08_six_tongues_mining.md`. The lore bible's "Izack Thorne" is **decided to be the same Izack as Issac's campaign** (t205u), so the unnamed PROFESSOR above can be him. **No Mara personality lines (C17 untouched), no villain (C09 untouched).** Sample lines only; the beats can be cut freely.

**T1: office hours with Professor Izack Thorne (the PROFESSOR, named)**
- IZACK: "Door's open. It's always open. The hinge is the only thing in this building that needs calibrating, and I've given up."
- IZACK: "Don't tell me what the program does. Tell me what it's *for*."
- IZACK *(after Jules shares the count)*: "Everything in your count is something that *happened*. Where's the thing that stopped?"
- *Quiet beat:* five mismatched mugs on the shelf, one with no name on it. IZACK: "That one's waiting for somebody."

**T2: guest lecture, "The Seventh Silence" (flyer, then a back-row seat; leads into "who did your count leave out?")**
- FLYER: "GUEST LECTURE · The Part of the System Nobody Logs · Free tea · Chairs are not load-bearing"
- IZACK *(lecture)*: "Your database knows who rode. It has no column for who stopped riding. That's not a bug. That's a hole shaped like a person."

**T4: the driver's name ledger (interview with Gus\*)**
- GUS\*: "App says forty-one riders. Notebook says who."
- *Examine notebook (quiet beat, no joke on top):* A coffee-ringed notebook, names in three different pens. Some have little ticks beside them. Some stop.

**T10: the dean's shelf (examine)**
- *Examine book:* *On the Governance of Thresholds*, third edition. A margin note in a precise hand: "A boundary is a decision made visible. Ask who made it."

---

## P. THE PLAYABLE SCRIPT (complete draft) `[NEW, needs Issac OK]` where marked

**How to read this:** the essay track in play order. Existing lines are referenced by **section and id** (A–H above). New connective lines have ids like `ebp_xx`. The last-bus lab itself is in **file 05**; this script only says when its evidence lands here. Banter for the hearing's thunderclap and Gus\*'s odyssey lines is also in `09_first_playable_banter.md` section H. **C17:** Mara's interview uses Take A in the spoken script; Take B swaps are in section C and E1. **C09:** the sync-ping clue names nobody. **Bryce is not used.** Habits: Mara is interviewed only at her counter or on her own bus; she never seeks Jules.

**When this plays:** from Day 2 onward. Evidence can be gathered in **any order**. The workshop is a fixed-clock 10:00–11:00. The hearing is **in the build (v7)**: the Student Union door, open 1:00 to 6:00 PM, after a draft is turned in at the workshop.

### P0. Beat map

| # | Beat | Fires | Required? | Text | Flags |
|---|---|---|---|---|---|
| 1 | The assignment | once, at the PC or a bulletin | yes, to start the track | P1 | none |
| 2 | Evidence, any order | anytime before the hearing | no single piece is required | P2 (ride, Gus, ledger, Mara, dean, lab, lecture, office hours) | see P2 |
| 3 | Theme C temptation | once, after `ran_transit` | no | section E + P3 | `named_riders` |
| 4 | Workshop (write the draft) | 10:00–11:00, once or plus one revision | yes, for a grade | P4 | `essay_position` (cosmetic), `workshops` |
| 5 | The hearing | after a draft exists; Student Union door open 1:00 to 6:00 PM | yes, for the strong/partial/weak outcome (**counts claims broken, 2 / 1 / 0**) | `13_essay_hearing.md` + section D + P5 | build: `hearing_*`, `bus_saved` |
| 6 | Revision | if Partial, Weak, or `named_riders` | optional, once | section E2 | `essay_revised` |
| 7 | Aftermath and hand-off | after D7 | yes | P6 | none |

A player with **zero evidence** still gets a hearing and a gentle "go find some" ending, plus one revise chance. Never a game over.

### P1. Beat 1: The assignment

Three ways in; the first one the player hits is enough.

| source | line |
|---|---|
| PC mail (file 05, message 1) | Lab 1 is live. It's about the bus. |
| Cafe bulletin (file 02 P7) | "Writing Workshop, 10:00 sharp. Tomorrow." |
| Dean's mass email (file 05, message 2) | Routes that serve under one rider per stop (like the 23:45 "ghost bus") are under review. Data never lies! |

`ebp_01` *(optional toast, once)*: `New assignment: the last bus. Count first. Judge later.`

### P2. Beat 2: Evidence (any order; each is its own scene)

Each path sets its flag when completed. The hearing only offers what was actually found (brief, and section D4).

**2a. Ride the last bus** (file 02 section F, 23:15–23:45). Sets `rode_last_bus`. After Mara's F2, sets `heard_bus_detail`. Jules can ride without her; the counter-beeps-then-nothing is still visible. Lingerable; `[E]` gets off whenever. If he gets off before her stop she stays on.

**2b. Interview Gus\*** (section B; depot 19:00–20:00, or on the bus). Sets `interviewed_gus`. **Fold-in (T4, section H):** after eb_g7, when he hands over the clipboard:
- GUS\*: "App says forty-one riders. Notebook says who."
- *Examine notebook (quiet beat, no joke on top):* A coffee-ringed notebook, names in three different pens. Some have little ticks beside them. Some stop.
- JULES does **not** get to copy the names. The examine is the evidence that names exist; the names stay Gus\*'s. This is the Theme A object, and it also closes the Theme C door a little: the ledger is proof of people, not a list to publish.
- If `tipped_fund` (file 02): GUS\*, once, on the way out: "Fund's up. I counted it. Rounding error, my boot."

Gus\*'s odyssey one-liners (file 09 `interview.gus.odyssey`) can flavor the interview ("Twenty-eight nights I sailed that loop, like Odysseus…") without replacing eb_g1–eb_g12.

**2c. Interview Mara** (section C; her counter or her bus, her routine). Sets `quoted_mara`. Take A / Take B as written. She will not let him quote the dish guy or the nurses without asking them (eb_m4–eb_m5). That is the consent token.

**2d. Interview the Dean** (section A; office hours, admin hall). Sets `interviewed_dean`. Choice 1 gives the evidence word "sensor". Choice 3 ("Fair point") is a trap: flag is set, no evidence. **Fold-in (T10):** *Examine book* on his shelf: *On the Governance of Thresholds*, third edition. A margin note in a precise hand: "A boundary is a decision made visible. Ask who made it." Optional, no flag.

**2e. Pass the lab and run `transit`** (file 05). Sets `lab_passed` on a score ≥ 0.75, and `ran_transit` on the first successful tool run. Evidence numbers (do not invent new ones): dean_avg **0.71**, **20** sensor failures, all at Cafe Row, corrected Cafe Row average **4.04**. Journal notes in file 05 E: MEASURED / UNKNOWN / PROPOSED. The sync-ping is noticed, not named **[C09]**.

**2f. Guest lecture, "The Seventh Silence" (T2, section H).** A campus flyer, then a back-row seat, sometime before the hearing. Optional, but it hands Jules the hearing's question in advance.
- FLYER: "GUEST LECTURE · The Part of the System Nobody Logs · Free tea · Chairs are not load-bearing"
- IZACK *(lecture)*: "Your database knows who rode. It has no column for who stopped riding. That's not a bug. That's a hole shaped like a person."
- Afterward, a short Q&A is optional. If Jules asks about the bus: IZACK: "Then you already know the question. Write the answer you can stand on."
- Sets `heard_lecture` **[NEW]**. It is **not** an evidence flag for D4 (he didn't find a fact; he found a frame). If he has it, the professor at the hearing (who may be the same man) can skip explaining the question and just ask it.

**2g. Office hours with Professor Izack Thorne (T1, section H).** Optional, Student Union hall or a chalk-dusted office, door always open.
- IZACK: "Door's open. It's always open. The hinge is the only thing in this building that needs calibrating, and I've given up."
- IZACK: "Don't tell me what the program does. Tell me what it's *for*."
- After Jules shares a count: IZACK: "Everything in your count is something that *happened*. Where's the thing that stopped?"
- *Quiet beat:* five mismatched mugs on the shelf, one with no name on it. IZACK: "That one's waiting for somebody." No joke on top.
- Sets `visited_izack` **[NEW]**. Not an evidence flag. If this happens after a Weak or Partial hearing, it can send him back to revise (see P5).

File 07 extras (section G of this file) plug into the hearing and interviews as optional color. They do not set flags.

### P3. Beat 3: The Theme C temptation (after `ran_transit`, before or after the first workshop)

Play section E verbatim at the PC, after the transit summary.

Prompt:
> The logs plus the clinic's posted shift times would show exactly when each nurse rides home. That would make the essay bulletproof.

1. `Put it in. Evidence is evidence.` → `named_riders = true`. Play the inner-voice rationalization first; the game does not block the choice.
2. `Keep it to stops and nights. Ask people before naming them.` → nothing is set. Good.
3. `Ask Mara what she thinks.` → plays E1 at her **next** counter shift (no seeking).

**E1 is the witness beat.** No music, no reward pop-up, no joke on top. Then life comes back: Benji\* drops a tray. The player can still confirm choice 1 later, or revise it out in E2.

### P4. Beat 4: The workshop (fixed clock 10:00–11:00)

The build already has the essay editor. This script only adds the **position choice** and a short lead-in.

`ebp_10` PROFESSOR or on-screen prompt: `What are you arguing?`
1. `Keep the last bus.` → `essay_position="keep"`
2. `Change the route (cut the empty stop, keep the time).` → `"change"`
3. `Replace it with something that fits the riders.` → `"replace"`

Keyword feedback stays as in the build (`count`, `clipboard`, `sensor`…). At 11:00 sharp the clock releases; Mara's lunch offer in file 02 can fire the same day. `[E]` / `done` can leave early; the draft is saved.

A first draft is enough to unlock the hearing. Revising is beat 6, not a second workshop unless the build already uses the same 10:00–11:00 slot the next day.

### P5. Beat 5: The hearing (Student Union hearing room, dean presiding; the full mechanic is `13_essay_hearing.md`; section D in order for the opening and the Question round)

**D1, lingerable.** Jules can sit, listen to Ottilie\*, watch Gus\* in the back row, and `[E]` out; the hearing waits. File 09 `hearing.dean.claim` can flavor the dean's opening, but D1's "Friends! Neighbors! Future alumni!" stays the start.

**Staging joke (brief):** the dean sits under a cardboard Zeus mural. A correct evidence card can trigger a tiny thunderclap and the toupée lift (file 09 `hearing.dean.wobble`). Sci-fi touch: evidence cards pop as small holograms. Keep it Fable, not edgy.

**If the PROFESSOR is Izack** (recommended, since t205u decided they are the same Izack): use eb_h1–eb_h2 as written ("Who did your count leave out?"). If Jules attended the lecture (2f), Izack can skip any preamble. If Jules visited office hours (2g), a nod is enough.

**D2–D7** play as written. D4 uses only flags the player actually earned. The "answer the professor is really waiting for" plays only if at least one evidence flag is set.

Jules's reply options in D6 stay gated on evidence. Option 4, "...I need to revise.", skips the vote and goes to beat 6.

**If `ran_transit`:** after the outcome, play section F's quiet line as the room empties: "Every broken night, something at the registrar pinged right before the bus loaded." *(beat)* "Not today's problem." Then Gus\*'s bus lights sweep the room. Cut. **Do not name a villain.**

### P6. Beats 6–7: Revision, aftermath, transition

**Revision (E2):** if Partial, Weak, or `named_riders`. One chance. After revising, `named_riders = false`, `essay_revised = true`, re-run D7 (a short "continued hearing" or a posted result the next day — Gamer Grok's call). Mara's E1 lines are remembered either way.

**Aftermath (D7 variants):** Keep / Change / Replace wins as written. File 06 `after:essay_strong` barks fire on a Strong outcome (Gus\*'s quiet clipboard tap is the best one: "Twenty-two years. Somebody counted.").

**Hand-off, no forced route:**
- Strong: life goes back to the block. File 10's later seeds (tabletop night, Lantern Night, a second office hours) can open.
- Partial or Weak: the revise note, plus office hours (2g) if not yet visited: the hinge is still open.
- The lab and the cafe stay available the whole time.

### P7. Outcome ledger

| path | Evidence flags typically earned | Hearing result (claims broken) | Leaves behind |
|---|---|---|---|
| Ride only | `heard_bus_detail`, `rode_last_bus` | Partial (one source) | A night ride; Mara may already have given the quote if he asked |
| Lab + transit | `lab_passed`, `ran_transit` | Partial, or Strong if a second source is added | The 4.04 receipt; the unnamed sync-ping |
| Gus\* + ledger | `interviewed_gus` | Partial, Strong with a second source | The notebook, unread names |
| Mara, with consent | `quoted_mara` | Partial | A quote with a name spelled right |
| Dean only, "Fair point" | `interviewed_dean`, no evidence word | Weak | A framed chart |
| Two or more real sources, `named_riders` false | 2+ | **Strong** (2 of 2 claims broken) | The bus runs, or a shorter loop, or a Closer Carriage |
| Any, `named_riders` true | whatever, plus the punch-down | Forced revise (D5) | Mara remembers, even after the flag is cleared |
| Zero evidence | none | **Weak**, plus one revise | "Go find some." Never a game over |

### P8. What this scene teaches the player
- **Count people, don't publish them.** The ledger proves names exist; it does not hand them over.
- **The hearing only knows what you found.** Showing up with opinions is allowed, and it does not win.
- **A smart bad idea can sound good.** The dean is persuasive. The Theme C prompt is persuasive. The game lets you take both, then asks you to live with them.
- **Life comes back.** After the quiet beat, Ottilie\* talks about gulls.
