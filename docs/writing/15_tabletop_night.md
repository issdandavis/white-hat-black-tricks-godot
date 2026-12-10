# 15 · Tabletop Night at the Arcade

> **Status: complete draft (Dec 5, 2026), by New Bot 1 (writing lane).** A full playable scene in the section-P format: beat map, dialogue with choice branches, outcomes, a transition and an outcome ledger. For Issac to review. Nothing here is in the build. No engine or `tools/campusos/` file was touched. Every invention is **[NEW, needs Issac OK]**. Issac (t207u, t208u): make lots, trim later. **C17 and C09 stay open:** no villain appears (no named villain, no book character), and Mara is optional with **both takes** written. **Bryce is not used.** Fun first; one quiet beat, no joke on top (darkness guide).

**Hook used:** H1 (file 07, Issac's Everweave habit of playing the game *with* friends) and seed S3 (file 10). It builds on Theo\*'s landing topic in file 01 F ("What would you like to do?") and Pip's baguette gag in file 09 F. Source flavor from the campaign (`source/everweave_izack_campaign.txt`): a solo-RPG with an over-planning player, "Magic is conversation, not command," a sand-and-water servant, and the habit of naming things carefully. **No book spoilers.** The campaign supplies the *spirit* (a player who asks "am I doing this right"), and the game's table gets the jokes.

**The whole scene in one line:** a Thursday at the arcade's back table; Theo\* DMs a short silly quest where the couch will not climb stairs, a laundromat dragon owns a dryer and a bus is also a ship. The best question in his game is the one he asked on the landing, *"What would you like to do?"*

---

## Open questions and conflicts (read first)

1. **Does Pip\* sit at the table?** Yes if `railing=="punch_up"` or the redemption beat has happened (file 03 P). If `railing=="pile_on"` and no redemption, Pip\* is *not* at Jules's table; Pip's seat is empty, and Theo\* says one quiet line (P2). Tanner\* is never invited.
2. **Is Rafa\* at the table?** Optional. Rafa\* treats the quest like a crossword. If Issac wants a smaller cast, delete Rafa; the scene still works with Theo, Jules and Pip.
3. **Where?** The arcade's back table, **"The Pixel Pit" [NEW name]**. The claw machine still owes Theo\* nine dollars (file 10 S3). The student union lounge is a fallback.
4. **Real dice?** The scene uses a single d6 for the whole night, rolled by the game. **Fail-forward only:** a bad roll changes the story, never ends it. No game-over.
5. **C17 (Mara).** If Jules and Mara are at Tier 2+ she can spectate once (P9). Take A (Coach) and Take B (Keeper) are both written. Mara never plays; she never goes looking for Jules.
6. **Myth trivia.** The Sphinx gate uses three of the 12 trivia items in file 09 E6 (`t01`–`t12`). They are the same IDs, so the UI table in file 12 does not need duplicates.
7. **Is "Izack mentioned" okay?** One optional wink: Pip says "My professor is basically a wizard," no name. Delete if it feels like a book crossover.

## Cast and speaker tags

| tag | who | note |
|---|---|---|
| `THEO` | Theo\*, the DM | Deadpan, generous, wears a vest with 14 pockets. "Respect." |
| `JULES` | the player | Dry; honest in a pinch. |
| `PIP` | Pip\*, the knight-wannabe | Brings a baguette and a lot of sincerity. |
| `RAFA` | Rafa\* *(optional)* | Crossword type; asks for exact rules. |
| `MARA` | optional spectator, see P9 | **C17: both takes.** |
| (no Tanner\*, no villain) | | |

---

## P. THE PLAYABLE SCRIPT `[NEW, needs Issac OK]`

**When this plays:** Thursday evening, after Jules has met Theo\* on the landing (file 01 F) *or* heard the invite on a bench or in the laundromat (file 06). Lingerable. `[E]` leaves anytime; **Theo\* saves your sheet under a soda can** (flag `tabletop_saved`). One tabletop night per Thursday; the first sets `tabletop_night`.

### P0. Beat map

| # | Beat | Fires | Text | Flags and state |
|---|---|---|---|---|
| 1 | The invite and the arcade | first time | P1 | none |
| 2 | Who is at the table | every visit | P2 | seats set by `railing` |
| 3 | The character sheet | first time | P3 | `tabletop_class` |
| 4 | Scene 1: The Wandering Couch | every visit | P4 | roll 1 |
| 5 | Scene 2: The Sphinx of the Stairwell (myth trivia) | every visit | P5 | up to 3 trivia |
| 6 | Scene 3: The Laundromat Dragon | every visit | P6 | roll 2 |
| 7 | The quiet beat | once | P7 | none |
| 8 | Optional: Jules runs a scene | once | P8 | `tabletop_dm` |
| 9 | Mara drops by (optional) | tier-gated | P9 | rapport, no more |
| 10 | Closing and the claw machine | every visit | P10 | `tabletop_night` |
| T | Transition out | every visit | P11 | none |

### P1. Beat 1: The invite and the arcade

Outside: a neon sign with one dead letter: "PIXEL PIT ARC DE." The lit window shows a back table under a lamp. Inside, a claw machine with a laminated sign: "OUT OF ORDER (FOR THEO)."

| id | speaker | line |
|---|---|---|
| tn_01 | THEO | *(from the table, without looking up)* "Thursday. Dice are optional. Hope is mandatory." |
| tn_02 | THEO | "Sit anywhere. The chairs are all the same chair. It's a very long meeting." |
| tn_03 | JULES | "I've never played." |
| tn_04 | THEO | "Great. Nobody here plays correctly. It's the first rule." |

*Examine claw machine:* "It owes Theo nine dollars. Or maybe Theo owes it. The glass is smudged on the *inside*."
*Examine table:* A hand-drawn map, three weird dice, a soda can, a baguette in a paper sleeve. *(Pip is expected.)*

### P2. Beat 2: Who is at the table (by `railing`)

| state | who sits | line |
|---|---|---|
| `punch_up` or redeemed | Theo\*, Pip\*, (Rafa\*) | PIP: "I came! I brought my baguette. I mean, a baguette. Mine's the good one." |
| `walked_away` or `none` | Theo\*, Pip\*, (Rafa\*) | PIP: "Hi Jules! I'm... figuring it out." *(No hostility; he is just shy.)* |
| `pile_on` and no redemption | Theo\*, (Rafa\*); **Pip's seat is empty** | THEO: "That seat's for somebody who's not here yet. It's all right." *(Quiet. One beat. No lecture; Theo\* doesn't say who.)* |

*(Tanner\* is never at the table. If he is on screen at all, he is in the arcade's front looking at the claw machine. He does not approach.)*

| id | speaker | line |
|---|---|---|
| tn_10 | RAFA *(optional)* | "Does the dragon have a *constitution* score? I'd like to see it. For the record." |
| tn_11 | THEO | "It has a constitution *and* a lease. The lease is stronger." |

### P3. Beat 3: The character sheet (choose a class)

Prompt: `Theo slides a blank sheet across the table. "Pick a class. Or invent one. Be weird."`

| choice | `tabletop_class` | THEO | passive |
|---|---|---|---|
| **Knight** | `knight` | "Knight! Very good. You have armor and *opinions*." | +1 on *Brave* rolls |
| **Oracle** | `oracle` | "Oracle. You see things. Mostly, you see *exits*." | +1 on *Clever* rolls |
| **Bard** | `bard` | "Bard. Your weapon is awkward charisma." | +1 on *Talk* rolls |
| **Gremlin** *(free-text allowed)* | `gremlin` | "...A gremlin. Fine. You can fit in the dryer." | +1 on *Chaos* rolls |
| **"I don't know"** | `undecided` | "Then you sit at the table and find out. Same rules." | +1 on everything, until you decide |

*(The "I don't know" branch is the **best** choice, and the game never says so. It is the thesis in one line.)*

Name your character: free text, default "Sir Jules the Slightly Late."

| id | speaker | line |
|---|---|---|
| tn_20 | PIP | "I'm Sir Pip of the Baguette. It's a mini. It has a name. Don't laugh." |
| tn_21 | THEO | "Pip's baguette is a **legendary weapon** now. Respect." |
| tn_22 | RAFA *(optional)* | "I am... a wizard? With a spreadsheet. Don't judge me." |

### P4. Beat 4: Scene 1, The Wandering Couch (a roll, fail-forward)

THEO narrates (read as one block; skippable):
> "Our heroes stand at the foot of a tower of one thousand stairs. At its top: a very small apartment. At its foot: a *very large couch.*"

| id | speaker | line |
|---|---|---|
| tn_30 | THEO | "The couch cannot climb stairs. The couch knows this. The couch is *sad.* What would you like to do?" |

Choices (always the same prompt; Jules can type anything and Theo\* maps it to the nearest):
1. **"Push the couch."** (Brave roll)
2. **"Convince it to climb."** (Talk roll)
3. **"Find another way up."** (Clever roll)
4. **"I don't know."** (see below)

**Roll (d6 + class bonus).** Game rolls; on-screen: `d6: [n]`.

| roll | result (all moves the story forward) |
|---|---|
| 1–2 | "The couch does a small sideways hop and lands on *you.* It's very comfortable. You are now a rug. **(+Comedy.)** The party carries you up, laughing." *(No damage; they get a free "now what" turn.)* |
| 3–4 | "The couch makes it up *seven* stairs. Then it sits down. It has made a decision." |
| 5–6 | "The couch climbs all the stairs. It is *furious* with pride." |

**If "I don't know":** THEO: "Then you sit on the bottom stair and think about it. *(beat)* That was a good plan, actually. The couch sits next to you. You've both made a choice." *(Auto-success with a warm beat; a tiny nod to file 01's "sit, or wrestle".)*

PIP: "Can I be a knight? I have a baguette I can use as a mini." THEO: "You may *knight the couch.* Kneel." *(The couch is now Sir Davenport. Theo hands out a sticker.)*

### P5. Beat 5: Scene 2, The Sphinx of the Stairwell (myth trivia)

THEO *(drops into a grand voice, badly)*:
> "At the landing sits the Sphinx. She is eleven feet tall and also *a small cat.* She asks: answer three, and the way is open."

Pick three from file 09 E6 (random, no repeats within a night). Jules answers by choosing the right name (3 choices: the correct answer, the joke "party-gag" answer, and a plain wrong answer). Use the same `t01`–`t12` ids and the right/wrong lines already written. **Table reactions (new):**

| result | THEO | PIP | RAFA |
|---|---|---|---|
| right | "The Sphinx nods. She is *impressed* and also, honestly, a cat." | "Yes! Well done! I knew that, but you said it first!" | "Citation accepted." |
| wrong | "The Sphinx *tsks.* A small cat tsks. It's worse than you think." | "That's fine! I'd have said the same!" *(he would not)* | "The correct answer is the other one. I'm sorry. It *is.*" |
| 3 of 3 | "Perfect. The Sphinx *rolls over* and asks for a belly rub." | "Do... do I rub the cat?" | "Noted." |

**Reward:** 3/3 right → `tabletop_sphinx_friend` **[NEW]**, unlocks one line in P6. Anything less changes nothing.

### P6. Beat 6: Scene 3, The Laundromat Dragon (roll 2)

THEO:
> "At the top of the stairs: the Dragon of Spin Cycle. She owns a laundromat. It's a long story. It's a short dryer."

| id | speaker | line |
|---|---|---|
| tn_40 | THEO | "She's not mean. She's *behind on her rent.* What would you like to do?" |
| tn_41 | RAFA *(optional)* | "Is she a dragon or a landlord? Those are different stat blocks." |
| tn_42 | THEO | "*Yes.*" |

Choices:
1. **"Fight the dragon."** (Brave) *Result:* The dragon blinks. "...with *what.* I'm literally holding your quarter." On 1–2 she gently pins you with a warm dryer sheet. On 5–6 you do a dramatic bow and she nods *back.*
2. **"Talk to the dragon."** (Talk) *Result:* The dragon says she's lonely. "Nobody calls it 'a spin cycle' anymore. They call it 'wash cycle.' It's *demoralizing.*"
3. **"Offer to help with the rent."** (Clever) *Result:* She hands you a rag. You fold three towels. The dragon *cries a little.*
4. **"I don't know."** Auto-warm: THEO: "Then you sit on a washing machine with a dragon and watch the clothes. *(beat)* That's a real thing people do." *(No roll.)*

**3/3 Sphinx bonus:** THEO: "The Sphinx cat jumps on your shoulder and whispers the dragon's real name. It's **Dolores.**" *(Dolores is the dragon's name; the whole table loses it.)*

**Resolve (all branches):** the dragon returns the stolen quarter, the couch gets a place to sit in the apartment, and the bus is mentioned.

THEO: "And from the tower window, you see the bus. It is, for the record, also a ship. It's carrying nobody. It's carrying *everybody.* It's a very confusing bus." *(A gentle wink at file 04's last bus, nothing more; the bus is not a plot point here.)*

### P7. Beat 7: The quiet beat (once, no joke on top)

After the final roll, nobody speaks for a moment. The jukebox is off. Theo\* is stacking the dice into a small tower.

| id | speaker | line |
|---|---|---|
| tn_50 | THEO | "I started doing this because I didn't know anybody here. I figured, if I made a table, somebody would sit at it." |
| tn_51 | THEO | "That's the whole trick." |

*(No joke. Hold two seconds. Then PIP, if present: "...Can I come back next week?" THEO: "It's a table. It doesn't have a door.")* If Pip's seat is empty: nothing else is said. The empty seat is still there.

### P8. Beat 8: Optional, Jules runs a scene (once per save)

After P6, THEO: "Want to run one? You can be the DM for one scene. I'd be terrible at being a player. I'd ask *so* many questions."
- **Yes** → `tabletop_dm` **[NEW]**. Jules picks a mini-prompt: *"The vending machine has a secret,"* *"A pigeon files a complaint,"* or *"The dean is stuck in a revolving door."* Theo\* reacts in character: asks 3 clarifying questions, wins the scene immediately, is delighted. THEO: "You're a *natural.* This is bad news for me." (Reward: a title, **"Keeper of the Pit,"** shows on the sheet.)
- **No** → THEO: "Next time. The chair isn't going anywhere."

### P9. Beat 9: Mara drops by (optional; C17 both takes; Tier 2+ and not at work)

MARA stands at the arcade door, holds her coat, watches for a few seconds. She does not sit. **She never plays and never goes looking for Jules.** She says one line and leaves.

**Take A (Coach):**
| id | speaker | line |
|---|---|---|
| tn_60a | MARA | "A table of people being gloriously bad at math. You're welcome, you're welcome." |
| tn_61a | MARA | *(to Jules)* "Roll something that makes me proud. I'll know." |

**Take B (Keeper):**
| id | speaker | line |
|---|---|---|
| tn_60b | MARA | *(softly)* "Don't let me interrupt. I was just checking the table was all right." |
| tn_61b | MARA | "It's a good table. Somebody should keep it." |

If Jules has no hangout with Mara yet: she does not appear.

### P10. Beat 10: Closing and the claw machine

THEO: "That's the session. Good table. Good quest. Nobody *died,* which is the bar."

| id | speaker | line |
|---|---|---|
| tn_70 | THEO | "Next Thursday: *the Dryer That Roared.* Or something else. Ask me again." |
| tn_71 | PIP | "Can I carry the baguette home? I'll bring it back." |
| tn_72 | THEO | "It's a legendary weapon, Pip. Of course you can carry it." |

Jules can try the claw machine (a free action, the same every time): **Every try fails with a different excuse:** "Out of order (for Theo)." / "The claw gently declines." / "The prize is a fish. You were never going to win a fish." / "Theo holds up nine fingers." *(Toast: `Nine dollars. The machine is owed.`)*

Packing: the soda can goes on the sheet. Toast: `Tabletop night: the table remembers.` Sets `tabletop_night`.

**Rapport:** Theo\* and Pip\* each take one `qualify(kind)` tick per visit (once per Thursday). No new forced friendship.

### P11. Transition out

Outside, the sign flickers: "PIXEL PIT ARC DE." The street is quiet and warm.

- **Next steps:** the PC (file 05), the dorm (file 01 end), or the last bus. If `rode_last_bus` is not set and it's past 22:00, the last bus can be heard idling nearby.
- **Callback for next Thursday:** *The Dryer That Roared*, with Sir Davenport the couch and Dolores the dragon. Flags: `tabletop_night`, `tabletop_class`, `tabletop_sphinx_friend`, `tabletop_dm`.
- **Optional wink:** if Jules has `visited_izack`, he can tell Izack on the next visit and Izack answers: "Tell the DM the dice are listening." *(File 14 P7.)*

### P12. Outcome ledger

| action | flags and state | what the player gets | tone |
|---|---|---|---|
| Sit at the table | `tabletop_night`, rapport tick Theo\*, Pip\* | a warm Thursday | silly, welcoming |
| Pick a class | `tabletop_class` | a title and a +1 | Fable-funny |
| "I don't know" (any scene) | none (auto-warm) | the best beat of that scene | the thesis, lightly |
| Scene 1 | roll 1, fail-forward | a couch, a stair, a joke | comedy |
| Sphinx (3 of 3) | `tabletop_sphinx_friend` | the dragon's real name | trivia payoff |
| Dragon | roll 2 | the rent, the quarter, a ship that is also a bus | cozy |
| Quiet beat | none | Theo\*'s one honest line | no joke on top |
| Run a scene | `tabletop_dm` | "Keeper of the Pit" | delighted |
| Pip's seat empty (`pile_on`, no redemption) | none | a quiet empty chair | consequences, not costumes |
| Mara drops by | rapport only | one line, both takes | warm |
| Leave early | `tabletop_saved` | sheet under a soda can | safe |

### P13. What this scene teaches the player
- **It's okay not to know.** "I don't know" is a real move.
- **A table is a promise.** Somebody sits at it, and somebody keeps it.
- **Fail forward.** A bad roll is a better story.
- **The empty seat is real.** It tells you what the night cost, with no lecture.

---

## Sample lines for a line sheet (file 11 can pull from these)

| id | line |
|---|---|
| tn_02 | "Sit anywhere. The chairs are all the same chair. It's a very long meeting." |
| tn_21 | "Pip's baguette is a legendary weapon now. Respect." |
| tn_40 | "She's not mean. She's behind on her rent. What would you like to do?" |
| tn_51 | "That's the whole trick." |
