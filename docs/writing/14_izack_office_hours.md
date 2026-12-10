# 14 · Office Hours with Professor Izack Thorne

> **Status: complete draft (Dec 5, 2026), by New Bot 1 (writing lane).** A full playable scene in the same format as section P of files 01–06: beat map, dialogue with choice branches, outcomes, a transition and an outcome ledger. For Issac to review. Nothing here is in the build. No engine or `tools/campusos/` file was touched. Every invention is **[NEW, needs Issac OK]**. Issac (t207u, t208u): make lots, trim later. **C17 and C09 stay open:** Mara is not in this scene, and no villain appears. **Bryce is not used. *Witnessed* is themes only.** Fable-funny first, then the darkness guide (one quiet beat, no joke on top).

**Hooks used:** T1 (file 08) and its sample lines in file 04 section H / file 10 seed S1. **Who he is:** the lore bible's "Izack Thorne," **decided to be the same Izack** as Issac's Everweave campaign and the book (Issac, t205u). **The "ordinary human namesake" option is closed** (Peyton's canon check, Dec 5; Issac confirmed): he is the same elven warlock with dimensional storage magic. This scene shows that lightly and warmly: a mug from a sleeve, chalk from nowhere, a shelf longer than its wall, and never explains it. What stays open (index Q16) is only how much to show.

**Sources for his voice** (all in `docs/writing/source/`; read for tone, nothing quoted wholesale): the campaign's Izack is a curious over-planner who asks "am I playing this game correctly" (p17), treats magic as conversation not command (p106, p108), jokes under pressure (p110), and names things carefully. The book's Izack smells of honeyed mint and pipe smoke, mourns chalk, makes terrible calibration jokes, and is warm and a little tired (Ch.29). **The wink is present, the book is not spoiled:** no Kael, no seventh-silence reveal, no "bound into the system," nothing a reader would need to have read. If you haven't read the book, every wink is just a quirk.

**Voice rules for Izack (for writers and MELON's line sheet):**
1. **Fable-funny.** Dry, a little pleased with his own jokes, never mean.
2. **Warm.** He asks before he explains. He never talks down to a student.
3. **A little uncanny, lightly, with warm storage magic.** The room is a touch bigger inside than the hall outside. Things come out of his sleeves and pockets that cannot possibly fit: a mug, a stick of chalk, a spare chair cushion. He never says "magic" and never shows off. The clock ticks very slightly faster than a heartbeat. He sometimes finishes a thought you haven't said yet. Use **two** of these per visit at most, and never as a scare.
4. **Plain answers first.** He gives the real answer, then the tangent. The tangent is the fun.
5. **He never follows.** He doesn't walk Jules out, doesn't text, doesn't appear in the hall. The door stays open and that is all.

---

## Open questions and conflicts (read first)

1. **Is he the Architect with a wink, or an ordinary emeritus?** (Q16.) **Peyton's canon check (Dec 5, 4:38 AM, `docs/research/writing_drafts_canon_check.md`) says identity is settled: the same Izack, an elven warlock with dimensional storage magic, so "ordinary human namesake" should be closed.** This draft now shows the storage magic lightly and warmly (a mug from a sleeve, chalk from nowhere, a shelf that is longer than it should be) and never explains it. A player who hasn't read the book just sees a quirky teacher with a very deep cardigan. Peyton's note is a recommendation until Issac says so.
2. **Where is his office?** This draft puts it on the second floor of the Student Union hall ("the room with the door that is always open"). The lore bible says "a photo in a campus hall." If Issac prefers a library or Learning Commons corner, only the arrival lines change.
3. **Is he named "Professor Izack Thorne" on campus?** The lore bible says "Izack Thorne." The design doc has an unnamed PROFESSOR (file 04). This draft names him on the door and in speaker tags.
4. **Lab retries.** File 05 says "office hours tomorrow at 14:00 reset one retry." This scene is where that happens. The nameplate says "whenever the door is open." Gamer Grok decides if the reset is real. Flagged **[NEW, engine ask]**.
5. **The mugs (T1).** Five mismatched mugs, one with no name. It is a quiet beat only. It is **not** a hidden plot about a missing person. Keep it a mug.
6. **Fizzlecress.** The book's pipe herb becomes a tea he calls "a mint of some kind." It is a wink for Issac. A player sees tea.

## Cast and speaker tags

| tag | who | note |
|---|---|---|
| `IZACK` | Professor Izack Thorne, emeritus | Tall, a bit stooped, kind tired eyes, chalk on a cardigan elbow. Never in a hurry, always slightly late. |
| `JULES` | the player | Dry, quick, a little cocky, honest when it counts. |
| `STUDENT*` | a passing student at the door (optional ambient) | Placeholder. Carries a mug, says one line, leaves. |

Nobody else is in the room. **Mara and Theo\* do not appear.** If Mara's schedule happens to put her in the hall, she walks past; she does not come in.

---

## P. THE PLAYABLE SCRIPT `[NEW, needs Issac OK]`

**When this plays:** any day Jules has started the lab (file 05) or been assigned the essay (file 04). **Fires:** every visit; most branches once. A visit is lingerable and `[E]` leaves at any time. **Rapport** ticks once per shift, same as hangouts.

### P0. Beat map

| # | Beat | Fires | Text | Flags and state |
|---|---|---|---|---|
| 1 | The hall and the door | every visit | P1 | none |
| 2 | Arrival (varies by context) | every visit | P2 | `visited_izack` set at the first line |
| 3 | The tea offer | once per visit | P3 | `izack_tea` **[NEW]** |
| 4 | The topic menu | until Jules leaves | P4 | see each topic |
| 5 | The quiet beat (the mug) | once, first visit | P5 | `izack_mug` **[NEW]** |
| 5b | Storage-magic touches (sleeve mug, chalk from nowhere, Topic 6) | as chosen | P3, P4 | none |
| 6 | Leaving | every visit | P6 | rapport tick |
| T | Transition out | every visit | P7 | none |

### P1. Beat 1: The hall and the door

Staging: a second-floor hall, old radiators, a corkboard of flyers. **The "Seventh Silence" flyer (file 04 P2f) is here if Jules hasn't attended** (see P7). One door at the end stands open with a rubber wedge shaped like a small brass owl. A paper sign on the door:

> PROF. I. THORNE · EMERITUS
> OFFICE HOURS: WHENEVER THE DOOR IS OPEN
> (IT'S OPEN)

*Examine door:* The hinge squeals once, a high thin note, then settles. Underneath the sign someone has stuck a smaller sign: "Hinge is fine. It likes the attention."

| id | speaker | line |
|---|---|---|
| ioh_01 | STUDENT\* *(optional; leaving as Jules arrives, carrying a mug)* | "Don't let him make you tea. It's good tea. That's the danger." |
| ioh_02 | JULES *(if he stands outside)* | *(knocks on the open door anyway)* |

### P2. Beat 2: Arrival (pick by context; first match wins)

The room is cluttered and warm. A chalkboard with one half-erased line. Books on every flat surface, including the radiator. A kettle that is already steaming. The window shows the quad from slightly too high for a second floor. *(Uncanny touch 1; do not mention it.)* IZACK is at a desk, writing in the margin of something by hand.

| context | id | speaker | line |
|---|---|---|---|
| first visit | ioh_10 | IZACK | *(looks up at the second knock, not the first)* "Door's open. It's always open. The hinge is the only thing in this building that needs calibrating, and I've given up." |
| first visit | ioh_11 | IZACK | "Sit. Mind the chalk. The chalk minds you." |
| first visit | ioh_12 | JULES | "I'm Jules. I... have a lab. And an essay." |
| first visit | ioh_13 | IZACK | "Of course you do. It's that time of the term." *(beat)* "Sit anyway. The lab will still be there. It's an unusually loyal lab." |
| return, lab not started | ioh_14 | IZACK | "Back again! Good. People either come back or they don't, and the ones who do get better tea." |
| return, lab failed with 0 retries | ioh_15 | IZACK | *(already pouring a second cup)* "Out of tries, hm? Sit. The grader is a very literal creature. We'll be literal back." |
| return, lab passed | ioh_16 | IZACK | "You got the green. Good. Now we find out whether it was the *right* green." |
| return, essay in progress | ioh_17 | IZACK | "How's the bus? I hear it's both empty and full. Schrödinger's route." |
| return, after the hearing (Strong) | ioh_18 | IZACK | "I heard the bus runs. Somebody told me. Several people told me. In shifts." *(smiles)* "Sit. You've earned a mug." |
| return, after the hearing (Weak or Partial) | ioh_19 | IZACK | "Not today's answer, perhaps. Sit. Tomorrow's answer is usually a better answer." |

**Lore note (for Issac only; no game text):** the first line is a nod to his campaign self, who asks "am I playing this correctly." Here he is the one who is not in a hurry to tell Jules he is.

### P3. Beat 3: The tea offer

| id | speaker | line |
|---|---|---|
| ioh_20 | IZACK | *(reaches into his left sleeve, which is not deep enough, and brings out a mug with a chip in the rim)* "Tea? It's a mint of some kind. The label has been wrong since the Tuesday I bought it." |

Prompt: `Izack is holding out a mug.`
1. **Take it** → `izack_tea = true`. IZACK: "Good. Don't ask where it grows." *(beat)* "It smells like dessert. That's all it's ever promised." Toast: `Mug acquired. It is warm. It is, honestly, excellent.`
2. **Politely decline** ("I'm good, thanks.") → IZACK: "Fair. The offer stays open, like the door. It's a whole philosophy." No penalty.
3. **Ask what's in it** → IZACK: "Mint. Honey. Something that smells like a pipe somebody wasn't allowed to light indoors." *(he taps a drawer; a pipe is visible, unlit, in a small cloth sack)* "I keep one for the nostalgia. It does not smoke. It *remembers.*" *(Wink only; nothing is explained.)* Then back to choices 1 or 2.

### P4. Beat 4: The topic menu (four slots; used topics drop off)

Prompt: `Office hours. Nobody's timing you.`

**Topic 1: "About the lab"** (always available)

| id | speaker | line |
|---|---|---|
| ioh_30 | JULES | "I'm stuck on the last-bus lab." |
| ioh_31 | IZACK | "Mm. Don't tell me what the program does. Tell me what it's *for*." |
| ioh_32 | JULES | "It's supposed to find out whether the bus really runs empty." |
| ioh_33 | IZACK | "Good. Then everything in it is a way of asking: *who got counted, and who got skipped?*" |

Then a sub-choice:
- `Show him the error` → IZACK reads it aloud like poetry: "'Division by zero.' A beautiful sentence. It means: you asked a question of nothing." *(He helps by asking questions, never by typing. He does not give the finished function.)* One tiered nudge from file 09 G2 is allowed here, in his voice: "Which rows does the dean's number use? And which ones is the machine blind on?" **No solution code.**
- `Ask for a retry` *(only if retries are 0)* → IZACK: "Office hours reset one try. That's a rule I made in a good mood. Go. Be curious at it." **[NEW, engine ask]** Reset one retry once per day. Toast: `One retry returned. Go be curious at it.`
- `Never mind` → IZACK: "Also a fine answer."

**Topic 2: "About the essay"** (available if the essay is assigned)

| id | speaker | line |
|---|---|---|
| ioh_40 | IZACK | "Tell me what you have. Not what you think. What you *have*." |

Jules gets a short evidence echo based on flags (use up to two; this is not a gate and sets no evidence):

| flag | IZACK says |
|---|---|
| `lab_passed` | "You have a number. Good. A number is a starting point, not a verdict." |
| `interviewed_gus` | "A clipboard. Twenty-two years of tally marks. You asked to see it. That's rarer than the clipboard." |
| `quoted_mara` | "Someone said you could use their words. Don't spend that lightly." |
| `heard_bus_detail` or `rode_last_bus` | "You rode it. Good. A route isn't a spreadsheet. It's a place people sit." |
| none | "That's all right. Everyone starts with opinions and a hunch. The trick is turning the hunch into a person you can name." |

Then the line that does the work: IZACK: "Everything in your count is something that *happened*. Where's the thing that stopped?" *(If `heard_lecture` is set he nods; he doesn't repeat the lecture.)* Sets `visited_izack` (already set at arrival). Not an evidence flag.

If `named_riders` is true: IZACK *(quietly, no joke)*: "Did the nurses say you could put their shifts on a page?" *(beat)* "It's all right to find out you should have asked. It's better to find out before the hearing." **No lecture. One sentence. The scene moves on.**

**Topic 3: "What's with the chalk?"** (a harmless wink)

| id | speaker | line |
|---|---|---|
| ioh_50 | JULES | "There's chalk on everything. Even the kettle." |
| ioh_51 | IZACK | "I once spent a whole week patting my pockets for chalk. Chalk means I can write an equation. An equation means the world is still something I can think about." |
| ioh_52 | IZACK | "I've found since that a good piece of chalk is a small act of faith." |
| ioh_53 | JULES | "That's a lot of faith for a stick." |
| ioh_54 | IZACK | "It's a very good stick." *(He reaches behind Jules's ear and produces a fresh stick of chalk, and offers it. Jules gets a small item: `Chalk (one stick, very good)`. Cosmetic; it can be used on any wall in the hall.)* |

**Topic 4: "Am I doing this right?"** (always available; the warm one)

| id | speaker | line |
|---|---|---|
| ioh_60 | JULES | *(a beat)* "Am I... playing this right? College. All of it." |
| ioh_61 | IZACK | "Ha. No one is. That's the secret. Everyone is making it up with a straight face and a decent mug." |
| ioh_62 | IZACK | "The question isn't 'am I allowed to stay here forever.' It's 'what would I like to do next?' Then you do a small version of that." |
| ioh_63 | JULES | "That's it?" |
| ioh_64 | IZACK | "That's it. The tragedy is how often it works." |

*(This echoes Theo\*'s "What would you like to do?" on the landing (file 01 and file 15) on purpose. Two people who never met say the same thing. It is the game's thesis said lightly.)*

**Topic 5, unlocked after Topic 1 and Topic 2: "How do you know all this?"** (the uncanny)

| id | speaker | line |
|---|---|---|
| ioh_70 | JULES | "How do you know about the bus?" |
| ioh_71 | IZACK | "I get the Union's mail. It's a small campus, and people leave things on my desk." *(he gestures at a stack; it is visibly mostly flyers)* |
| ioh_72 | JULES | "That's not an answer." |
| ioh_73 | IZACK | *(smiling, not unkind)* "It's an answer shaped like one. Take it with the tea." |
| ioh_74 | *(the clock on the wall ticks, very slightly faster than a heartbeat)* | *(Uncanny touch 2. No line. Do not explain.)* |

**Topic 6, unlocked after Tea: "Where did the mug come from?"** (the storage magic; light)

| id | speaker | line |
|---|---|---|
| ioh_75 | JULES | "Where did that mug come from? Your sleeve isn't that deep." |
| ioh_76 | IZACK | "Storage. A small pocket with large opinions about space." |
| ioh_77 | IZACK | "Everything I own is *somewhere.* The art is knowing where, and being on speaking terms with it." |
| ioh_78 | JULES | "Is that... a spell?" |
| ioh_79 | IZACK | "It's tidiness with ambitions." *(He pats the sleeve. Something inside it rattles politely.)* |

**Topic: "Just sit."** Closes the menu and starts the idle loop (P5). Pressing `[E]` near the desk reopens it.

### P5. Beat 5: The quiet beat (once, first visit only; no music, no joke on top)

If Jules has the tea or just sits for 20 seconds, his eye falls on the shelf. Five mismatched mugs sit in a row. Four have names on them in a small, careful hand. One does not.

*Examine shelf:* Five mismatched mugs. Four are labeled. The fifth has been washed and dried and turned upright, and it is empty. *(The shelf is a little longer than the wall it is on. Nobody mentions it.)*

| id | speaker | line |
|---|---|---|
| ioh_80 | IZACK *(he notices, and says it simply)* | "That one's waiting for somebody." |

*(Nothing follows. Room tone only. Two seconds. Then the kettle clicks, and life goes on.)* If Jules asks, there is no answer: IZACK: "Someday. It's a long shelf." **Keep it a mug. It is not a plot about a person.** Sets `izack_mug`.

**Idle loop** (one line every 40–60 seconds while Jules sits; no repeats; neutral on C17, no Mara):
- IZACK: "I used to try to hold too many things at once. I called it calibration. It was mostly pride."
- IZACK: "A function that is correct and a world that is wrong. The function is answering the wrong question."
- IZACK: *(to the kettle)* "Not yet. Patience is a mineral, you know."
- IZACK: "Do you know the oldest bug? It's 'I assumed.'"
- IZACK: "Magic is conversation, not command. I once said that to a student. She wrote it on her hand. It washed off. It stayed."
- IZACK: "If you want to know what a thing is for, ask the person who has to carry it."
- IZACK: "Counting people is easy. Counting them *back in* is the work."
- IZACK: "I was a terrible planner once. I made a three-hour list for a beach."
- IZACK *(rare; after 3 minutes)*: "There's a raven I know who would tell you to go eat lunch. She'd be right."

### P6. Beat 6: Leaving

`[E]` gets up. Exit line by how long Jules sat (real minutes):

| sat for | line |
|---|---|
| under 1 min | IZACK: "A brief visit. The door remembers." |
| 1–5 min | IZACK: "Come back whenever it's open. It always is. That's the one joke I'm sure of." |
| 5–15 min | IZACK: "Good sit. Bring a question next time, or a better excuse." |
| 15 min or more | IZACK: *(without looking up)* "...Hm? Oh. Take the rest of your tea. Rinse the mug. I mean it." |

Toast: `Office hours: Professor Thorne remembers you sat.` **ALT:** `The door is open. It stays open.`

**Rapport:** one `qualify(Izack, kind)` tick per shift, independent of topics. No boundary or withdrawal logic needed: he never gets mad.

### P7. Transition out

The hall again. The door is still open. No one follows.

- **Lab:** if Jules is stuck, he can go straight to the PC (file 05). If a retry was returned, the PC shows `Lab 1: 1 try left.`
- **Essay:** file 04. `visited_izack` is set and may flavor the hearing (the professor there can skip the preamble).
- **Lecture:** if `heard_lecture` is not set and the flyer is on the corkboard, Izack can mention it once as he sees Jules out: IZACK: "There's a talk on Thursday. Free tea. The chairs are not load-bearing. Don't sit on the ones that aren't." (See file 04 P2f and file 10 seed S2.)
- **Tabletop:** if Theo\* has advertised it (file 01, file 06), Izack can say once, if Jules mentions Thursday: IZACK: "Ah. The arcade table. A very good table. Tell the DM the dice are listening." *(File 15.)*

### P8. Outcome ledger

| action | flags and state | what the player gets | tone |
|---|---|---|---|
| Walk in and sit | `visited_izack`, rapport tick | warm talk, no pressure | Fable-funny, a little uncanny |
| Take the tea | `izack_tea` | a harmless wink; a toast | warm |
| About the lab | none; **maybe a retry returned** if retries = 0 **[NEW, engine ask]** | one in-voice nudge, never solution code | honest, kind |
| About the essay | none (not evidence) | an echo of the evidence he has, one thought on "what stopped" | quiet pointer |
| `named_riders` is true | none | one sentence: "Did the nurses say you could?" | quiet beat, no joke |
| Chalk | `chalk_stick` item (cosmetic) **[NEW]** | a wink and a small item | funny |
| "Where did the mug come from?" | none | the storage-magic wink, never explained | warm, uncanny-light |
| "Am I doing this right?" | none | the scene's thesis, lightly | warm |
| "How do you know all this?" | none | an uncanny non-answer | a little eerie, not scary |
| First-visit mug | `izack_mug` | one quiet beat | no joke on top |
| Leave early or late | rapport tick (once per shift) | an exit line by sit length | warm |

### P9. What this scene teaches the player
- **Ask what it's for.** The question is more useful than the answer.
- **Nobody is playing it right.** That's the relief.
- **Help is a question, not a function.** Hints explain why and never give the finished code.
- **An open door is a promise.** It is never a trap.

---

## Sample lines for a line sheet (file 11 will pull from these)

| id | line |
|---|---|
| ioh_10 | "Door's open. It's always open. The hinge is the only thing in this building that needs calibrating, and I've given up." |
| ioh_31 | "Don't tell me what the program does. Tell me what it's *for*." |
| ioh_62 | "The question isn't 'am I allowed to stay here forever.' It's 'what would I like to do next?'" |
| ioh_80 | "That one's waiting for somebody." |
