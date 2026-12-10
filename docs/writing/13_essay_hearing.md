# 13 · The Essay Hearing: the full script (Hearing v2)

> **Status: complete draft for Steps 1 and 2 (Dec 5, 2026), by New Bot 1 (writing lane).** The script for the last-bus Hearing, written to Peyton's `docs/research/essay_hearing_spec.md` ("Hearing v2", an upgrade to the simple v7 Hearing in `godot_slice/scripts/hearing.gd`) and to its section 12 line list: **110 new lines** (about 100 for Step 1, 10 for Step 2) with every key the spec names. It reuses the lines the spec lists instead of rewriting them. Nothing here is in the build; no engine, chapter or `tools/campusos/` file was touched. Every invention is **[NEW, needs Issac OK]**. **C09 stays open** (the dean is an unnamed placeholder, no villain). **C17 stays open** (Mara's quote card is neutral on both takes).
>
> **Ace Attorney is a reference for the *mechanic* only** (ask more, show proof, watch the patience). **None of its catchphrases, art or music is used** (its shouted catchphrases are deliberately absent). The break is a **thunderclap**, not a shout. The only optional shouts are "Point of order!" and "Beg pardon?" (spec section 12).

**Aligned with the build (Dec 5):** the venue is the **Student Union hearing room, with the dean presiding** (open 1:00 to 6:00 PM), the season in the build is **summer** (still on Issac's open list; lines avoid naming a season), the verdict counts **how many of the dean's two claims were broken** (2 / 1 / 0 → Strong / Partial / Weak), and flags use the build's names (`rode_last_bus`, `interviewed_gus`, `heard_bus_detail`, `ran_transit`, `hearing_revised`, `hearing_*`, `bus_saved`) where they exist. `04_last_bus_essay.md` was updated to match (alignment block at the top of that file).

## Open questions and hooks (read first)

1. **Is this Hearing the build?** The spec is not approved by Issac. It is written so every step is optional and plays on its own (spec section 2).
2. **The dean has no name** and stays `DEAN`. The panel Chair of 04's first draft became `COURT`.
3. **Season** (summer in the build, fall in the design doc and CSV) stays open. v7's lines "reviewed in the fall" and "table this until fall" are the only leftover; replacement lines are in section 5.
4. **HOOK (mechanic open):** the spec says the *Bluster* option (spec 7.3) is a stretch. Six `ht.bluster.1..6` lines are written in section 6, **marked optional, cut first**.
5. **HOOK (mechanic open):** the **chicken-gavel** and the **chicken hat** (spec gag bank 3 and 11) are written as one-liners only. They need a cheap prop from Gamer Grok; cut them if unfunny.
6. **HOOK (Step 2 depends on 04 section E):** the tainted card `shift_list` and its quiet beat only run if the player chose "Put it in" at the PC (`named_riders`). If section E is cut, drop the `ht.tainted.*` rows.
7. **Rename suggestion:** the spec's Step 2 card `harbor_end_zero` should be `old_clinic_zero` (the empty stop is now called **Old Clinic**; Harbor End is the whole town). Labels use "Old Clinic". The lab CSV still says Harbor End.
8. **Revise screen wording** (spec 14.7): it still says "Claim 1 / Claim 2"; with statements added, Gamer Grok should update the wording. The two "once" rules must not be mixed up: **the essay revision is once; Recess retries are unlimited.**
9. **Case 2** (Stage 8, the basement housing panel) is **not** in this file; its panel script is in `16_basement_inspector_lines.md`. The system is the same; the data is different.
10. **Privacy:** no text from Issac's private essays (including the unused Essay 3) is used. Only themes already in `darkness_tone_guide.md` and `04_last_bus_essay.md` appear.

## Speaker tags

`DEAN` (presides, pompous, persuasive, keeps his dignity), `COURT` (the voice that runs the rules, the meter and the Recess; a caption with the gavel sound in v7), `JULES` (the straight man: dry, calm, short; no clowning), `OTTILIE\*` (hint voice, Round 1; retired, counts buses from her porch), `GUS\*` (hint voice, Round 2; back row, clipboard on his knee), `PROFESSOR` (Izack, Step 2 only), `MARA` (quiet cameo; both takes).

**Tone rules (from the spec and the board):** Fable-style: the world is silly, Jules plays it straight. Greek gods, knights and sci-fi (a cardboard Zeus, laurel leaves, a knight's gavel, holographic cards). **Joke before the quiet beat, never on top.** Aim up, not down: the dean's pomposity is the target; the riders, Gus\* and Mara are never the butt. No death or prison talk (the Socrates and Orestes jokes are about lunch and ties).

---

## 1. What is reused and what is new

**Reused, not rewritten (from `09_first_playable_banter.md` section H and `04_last_bus_essay.md` section D, and v7's lines in `hearing.gd`):**

| what | where it is |
|---|---|
| The dean's claims and extra claim lines | 09 H2 `hearing.dean.claim.*` (the two brief claims are v7's statement 1 of each round) |
| The dean's wobble after a good card | 09 H3 `hearing.dean.wobble.*` (plays on every break) |
| The dean's shrug-off on a weak card | 09 H4 `hearing.dean.shrug_off.*` (may also play on a near-miss) |
| Card pickup toasts for the three v7 cards | 09 H1 `evidence.pickup.clipboard_count / sensor_drop / closers` |
| Gus\*'s voyage | 09 H5 `interview.gus.odyssey.*` (used in the interview, not the hearing) |
| End-of-hearing result lines and revise prompts | 09 H6 `hearing.result.win / partial / none`, `hearing.revise.prompt` |
| Jules's closing answers, the professor's question and replies, the dean's rebuttals, the after-variants | 04 D3 to D7 (`eb_h1`, `eb_h2`, the D4 table, D5, D6, D7) |
| v7's in-build lines (opening "Order. ORDER.", the two claims, the good-card replies, "Lovely. Does not answer my claim. Next.", the verdicts) | `hearing.gd` (read only); keep as the base |

**New in this file (110 lines):** door sign, tutorial, statements 2 to 4 for each round, press and second-press replies, near-miss replies, the break lines, loop gags, four new cards (labels, text, pickup toasts, Jules's present lines), COURT warnings, one-leaf warnings, ribbon lines, Recess and Sentencing, welcome-backs, hints, stamps, the tied-vote gag, the dean's seat, and the ten Step 2 lines.

## 2. The playable script `[NEW, needs Issac OK]`

**When this plays:** after the workshop essay is handed in, any day, 1:00 to 6:00 PM, at the Student Union hearing room door (`[E]` at the door; walk away and come back any time). **Nothing is timed. Quitting mid-hearing restarts at the door and uses no attempt** (spec 13.6).

### P0. Beat map

| # | Beat | Text | Flags and state |
|---|---|---|---|
| 1 | Door check | `ht.door.ready / thin / empty` | none |
| 2 | Opening (the build's "Order. ORDER.") and the five tooltips (first time only) | v7 opening; `ht.tutorial.1..5` | none |
| 3 | Round 1: "Nobody rides the last bus" | section 3, `ht.r1.*` | leaves = 5 |
| 4 | Round 2: "The sensor counts are accurate" | section 3, `ht.r2.*` | leaves = 5 |
| 5 | Round 3: the Question *(Step 2)* | `ht.q.*`, `ht.close.*`, 04 D3 to D5 | no meter, no grade change |
| 6 | Verdict and stamp | section 5 | `hearing_result`, `hearing_score`, `bus_saved`, `hearing_recesses`, `hearing_stamp` |
| 7 | Revise once (if not Strong) | 09 H6 revise prompts | `hearing_revised` |
| 8 | Aftermath (the bus, the dean's seat) | `ht.after.*`, `ht.dean.seat.*` | none |

### P1. How one statement plays (spec 4.2)

1. The dean says the statement (`ht.rN.stK`). The menu shows: **Ask more** (free), **Show a card**, **Next**, **Previous**, **I have nothing more for now**.
2. **Ask more** plays `ht.rN.press.K` (and `press2` the second time on the two statements that have one). A weak spot's answer has a **tell**; a decoy's has a **nudge**; a joke gets a **joke**. No cost, no order.
3. **Show a card.** A hologram pops up and Jules says `ht.present.<id>`.
   - **A card whose `facts` match the statement's `accepts`**: the **break**. The dean's wobble plays (09 H3, plus `ht.r1.break.people` or `ht.r2.break.machine`), one thunderclap, the toupée lifts. The round ends.
   - **A wrong card**: the first in a round plays a `ht.warning.*` (no leaf lost). After that each costs one leaf (a gentle plink). A **ribboned** card (the player's essay mentions its words) costs nothing and plays `ht.ribbon.*`. Near-miss replies (`ht.rN.nearmiss.*`) are the dean's "true, but not that kind of true". 09 H4 shrug-offs can also play.
   - At **one leaf left**: `ht.onelast.*`.
4. **Loop.** After statement 4 it returns to 1 with `ht.rN.loop.*`. The dean never runs out of patience first.
5. **"I have nothing more for now"** ends the round gently, no penalty.

### P2. The Recess (the fail state; never a game over)

At zero leaves: `ht.recess.*` (a biscuit joke; after the first Recess the gavel is a rubber chicken that squeaks) → the **Sentencing** gag (`ht.sentence.prompt`, three harmless buttons `ht.sentence.opt.1..3`, a `ht.sentence.react.*` each; nothing is subtracted) → the **hint** from the gallery (`ht.hint.rN.l1/l2/l3`, clearer each Recess; level 3 is the owl: the right cards glow) → `ht.welcomeback.*` → leaves refill to 5 and **the round restarts at statement 1**. Breaks already won in other rounds stay. After any Recess the player may pick "Take the tabled result" and go find more evidence.

### P3. Fits table (which card opens which door; section 4.3 of the spec)

| Round | Statement | Type | Accepts | Cards that fit |
|---|---|---|---|---|
| 1 | st1 "Nobody rides" | weak spot (numbers door) | `count`, `riders` | `clipboard_count`, `closers`, `mara_quote`, `ride_memory`, `lab_receipt` |
| 1 | st2 "0.71 a stop" | **decoy** | none | none (near-miss only) |
| 1 | st3 "anecdotes and cousins" | weak spot (people door) | `riders` | `closers`, `mara_quote`, `ride_memory`, `clipboard_count` |
| 1 | st4 "from a car" | **joke** | none | none |
| 2 | st1 "counts are accurate" | opener (not a door) | none | none |
| 2 | st2 "Facilities checks. One assumes." | weak spot (his own words) | `admission` | `dean_unchecked` |
| 2 | st3 "an alarm, not a zero" | weak spot (machine door) | `sensor`, `count` | `sensor_drop`, `lab_receipt`, `ride_memory`, `clipboard_count` |
| 2 | st4 "numbers and gods" | **joke** | none | none |

*Back-compat (spec section 4.3):* with only the three v7 cards, `clipboard_count` or `closers` still breaks Round 1, `sensor_drop` or `clipboard_count` still breaks Round 2; any set that scored 2 of 2 in v7 still does.

### P4. Card earn paths (so no card is ever missing)

| card | how earned (build flag / [NEW]) | step |
|---|---|---|
| `clipboard_count` | ending a last-bus ride (`rode_last_bus`) or Gus\*'s clipboard (`interviewed_gus`) | v7 |
| `sensor_drop` | the `transit` tool (`ran_transit`) | v7 |
| `closers` | Mara on the bus, or asking Gus\* about the closers (`interviewed_gus`) | v7 |
| `lab_receipt` | passing the first Python lab (`lab_passed`) | 1 |
| `ride_memory` | the driver's broken-counter remark (`heard_bus_detail`) | 1 |
| `dean_unchecked` | asking the dean "Who checks the sensors?" (`interviewed_dean`, choice 1) | 1 |
| `mara_quote` | asking Mara first (`quoted_mara`, [NEW]) | 1 |
| `old_clinic_zero` (spec: `harbor_end_zero`) | the lab or Gus\* | 2 |
| `shift_list` | "Put it in" at the PC (`named_riders`, [NEW]); **tainted**: caps the verdict at Partial and forces the revise | 2, optional |

---

## 3. Step 1 and Step 2 lines (paste-ready)

Every row is one line, **18 words or fewer** (HT-15), except the two marked reuse (`ht.r2.st4` is 04's `eb_d7`, 19 words).

### Door check (the Student Union sign; three states) [extra, not in the slot list]

The sign by the hearing-room door counts your cards. Nothing changes if you walk away.

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.door.ready` | COURT | READY: you hold two or more cards. The court is in session. | sign text |
| `ht.door.thin` | COURT | THIN: one card. You may go in, or go find another. | sign text |
| `ht.door.empty` | COURT | EMPTY: no cards yet. Ride the bus, ask Gus, run the parser. | sign text; matches v7's 'go find some' path |

### Tutorial tooltips (COURT; shown once, first hearing only)

`ht.tutorial.1..5`, under 14 words each.

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.tutorial.1` | COURT | Ask more is free. Ask as often as you like. | tooltip 1 |
| `ht.tutorial.2` | COURT | Show a card to break a shaky statement. Only cards you found. | tooltip 2 |
| `ht.tutorial.3` | COURT | These laurels are the court's patience. Five leaves a round. | tooltip 3 |
| `ht.tutorial.4` | COURT | A wrong card costs a leaf. The first one each round is a warning. | tooltip 4 |
| `ht.tutorial.5` | COURT | Out of leaves means a Recess. A Recess is not the end. | tooltip 5 |

### Round 1: "Nobody rides the last bus" (statements, press, near-misses, break, loop)

Statement 1 is v7's claim (reuse). Statement 2 is the decoy, 3 is the people door, 4 is the joke. Fact tags and fitting cards are in section 4.3 of the spec and in the card table below.

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.r1.st1` | DEAN | Nobody rides the last bus. It runs empty. | v7 claim, REUSE. Weak spot (numbers door): accepts `count`, `riders`. |
| `ht.r1.st2` | DEAN | The sensors average 0.71 riders a stop. Point seven one. Framed. | DECOY: true but incomplete. Accepts nothing. |
| `ht.r1.st3` | DEAN | The so-called riders are anecdotes, cousins and rumors. Nothing I can chart. | Weak spot (people door): accepts `riders`. |
| `ht.r1.st4` | DEAN | The bus is empty. I've seen it. Once. From a car. | JOKE (reuse 09 H2). Accepts nothing. |
| `ht.r1.press.1` | DEAN | Empty! Entirely! Well, mostly. The chart says so. I haven't, strictly, looked. | press st1: a tell (he hedges) |
| `ht.r1.press.2` | DEAN | Point seven one. Accurate to the decimal. Complete? That's a different chart. | press st2: a nudge toward 'true but incomplete' |
| `ht.r1.press.3` | DEAN | Names? I don't keep names. Names don't fit on a chart. | press st3: a tell (he changes the subject) |
| `ht.r1.press.4` | DEAN | A quick glance. The car was moving. So was the bus. Possibly together. | press st4: a joke |
| `ht.r1.press2.st4` | DEAN | It was a nice car. | second press (press ladder), a bigger joke |
| `ht.r1.press2.st3` | DEAN | I don't know the riders. I know the average rider. He's lovely. He doesn't exist. | second press st3: a bigger tell |
| `ht.r1.nearmiss.1` | DEAN | A fascinating sensor. We are discussing people, not machines. Try again. | wrong card: `sensor_drop`, `lab_receipt` shown at a people statement |
| `ht.r1.nearmiss.2` | DEAN | Yes, I assume things. We are discussing riders, not my habits. | wrong card: `dean_unchecked` shown in Round 1 |
| `ht.r1.nearmiss.3` | DEAN | The chart is true. Does your card say it is also complete? | wrong card on the decoy (st2) or the joke (st4): nudge toward the real doors |
| `ht.r1.break.people` | DEAN | People. On the bus. With names, apparently. I may have said 'nobody' broadly. | the wobble after the people door breaks (the numbers door uses v7's good line) |
| `ht.r1.loop.1` | DEAN | As I was saying... | after statement 4, the loop gag |
| `ht.r1.loop.2` | DEAN | Where was I? Ah yes. The empty bus. | after statement 4, the loop gag |

### Round 2: "The sensor counts are accurate" (statements, press, near-misses, break, loop)

Statement 1 is v7's opener (not a door). 2 is his own words, 3 the machine door, 4 the joke (reuse 04 eb_d7).

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.r2.st1` | DEAN | And the ridership counts are accurate. The sensor says so. | v7 claim, REUSE. Opener, not a door. Accepts nothing. |
| `ht.r2.st2` | DEAN | Facilities checks the sensors. Regularly. One assumes. | Weak spot (his own words): accepts `admission`. |
| `ht.r2.st3` | DEAN | A broken sensor would sound an alarm. It would not quietly log a zero. | Weak spot (machine door): accepts `sensor`, `count`. |
| `ht.r2.st4` | DEAN | Numbers are the closest thing we have to the gods. They don't lie, and they don't ask for raises. | JOKE, REUSE 04 eb_d7 (19 words; exempt from the 18-word lint). Accepts nothing. |
| `ht.r2.press.1` | DEAN | The sensor says so. It has never lied to me. We have never discussed it. | press st1: a joke |
| `ht.r2.press.2` | DEAN | Who checks? Facilities. I assume. I have not asked. They're Facilities. | press st2: a tell (the admission) |
| `ht.r2.press.3` | DEAN | An alarm? Is there an alarm? I've never heard one. Which is what a quiet alarm sounds like. | press st3: a tell |
| `ht.r2.press.4` | DEAN | The gods are very accurate. Ask three oracles. They'll agree, vaguely. | press st4: a joke |
| `ht.r2.press2.st4` | DEAN | Numbers have never once asked me for a day off. That's loyalty. | second press st4 |
| `ht.r2.press2.st3` | DEAN | Fine. Perhaps the sensor is shy. Shy is not broken. | second press st3: a bigger tell |
| `ht.r2.nearmiss.1` | DEAN | Admirable. But I asked who checks the machine, not who rides it. | wrong card: `closers`, `clipboard_count` shown at the admission statement |
| `ht.r2.nearmiss.2` | DEAN | A quote is charming. A quote is not a log. | wrong card: `mara_quote` shown at the machine statement |
| `ht.r2.nearmiss.3` | DEAN | A fine card. It has nothing to do with that statement. | wrong card on the opener (st1) or the joke (st4) |
| `ht.r2.break.machine` | DEAN | A zero, while people boarded. Then the machine isn't accurate. It's merely confident. | the wobble after the machine door breaks |
| `ht.r2.loop.1` | DEAN | As I was saying: numbers, gods, accuracy. | loop gag |
| `ht.r2.loop.2` | DEAN | From the top. The sensor is accurate. | loop gag |

### Four new cards: label, description, pickup toasts, and the line Jules says when he shows them

`ht.card.<id>.label` (under 45 characters), `.text`, `evidence.pickup.<id>` (2 each), `ht.present.<id>`. The three v7 cards keep their labels and their pickup toasts (09 H1); only their `ht.present` lines are new here.

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.card.lab_receipt.label` | (card) | Lab: 20 broken rows, real average 4 | label, title of the card |
| `ht.card.lab_receipt.text` | (card) | Twenty sensor failures, all at Cafe Row. With the driver's counts swapped in, the average is over four. | description, 1 to 2 sentences |
| `evidence.pickup.lab_receipt.1` | narration | Receipt acquired: twenty broken nights, all at Cafe Row. | pickup toast |
| `evidence.pickup.lab_receipt.2` | narration | The lab doesn't lie. The dean's number was a broken sensor's opinion. | pickup toast |
| `ht.present.lab_receipt` | JULES | Twenty broken rows. All at Cafe Row. Check the numbers. | shown as a hologram; fits `sensor`, `count`; earned by passing the first Python lab (`lab_passed`) |
| `ht.card.ride_memory.label` | (card) | The counter beeps and records nothing | label, title of the card |
| `ht.card.ride_memory.text` | (card) | You heard it on the ride: the rider counter beeps at every boarding and writes down nothing. | description, 1 to 2 sentences |
| `evidence.pickup.ride_memory.1` | narration | Memory logged: the counter beeps and records nothing. | pickup toast |
| `evidence.pickup.ride_memory.2` | narration | You were there. The counter beeped. The page stayed blank. | pickup toast |
| `ht.present.ride_memory` | JULES | I rode it. The counter beeps and records nothing. | shown as a hologram; fits `riders`, `sensor`; earned by riding with Mara aboard / the driver's counter remark (`heard_bus_detail`) |
| `ht.card.dean_unchecked.label` | (card) | Dean: 'Facilities checks. I assume.' | label, title of the card |
| `ht.card.dean_unchecked.text` | (card) | You asked who checks the sensors. The dean said Facilities, then said he assumes. He never asked. | description, 1 to 2 sentences |
| `evidence.pickup.dean_unchecked.1` | narration | Quote noted: the dean assumes Facilities checks the sensors. | pickup toast |
| `evidence.pickup.dean_unchecked.2` | narration | 'I assume' is not a maintenance record. You asked. He didn't. | pickup toast |
| `ht.present.dean_unchecked` | JULES | You said Facilities checks. You assumed. | shown as a hologram; fits `admission`; earned by asking the dean 'Who checks the sensors?' (`interviewed_dean`) |
| `ht.card.mara_quote.label` | (card) | Mara: 'Nobody's counting us.' | label, title of the card |
| `ht.card.mara_quote.text` | (card) | Mara says the counter reads zero because nobody counts them. She said you could quote her. | description, 1 to 2 sentences |
| `evidence.pickup.mara_quote.1` | narration | Quote acquired: Mara's, with permission, spelled right. | pickup toast |
| `evidence.pickup.mara_quote.2` | narration | You asked first. Her words carry weight because of that. | pickup toast |
| `ht.present.mara_quote` | JULES | Mara says nobody's counting them. I'm quoting her, with permission. | shown as a hologram; fits `riders`; earned by asking Mara first (`quoted_mara`) |
| `ht.present.clipboard_count` | JULES | Six riders on the driver's clipboard. | v7 card `clipboard_count`: fits `count`, `riders` |
| `ht.present.sensor_drop` | JULES | The sensor read zero while people boarded. | v7 card `sensor_drop`: fits `sensor` |
| `ht.present.closers` | JULES | The cafe closers ride it home every night. | v7 card `closers`: fits `riders` |

### COURT lines: warning, one leaf left, ribbon, Recess, welcome back

The COURT voice (new speaker tag) runs the rules and the Recess. In v7 it can be a caption with the gavel sound. Kind and funny, never scolding.

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.warning.1` | COURT | A card, not a hit. The first one in a round is a warning. | first wrong card in a round: 0 leaves |
| `ht.warning.2` | COURT | Not that one. Consider it a friendly cough from the bench. | warning |
| `ht.warning.3` | COURT | That doesn't fit. No leaf lost. The court is feeling generous. | warning |
| `ht.warning.4` | COURT | Gently. That card belongs somewhere else. Try another. | warning |
| `ht.onelast.1` | COURT | One leaf left. The court is, for now, still listening. | at 1 leaf |
| `ht.onelast.2` | COURT | One leaf. The mural of Zeus has started to fidget. | at 1 leaf |
| `ht.onelast.3` | COURT | Last leaf. Choose kindly. Or choose well. Ideally both. | at 1 leaf |
| `ht.ribbon.1` | COURT | You wrote about this. The court allows it. No leaf lost. | wrong but ribboned card: 0 leaves |
| `ht.ribbon.2` | COURT | It's in your essay, so the court lets it slide. | ribbon |
| `ht.ribbon.3` | COURT | Mentioned in your essay. No penalty. The court appreciates homework. | ribbon (never mentions the essay's wording) |
| `ht.recess.1` | COURT | The court has run out of patience and biscuits. Recess. | at 0 leaves |
| `ht.recess.2` | COURT | Recess! The court requires a snack and a lie-down. | at 0 leaves |
| `ht.recess.3` | COURT | Leaves gone. The court takes five. Please bring biscuits. (Squeak.) | at 0 leaves; the gavel is now a rubber chicken after the first Recess (gag 3, cut if unfunny) |
| `ht.sentence.prompt` | COURT | By ancient custom, the defendant proposes a penalty. | Recess: the Socrates gag |
| `ht.sentence.opt.1` | JULES (button) | Free lunch at the Union, for life. | harmless penalty 1; its callback bark appears later in a cafeteria |
| `ht.sentence.opt.2` | JULES (button) | A stern look from Ottilie. | harmless penalty 2 |
| `ht.sentence.opt.3` | JULES (button) | Dust the cardboard Zeus. | harmless penalty 3 |
| `ht.sentence.react.1` | COURT | Denied. But the cafeteria heard you, and so did the soup. | reaction to option 1 |
| `ht.sentence.react.2` | COURT | Granted. Ottilie's look is terrifying, and she's only warming up. | reaction to option 2 |
| `ht.sentence.react.3` | COURT | Granted. Zeus hasn't been dusted since the Bronze Age. | reaction to option 3 |
| `ht.welcomeback.1` | COURT | The court returns, refreshed. Five leaves. Proceed. | back from Recess |
| `ht.welcomeback.2` | COURT | Order. Biscuits consumed. Leaves restored. Carry on. | back from Recess |
| `ht.welcomeback.3` | COURT | Back in session. The round begins again from the top. | back from Recess |

### Hints from the gallery (Ottilie\* for Round 1, Gus\* for Round 2; clearer each Recess)

Level 1 names a shaky statement, level 2 names the kind of evidence, level 3 is the owl (the right cards glow).

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.hint.r1.l1` | OTTILIE* | Number three sounds like he's guessing, dear. | Round 1, Recess 1 |
| `ht.hint.r1.l2` | OTTILIE* | Somebody who actually rides it would know. Think who. | Round 1, Recess 2 |
| `ht.hint.r1.l3` | OTTILIE* | Athena's owl is out. The right cards are glowing. Shh. | Round 1, Recess 3: owl glow on the shelf |
| `ht.hint.r2.l1` | GUS* | Statement two. 'One assumes.' Sounds like nobody asked. | Round 2, Recess 1 |
| `ht.hint.r2.l2` | GUS* | He never asked Facilities. Who has proof of the machine? | Round 2, Recess 2 |
| `ht.hint.r2.l3` | GUS* | The owl's out. Right cards glow. You didn't hear it from me. | Round 2, Recess 3: owl glow |

### Stamps, the tied-vote gag, and the dean's seat

Stamps are fun only and change nothing else. Names can be changed.

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.stamp.1` | COURT | Flawless Owl. Not one leaf lost. The mural is jealous. | no leaf lost in the whole hearing |
| `ht.stamp.2` | COURT | Steady Laurel. A few leaves fell. None were lost for good. | 1 to 3 leaves lost, no Recess |
| `ht.stamp.3` | COURT | Scrappy Knight. Many leaves lost. Honor intact. | 4 or more leaves lost, no Recess |
| `ht.stamp.4` | COURT | Recess Hero. You rested, returned and won. That's good form. | one or more Recesses (a compliment, not a scold) |
| `ht.tie.1` | COURT | The vote is tied. By ancient custom, a tie goes to the defendant. Tabled. | Partial (1 of 2 claims broken) |
| `ht.tie.2` | COURT | Tabled, not thrown out. Athena did the same once. She had an owl. | Partial; Eumenides nod |
| `ht.dean.seat.1` | COURT | The court names the dean Honorary Keeper of the Counter. He accepts. | after a Strong result: a face-saving title, quiet, no gloating |
| `ht.dean.seat.2` | COURT | A seat at the counter is kept for the dean. He seems moved. And confused. | alternate |

### Step 2: Round 3, the Question, the tainted card, and the after-lines (about 10 lines)

Round 3 has no meter and does not change the grade. 04 D3 to D5 remain the base; these fill the gaps. The empty stop is now called **Old Clinic** (04 alignment); the spec's card `harbor_end_zero` should be renamed `old_clinic_zero` (the CSV still says Harbor End).

| key | speaker | line | when / notes |
|---|---|---|---|
| `ht.q.shelf` | COURT | Izack's question. Choose up to three cards for your answer. | prompt before Round 3 (or PROFESSOR) |
| `ht.close.sensor_drop` | JULES | The sensor logged zero while people boarded. The machine couldn't see them. | the one closing line missing from 04 D4 |
| `ht.close.dean_unchecked` | JULES | The dean's chart is accurate. It's accurately measuring a sensor nobody checked. | adapted from 04 D4's `interviewed_dean` line, to fit this card |
| `ht.q.none` | JULES | ...The people who, um. Ride it? Probably? | 04 D4's opinion-only fallback, confirmed as written |
| `ht.tainted.pre` | JULES | I could line up the clinic shifts with the logs. That would prove it. | only if `shift_list` is chosen (04 section E) |
| `ht.tainted.quiet` | PROFESSOR | And did the nurses say you could put their shift times in front of a court? | quiet beat: no music, no joke on top; adapted from 04 D5 ('council' became 'court') |
| `ht.tainted.after` | OTTILIE* | I could've told you all this from my porch! Item five: the gulls. | life comes back |
| `ht.after.keep` | COURT | The motion carries. The last bus runs, pending a sensor repair. | `essay_position = keep`, after a Strong result |
| `ht.after.change` | COURT | The loop is shortened. The Old Clinic stop retires. Cafe Row stays. | `essay_position = change` |
| `ht.after.replace` | COURT | A small van called Closer Carriage will run from Cafe Row at 23:45. | `essay_position = replace` |


## 4. The Hearing, one example play-through (for the reader)

> *The player has `clipboard_count`, `closers`, and `lab_receipt`. No essay ribbon. Clean run.*

- **Door:** `ht.door.ready`.
- **Opening (v7):** DEAN: "Order. ORDER. The Harbor State Summer Hearing will now consider: should the last bus be cut?" Tooltips 1 to 5.
- **Round 1, statement 1:** DEAN: "Nobody rides the last bus. It runs empty." Jules presses once: DEAN: "Empty! Entirely! Well, mostly. The chart says so. I haven't, strictly, looked." Jules shows `clipboard_count`: JULES: "Six riders on the driver's clipboard." DEAN *(v7)*: "...Six people on a clipboard is not 'nobody'. Noted." Thunder, toupée. Round 1 broken.
- **Round 2, statement 1:** DEAN: "And the ridership counts are accurate. The sensor says so." Next. Statement 2: "Facilities checks the sensors. Regularly. One assumes." Jules shows `lab_receipt` here by mistake: first wrong card in the round, a warning: COURT: "Gently. That card belongs somewhere else. Try another." Next to statement 3: "A broken sensor would sound an alarm. It would not quietly log a zero." Jules shows `lab_receipt`: JULES: "Twenty broken rows. All at Cafe Row. Check the numbers." DEAN: "A zero, while people boarded. Then the machine isn't accurate. It's merely confident." Thunder. Round 2 broken.
- **Verdict (2 of 2 = Strong):** COURT: stamp **Flawless Owl** (no leaf lost; the one free warning does not count). v7: DEAN: "Two claims, two rebuttals, one toupee. The motion fails. The LAST BUS STAYS." COURT names the dean **Honorary Keeper of the Counter**. Gus\* taps the clipboard twice (no line).

## 5. Verdict, stamps and the v7 leftovers

**Verdict (unchanged from v7, so nothing built breaks):**

| claims broken | result | name | flags |
|---|---|---|---|
| 2 of 2 | `saved` | **Strong** | `bus_saved`; the dean gets a seat (`ht.dean.seat.*`) |
| 1 of 2 | `partial` | **Partial** | tabled with the tied-vote gag (`ht.tie.*`); one essay revise, then a second try |
| 0 of 2 | `none` | **Weak** | tabled, "go find some"; one revise; zero cards uses no attempt |

**The stamp (fun only):** Flawless Owl (no leaf lost) · Steady Laurel (1 to 3 lost, no Recess) · Scrappy Knight (4+ lost, no Recess) · Recess Hero (any Recess). Lines: `ht.stamp.1..4`. The stamp shows in the notebook and changes no credits or story.

**Suggested replacements for v7's season leftovers** (a small edit for Gamer Grok; the build text is not changed here):

| v7 line (in `hearing.gd`) | suggested replacement |
|---|---|
| "One rebuttal. The last bus is kept on probation, reviewed in the fall. Do ride it, Jules." | "One rebuttal. The last bus is kept on probation, reviewed again soon. Do ride it, Jules." |
| "The committee will table this until fall. Nothing is cut yet. Go enjoy your summer." | "The committee will table this for now. Nothing is cut yet. Go and gather your evidence." |

## 6. Optional: Bluster (stretch; cut first) `[NEW]`

*Spec 7.3: a seventh menu option, "Bluster," lets Jules say something confident and empty. It always fails, always gets a joke, and costs one leaf (no free warning). **Mechanic open (HOOK)**; the lines are ready if it is built.*

| key | speaker | line |
|---|---|---|
| `ht.bluster.1` | JULES | "Let the record show I feel very strongly about this." |
| `ht.bluster.2` | JULES | "Everyone knows. Everyone. I've heard it said." |
| `ht.bluster.3` | JULES | "With respect, the bus is vibes. Strong vibes." |
| `ht.bluster.4` | JULES | "I'd like to remind the court that I have a hoodie." |
| `ht.bluster.5` | JULES | "Point of order! ...I forgot the order." |
| `ht.bluster.6` | JULES | "Beg pardon? ...No, that was me asking myself." |
| `ht.bluster.react` | DEAN | "Confidence! Admirable. Evidence! Absent. Do continue." |

*(Bluster always fails; real evidence wins.)*

## 7. Outcome ledger

| action | flags and state | what the player gets | tone |
|---|---|---|---|
| Walk in with 0 cards | none; no attempt used | "go find some," no penalty | gentle |
| Press anything | none | a joke or a clue | free |
| Right card on a weak spot | claim broken (internal state) | the break, thunder, toupée | big payoff |
| First wrong card in a round | none | a warning | kind |
| Each wrong card after | −1 leaf | a plink and a near-miss | light |
| Ribboned wrong card | none | no penalty | forgiving |
| Zero leaves | `hearing_recesses` +1 | a Recess, a Sentencing gag, a hint, a replay | silly |
| 2 of 2 | `saved`, `bus_saved` | the bus stays; the dean gets a seat | warm |
| 1 of 2 | `partial` | tabled, a tied-vote gag, one revise | gentle |
| 0 of 2 | `none` | tabled, "go find some", one revise | gentle |
| `shift_list` used | verdict capped at Partial, revise forced | one quiet beat, no joke on top, then life comes back | Theme C |

## 8. What this teaches the player
- **You can only argue what you found.** The cards are what you really did.
- **A wrong answer is a nudge,** not a punishment. Pressing is always free.
- **The skill that helps can also harm** (Theme C). The tainted card is that idea, with one quiet beat.
- **The dean keeps his dignity.** He is wrong and persuasive, and he is never a villain.
