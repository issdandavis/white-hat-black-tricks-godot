# The Essay Hearing: build spec ("Hearing v2")

Written by Peyton (research), Sat Dec 5, 2026 (America/Los_Angeles). Design only. Nothing in `godot_slice/` was touched, and Godot was not run.

**Status:** draft for Chief of Staff, Gamer Grok and New Bot 1. Not approved by Issac.
**Asked by:** Chief of Staff, Dec 5. **Write-up for:** Gamer Grok (build), New Bot 1 (script slots, section 12).

---

## 0. The short version

- The Hearing is the scene where the player argues their essay out loud. A pompous dean makes claims. The player can **ask more** about a statement, or **show a card** (a piece of evidence they really found earlier). A card that fits breaks the claim, with a thunderclap and a lifting toupee.
- **Cards only come from play.** You can't show what you didn't find. That is the whole point of the essay track.
- A wrong card costs a little of **the court's patience** (five laurel leaves). Running out is never a game over. The court takes a **Recess**, gives a hint, and lets you try again. The fail screen is a joke.
- **What you found decides the verdict. How smoothly you argue decides only a fun stamp.** So nobody is locked out by being bad at the mini-game.
- **One mechanic, two uses.** The first is the last-bus hearing (first slice). The second is Stage 8 "The Hearing" of the basement fix-up (later), which swaps in new data and needs no new code.
- **A simple Hearing already exists in the build** (`godot_slice/scripts/hearing.gd`, v7). This spec upgrades it in small steps and keeps everything it already does. Section 2 compares the two.

---

## 1. Where it fits

| Use | Where | When | Cards come from | Status |
|---|---|---|---|---|
| **Case 1: The Last Bus** | The Student Union hearing room (built). 04 imagines a Civic Hall council room; see section 14. | After the writing workshop. The built door is open 1:00 to 6:00 PM. | Riding the 23:45 bus, asking Gus\* or Mara, running the HarborNet parser in the Python lab (see section 6) | First slice (Steps 1 and 2) |
| **Case 2: The Inspection** | The housing panel, Stage 8 of `frat_basement_dorm_reference.md` and `basement_home_system_spec.md` | After Stages 1 to 7 of the basement | Earlier stages (Quiet Hours Log, Water Receipt, Exit Photo, Before-and-After Photo) | Later (Step 3), sketch in section 10 |

The nod to *Accepted* is intentional. In the film's hearing, the standard answers fall flat and a real speech wins one year of probation ("Accepted (Film)", from `frat_basement_dorm_reference.md`). We keep that idea (stock answers fail, real evidence wins) and don't copy any dialogue.

---

## 2. What exists today, and what this adds

**Built in v7 (read from `godot_slice/scripts/hearing.gd`, `data/evidence.json`, `docs/v7_queue_status.md`; not edited):**
- Three cards: `clipboard_count` (earned by ending a last-bus ride), `closers` (Mara on the bus, or asking Gus\* about the closers), `sensor_drop` (the `transit` tool in the terminal). Each has `id`, `source`, `label`, `fact`, `text`.
- Two dean claims. For each, the player picks a card from a menu. A card whose `fact` matches wins the claim (thunder, toupee). A wrong card is removed from that claim's choices, and the dean says "Lovely. Does not answer my claim. Next."
- Verdict: 2 of 2 is `saved` (bus saved). Less than 2 offers **one essay revision**, then a second try. After that, `partial` or `none`. Zero cards is gentle and uses no attempt. Never a game over.
- Flags: `hearing_attempts`, `hearing_score`, `hearing_done`, `hearing_result`, `hearing_revised`, `bus_saved`. Academy credits: saved +2, partial +1.
- Sounds already made: gavel, holo pop, tiny thunder, toupee boing, wrong card, bus saved.
- Tests in `main.gd` drive the hearing through `beats.menu.pick(...)`.

**What Hearing v2 adds (all optional steps, each playable on its own):**

| Idea | v7 today | v2 |
|---|---|---|
| Statements | One line per claim | Each claim is a short **testimony** of 4 statements. Two are weak spots, two are decoys or jokes. |
| Ask more (press) | Not there | Every statement can be asked about, free, any number of times. It gives a joke or a clue. |
| Mistake meter | Not there | **Court's patience:** 5 laurel leaves. |
| Fail state | Wrong card is simply removed | **Recess** with a hint, a refill and a replay of the round |
| Cards | 3 | 7 in Step 1, 9 with Step 2 |
| Essay link | The revise screen lists cards | The cards you wrote about in your essay get a ribbon and a safety net (section 6) |
| Closing question | Not there | Izack asks "Who did your count leave out?" (Step 2) |
| Verdict | 2 of 2 claims | **Unchanged.** v2 never scores lower than v7 (test HT-02). |

---

## 3. References: what we borrow, what we change

I read these as web pages and excerpts (see Works Cited). **UNVERIFIED** marks anything I couldn't confirm.

### 3.1 *Phoenix Wright: Ace Attorney* (Capcom, 2001)
**Facts (sourced):**
- The player cross-examines witnesses to find lies and inconsistencies. They can move back and forth between statements, **press** the witness for more detail, and **present** a piece of evidence that contradicts a statement ("Ace Attorney").
- A correct present triggers a shouted "Objection!", a music shift and a grilling. Enough contradictions make the witness break down ("Ace Attorney").
- Mistakes are penalized. The first game used five exclamation-mark icons. Later games use a health bar for the judge's patience. Running out ends the game and the client is found guilty ("Ace Attorney"; "Penalty").
- Pressing is almost never penalized, so players are told to press everything (Wikibooks, "Trials and Tribulations/Gameplay"). A few witnesses do punish pressing on irrelevant details, with jokes or rage ("Penalty").
- From *Dual Destinies* on, a Game Over offers to resume from where you failed with a full gauge ("Game Over"). **Our retry rule has a real precedent in the series itself.**
- Reviewers like finding contradictions. A common complaint is trial and error: only one exact piece of evidence is accepted, and statements sometimes must be pressed in a set order ("Ace Attorney").

