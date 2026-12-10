# 16 · Basement Inspector Lines (the 8 stages)

> **Status: complete first pass (Dec 5, 2026), by New Bot 1 (writing lane).** A drop-in line script for the friendly inspection at the end of each of the 8 stages of the basement fix-up in `docs/research/basement_home_system_spec.md` (Peyton, Dec 5). Requested in Peyton's canon check (`docs/research/writing_drafts_canon_check.md`, "Copy requested from New Bot 1, item 1"). **Built from the jokes already in the spec** (marked *(spec)*); nothing contradicts them, and every new line is an alternate or a connective. Nothing here is in the build; no engine, chapter or `tools/campusos/` file was touched. Every invention is **[NEW, needs Issac OK]**. **C09 and C17 stay open** (no named villain; Mara appears only as a paperwork helper in Stage 7, her personality unspecified). **C08 is not settled:** nobody here calls Jules "faculty chief" or uses CSSID. **C12 is not settled** (this is the basement-under-the-frat chapter, C05, which is decided). **Bryce is not used.** Warm and goofy, Fable-style; no dark magic, no skulls.

**What each stage block has:** who signs off, an inspect-start line, the spec's pass joke plus alternates, a "Pass with a Note" line, the spec's Not Yet joke plus alternates and a to-do list template, one examine line for the finished space, and Jules replies. Plus Stage 1–4 phone-checklist text merged with the Section 06.4 cleanup list (1–7), and the Stage 8 panel script.

**Rules the lines follow (spec section 8):** Pass, Pass with a Note, or Not Yet. **Never a game over, never a lasting penalty.** Not Yet is a short list and a free retry. The covering rule ("Did you cover that wire?") is at most once per task. Jules is dry and grounded; the world is the silly part. The darkness in this game is consequences, not costumes, so this system stays light.

## Open questions (read first)

1. **Real names for the three placeholders** (spec section 12, item 3). Suggested, all **[NEW, needs Issac OK]**:

| placeholder | proposed real name | why |
|---|---|---|
| RA Dana | **Dana Ferris**, housing RA | Keep "Dana" (Peyton's pick). Ferris is short, ordinary and has no clash with Whitlock, Calder, Holland or Amari. Reads as a tired, fair RA with a lanyard. |
| "Trey" (frat president) | **Trey Halvorsen**, house president | Keep "Trey." A real surname makes him a person, not a stock frat guy. He is *not* a villain (C09). He runs the stopwatch app. |
| Marshal Pell | **Fire Marshal Beatrix Pell** ("the Marshal") | Keeps the placeholder surname so the spec still reads. First name "Beatrix" gives her a little gravitas and a little joke ("Bea" to the crew after Stage 7). |

2. **Stage 7's building** (armory vs. planetarium, spec section 12 item 6) is not approved. Stage 7 lines say "the hall" and are written to work for either; two swap-in lines are marked.
3. **The Stage 8 dean cameo.** The spec asks whether the dean from the last-bus hearing chairs the panel. Safest: **no**, the panel chair is a different, unnamed housing administrator ("Panel chair"). A cameo is written as an optional line (8-cameo) only if Issac wants it.
4. **Mara in Stage 7.** She is a paperwork helper only. Her lines are neutral on C17; a Take A and a Take B variant are both written so either works.
5. **Stage 8 is not the bus vote again.** It reuses the *system* from file 04 and file 13 (present only the cards you collected) but has its own council, cards and jokes.
6. **Phone text** assumes a phone note or diegetic checklist (Section 06.4). Gamer Grok picks the UI.

## Cast and speaker tags

| tag | who | note |
|---|---|---|
| `SKI` | Ski, canon helper, Stage 1 inspector | Cheerful, over-dramatic about sofas. "Sir" and "heroes" a lot. |
| `AMARI` | Amari, canon, Stage 2 | Electrician's kid. Dry. Loves the karaoke gag. |
| `HOLLAND` | Holland, canon, Stage 3 | Old fight-club leader. Proud, quietly knows the pipes. Not a villain. |
| `DANA` | RA Dana Ferris **[NEW name]**, Stages 4, 6, 7 | Tired, fair, quoting the handbook. Secretly delighted. |
| `TREY` | Trey Halvorsen **[NEW name]**, Stage 5 | Cheerful house president with a stopwatch app. Not a villain. |
| `PELL` | Fire Marshal Beatrix Pell **[NEW name]**, Stage 7 | Dry, deadpan, precise. Likes a good sport. |
| `CHAIR` | Panel chair (unnamed), Stage 8 | Polite housing administrator. |
| `JULES` | the player | Dry, honest. |
| `PHONE` | the phone UI text | Short, kind, never nags. |

## How a stage plays (all stages)

1. **Ready for Inspection.** The phone buzzes and shows a checkmark and the helper's name (`PHONE` line below).
2. **Inspect-start line.** The inspector walks the work.
3. **Result.** Pass, Pass with a Note, or Not Yet (each has a pool; pick one, no repeats until the pool runs out).
4. **Gold Star** (all rooms 70+): one extra line.
5. **Examine line** is added to the finished space (a one-liner when Jules looks at the room).

IDs: `insp_s<stage>_<nn>`.

---

## Phone checklist copy (Section 06.4 merged with Stages 1–4) `[NEW, needs Issac OK]`

| Section 06.4 task | Stage | `PHONE` checklist text (short) | Done toast |
|---|---|---|---|
| 1. Clear trash and busted furniture from the main hall | 1 | "Bag the piles. Haul the three busted things. (Sofa is a two-person lift.)" | "Hall: cleared. The floor is visible. Allegedly." |
| 2. Sweep / mop the sticky floor | 1 | "Mop the floor. Glowing patches count." | "Floor: mopped. Not sticky. Suspicious." |
| 5. Make the sleeping alcove livable (mattress, lamp) | 1 | "Flip the mattress. Tighten the frame. Sweep the alcove." | "Bed: livable. The mattress has stopped judging you." |
| 3. Restore power to half the lights (breaker in Utility) | 2 | "Fuse. Three bulbs. A cord. Then the cover plate, **after** Amari looks." | "Lights: on. Somewhere upstairs, karaoke." |
| 4. Water and shower | 3 | "Find the leak. Plug it. Water runs. Bucket goes." | "Water: running. The oracle has gone quiet." |
| 6. Unlock and clear the chapter room | 4 | "Pry the door. Clear the room. Find the charter. Three members. One mascot." | "Chapter room: open. The mascot is in a cone." |
| 7. Place bonus items (lockbox, egg, gecko) | any | "Bonus item: place it somewhere sensible." | "Placed. The gecko approves. (Gecko, if you have one.)" |

`PHONE` ready lines (pick one per stage):
- "Ready for inspection: {helper} is on the way."
- "{helper} would like a look. Don't cover anything yet."
- "Inspection time. Remember: the answer is rarely 'it's fine.'"

`PHONE` retry lines (after Not Yet, never nags):
- "A short list. Free retry. Take your time."
- "{helper} left notes. The notes are kind."

---

## Stage 1: Muck Out. Inspector: **Ski** (clipboard that is clearly a pizza-box lid)

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s1_01 | SKI | *(taps the pizza-box lid with a pen)* "Inspection! Official. Forms are in triplicate. It's a pizza box. It's folded in three." |
| insp_s1_02 | SKI | "Hold up, hold up. First: the sweep. I need to see the floor. Rumor has it there is one." |
| insp_s1_03 | JULES | "There's a floor. I've seen it. We spoke." |

**Gags during the sweep:**
- SKI *(on the 2009 pizza box)*: "Carbon-date it. Could be a relic." *(spec)*
- SKI: "That's not a relic. That's a *prophecy.* It says: 'order more pizza.'"
- JULES: "Please don't put it in the museum."

**Pass:**
- SKI: "Floor: not sticky! Heroes have died in less sticky mazes. I'd give it a B-minus and a handshake from Hephaestus." *(spec)*
- SKI: "A floor! A *real* floor! Somebody call the Greeks. Tell them we've found the ground."
- SKI: "Pass! I'd carry you out on my shoulders, but the sofa already did that and look how it went."
- JULES *(dry)*: "It's a floor. It's just a floor again." *(spec)*

**Pass with a Note** (a room at 15 to 19):
- SKI: "Pass. With a note. The {room} is... enthusiastic. Give it a *wipe.* The next stage will wait."
- SKI: "That's a pass, sir. One note: the {room} is still sticky with *regret.* Mop it with feeling."

**Not Yet** (examples; use the real missing items):
- SKI: "Sir, there is still a sofa shaped like a bad decision. Please remove the sofa." *(spec)*
- SKI: "Not yet! I heard a squelch. That's the sound of the floor being proud of itself."
- SKI: "Almost. There's a full bag in the hall. A bag in the hall is a bag in the *way.*"
- SKI: "Not Yet. The mattress is still doing its own thing. Flip it. Gently. It has feelings."
- *To-do template (1 to 3 lines, from the missing tasks):* "Left to do: {haul the sofa} · {mop the last 3 patches} · {flip the mattress}."

**Gold Star:** SKI: "Everything's above 70. You get a gold star. I drew it myself. On the pizza box."

**Examine (finished space):**
- Main hall: "The floor has been returned to the people. It's wood. Who knew."
- Bedroom: "A bed. A frame that doesn't wobble. A mattress with an opinion about you. Positive."

---

## Stage 2: Let There Be Light. Inspector: **Amari**

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s2_01 | AMARI | "Okay. Hands in pockets. Don't touch anything till I say." |
| insp_s2_02 | AMARI | *(holds up a voltage pen like a wand)* "Let's see what you did to my breaker box." |
| insp_s2_03 | JULES | "It's *your* breaker box?" |
| insp_s2_04 | AMARI | "It's everyone's. I'm just the only one who reads the manual." |

**The karaoke gag (once per flip; does not fail the inspection):**
- AMARI *(when the karaoke starts again)*: "That's the frat's way of saying the lights work. Don't thank them." *(spec)*
- AMARI: "Every time. Every flip. It never stops being funny."
- JULES: "I'd like it to stop being funny."
- AMARI: "You'll have to become a different person."
- *(from upstairs, muffled)* "...*Don't stop believin'...*"

**Pass:**
- AMARI: "Lights on. Zeus will take the credit, as usual." *(spec)*
- AMARI: "It works. I'm as surprised as you are. Slightly more."
- AMARI: "Three bulbs, one cord, zero sparks. That's a pass. Don't let it go to your head. It's a *cord.*"
- JULES: "I'd like it noted that I was only a little shocked." *(spec)*

**Pass with a Note:** AMARI: "Pass. With a note. {room} is a little dim. Swap the bulb; it's a bulb, not a quest."

**Not Yet (the covered-wire fail; happens once per task):**
- AMARI: "Did you cover that wire? You wired that like a Greek tragedy. Everyone ends up in the dark. Open it back up." *(spec)*
- AMARI *(pulling the cover plate off)*: "Rule one: let the inspector *look.* Rule two: let the inspector *look.*"
- AMARI: "I'm not mad. I'm just *thorough.* Take it off. Show me. Put it on. Show me again."

**Not Yet (ordinary):**
- AMARI: "Two bulbs. I asked for three. I'm not a mathematician, but that's less."
- AMARI: "The bedroom's dark. It's a *vibe,* but it's not a *code.*"
- *To-do template:* "Left to do: {third bulb} · {cord to the bedroom} · {cover plate (after I look)}."

**Gold Star:** AMARI: "Seventy plus. Gold star. I don't hand those out. Enjoy it. Don't frame it."

**Examine:** Utility: "A breaker box, labelled in a hand that has seen things. The labels are accurate." / Main hall: "Warm light. The shadows have been told to leave."

---

## Stage 3: Tame the Waters. Inspector: **Holland**

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s3_01 | HOLLAND | *(arms folded, wrench on his shoulder like a staff)* "Let's hear it. The pipes. Not you. The pipes." |
| insp_s3_02 | HOLLAND | "Drip test. Sixty seconds. Nobody talks. Not you, not me, not the plumbing." |
| insp_s3_03 | JULES *(before the fix, to the drip)* | "It only says 'plink.' Delphi had better customer service." *(spec)* |

*(Sixty seconds of a quiet kitchenette; room tone only. A tiny joke at the end if it passes.)*

**Pass:**
- HOLLAND: "The Oracle said 'plink' for nine years. Now she says nothing. That's the best prophecy this house ever gave." *(spec)*
- HOLLAND *(a rare, tiny smile)*: "That's... that's a good plug. I'd have used the same one."
- HOLLAND: "Water runs. Bucket's gone. The kitchenette is a kitchenette again. Respect."
- JULES: "Is that approval?" / HOLLAND: "It's a *pass.* Don't push it."

**Pass with a Note:** HOLLAND: "Pass. Note: the {room} still has a... *mood* around the baseboard. Wipe it. It's not water. It's pride."

**Not Yet:**
- HOLLAND: "I heard a plink. The plink is the sound of a hero's 20 dollars leaving." *(spec)*
- HOLLAND: "The drip is back. It's *persistent.* I respect that. I'm failing you anyway."
- HOLLAND: "Bucket's still there. A bucket is a sign. The sign says 'not done.'"
- *To-do template:* "Left to do: {plug the kitchenette leak} · {bucket out} · {check the shower line}."

**Gold Star:** HOLLAND: "Seventy plus. That's a gold star. Don't tell the guys I gave you a gold star."

**Examine:** Bath: "A working shower. A pipe that has nothing to say. Both are miracles." / Kitchenette: "A sink. A drip that used to be famous."

---

## Stage 4: The Chapter Room. Inspector: **RA Dana Ferris** [NEW name] (a housing RA who arrives with the Section 06.3 notice)

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s4_01 | DANA | *(clipboard, lanyard, the face of someone who read the handbook twice)* "I'm here about the chapter. The *charter.* Same word. Different forms." |
| insp_s4_02 | DANA | "A chapter needs a charter, three members and a mascot, by the handbook. I'm told you have all three." |
| insp_s4_03 | JULES | "Technically." |
| insp_s4_04 | DANA | "Technically is the only way I check things." |

**The mascot beat (spec):**
- DANA: "A chapter needs a charter, three members and a mascot, by the handbook. Yours is a plaster Zeus in a traffic cone." *(spec)*
- DANA *(second beat)*: "Honestly, it's the most Greek thing this house has ever done, and this is a Greek house." *(spec)*
- JULES: "Nobody remembers voting for the cone." *(spec)*
- DANA: "It passed unanimously. By default. Which is how most things pass."

**Pass:**
- DANA *(stamp)*: "Welcome to the chapter. Please don't use the word 'Olympus' on any official form." *(spec)*
- DANA: "Signed. Stamped. Filed. Somewhere a tiny clerk is crying with joy."
- DANA: "Pass. The charter's good. The cone's... authentic."
- DANA: "One more thing. The handbook doesn't say anything about 'gods in traffic cones.' I'm going to pretend that's an oversight."

**Pass with a Note:** DANA: "Pass. Note: {room} still has a trace of the 2011 pizza era. Handbook, page nine: 'visible evidence of past parties is a fire hazard.'"

**Not Yet:**
- DANA: "I can't sign a charter with two members. It's a *duet.*"
- DANA: "The chapter room still has a shelf of unlabeled boxes. I can't certify *boxes.*"
- DANA: "No mascot, no charter. That's not the rule. That's the *vibe.* Fix the vibe."
- *To-do template:* "Left to do: {third member (Ski? Amari? Holland?)} · {clear the shelf} · {place the mascot}."

**Gold Star:** DANA: "Seventy plus in the chapter room. That's a gold star. I'm not allowed to give those. This one's unofficial."

**Examine:** "The chapter room. A map table. A cone with a god in it. A feeling of having joined something." / Mascot: "Zeus, in a traffic cone, looking down on the room with the calm of a god who has no say."

---

## Stage 5: Hush the Revelers. Inspector: **Trey Halvorsen** [NEW name], house president (stopwatch app)

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s5_01 | TREY | *(opening an app that makes a very loud ticking noise)* "Okay. Thump Test. I'm going to make some noise upstairs. Don't be scared." |
| insp_s5_02 | TREY | "Quiet hours are from 4:00 to 4:05 a.m. That's legally a quiet hour. In Sparta." *(spec)* |
| insp_s5_03 | JULES | "Four minutes and some change. Great." *(spec)* |

*(A bass thump from upstairs. Count of 3 seconds. A tiny jar rattles on a shelf.)*

**Pass:**
- TREY: "The Thump Test says you can sleep through a chariot race. Impressive." *(spec)*
- TREY: "Silent! I can't hear *me.* That's the first time since 2019."
- TREY: "Okay, I'll say it: you've made the quietest room in a very loud house. I'm kind of jealous."
- JULES: "Does that mean you'll lower the bass?" / TREY: "...It means I'll *think about it.*"

**Pass with a Note:** TREY: "Pass! One note: the {room} gets a little 'rumble' on the left. Hang a blanket. It's a life hack."

**Not Yet:**
- TREY: "The sound of my house is at the level of a small, friendly volcano. Add foam." *(spec)*
- TREY: "I felt that in my *molars.* Your bed is still in the splash zone."
- TREY: "Okay, that was too loud. For a *normal* person. For me it was a *lullaby.*"
- *To-do template:* "Left to do: {hang foam over the bed} · {lay the rug} · {the quiet-hours deal with Trey}."

**Gold Star:** TREY: "Seventy plus. Gold star. Don't tell anyone I like quiet. It's bad for my brand."

**Examine:** Bedroom: "The party is upstairs. You can hardly tell. A foam wall, a rug, a very small silence."

---

## Stage 6: The Coal Chute Gate. Inspector: **RA Dana Ferris** (fire-exit rule)

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s6_01 | DANA | "I'm here about the exit. The fire-exit rule is the only rule I'll die on." |
| insp_s6_02 | DANA | "The gate must open *from the inside.* I'll wait." |
| insp_s6_03 | JULES | *(stuck halfway in the chute on a test climb)* "This is a tactical pause." |
| insp_s6_04 | SKI | "This is a tactical pause." *(spec; Ski says it too, a beat after)* |

**Pass:**
- DANA: "Every legend of a labyrinth starts with a door that only opens one way. Yours opens both ways. Boring. Approved." *(spec)*
- JULES: "Boring is the goal." *(spec)*
- DANA: "I stand corrected. I'm also standing in a coal chute. This is the strangest inspection of my career."
- DANA: "The gate opens. The gate closes. The gate has a *latch.* You've made a door. Congratulations."

**Pass with a Note:** DANA: "Pass. Note: the paint. You picked 'bruise.' It's a color. It's not a *good* color."

**Not Yet:**
- DANA: "The door must open from the inside. I'll say it again, softly: the door must open from the inside."
- DANA: "I pushed. It didn't. A door that doesn't open is a wall with ambitions."
- *To-do template:* "Left to do: {hinge the gate so it opens inward} · {check the latch from inside} · {paint (optional)}."

**Gold Star:** DANA: "Seventy plus. Gold star. Technically a *fire-exit* gold star. They exist."

**Examine:** Chute gate: "A door that opens both ways. The most reassuring thing in the basement." / Side yard: "A gate. A path. A way out. All three feel new."

---

## Stage 7: The Armory (act 2; outline). Inspector: **Fire Marshal Beatrix Pell** [NEW name] (with Dana)

*(Written for "the hall"; swap in "armory" or "planetarium" when Issac decides.)*

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s7_01 | PELL | "I'm the Fire Marshal. I'm here because someone said 'club' and 'hall' in the same sentence." |
| insp_s7_02 | DANA | "I'm here to make sure she's nice to you." |
| insp_s7_03 | PELL | "I'm *always* nice. I'm also *thorough.*" |

**Mara (paperwork helper; both takes; neutral on C17):**
- Take A: MARA: "I did the forms. Four of them. Don't ask me which."
- Take B: MARA: "The forms are filed. Nothing's missing. Ask me if you want to check."

**The sign-up gag (spec):**
- PELL: "'Jousting (with mops).' It fills in four minutes. Is that a real sport?" *(spec)*
- DANA: "It is now." *(spec)*
- JULES: "It was supposed to be a joke." *(spec)*
- PELL: "The best sports are." *(spec)*

**Pass:**
- PELL: "Lease signed. Site live. The hall is cleared. Exits are exits. This is, annoyingly, in order."
- PELL: "Pass. I'd like it on record that I've never given a pass for a mop-jousting league. It's a first. It feels fine."
- DANA *(to Pell)*: "You said that about the cone."
- PELL: "I did. The cone was a good cone."

**Not Yet:**
- PELL: "The exit's blocked by what I believe is a 'throne.' A throne is not an exit."
- PELL: "No sign for the extinguisher. I'm not a monster. It's just the rule."
- *To-do template:* "Left to do: {clear the exit} · {extinguisher sign} · {a lease with all the signatures}."

**Gold Star:** PELL: "Seventy plus. Gold star. I don't. But I do."

**Examine:** Hall: "A big room with a sign that says 'JOUSTING (WITH MOPS)'. A line of mops, each with a name tag." *(armory)* / "A big dome with a ceiling that has been told it's a night sky." *(planetarium swap)*

---

## Stage 8: The Hearing. The panel: **Panel chair** (unnamed) and two members

**The scene:** a small housing panel asks three questions: **Is it clean? Is it quiet? Can everyone get out?** Jules presents only the cards he collected: **Quiet Hours Log** (Stage 5), **The Water Receipt** (Stage 3), **The Exit Photo** (Stage 6), **The Before-and-After Photo** (Stage 1). Win 2 of 3 passes. **Never a game over** (the panel gives a week and a second try). **Hooks for file 13:** if Peyton's Hearing spec changes the mechanic, only the "present" and "score" lines change.

**Start:**
| id | speaker | line |
|---|---|---|
| insp_s8_01 | CHAIR | "Thank you all for coming. This panel is here to decide whether this basement may continue to exist." |
| insp_s8_02 | CHAIR | "Please be brief. We have another hearing about a broken vending machine." |
| insp_s8_03 | JULES | "That sounds important." |
| insp_s8_04 | CHAIR | "It is. It has a peanut allergy angle." |
| insp_s8_05 | CHAIR | "Three questions. Please show your evidence." |

**Question 1: Is it clean?**
- CHAIR: "Is it clean?"
- *(right card: Before-and-After Photo)* CHAIR: "Oh. Oh my. That's the same room?" / JULES: "Same room." / CHAIR: "...Clean. Noted."
- *(wrong or no card)* CHAIR: "That's... evidence of something. Not of *clean.* Try again."

**Question 2: Is it quiet?**
- CHAIR: "Is it quiet?"
- *(right card: Quiet Hours Log)* CHAIR: "A thump. Of three. After the foam. Fascinating." *(He scribbles.)*
- *(wrong or no card)* CHAIR: "That doesn't tell us about the noise. We would like to hear about the noise."

**Question 3: Can everyone get out?**
- CHAIR: "Please show us your fire plan." *(spec)*
- JULES *(points at the bedroom egress window)*: "Up and out. Like Icarus, minus the ending." *(spec)*
- CHAIR: "...That was, technically, a plan." *(spec)*
- *(right card: Exit Photo)* CHAIR: "A door that opens from the inside. In a basement. That's... *very* good."
- *(wrong or no card)* CHAIR: "We would like a plan. A window is a plan, but it is not *a plan.*"

**Results:**
- *Win (2 or 3 of 3):* CHAIR: "The panel approves. You may continue to have a basement. Please keep the cone."
- *Win (3 of 3):* CHAIR: "Unanimous. It's a record. The last unanimous vote was about a tree."
- *Not Yet (0 or 1 of 3):* CHAIR: "The panel would like you to try again in a week. Please bring... more evidence. And possibly a cake."
- Jules reply (any): JULES: "A week. Got it."

**Optional cameo (8-cameo; only if Issac wants it):** the dean with the toupée sits at the end of the table and says one line: DEAN: "I'm here as an observer." *(his toupée lifts at the second question)*. If used, add a note that this is the same placeholder dean from file 04 and file 13.

**Examine (after Pass):** "A certificate on the wall. It is framed in a cardboard frame. It says: 'APPROVED (PROBATIONARY).'"

---

## Outcome ledger (all stages)

| result | flags and state | what the player gets |
|---|---|---|
| Pass | stage closed, unlocks, Handiness XP | the helper's pass line, a toast |
| Pass with a Note | same, plus a named touch-up | one room named, next stage opens |
| Not Yet | none lost | a 1 to 3 item to-do list, free retry |
| Gold Star (all rooms 70+) | +1 favor | one extra line |
| Covered-wire fail (Stage 2) | task reopens once | a joke; no lasting penalty |
| Stage 8 win (2 of 3) | probation, armory opens | a framed certificate |

## What this teaches the player
- **Look before you cover.** Inspectors want to see the work.
- **Boring is the goal.** A working door beats a cool door.
- **A fail is a list.** Never a punishment.