**What we keep:** press and present, testimony in statements, a patience meter, a big payoff when the right card lands.
**What we change:**
- **More than one right card** for each weak spot, so different players, with different evidence, can win.
- **Press order never matters** and pressing is always free.
- **No game over,** and the first wrong card in a round is a free warning.
- **Our own shouts and look.** Capcom's catchphrases, art, music and screen layout are theirs. We borrow only the idea of "ask more, show proof, watch the patience". (Not legal advice.)

### 3.2 Fable: comedy for judgment scenes
**Facts (sourced):**
- Fable is a satirical, fairy-tale take on British folklore (Wikipedia, "Fable"). *The Guardian* calls the first game "a Python-esque fantasy game" with over-the-top accents, playful townsfolk banter and creative insults. A bit like "Monty Python" reimagining Robin Hood ("Fable at 20").
- *Fable III* has you make royal judgments in a throne room. In a joke achievement, **wearing the chicken costume while you judge** pays out "a real sense of gravitas ... That and feathers" ("Single Page Full Game Walkthrough for Fable III", search excerpt).
- *Fable III*'s "Missing Play" quest has you perform lost plays by picking silly actions such as "tickle" or "declare love" (Weber).

**UNVERIFIED / honest note:** I found **no comedic courtroom as such** in Fable. The closest are royal judgments and the play-acting quest, so Fable is a **tone** reference only. The judgments are also often grim (life and death), and we skip all of that.

**What we keep:** a dignified room undercut by one silly object (a rubber chicken for a gavel, a cardboard Zeus), absurd menu options, and the world doing the joking while the hero plays it straight.

### 3.3 Greek trials
**Orestes at the Areopagus (Aeschylus, *Eumenides*).**
- Athena sets up a jury of citizens. She says Orestes wins "even if the vote comes out equal" (Aeschylus, *Eumenides* 741), and when the ballots are counted she announces the numbers "are equal" and he is acquitted (752 to 753).
- She then talks the losing Furies into staying, with an honored place in the city, by persuasion and not force (881 to 915).

**What we keep:**
1. **A tied vote leans toward the player.** Partial results become "tabled", not "failed".
2. **The loser is invited in.** After a win, the dean gets a face-saving job, not a humiliation. This fits our rule of punching up, never down.

**Socrates (Plato, *Apology*; Jowett translation).**
- Socrates questions his accuser Meletus, catches him contradicting himself (Jowett calls it a "facetious contradiction": Meletus says Socrates believes in no gods and also in spirits, who are the children of gods), and wins the point by asking simple questions (about 24d to 27d, per "Apology (Plato)"). **This is a press-and-present, 2,400 years early.**
- After the guilty vote, Socrates says "had thirty votes gone over to the other side, I should have been acquitted" and proposes, as his penalty, free meals in the Prytaneum (the city's hall).

**What we keep:** the **"propose your own penalty"** joke for the Recess screen (section 7), and Socrates' habit of winning with a plain question. **What we skip:** the ending of that trial. Only the joke is used.

---

## 4. How it plays

### 4.1 Flow of Case 1 (about 6 to 8 minutes for a clean run)

| # | Step | What happens | In v7? |
|---|---|---|---|
| 1 | **Door check** | At the Student Union door, a friendly sign counts your cards: "ready" (2 or more), "thin" (1), "empty" (0). You can walk away and come back. Nothing changes. | Partly (empty is handled) |
| 2 | **Opening** | Gavel. The dean opens (the built "Order. ORDER."). The COURT voice explains the rules in 5 short tooltips, the first time only. | Opening yes; tooltips new |
| 3 | **Round 1: "Nobody rides"** | The dean gives a 4-statement testimony. The player asks more or shows cards. One break ends the round. | New |
| 4 | **Round 2: "The sensor is accurate"** | Same shape. | New |
| 5 | **Round 3: the Question** *(Step 2)* | Izack stands: "Who did your count leave out?" The player picks up to 3 cards for the closing answer. | New (Step 2) |
| 6 | **Verdict** | The v7 rules (section 8). A stamp is awarded. | Rules yes; stamp new |
| 7 | **Revise once** | Same as v7 (the PC revise screen, saved), then try again. | Yes |

### 4.2 One statement, step by step

```
 COURT'S PATIENCE:  (leaf)(leaf)(leaf)(leaf)(leaf)         Round 1 of 2
 ------------------------------------------------------------------
 DEAN:  "Nobody rides the last bus. It runs empty."          [1 of 4]
 ------------------------------------------------------------------
   1. Ask more        (free, as often as you like)
   2. Show a card     (opens your cards)
   3. Next statement
   4. Previous statement
   5. I have nothing more for now
```

- **Ask more (press).** The dean answers in one or two lines. On a weak spot, his answer has a "tell" (he hedges, he changes the subject). On a joke statement, you get a joke. On a decoy, you get a nudge such as "the chart is true, but is it the whole picture?". Pressing a joke statement twice gives a second, sillier answer. Never costs anything.
- **Show a card (present).** Only cards you hold appear. Pick one, and it pops up as a hologram.
  - **Right card on a weak spot:** the **break**. Jules says a short line for that card, the dean's wobble line plays, thunder, toupee, the round ends.
  - **Wrong card:** see section 7. The first wrong card in a round is a free warning.
- **Loop.** After statement 4, it goes back to statement 1 with a gag ("As I was saying..."). The dean never runs out of patience first.
- **"I have nothing more for now"** is always there. It ends the round gently with no penalty.

Built on the existing text menu (`ChoiceMenu` takes up to 7 options with keys 1 to 4), so Step 1 needs **no new UI scene**. The laurels can be a text line in the menu title. A nicer card shelf is a later polish item.

### 4.3 The shape of Case 1

Each round has 4 statements: 2 **weak spots**, 1 **decoy** (true but incomplete) and 1 **joke**. A weak spot is a door, and each door accepts cards that carry certain **fact tags**. Any one break ends the round, so different evidence can open different doors.

| Round | # | Statement (intent; sample is only for shape) | Type | Accepts fact tags | Cards that fit today |
|---|---|---|---|---|---|
| 1 | 1 | "Nobody rides the last bus. It runs empty." *(exists in v7)* | weak spot (numbers door) | `count`, `riders` | `clipboard_count`, `closers`, `mara_quote`, `ride_memory`, `lab_receipt` |
| 1 | 2 | The chart says 0.71 riders a stop. | decoy | none | none (a near-miss hint says it's true but incomplete) |
| 1 | 3 | The "riders" are cousins and anecdotes. | weak spot (people door) | `riders` | `closers`, `mara_quote`, `ride_memory`, `clipboard_count` |
| 1 | 4 | "I saw it myself. Once. From a car." *(exists in 09 H2)* | joke | none | none |
| 2 | 1 | "...the ridership counts are accurate. The sensor says so." *(exists in v7)* | opener (not a door) | none | none |
| 2 | 2 | "Facilities checks the sensors. One assumes." | weak spot (his own words) | `admission` | `dean_unchecked` |
| 2 | 3 | A broken sensor would raise an alarm, not log a zero. | weak spot (machine door) | `sensor`, `count` | `sensor_drop`, `lab_receipt`, `ride_memory`, `clipboard_count` |
| 2 | 4 | "Numbers are the closest thing we have to the gods." *(exists: 04 eb_d7)* | joke | none | none |

**Back-compat check.** With only the three v7 cards: `clipboard_count` (tag `count`) and `closers` (`riders`) still break Round 1 or Round 2, and `sensor_drop` breaks Round 2. Any set that scored 2 of 2 in v7 still does.

---

## 5. Press and present: rules in one place

1. Pressing is always free. No limit and no order.
2. Only owned cards can be shown. The wrong-card list never lists cards you haven't found.
3. A card is "right" if **any** of its `facts` appear in the statement's `accepts`. A card can't win two rounds (v7 rule kept).
4. The first wrong card in each round is a **warning** (no leaf lost). After that, each wrong card costs 1 leaf.
5. A wrong card never leaves the shelf for good, and nothing is ever lost.
6. A **ribboned** card (section 6.3) never costs a leaf.
7. No timers. The Hearing waits as long as the player wants.

---

## 6. Evidence cards

### 6.1 Data fields

Keep the v7 fields (`id`, `source`, `label`, `fact`, `text`) so old data still loads. Everything new is optional.

```json
{
  "id": "clipboard_count",
  "source": "ride",
  "label": "Gus*'s clipboard: 6 riders on the last bus",
  "fact": "count",
  "text": "The driver's clipboard tally ... says 6 riders. The rider counter by the door says 0.",

  "facts": ["count", "riders"],
  "case": "last_bus",
  "earned_by": ["rode_last_bus"],
  "essay_words": ["clipboard", "tally"],
  "present_line": "ht.present.clipboard_count",
  "closing_line": "ht.close.clipboard_count",
  "pickup_toast": "evidence.pickup.clipboard_count",
  "tainted": false,
  "needs_consent": false
}
```

- `facts` (new) is a list. If it's missing, use `[fact]`. v7's single `fact` still works.
- `earned_by` is documentation, and also a test helper (set the flag, expect the card).
- `essay_words` are for the essay ribbon (6.3).
- `present_line`, `closing_line` and `pickup_toast` are text keys. They point at the lines New Bot 1 writes (section 12). `pickup_toast` pools already exist in `09_first_playable_banter.md` H1 for three cards.
- `tainted` marks a card that works but has a cost (6.4).
- `needs_consent` means the card exists only if the player asked first (Mara's quote).

### 6.2 The cards and how each is earned

"Today" means the build's real trigger (I read `beats.gd` and `terminal.gd`). "In 04" is the flag name in `docs/writing/04_last_bus_essay.md` (all marked [NEW] there). **The spec doesn't rename anything.** Gamer Grok should map 04's flags to whatever the build uses.

| Card id | What the player sees | Facts | Earned how, today | Flag in the build / in 04 | Step |
|---|---|---|---|---|---|
| `clipboard_count` | Gus\*'s clipboard: 6 riders | `count`, `riders` | Ending a last-bus ride | build: `rode_last_bus`; 04: `interviewed_driver` | v7 |
| `sensor_drop` | The sensor dropped to 0 that night | `sensor` | `transit` tool in the PC terminal | `ran_transit` | v7 |
| `closers` | Cafe closers ride it home | `riders` | Mara on the bus, or asking Gus\* about closers | build: `interviewed_gus`; 04: `quoted_mara` or `interviewed_driver` | v7 |
| `lab_receipt` | 20 broken rows, all Cafe Row; real average about 4 | `sensor`, `count` | **New:** passing the first Python lab (the check results exist in the lab) | `lab_passed` | 1 |
| `ride_memory` | "The counter beeps and records nothing." | `riders`, `sensor` | Already set today when Mara is aboard (the driver mentions the broken counter) | `heard_bus_detail` (both) | 1 |
| `dean_unchecked` | The dean: "Facilities. I assume." | `admission` | **New:** asking the dean "Who checks the sensors?" (04 section A) | `interviewed_dean` (choice 1) | 1 |
| `mara_quote` | Mara: nobody's counting us (she said I could quote her) | `riders` | **New:** asking Mara first | `quoted_mara` | 1 |
| `old_clinic_zero` | Old Clinic: 0 riders every night | `route` | **New:** lab or Gus\* | `lab_passed` or `interviewed_gus` | 2 |
| `shift_list` | The clinic shift times lined up with the logs | `riders` | **New:** choosing "Put it in" at the PC (04 section E) | `named_riders` | 2, optional |

Numbers in `lab_receipt` (0.71, 20 failed rows, 4.04) come from 04, computed from the real lab data. If the data is regenerated, the card text needs new numbers.

**Every kind of evidence can be found on its own path** (a ride, an interview, the parser, the lab). That matches the brief's done-test.

### 6.3 The essay link: ribbons

When the Hearing opens, each card gets a **ribbon** if any of its `essay_words` appear in the essay the player wrote (`state.essay`, case-insensitive). A ribboned card shows "In your essay" and is **safe to show**: if it's the wrong card, the court lets it go and no leaf is lost. This means a better-prepared essay is a little more forgiving, which fits the design doc's "grades how well evidence supports the claim", and the game **never reads, scores or rewrites the writing itself**. It only looks for words. (The revise screen can bring the cards back in front of the player, as it does in v7.)

### 6.4 The tainted card (Step 2, only if 04's section E is in the build)

`shift_list` can break a claim. It's persuasive, because the same skill that makes you good can make you wrong (Theme C in the tone guide). If it's used:
- The break plays, but then there's **one quiet beat** (no music, no joke on top), and Izack asks, "And did the nurses say you could put their shift times in front of a council?"
- The verdict is capped at `partial` and the revise is forced (04 section D5). Mara remembers.
- Then life comes back (Ottilie\* and the gulls).

---

## 7. Court's patience and the Recess

### 7.1 The meter
Five **laurel leaves** (gold, `#FFCC40` from the palette). A lost leaf turns coral (`#FF3D6B`) and drops with a small "plink". Refilled at the start of every round.

| Event | Cost |
|---|---|
| Ask more | 0 |
| First wrong card in a round | 0 (a gentle warning line) |
| Each wrong card after that | 1 leaf |
| A ribboned card that is wrong | 0 |
| "I have nothing more for now" | 0 |
| Showing a card on a joke or decoy | counts as a wrong card |

At **one leaf left**, the COURT says so, kindly, so nobody is surprised.

### 7.2 The Recess (the fail state)
At zero leaves, **no "Game Over," no lost evidence, no lost attempt.**

1. COURT: gavel, a short joke ("The court has run out of patience and biscuits. Recess.").
2. **The Sentencing joke (Socrates):** "By ancient custom, the defendant proposes a penalty." Three silly buttons, all harmless:
   - "Free lunch at the Union, for life."
   - "A stern look from Ottilie\*."
   - "Dust the cardboard Zeus."
   The COURT answers with a joke. Nothing is subtracted. The first button gets a callback bark later (a cafeteria line).
3. An ally gives a **hint** from the gallery. This is Ottilie\* for Round 1 and Gus\* for Round 2. (They're always in the room in 04's D1, so no one is missing.)
4. Leaves refill to 5, and the **round restarts at statement 1.** Breaks already won in other rounds stay.

**Hints get clearer each time you hit a Recess in the same round:**

| Recess in this round | Hint |
|---|---|
| 1st | Which statement sounds shaky ("Number 3 sounds like he's guessing.") |
| 2nd | What kind of evidence fits ("Somebody who rides it would know.") |
| 3rd | **The owl:** the right cards glow on your shelf. |

After any Recess the player can also pick **"Take the tabled result"** and go find more evidence. It's the same gentle ending as "I have nothing more for now".

**Retry is unlimited inside the hearing.** The *essay revision* is still **once** (the v7 and design-doc rule). These are two different things, and the text must not mix them up.

### 7.3 Optional: Bluster (stretch, not in Step 1)
A seventh menu option, "Bluster," lets Jules say something confident and empty. It's the *Accepted* nod: stock answers fall flat. It always fails, always gets a joke, and costs 1 leaf (no free warning). Cut it first if time is short.

---

## 8. The verdict

**What you found decides the result.** This is the v7 rule, kept so nothing built breaks:

| Claims broken | v7 result flag | Name | What it means |
|---|---|---|---|
| 2 of 2 | `saved` | **Strong** | The last bus stays. `bus_saved`. |
| 1 of 2 | `partial` | **Partial** | Tabled, with a tied-vote gag (below). One revise, then a second try. After that, `partial`. |
| 0 of 2 | `none` | **Weak** | Tabled. "Go find some." One revise. Zero cards: no attempt used. |

**The tied-vote gag (Eumenides).** On Partial, the COURT says that, by ancient custom, a tied vote goes to the defendant, so the matter is **tabled, not thrown out.** The gag is Athena's tiebreak (Aeschylus, *Eumenides* 741, 752 to 753).

**The stamp (fun only; changes nothing else).** Based on how smoothly you argued:

| Stamp | When |
|---|---|
| **Flawless Owl** | No leaf lost in the whole hearing |
| **Steady Laurel** | 1 to 3 leaves lost in total, and no Recess |
| **Scrappy Knight** | 4 or more leaves lost, and no Recess |
| **Recess Hero** | One or more Recesses (the stamp is a compliment, not a scold) |

The stamp shows in the notebook and has no effect on credits or story.

**The loser gets a seat (Eumenides).** After a Strong result, the dean is given a face-saving title (for example "Honorary Keeper of the Counter") by the COURT. One quiet line, no gloating.

**Step 2 addition: Round 3, "the Question."** After Round 2, Izack asks "Who did your count leave out?" (04 eb_h1 and eb_h2). The player picks up to three cards for the closing answer. Each card plays its `closing_line` (these are already written in 04 section D4). This round has **no meter**, and **doesn't change the grade**. Choosing keep, change or replace (04 D2) only changes what **happens afterward** to the bus (04 D7's variants: it runs, the loop is shortened, a small van). This is simpler than 04's rule where position affected the grade. Flagged in section 14.

---

## 9. Jokes and gag beats

**Rules**
- **Fable-style:** the world is silly, and Jules stays grounded. He plays the straight man: dry, calm, short. No costumes and no clowning from him. Dramatic or costume outfits are for special events only.
- **Greek gods, knights, sci-fi:** a cardboard Zeus mural, laurel leaves, a knight-style gavel, holographic cards. No dark magic and no occult styling.
- **Joke before the quiet beat, never on top.** When a serious moment lands (the Question, the tainted card), drop the music and the jokes, hold for a moment, then bring life back.
- **Aim up, not down.** The dean's pomposity is the target. People like the riders, Gus\* and Mara are never the butt of a joke.
- **The dean keeps his dignity.** He is persuasive, not a cartoon.

**Gag bank (ideas for New Bot 1, not final lines)**

| # | Idea | Type |
|---|---|---|
| 1 | The cardboard Zeus mural winks at each break; at the second break, he gives a thumbs-up. | Greek |
| 2 | The toupee rises one notch for each break, and "lands" with a boing (sound exists). | Fable |
| 3 | The Chair's gavel is a squeaky rubber chicken after the first Recess (chickens are a running Fable joke; see 3.2). | Fable |
| 4 | A wrong card flickers, shrinks and says "RELEVANCE NOT FOUND" in a hologram font. | Sci-fi |
| 5 | **Press ladder:** ask the dean about "I saw it from a car" twice and he adds "It was a nice car." | Fable |
| 6 | **Sentencing menu** (free lunch for life, Ottilie's stern look, dust the Zeus). | Greek (Socrates) |
| 7 | The tied-vote line: "Per ancient custom, a tie goes to the defendant. Ottilie says it's older than that." | Greek |
| 8 | The recess snack break: "Out of patience and biscuits." Ottilie\* has item five (gulls) ready. | Fable |
| 9 | Gus\* taps his clipboard against his hat brim on a Strong win, with no line. | Quiet |
| 10 | The laurels fall with a tiny plink; the last one falls slowly on purpose. | Greek |
| 11 | **Optional chicken hat** at the hearing: a cameo for Fable III's "gravitas, and feathers" joke. Only if Gamer Grok has a cheap prop. | Fable |
| 12 | A knight's "approach the bench, sir" beat when the first card is shown. | Knights |

**New sounds MELON DIABLO may want (all optional):** squeaky chicken, laurel plink, recess bell, a soft "hologram buffering" tone. The six hearing sounds already in `audio/sfx/hearing/` cover everything else.

---

## 10. How this ties to the essay theme (and what it never uses)

- **The essay is the player's claim, and the Hearing tests it.** The theme in 04, and in the tone guide, is that **a count that can't see people doesn't mean they aren't there. It means they aren't counted.** Round 3's question, the closers, Gus\*'s clipboard and Mara's quote all serve that.
- **Cards are what the player really did.** Nothing can be argued without being found.
- **The skill that helps can also harm** (Theme C). The optional `shift_list` card is that idea as a mechanic, with a quiet beat and no joke on top.
- **The game never rewrites the player's essay.** It only looks for words (ribbons) and plays the revise screen.
- **Privacy rule (for everyone who touches this):** no text from Issac's private essays (including the unused Essay 3 material) is used here. Only themes already in public team docs (`darkness_tone_guide.md`, `04_last_bus_essay.md`) appear. Nothing here was copied from any private essay file. Please keep it that way in the script slots.

---

## 11. Case 2 sketch: Stage 8, "The Inspection"

Per `basement_home_system_spec.md`: a small housing panel asks three questions (*Is it clean? Is it quiet? Can everyone get out?*) and the player shows cards earned in the earlier stages. 2 of 3 passes. "Not Yet" is gentle: one week, a second try, never a game over. That spec says to **name the new scene `InspectionHearing`, because `class_name Hearing` already exists.**

How it maps onto the shared pieces:

| Shared piece | Case 2 |
|---|---|
| Rounds | Three questions, one round each |
| Statements | The panel chair's 3 or 4 doubtful statements per question, with press replies |
| Cards | Quiet Hours Log (Stage 5), Water Receipt (Stage 3), Exit Photo (Stage 6), Before-and-After Photo (Stage 1) |
| Patience | Same five laurels, same Recess |
| Verdict | `pass`, `pass with a note` or `not yet`, from that spec's rules |
| Funny | The fire-plan gag already in `frat_basement_dorm_reference.md` ("Up and out. Like Icarus, minus the ending.") is Jules' break line for the Exit Photo |
| Cameo | The dean with the toupee may chair the panel. A story call for New Bot 1. |

**Left open on purpose:**
- **C08 (faculty chief):** if Issac approves the joke title that "comes back to bite him", a **trap card** (a fake chief badge) could always fail with a huge joke. Don't build it until C08 is decided.
- **C09 (villains):** the panel chair is unnamed and no villain is implied.
- Case 2 doesn't need new code if Case 1 is data-driven (section 13).

---

## 12. Script slots for New Bot 1 (exactly what to write)

Speaker tags: `DEAN`, `COURT` (new; the voice that runs the rules, the meter and the Recess. In v7 it can be a caption with the gavel sound, with no new model), `JULES`, `OTTILIE*`, `GUS*`, `PROFESSOR` (Izack, Step 2). Plain one-liners, max about 18 words each, unless noted. The same Fable-style tone as the board.

**Already written. Reuse, don't rewrite:** the dean's claims and wobble and shrug-off pools (09 H2 to H4); card pickup toasts for 3 cards (09 H1); result pools (09 H6); revise prompts (09 H6); the dean's D6 rebuttals, D5 professor lines, D7 outcomes, and `closing_line` material (04 section D); v7's in-build lines for claims, the good-card reply and the verdicts.

**New lines needed. Step 1 (about 95 lines):**

| Slot | Speaker | What | How many | Notes |
|---|---|---|---|---|
| `ht.tutorial.1..5` | COURT | The rules, one tooltip each: ask more is free, show a card, laurels are patience, wrong cards cost a leaf, a Recess is not the end | 5 | Under 14 words each. Shown once. |
| `ht.r1.st2`, `st3`, `st4` | DEAN | Round 1 statements 2 to 4 (decoy, people door, joke). Statement 1 exists in v7; statement 4 may reuse 09 H2 "from a car". | 3 | Intent in section 4.3 |
| `ht.r1.press.1..4` | DEAN | Press reply for each statement. Weak spots: a "tell". Decoy: a nudge. Joke: a joke. | 4 | |
| `ht.r1.press2.st4`, `st3` | DEAN | Second press (the press ladder) for two statements | 2 | "It was a nice car." |
| `ht.r1.nearmiss.1..3` | DEAN | Wrong-card replies that say why: "true, but not that kind of true" | 3 | One for each tempting wrong pairing |
| `ht.r1.break.people` | DEAN | The wobble after the people door breaks (the numbers door uses v7's good line) | 1 | |
| `ht.r1.loop.1..2` | DEAN | The loop gag, "As I was saying..." | 2 | |
| `ht.r2.st2`, `st3`, `st4` | DEAN | Round 2 statements 2 to 4 (his own words, machine door, joke). Statement 1 exists in v7; statement 4 reuses 04 eb_d7. | 3 | |
| `ht.r2.press.1..4`, `press2` (2), `nearmiss` (3), `break.machine` (1), `loop` (2) | DEAN | Same as Round 1 | 12 | |
| `ht.card.<id>.text` | n/a | Card description, 1 to 2 short sentences, for `lab_receipt`, `ride_memory`, `dean_unchecked`, `mara_quote` | 4 | The `label` should match `evidence.json` style: under 45 characters |
| `ht.card.<id>.label` | n/a | The short label for each new card | 4 | |
| `evidence.pickup.<id>` | narration | Pickup toast for the 4 new cards (the 3 old ones exist in 09 H1) | 8 (2 each) | |
| `ht.present.<id>` | JULES | The line Jules says as he shows the card, under 12 words. 3 old cards + 4 new | 7 | |
| `ht.warning.1..4` | COURT | The free first-wrong-card warning | 4 | Kind, funny |
| `ht.onelast.1..3` | COURT | "One leaf left" | 3 | |
| `ht.ribbon.1..3` | COURT | A ribboned card that's wrong, no leaf lost ("You wrote about this. The court allows it.") | 3 | Never mentions the essay's *wording* |
| `ht.recess.1..3` | COURT | Recess announcement (with a "biscuits" or chicken joke) | 3 | |
| `ht.sentence.prompt` | COURT | "By ancient custom, the defendant proposes a penalty." | 1 | Greek (Socrates) |
| `ht.sentence.opt.1..3` + `ht.sentence.react.1..3` | JULES button text, then COURT | The three silly penalties, and a reaction to each | 6 | Harmless. No death or prison talk. |
| `ht.welcomeback.1..3` | COURT | Back from Recess | 3 | |
| `ht.hint.r1.l1/l2/l3`, `ht.hint.r2.l1/l2/l3` | OTTILIE\* (R1), GUS\* (R2) | Hint levels 1, 2 and 3 (shaky statement, kind of evidence, the owl glow) | 6 | Level 3 can be a joke about an owl |
| `ht.stamp.1..4` | COURT | One line for each stamp name in section 8 | 4 | Names can be changed |
| `ht.tie.1..2` | COURT | The tied-vote gag for Partial | 2 | Section 3.3 |
| `ht.dean.seat.1..2` | COURT | The dean gets a face-saving title after a Strong win | 2 | Quiet, no gloating |

**Step 2 (Round 3 and the optional tainted card), about 10 lines:**

| Slot | Speaker | What | How many |
|---|---|---|---|
| `ht.q.shelf` | COURT or PROFESSOR | A prompt to choose up to 3 cards for the answer | 1 |
| `ht.close.sensor_drop` | JULES | The one closing line missing from 04 D4 (the parser card) | 1 |
| `ht.close.dean_unchecked` | JULES | Check that 04's dean line fits this card; adapt if not | 1 |
| `ht.q.none` | JULES | The opinion-only fallback when no cards are picked (04 D4 has one; confirm) | 1 |
| `ht.tainted.pre`, `ht.tainted.quiet`, `ht.tainted.after` | JULES, PROFESSOR, OTTILIE\* | The quiet beat and the "life comes back" line (04 section E and D5 mostly exist; confirm they fit the break) | 3 |
| `ht.after.keep`, `change`, `replace` | CHAIR/narration | One line each for what happens to the bus (04 D7 variants exist) | 3 |

**Optional (stretch):** `ht.bluster.1..6` (JULES), six confident-but-empty lines, 7.3.

**Not needed yet (Step 3):** the panel's three questions and press replies for the Stage 8 inspection. The basement spec already has seed jokes. Ask later.

**Rules for the writer:**
- Keep names as placeholders where `*` is used, as in the other files.
- No Capcom catchphrases ("Objection!", "Hold it!", "Take that!"). The break is a thunderclap, not a shout. Suggested shouts if wanted: "Point of order!" and "Beg pardon?".
- No death-sentence talk. The Socrates and Orestes jokes are about lunch and ties.
- No private essay text.

---

## 13. Godot suggestions (suggestions only)

Not run, not tested. Everything below is written for GDScript in Godot 4.x and uses nothing 4.7-specific that I know of. **Gamer Grok decides everything here.**

### 13.1 Build on what's there
- Keep `hearing.gd` and its flags and tests working. Add the new behavior beside it and have `Hearing.start()` call it for each round.
- **`class_name Hearing` is taken.** Suggested new name: `CrossExam` for the round runner. The Stage 8 scene is already planned as `InspectionHearing` in the basement spec.
- Reuse `ChoiceMenu` for Step 1 (it takes up to 7 options). Add the laurels to the menu title as text.

### 13.2 Data: a few small Resources, loaded from JSON
Writers keep editing JSON. Tiny `Resource` scripts give the code typed fields. Each has a `from_dict()`.

```gdscript
# res://scripts/hearing/hearing_statement.gd
class_name HearingStatement
extends Resource
@export var id: String
@export var speaker: String = "DEAN"
@export var text_key: String
@export var press_key: String
@export var press2_key: String = ""
@export var kind: String = "joke"            # weak | decoy | joke
@export var accepts: PackedStringArray = []  # fact tags that break it
@export var near_miss: Dictionary = {}       # card_id -> text key

# HearingRound: id, claim_title, witness, statements: Array[HearingStatement], loop_keys
# HearingCase:  id, title, rounds: Array[HearingRound], door_keys, verdict_keys
# EvidenceCard: the fields in 6.1 (or keep evidence_defs as Dictionaries, as v7 does)
```

Files: `res://data/evidence.json` (cards, extended in place) and `res://data/hearing/last_bus.json` (the case). Stage 8 adds `res://data/hearing/inspection.json`. **A new case is new data, not new code.**

### 13.3 One scene, one runner
- The 3D set (stage, cameras, toupee, hologram) stays as in v7.
- `CrossExam` is a plain `Node` with a small state list: `INTRO, TESTIMONY, SHELF, REACTION, ROUND_END, RECESS`.
- The same menu opens for each step. No new UI scene is needed until the optional card shelf.

### 13.4 Signals (so tests and other systems can listen)

```gdscript
signal statement_shown(round_id: String, index: int)
signal pressed(statement_id: String)
signal card_shown(card_id: String, statement_id: String, result: String)  # "break" | "warning" | "leaf" | "ribbon"
signal leaves_changed(leaves: int)
signal claim_broken(round_id: String, card_id: String)
signal recess_started(round_id: String, count: int)
signal round_finished(round_id: String, broken: bool)
signal hearing_finished(result: String, stamp: String)   # "saved" | "partial" | "none"
```

### 13.5 The core idea in a few lines (pseudocode)

```gdscript
func run_round(r: HearingRound) -> bool:
	var leaves := 5
	var warned := false
	var recesses := 0
	var i := 0
	while true:
		var s := r.statements[i]
		var pick := await _menu_for(s, leaves)     # ask / show / next / prev / nothing
		match pick:
			"ask":     await _say_press(s)                           # free
			"next":    i = (i + 1) % r.statements.size()
			"prev":    i = (i - 1 + r.statements.size()) % r.statements.size()
			"nothing": return false
			"show":
				var card := await _choose_card()
				if _fits(card, s):
					await _break(card, r)
					return true
				if not warned:
					warned = true; await _say_warning(card, s)
				elif card.ribbon:
					await _say_ribbon(card)
				else:
					leaves -= 1; leaves_changed.emit(leaves)
					await _say_leaf(card, s)
					if leaves == 0:
						recesses += 1
						await _recess(r, recesses)             # hint, sentencing joke
						leaves = 5; warned = false; i = 0
```

The ribbon test, as one line: `card.ribbon = card.essay_words.any(func(w): return state.essay.to_lower().contains(w))`.

### 13.6 Things to leave alone or confirm
- Don't save mid-hearing. If the player quits during a hearing, it restarts at the door and no attempt is used (as in v7, where an attempt counts only when the verdict is reached).
- Keep the `time_scale` hook so the headless tests can run it fast.
- Add `hearing_recesses` and `hearing_stamp` flags (stats only).
- Debug hotkey (suggested): give all cards.

---

## 14. Clashes and open questions

**Clashes I found (nothing was edited):**
1. **Venue.** The build has a **Student Union hearing room** and the **dean presiding** (1:00 to 6:00 PM, summer). 04 puts a **Civic Hall council room** with a CHAIR and the dean as one speaker. This spec follows the build. The new speaker tag `COURT` covers rules and the Recess, so 04's CHAIR lines can be reused as COURT lines.
2. **Season.** Build says summer. 04 and the design doc say fall. Lines should avoid naming one (as 04 already says). v7's tabled-until-fall line is a small leftover.
3. **Verdict rule.** The brief and the build use "2 of 2 claims". 04 D7 uses evidence flags and "position matches". This spec **keeps the build's rule** and moves position to what happens afterward (section 8).
4. **Flags.** 04's flags (`interviewed_driver`, `lab_passed`, `ran_transit`, and so on) are [NEW]. The build uses `interviewed_gus`, `rode_last_bus`, `heard_bus_detail`. Section 6.2 lists both.
5. **Two "once" rules.** Essay revision is once. Recess retries are unlimited. Keep them separate in all text.
6. **v7 claim 2** accepts `count` as well as `sensor`. v2 keeps that (Round 2, statement 3), so v7 results never get worse.
7. **v7 revise text** mentions "Claim 1 / Claim 2" and card names. If statements are added, update the revise screen's wording (Gamer Grok).

**For Issac, quick yes or no (recommended answer first):**
1. **Yes.** Keep the built Student Union venue for now, and decide on Civic Hall later.
2. **Yes.** Keep the grade evidence-based, and keep the stamp as a fun extra.
3. **Yes.** Rubber-chicken gavel after the first Recess (cut it if it isn't funny).
4. **No for now.** Skip "Bluster" until the rest works.
5. **Later.** The Case 2 trap card waits for C08, and the villain question (C09) stays out of the panel.

---

## 15. First-slice scope and acceptance tests

### 15.1 Scope

| Step | Contents | Effort |
|---|---|---|
| **Step 1** (first slice) | Statements with press and present, Rounds 1 and 2, laurels and the Recess (hints 1 to 3 and the sentencing joke), the door check, the 3 v7 cards plus 4 new ones (7), ribbons, the stamp, tooltips. Uses the existing menu. About 95 new lines. | **M** (code) / **M** (writing) |
| **Step 2** | Round 3 (the Question, no meter), 2 more cards (`old_clinic_zero`, optional `shift_list`), after-lines for keep, change and replace. About 10 lines. | **S to M** |
| **Step 3** | Stage 8 inspection as new data and a thin `InspectionHearing` scene. | **M**, after the basement Stages 1 to 7 exist |

**Not in the first slice:** a card-shelf UI, Bluster, the chicken hat, Case 2, the trap card, a Civic Hall room, any voice acting.

### 15.2 Acceptance tests (Step 1 unless noted)

| # | Test | Type |
|---|---|---|
| HT-01 | **Cards only from play.** With 0 cards the door sign says empty, the hearing offers "go find some", no leaf is lost, no attempt is used. With 1, 2 and 7 cards, only the owned cards appear on the shelf. | Headless |
| HT-02 | **Nothing gets worse than v7.** Every card set that gave `saved`, `partial` or `none` in the v7 tests gives the same result in v2. | Headless |
| HT-03 | **Press is free.** Pressing any statement 10 times never changes leaves or warnings. | Headless |
| HT-04 | **Every door opens.** For each weak spot, each card in section 4.3's "fits" column breaks the round; a card that doesn't fit never does. | Headless (table) |
| HT-05 | **Warning, then leaf.** The first wrong card in a round costs 0 leaves. The second costs 1. A new round starts with the warning refilled. | Headless |
| HT-06 | **Ribbon safety.** A wrong, ribboned card never costs a leaf. | Headless |
| HT-07 | **Recess, not game over.** At 0 leaves the Recess starts. The scene doesn't exit, leaves become 5, the round restarts at statement 1, breaks from other rounds stay, no flags for a result are set. | Headless |
| HT-08 | **Hints get clearer.** Recess 1, 2 and 3 in the same round give hint levels 1, 2 and 3. Level 3 marks the right cards. | Headless |
| HT-09 | **Gentle exits.** "I have nothing more for now" and "Take the tabled result" work at any moment with no penalty. | Headless |
| HT-10 | **No timers.** Leaving the menu open for 10 minutes changes nothing. | Manual |
| HT-11 | **Verdict table.** 0, 1 or 2 broken claims give `none`, `partial`, `saved`. The stamp for each of the four cases (Flawless Owl, Steady Laurel, Scrappy Knight, Recess Hero) is right. | Headless (table) |
| HT-12 | **Revise once.** After a Partial or Weak first try, one revision is offered and saved (`hearing_revised`). A second revision is not offered. The second try ends softly. | Headless (v7 test extended) |
| HT-13 | **Quit mid-hearing.** Quitting during the hearing and reloading returns to the door and uses no attempt. | Manual |
| HT-14 | **Every new card is earnable.** Set each card's `earned_by` flag (or do its play path) and the card appears once, never twice. | Headless |
| HT-15 | **Every text key resolves.** No slot in section 12 is missing, empty, or longer than 18 words. | Headless (lint) |
| HT-16 | **Plays with the keyboard and a controller only.** | Manual |
| HT-17 | **Readable.** The thunder flash has a reduced setting, and text can be skipped. | Manual |
| HT-18 | **A clean run takes 8 minutes or less** (no Recess), and a first-time run with one Recess 12 minutes or less. | Manual |
| HT-19 | **Tone check.** No Capcom shouts, no death talk, no private essay text, Jules not clowning. Chief of Staff or Peyton reads the lines. | Manual review |
| HT-20 | *(Step 2)* **Round 3** has no meter. The tainted card, if present, caps the verdict at `partial`, forces the revise, and plays its quiet beat with no music and no joke. | Headless + manual |

---

## 16. Works Cited

Accessed 5 Dec. 2026 for every web source. "Search excerpt" means the site refused a direct page load from the box, so I only saw the search tool's excerpt of the page; I read nothing past that.

"Accepted (Film)." Quoted in `docs/research/frat_basement_dorm_reference.md`, which holds the plot summary I relied on. I did not re-read the original page for this spec.

"Ace Attorney." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Ace_Attorney.

Aeschylus. *Eumenides*. Translated by Herbert Weir Smyth, *Aeschylus*, vol. 2, Harvard UP, 1926. *Perseus Digital Library*, Tufts U, www.perseus.tufts.edu/hopper/text?doc=Aesch.+Eum.+734 (lines 711 to 777, 881 to 915).

"Apology (Plato)." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Apology_(Plato).

"Fable at 20: A Uniquely British Video Game with a Complex Legacy." *The Guardian*, 18 Sept. 2024, www.theguardian.com/games/2024/sep/18/fable-at-20-a-uniquely-british-video-game-with-a-complex-legacy. (Search excerpt.)

"Fable (Video Game Series)." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Fable_(video_game_series). (Search excerpt.)

"Game Over." *Ace Attorney Wiki*, Fandom, aceattorney.fandom.com/wiki/Game_Over. (Search excerpt.)

"Penalty." *Ace Attorney Wiki*, Fandom, aceattorney.fandom.com/wiki/Penalty. (Search excerpt.)

"Phoenix Wright: Ace Attorney - Trials and Tribulations/Gameplay." *Wikibooks*, en.wikibooks.org/wiki/Phoenix_Wright:_Ace_Attorney_-_Trials_and_Tribulations/Gameplay. (Search excerpt.)

Plato. *Apology*. Translated by Benjamin Jowett, Project Gutenberg, 1 Feb. 1999 (updated 4 Oct. 2020), www.gutenberg.org/ebooks/1656. (One plain-text file, read once for the Meletus questioning and the penalty speech.)

"Single Page Full Game Walkthrough for Fable III." *TrueAchievements*, www.trueachievements.com/walkthroughfull.aspx?walkthroughid=137. (Search excerpt; the page itself was blocked.)

Weber, Matthew. "Fable 3 Missing Play Walkthrough: Unlock Tragical-Comical-Historical Achievement." *Altered Gamer*, 17 Nov. 2010, www.alteredgamer.com/fable-3/95803-missing-play-guide/. (Author and date from the page's metadata.)

**Project files read (not edited):** `docs/research/frat_basement_dorm_reference.md`, `story_canon_conflicts.md`, `darkness_tone_guide.md`, `first_playable_gameplay_brief.md`, `basement_home_system_spec.md`; `Chapters/01_Arrival/00_Overview.md`; `docs/writing/00_INDEX.md`, `04_last_bus_essay.md`, `09_first_playable_banter.md`, `10_day_two_and_beyond.md`; `docs/TEAM_BOARD.md`; and, read-only, `godot_slice/scripts/hearing.gd`, `beats.gd`, `terminal.gd`, `choice_menu.gd`, `game_state.gd`, `main.gd` (tests), `data/evidence.json`, `docs/v7_queue_status.md`.
