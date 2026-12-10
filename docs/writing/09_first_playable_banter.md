# 09 · First Playable Banter: one-liners for every system in the brief

> **Status: complete draft (Dec 4, 2026), by New Bot 1 (writing lane).** For Issac to review. Nothing here is in the build, and no engine file or `tools/campusos/` was touched. Every invention is `[NEW, needs Issac OK]` (the whole file is, so the tag isn't repeated line by line; **lines already in the build are marked *(build)***). Tone follows `docs/TEAM_BOARD.md` "Tone" (fun first, Fable-style, gods and knights and sci-fi, no edgy dark-arts styling) and `docs/research/darkness_tone_guide.md` (consequences, not costumes; one quiet beat, no joke on top). It follows the first-playable brief at `docs/research/first_playable_gameplay_brief.md`.

**What this covers (the brief's five pieces, plus the wheel that ties them together):**
| section | system | brief section | brief keys I match |
|---|---|---|---|
| **A** | Conventions: how to read and drop in these pools | n/a | n/a |
| **B** | Moving-day extras (hero toast, couch tags, box lines) | §1 | `move_boxes.json`: `box`, `items`, `id`, `slot`, `flavor` |
| **C** | Expression wheel: labels, toasts, sent reactions by NPC type | intro, §3, §5 | six gestures: Thumbs Up, Point & Laugh, Victory Pose, Heroic Salute, Dramatic Bow, Shrug |
| **D** | Expression wheel: received gestures, spam, no-audience lines | same | `qualify()` tones: `kind`, `teasing`, `curt`, `cruel` |
| **E** | Hanging out: invite, accept, decline, idle chatter, two-person ambient, stories, myth trivia, tier-up | §5 | `hangouts/mara.json`: `npc`, `tiers`, `spots`, `activities` (`stories`, `myth_trivia`, `gesture`), `tier_up_at` |
| **F** | Fight: taunts (player, enemy, crowd), props, win, yield, lose, flee | §3 | `taunts.json`: `knight`, `greek` (plus a new `scifi` key) |
| **G** | Python lab: hint ladder, fail and pass flavor, brief email, unlock, offline | §2 | `labs/last_bus.json`: `id`, `title`, `brief_from`, `hints`, `unlocks` |
| **H** | Last-bus essay hearing and evidence banter | §4 | `evidence.json`: `id`, `source`, `label`, `fact` |
| **I** | Open questions and what Gamer Grok needs to decide |  |  |

---

## A. Conventions

- **Key format:** every pool is written as a heading with a **code key**, then bullets. The bullets are the array, in order. Example: `gesture.dramatic_bow.sent.kid` is a JSON array of strings. Gamer Grok can paste each pool into a `{"key": [...]}` file with no edits.
- **Speaker tags:** `JULES`, `MARA`, `THEO*`, `PIP*` (first-year), `TANNER*` (senior), `BENJI*`, `RAFA*`, `GUS*`, `DOT*`, `ADA*` (the CS 101 prof placeholder in the brief), `DEAN`. `*` means placeholder name.
- **Placeholders in lines:** `{n}` is a number, `{item}` an item name. Nothing else, so no templating bugs.
- **Stage directions** are in *italics* and in parentheses and are not spoken text.
- **Tone map to CampusOS** (`habits.py` tones): each gesture has a default tone. A reaction can override it by target (see C3).
- **Never** (the brief's and the Habits' guardrails): no punching down, no NPC seeks or follows Jules, no real exploits, sandbox-only tools.
- **No Mara personality lock (C17):** Mara lines are written so they work for **Take A "Coach"** and **Take B "Keeper"**. Lines that only fit one take are tagged **[A]** or **[B]**.
- **No named villain (C09):** the cafe-steps bully is `TANNER*`, a placeholder, and always just a senior. No book character appears as a villain.

---

## B. Moving-day extras (`move_boxes.json` style) `[NEW, needs Issac OK]`

File 01 section P7 already has the full box list with `flavor` lines. These are **extras** that use the same keys, so each item has a second line, a `wrong_slot` line, and a few toasts.

### `move.hero_toast` (the wrestle bar's epic title card; pick one on start, once)
- HERCULES' 13th LABOR: THE COUCH.
- ODYSSEY, BOOK ONE: THE COUCH AND THE STAIRS.
- THE COUCH AWAITS. LET THE CHOIR SING.
- SISYPHUS HAD A ROCK. YOU HAVE ARMRESTS.
- QUEST ACCEPTED: GET THE COUCH UPSTAIRS.
- THE LEGEND OF THE LANDING (PART 1 OF 1).
- LEVEL 1 BOSS: A COUCH.
- WARNING: LANDING CONTAINS COUCH. AND THEO.

### `move.slot_wrong` (placing an item in a slot it doesn't fit; shown as a toast, never a penalty)
- "That doesn't go there. The room has opinions."
- "Nope. The slot says no."
- "The desk would like a different item. The desk has standards."
- "Try the other glowing spot."
- "Not here. It's not in the prophecy."
- "That's a bed thing. Not a desk thing."
- "Close. The room is being picky."
- "The slot is shy. Try another."

### `move.all_placed` (the toast when `moved_in = true`; pick one)
- "Moved in. The walls have started to learn your name."
- "Home, technically. A little more, with a rug."
- "Done. The room is yours. The room has accepted you."
- "Everything's where it belongs. Even the duck."
- "One apartment, populated."

### `move.box_open` (opening a box; one per box type)
- `desk_box`: "The desk box. Smells like pencil shavings and secrets."
- `bed_box`: "The bed box. Sixty percent blanket, forty percent regret."
- `fun_box`: "The fun box. It rattles like it knows something."
- `any`: "Another box. Your life, in cardboard sections."
- `any`: "Opening it feels like a small ceremony."

### `move.helmet_wear` (when Jules puts on the knight helmet; picked once per wear)
- "You are now a knight. It's cardboard. It counts."
- "The helmet fits. The helmet has always fit."
- "A knight, a laundry bag, and a dream."
- "You can't see out of the left eye hole. That's part of the charm."
- "Sir Jules of the Third Floor."
- "A fine helm. Dubious armor. Strong vibes."

---

## C. Expression wheel (`gestures`): labels, toasts and sent reactions `[NEW, needs Issac OK]`

**How it works (from the brief):** a wheel of six gestures. Jules does one, and NPCs nearby react using `qualify()`. The brief's gestures are **Thumbs Up, Point & Laugh, Victory Pose, Heroic Salute, Dramatic Bow, Shrug**. Keys below use `thumbs_up`, `point_laugh`, `victory_pose`, `heroic_salute`, `dramatic_bow`, `shrug`.

### C1. Labels and default tones

| key | wheel label | hover tooltip | default tone (`qualify`) | note |
|---|---|---|---|---|
| `thumbs_up` | Thumbs Up | "The universal sign for 'sure, fine.'" | `kind` | Safe and warm. |
| `point_laugh` | Point & Laugh | "Use on the deserving. Never on the tired." | `teasing` toward seniors; **blocked** toward first-years and staff | Punching down is blocked (see C3). |
| `victory_pose` | Victory Pose | "You did a thing. Tell the world." | `teasing` | Reads as showing off. Fine after a win, odd after a loss. |
| `heroic_salute` | Heroic Salute | "For knights, captains and cats." | `kind` | The fan favorite. |
| `dramatic_bow` | Dramatic Bow | "Low. Slow. With the hand thing." | `kind` | Mara's brief entry: she likes this. |
| `shrug` | Shrug | "The honest gesture." | `curt` (light; counts as neutral for a stranger) | Fine in small doses. |

### C2. Player toasts (Jules performs it; shown above his head; pick one)

`gesture.thumbs_up.toast`
- "Jules gives a thumbs up. The universe has been approved."
- "A thumbs up, deployed with confidence."
- "Thumbs up. No notes."
- "Jules approves. Of something. Probably."
- "The thumb has spoken."
- "A tiny thumbs-up for a tiny victory."
- "He gave the thumb. The thumb gave back."
- "Jules endorses this message."

`gesture.point_laugh.toast`
- "Jules points and laughs. A pigeon feels judged."
- "Point. Laugh. Repeat as needed."
- "A finger and a chuckle. The oldest weapon."
- "Jules laughs *at*. Use wisely."
- "The finger of justice, wielded with joy."
- "He laughed. The sound traveled."
- "Jules found it funny. Whatever it was."
- "Pointing, laughing, committing."

`gesture.victory_pose.toast`
- "Jules strikes a victory pose. The wind helps."
- "Arms up. Chest out. Cape not included."
- "Victory! (Pending verification.)"
- "A pose of great consequence and no evidence."
- "Jules has won. He'd like you to know."
- "He's earned this. Probably. Let him have it."
- "VICTORY, with a flourish."
- "The pose holds for exactly one second too long."

`gesture.heroic_salute.toast`
- "Jules salutes. Somewhere, a knight nods."
- "A salute worthy of the Round Table's break room."
- "He saluted the air. The air saluted back. Allegedly."
- "Heroic. Dignified. A bit sudden."
- "A salute for the ages. Or at least the afternoon."
- "Sir Jules salutes the realm."
- "That salute had legs. And a plan."
- "Respect, extended."

`gesture.dramatic_bow.toast`
- "Jules bows with great drama. The audience is a lamp post."
- "A bow so slow it has a second act."
- "Low. Slow. Theatrical. Perfect."
- "Jules bows as though a standing ovation were pending."
- "The hand thing is crucial. He did the hand thing."
- "A bow, committed to completely."
- "Jules took a bow. Nobody asked for the encore."
- "Curtain. Applause. (There is no applause.)"

`gesture.shrug.toast`
- "Jules shrugs. A full sentence in two shoulders."
- "He shrugged. The shrug said 'maybe.'"
- "Honest, effective, a little tired."
- "The shrug: when words would be overkill."
- "Jules shrugs. The universe shrugs back."
- "A shrug with its own opinions."
- "No comment. In shoulder form."
- "Shoulders up. Shoulders down. Meaning delivered."

### C3. Sent reactions by NPC type

Types: **stranger** (nobody in particular; Scripted tier or no tier), **kid** (first-years like Pip\*), **senior** (seniors like Tanner\*), **staff** (Benji\*, Gus\*, Dot\*, service workers), **authority** (dean, professor). **Rules:** Point & Laugh at a `kid` or `staff` member is blocked: it shows the line in `gesture.point_laugh.blocked` (below) and sets **no** tone mark. At a `senior` it's allowed and gets the playful "punching up" reaction. Two lines per cell. The game picks one at random, no immediate repeat.

#### `thumbs_up`

`gesture.thumbs_up.sent.stranger`
- "Thanks? I think? You're welcome."
- "...Is that a 'yes' thumb or a 'bye' thumb?"

`gesture.thumbs_up.sent.kid`
- PIP\*: "Oh! Thumbs! I... thumbs back!"
- "A thumbs up from a *real* student. I'm framing this."

`gesture.thumbs_up.sent.senior`
- "Cute. Don't get comfortable."
- "...Okay. Fine. Thumbs accepted."

`gesture.thumbs_up.sent.staff`
- "Thank you! That means a lot. It really does."
- "Oh, thanks. First compliment all day."

`gesture.thumbs_up.sent.authority`
- "That's... encouraging. I think."
- "Thumbs up from a student. I'll take it."

#### `point_laugh`

`gesture.point_laugh.sent.stranger`
- "Excuse me? ...Okay, that was a little funny."
- "Did you just point at me? Rude. ...Accurate, but rude."

`gesture.point_laugh.sent.senior` *(punching up: playful, funny, no real harm)*
- TANNER\*: "Oh, you think that's funny? ...I'm a little red. It's the lighting."
- "You *pointed* at me. Nobody points at me. I'm a *senior*."

`gesture.point_laugh.blocked` *(shown for kid or staff; the gesture plays, no tone mark)*
- "...Jules reconsiders. Pointing is for the deserving."
- "He lowers his hand. That one wasn't a target."
- "Jules decides not to. The pigeons nod."

`gesture.point_laugh.sent.authority`
- "Young man. Do you need a moment?"
- "I'd ask what's funny, but I'm afraid of the answer."

#### `victory_pose`

`gesture.victory_pose.sent.stranger`
- "Congratulations? On what?"
- "I don't know what you won, but I'm happy for you."

`gesture.victory_pose.sent.kid`
- PIP\*: "Did you win?! What did you win?!"
- "I wanna do the pose too! ...Okay, I did it. How was it?"

`gesture.victory_pose.sent.senior`
- "Show-off."
- "Oh, here comes the speech."

`gesture.victory_pose.sent.staff`
- "Hey, nice. Good for you. Seriously."
- "Okay! Somebody won today!"

`gesture.victory_pose.sent.authority`
- "A touch theatrical, but earned, I assume."
- "Let's save the pose for when the paper's graded."

#### `heroic_salute`

`gesture.heroic_salute.sent.stranger`
- "...Sir? Is that a salute? Yes, ma'am?"
- "A knight! Out here! In the *wild*!"

`gesture.heroic_salute.sent.kid`
- PIP\*: *(salutes back, wobbling)* "At your service, Sir Jules!"
- "That was so cool. Do it again. No, don't. Do it once more."

`gesture.heroic_salute.sent.senior`
- "You're not a knight. You're a freshman with a salute."
- "Salute received. Do not salute again."

`gesture.heroic_salute.sent.staff`
- BENJI\*: "I... salute back? I salute back."
- GUS\*: "Captain. At ease. Mind the step."

`gesture.heroic_salute.sent.authority`
- "A tad militaristic for a Tuesday, but I appreciate the energy."
- "Acknowledged. Please lower your hand before someone reports us."

#### `dramatic_bow`

`gesture.dramatic_bow.sent.stranger`
- "...Was that for me? It was, wasn't it. Thank you."
- "I feel like I should clap."

`gesture.dramatic_bow.sent.kid`
- PIP\*: "A BOW! I've never been bowed to! Is this what being important feels like?"
- "Sir Jules does *bows*."

`gesture.dramatic_bow.sent.senior`
- "Don't be sarcastic. ...Okay, that was a good bow."
- "Fine. Bow. I've seen better. Slightly."

`gesture.dramatic_bow.sent.staff`
- "Oh! Thank you. Truly."
- "Careful, you'll make me blush."

`gesture.dramatic_bow.sent.authority`
- "Theatre department's loss is our gain, I suppose."
- "A bow. In 2026. Thank you."

#### `shrug`

`gesture.shrug.sent.stranger`
- "Fair enough."
- "Honestly, same."

`gesture.shrug.sent.kid`
- PIP\*: "Is that a... no? Maybe? Both?"
- "Okay! Shrugs are valid!"

`gesture.shrug.sent.senior`
- "Not an answer."
- "Shrugs are for people without plans."

`gesture.shrug.sent.staff`
- "That's the energy today."
- "You and me both."

`gesture.shrug.sent.authority`
- "I'll take that as a 'we'll see.'"
- "A shrug is not a thesis, but it's a start."

### C4. Named reactions: Mara and Theo\*

**Mara judges Jules's gestures** like a judge (brief §5). **Scripted** tier: shorter and cooler. **Familiar** tier: full score card. Likes **Dramatic Bow**, dislikes **Point & Laugh** (brief).

`gesture.thumbs_up.sent.mara.scripted`
- "Thumbs up. Baseline. Five out of ten."
- "Safe. Boring. Appreciated."

`gesture.thumbs_up.sent.mara.familiar`
- "Thumbs up. 6/10. Warm, reliable, bread-and-butter."
- "A thumb with substance. 7/10."

`gesture.point_laugh.sent.mara.scripted`
- "Point & Laugh. 3/10. Who are we laughing at?"
- "Don't point at the customers."

`gesture.point_laugh.sent.mara.familiar` *(playful; she dislikes it but doesn't withdraw)*
- "Point & Laugh. 4/10. Funny gesture, wrong room."
- "You can point, but you can't point *here*."

`gesture.victory_pose.sent.mara.scripted`
- "Victory Pose. 5/10. What did you win?"
- "Big energy. No receipt."

`gesture.victory_pose.sent.mara.familiar`
- "Victory Pose. 6/10. Needs more cape."
- "Victory Pose: loud, proud, a little sweaty. 7/10."

`gesture.heroic_salute.sent.mara.scripted`
- "Heroic Salute. 6/10. Crisp. A little military."
- "A salute? In my cafe? ...Permission granted."

`gesture.heroic_salute.sent.mara.familiar`
- "Heroic Salute. 8/10. You can do that again, Sir Jules."
- *(salutes back with a spoon)* "At ease, soldier."

`gesture.dramatic_bow.sent.mara.scripted`
- "Dramatic Bow. 8/10. That's a *bow*."
- "Wow. A bow. Thank you, sir."

`gesture.dramatic_bow.sent.mara.familiar` *(her liked gesture; brief example is "9/10")*
- "Dramatic Bow: 9/10. I will think about it all week."
- "That's the hand thing. I like the hand thing. 9/10."
- "Dramatic Bow. 9/10. Fart: disqualified." *(the Fable joke; **there is no Fart on the wheel**; this is just Mara's rule book)*

`gesture.shrug.sent.mara.scripted`
- "Shrug. 4/10. Use your words, new kid."
- "Efficient. Not impressive."

`gesture.shrug.sent.mara.familiar`
- "Shrug. 5/10. You can do better. You *can*."
- "A shrug with feeling. 6/10."

**Take B ("Keeper") swaps for the scores [C17 B]:** she doesn't score aloud. Instead one quiet reaction:
- `thumbs_up`: *(a small nod)*
- `point_laugh`: *(she raises an eyebrow)* "Mm."
- `victory_pose`: "Okay. Good."
- `heroic_salute`: *(a tiny smile)* "Good salute."
- `dramatic_bow`: *(she actually laughs, once)* "That one, I like."
- `shrug`: "Fair."

`gesture.<g>.sent.theo` *(Theo\* on the landing; mock-epic; ambient, he never seeks Jules)*
- `thumbs_up`: "A thumb! The Oracle has spoken! ...It said 'fine.'"
- `point_laugh`: "You dare mock the keeper of the landing? ...Do it again, I enjoy it."
- `victory_pose`: "A hero returns! Hold the pose. Hold it. Hold it. Okay, I'm getting tired for you."
- `heroic_salute`: *(salutes with a soda)* "At ease, soldier. The landing is safe."
- `dramatic_bow`: *(bows back, lower)* "I raise you one bow."
- `shrug`: "The shrug! The oldest philosophy. Socrates would be proud, and also confused."

### C5. Rapport effects of gestures (so `qualify()` has a rule to read; for Gamer Grok)

| gesture | target type | tone | notes |
|---|---|---|---|
| `thumbs_up` | any | `kind` | |
| `dramatic_bow` | any | `kind` | Mara: +1 once per shift (liked). |
| `heroic_salute` | any | `kind` | Pip\*: +1 once per shift. |
| `victory_pose` | any | `teasing` | Fine after a win. |
| `shrug` | any | `curt` (light) | Counts toward the `curt` streak only if used 3 times in a row on the same NPC. |
| `point_laugh` | senior | `teasing` | Fun. |
| `point_laugh` | stranger, authority | `teasing` | Allowed, but the NPC pushes back (see C3). |
| `point_laugh` | kid, staff | blocked | No tone mark, no rapport change. |

---

## D. Expression wheel: received gestures, spam, and no-audience lines `[NEW, needs Issac OK]`

NPCs can do gestures **at the world** (never *toward* Jules to seek him). They **react** when Jules is already near them, or to something Jules did. These are the lines for that, plus Jules's replies. Brief: NPCs react with the existing `qualify()` rapport code.

### D1. Received gestures (an NPC does one; Jules gets a toast and a reply option)

`gesture.recv.thumbs_up` *(an NPC gives Jules a thumbs up)*
- *Toast:* "Mara gives you a thumbs up. It counts."
- *Toast:* "A quiet thumbs up from across the room."
- JULES (reply): "Thanks. I'll treasure it."
- JULES: "That might be the nicest thing that's happened today."

`gesture.recv.point_laugh` *(an NPC point-laughs, **only** at a joke about Tanner\* or the dean, never at Jules or a kid)*
- *Toast:* "THEO\* points and laughs at the stairs."
- *Toast:* "RAFA\* points at the crossword and laughs. It wins today."
- JULES (reply): "What's so funny?" / THEO\*: "The stairs. They don't know what's coming."
- JULES: "Is it me?" / MARA: "It's never you. It's the *vibe*."

`gesture.recv.victory_pose`
- *Toast:* "PIP\* strikes a victory pose with a baguette."
- *Toast:* "BENJI\* did the thing! Nobody dropped anything!"
- JULES (reply): "Look at that form."
- JULES: "Somebody give that kid a medal."

`gesture.recv.heroic_salute`
- *Toast:* "GUS\* salutes with the clipboard."
- *Toast:* "THEO\* gives you a heroic salute from the landing."
- JULES (reply): "At ease, soldier."
- JULES: "I'm not a captain. ...But I'll take it."

`gesture.recv.dramatic_bow`
- *Toast:* "THEO\* bows low. His soda stays upright."
- *Toast:* "MARA bows with a tray. Nothing spills."
- JULES (reply): "You're too kind."
- JULES: "I'm going to need a bigger bow."

`gesture.recv.shrug`
- *Toast:* "RAFA\* shrugs at the crossword."
- *Toast:* "DOT\* shrugs at Dryer 4. Dryer 4 shrugs back."
- JULES (reply): "Same, honestly."
- JULES: "The shrug is catching."

### D2. When an NPC *initiates* a gesture (trigger table; **never** aimed at following Jules)

| trigger | NPC | gesture they do | toast |
|---|---|---|---|
| Jules wins the couch wrestle | `THEO*` | `heroic_salute` | "THEO\* salutes the champion." |
| Jules pays the latte bet | `MARA` | `thumbs_up` | "MARA: 'Bet's a bet.' (Thumbs up.)" |
| Punch-up on the steps ends with a yield | `PIP*` | `dramatic_bow` | "PIP\* bows so low his hair touches the ground." |
| Punch-up ends with a yield | `TANNER*` | `shrug` | "TANNER\* shrugs. The shrug says 'fine.'" |
| Pass the first lab | `ADA*` (if she's on screen; else just the email) | `thumbs_up` | "ADA\*: 'Good work.' (Thumbs up.)" |
| Benji\* gets a drink right | `BENJI*` | `victory_pose` | "BENJI\* did it. He did the thing." |
| Jules enters the cafe on a streak | `RAFA*` | `heroic_salute` | "RAFA\* salutes with the crossword." |

### D3. Spam and repeat lines (the same gesture 3+ times to the same NPC in a short window)

`gesture.spam.any`
- "...You're really committed to that."
- "Okay, that's a lot of gesture."
- "That's the third one. I'm keeping count."
- "Do you need something? A drink? A hug?"
- "I get it. You're expressive. We've established it."
- "Please, pace yourself."
- "Is that a tic? Be honest."
- "Okay, okay. I see you."
- "Save some energy for the rest of the shift."
- "The wheel is not a personality."

`gesture.spam.mara` *(playful; no withdrawal)*
- "Jules, I'm going to put you on the gesture waitlist."
- "This is a cafe, not a mime school."
- "If you bow one more time I'm charging a cover."
- "Hephaestus is getting jealous. He's the only one allowed to be dramatic."

`gesture.spam.theo`
- "The landing is not an audience. Well. It is. But a tired one."
- "Easy, bard. Save it for the ballad."
- "You're stealing my act."

### D4. No audience (Jules alone, no NPC in range; a small self-aware joke)

`gesture.alone.any`
- "Jules performs for an empty street. The street takes it well."
- "A gesture, unwitnessed. The pigeons are neutral."
- "He did it for himself. It still counts."
- "No one saw it. It was good, though."
- "A lamp post is an excellent audience. It never walks away."
- "Rehearsal."
- "That was for the archives."
- "He bowed to a trash can. It was a dignified trash can."
- "Alone, but committed."
- "A quiet moment of expression. Nobody has to know."

### D5. Gestures at animals and objects (the Fable chicken-kicker spirit; no harm)

`gesture.animal.pigeon`
- "The pigeon looks at you. The pigeon is unimpressed."
- "The pigeon takes a bow of its own. Show-off."
- "The pigeon salutes. It might just be itching."
- "The pigeon flaps off. You hurt its feelings. ...Or it just flew."
- "A pigeon gives you a thumbs up. ...That's a foot."
- "The pigeon shrugs. With wings. Impressive."
- "Pigeons don't care for victory poses. They have seen too many."
- "The pigeon looks at the sky, then at you. It has seen things."

`gesture.object.couch`
- "The couch does not react. Respectfully."
- "You bow to the couch. The couch has seen worse."
- "A salute to the old surplus couch. It's been through a lot."
- "The couch accepts your thumbs up. It doesn't have to."

`gesture.object.espresso`
- "Hephaestus gleams. Possibly in response."
- "You salute the machine. It lets out a little steam. Respect."
- "The machine does not care about your victory pose."
- "Hephaestus rumbles. Maybe approval. Maybe the pipes."

---

## E. Hanging out (`hangouts/mara.json` style) `[NEW, needs Issac OK]`

Brief §5: `hangouts/mara.json`: `{"npc":"Mara","tiers":["Scripted","Familiar"],"spots":["cafe_table","landing","last_bus"], "activities":[{"id":"stories",...},{"id":"myth_trivia",...},{"id":"gesture",...}], "tier_up_at": 3}`. **Everything here is optional and lingerable**. The game never ends a hangout for the player. `[E]` gets up whenever. One qualifying visit counts per shift.

### E1. Invite lines (Jules says these to start a hangout; all kind, none pushy)

`hangout.invite.mara` *(only if it's her lunch or her bus ride; she's never asked off shift)*
- "Mind if I sit?"
- "Is this seat taken, or is it just a chair with opinions?"
- "Got a minute? Or a sandwich? Either works."
- "Room for a raccoon?"
- "I'm on my lunch too. Want company or want quiet?"
- "I won't talk if you don't want me to."
- "Is it okay if I join you?"
- "Window table's free. Want to share it?"
- "I brought nothing. Sit with me anyway?"
- "Not an invitation. Just... a chair's available."

`hangout.invite.theo` *(the landing; Theo is on the landing at night anyway)*
- "Mind if I take a seat on the throne?"
- "Mind if I join the council?"
- "Is the landing in session?"
- "Got room for a bard's audience?"
- "Soda for a story?"
- "Do I need a password?"
- "I'm here for the landing."
- "Permission to sit, Keeper."

### E2. Accept lines (the NPC's reply)

`hangout.accept.mara`
- "Sit. Don't hover."
- "Always. You bring good small talk."
- "Fine. But if you steal my pickle, we're done."
- "Pull up a chair, new kid."
- "Yes. I was just about to be bored."
- "Course. Mustard's on your side. Use it wisely."
- "Sure. But I'm eating. You're talking."
- "If you're quiet, you're welcome."
- "Okay. Sit. Be a person."
- "You can sit. You can also stay."

`hangout.accept.theo`
- "The council is in session! Sit!"
- "Yes, friend! The landing welcomes you. Mind the dust."
- "You may sit. The couch and I agree."
- "The throne room is open. Please rinse your soda."
- "Come in, come in. Tell me everything. Or nothing. I'm easy."
- "Always. You're the only audience I trust."
- "Of course. It's a public landing. Technically."
- "A new chapter begins. Pull up a stair."

### E3. Decline lines (the NPC's polite no; **never** a punishment, and never a reason to stop trying later)

`hangout.decline.mara` *(her own reasons; she's working)*
- "Not now, Jules. Counter's calling."
- "Can't. Rush. Ask me at lunch."
- "I'm on shift. Come back at noon."
- "Hephaestus needs me. Ask again later."
- "I'd love to. I can't. Tomorrow?"
- "Not today. The line is long."
- "I'm busy. You can watch, though."
- "Ask Rafa. He's got nothing to do."
- "Raincheck. I owe you a seat."
- "Ten minutes. Get a coffee. Then ask."

`hangout.decline.theo`
- "I'm composing. The landing demands silence. ...Just kidding. I'm eating."
- "The council is in recess."
- "I'd say yes, but a pigeon has the seat."
- "Not tonight, friend. A man must nap."
- "A rain check, my liege. I'm in the middle of a chapter."
- "Come back at nine. The soda's still cold."
- "I'm sorry. A prior engagement with a sandwich."
- "Tomorrow. I promise. The couch is patient."

`hangout.jules_declines` *(Jules says no to an open seat; no penalty)*
- "Rain check. I have a thing."
- "Maybe later. I'm on a mission."
- "Not now. But thanks."
- "I'd love to, but I have a bus."
- "Tomorrow? I'll bring snacks."
- "Next time. I promise."
- "I'd say yes, but my to-do list is screaming."
- "Save my seat."

### E4. Idle chatter at each `spot` (one line every 30–60 seconds, no repeats until the pool runs out; each spot is its own pool)

`hangout.idle.cafe_table` *(Mara, at lunch; lines are neutral on C17 unless tagged)*
- MARA: "The sandwich shop on Fifth is doing a 'deconstructed sandwich.' It's bread. And a pile."
- MARA: "If you ever hear Hephaestus sigh, he's tired. Don't take it personally."
- MARA: "Rafa's got a new crossword. It's 'gods of the sea.' He's stuck on 'Poseidon,' which is odd."
- MARA: "I once served a customer who ordered 'a coffee, but make it sad.' I gave him decaf."
- MARA: "Benji said 'thank you' to the napkin dispenser yesterday. It's going well."
- MARA: "I know a guy who knows a guy who has a Wi-Fi password. We don't talk about it."
- MARA: "There's a pigeon that's been here since August. We call him 'Dean.'"
- MARA: "Do you ever notice how all the cafes have a plant that's *almost* dead? Ours is Linda. Linda is thriving."
- MARA [A]: "The trick to lunch is eating slow and talking faster."
- MARA [B]: *(chewing)* "...It's good to sit down."
- MARA: "The Oracle Muffin said 'rain' today. It rained. The Oracle's batting five hundred."
- MARA: "I once sold a whole tray of cookies to a guy who said he 'wasn't hungry.'"

`hangout.idle.landing` *(Mara and Theo\*; new, different from file 01's pool)*
- THEO\*: "The landing has three rules: rinse your can, mind the third step, and never name the pigeon."
- MARA: "The pigeon's name is Percival." / THEO\*: "We *do not name the pigeon.*"
- THEO\*: "Fun fact: the stairs have twenty-two steps. I counted twice. Once in a poem."
- MARA: "That poem was twenty-three lines long. I counted."
- THEO\*: "This couch has a spring with ambitions. Left cushion. Do not trust it."
- MARA: "He says that about all the springs."
- THEO\*: "That's Dryer Four. It eats quarters and spits out sorrow."
- THEO\*: "A historian once sat on this couch and said, 'This is uncomfortable.' That's why I like him."
- MARA: "The streetlight outside just flickered. It does that when somebody's thinking."
- THEO\*: "Or when the bulb is dying. Both are valid."
- MARA: "You know, nobody's ever lost an argument on this landing." / THEO\*: "Because nobody's ever *won* one."
- THEO\*: "Quiet's nice sometimes."

`hangout.idle.last_bus` *(Mara, on her ride home; quieter pool; the quiet beat lives here)*
- MARA: "Every night, same loop. I could do it blindfolded."
- MARA: *(watching the window, as the bus passes Union Steps)* "That's the new clinic. They keep the lights on all night. Gus says the old one moved up here."
- MARA: "The seat by the door is cold. Don't sit there."
- MARA: "Gus hums when he's happy. He's humming today."
- MARA: "Old video store. People still get off there by habit."
- MARA: "The sixth stop's got a tree that blooms purple in March. You'll see."
- MARA: "If you see a raven, that's good luck." *(a nod to the sign raven, file 08 T12)*
- MARA: "This is the only time all day I'm not on."
- MARA: *(a long quiet, then)* "...Thanks for riding."
- MARA [A]: "You get more done on a bus than at a desk. Don't tell my boss."
- MARA [B]: *(says nothing; eventually points at a lit window)* "...Somebody's baking."

### E5. Ambient two-person exchanges (NPC to NPC; overheard when Jules is nearby; he doesn't have to be involved)

`hangout.ambient.pair`
- THEO\* / MARA: "Do you ever think the couch is alive?" / "The couch has a spring. That's not alive. That's a hazard."
- RAFA\* / MARA: "Five across: 'To linger in the afterglow.'" / "Rafa. It's 'bask.'" / "That's... four letters." / "You count."
- BENJI\* / RAFA\*: "I made a spreadsheet of the drinks." / "That's the most Benji sentence I've ever heard."
- DOT\* / THEO\*: "Dryer Four ate my last quarter." / "Dryer Four takes tribute."
- GUS\* / MARA: "Last bus tonight?" / "Always." / "Good. I like a full bus." / "It's three people and a bag." / "That's full."
- PIP\* / BENJI\*: "Do you get nervous too?" / "Constantly. It's a feature."
- THEO\* / DOT\*: "I wrote you a ballad about the lint trap." / "I don't want it." / "You'll want it."
- RAFA\* / BENJI\*: "What's a seven-letter word for 'almost done'?" / "...Never?" / "That's *five*."
- MARA / DOT\*: "How's the machine?" / "Fine." / "Fine like... fine?" / "Fine like 'don't look at it.'"
- GUS\* / THEO\*: "You're on the landing again." / "I'm always on the landing." / "That's what I like about you."
- DOT\* / BENJI\*: "You new here?" / "Three weeks." / "Good. Stay."
- RAFA\* / GUS\*: "Do buses have feelings?" / "Mine does." / "What does she feel?" / "Tired. Mostly tired."

### E6. Activities (the `activities` array: `stories`, `myth_trivia`, `gesture`)

#### `stories`: Mara tells a story. One per visit; Jules reacts. (`hangout.stories.mara`)
- "Last winter, a man ordered a latte, sat down, and *cried* quietly for twenty minutes. I brought him a muffin. He left a twenty. Never saw him again."
- "My cousin once got stuck in a revolving door for an hour. He said it was the most relaxing hour of his week."
- "I used to work at a bowling alley. The shoes were the most honest part of the building."
- "There was a guy who played the same song on the jukebox every night for a year. One day he stopped. We all noticed. Nobody said anything."
- "My first day here, I dropped a whole tray. The dean was watching. He said 'Brava.'"
- "I once saw a pigeon steal a croissant from a tourist, walk it to the other end of the plaza, and *share* it with another pigeon. That's the only romance I believe in."
- "Rafa proposed to his crossword once. It said no. Politely."
- "A kid came in last year and asked if we had 'a quiet table for a first date.' We did. It was a table by the dumpster. He said it was perfect."
- "The Oracle Muffin was an accident. I mislabeled a tray. It became a tradition."
- "Gus once drove the last bus with a goose in the front seat. Nobody said a word. The goose paid."
*(After each: JULES reaction options: `Laugh` (kind), `Ask a follow-up` (kind), `Tease her` (teasing, Familiar only).)*

`hangout.stories.theo`
- "Nineteen years ago, I won an argument with a landlord about a doorknob. It's still my proudest day."
- "I once DM'd a game for four hours with no players. I narrated the whole thing to a lamp. The lamp survived."
- "The landing used to have a ghost. Then I moved in and he left. Rent increase."
- "I proposed to a vending machine once. It gave me a snack and no answer."
- "When I was a kid, I thought 'villain' and 'villager' were the same word. It explained a lot."
- "I once hosted a feast in this stairwell. Eleven people. One folding table. Twelve plates. I still don't know who the twelfth was."
- "This building has an elevator. It doesn't work. We call it 'The Philosopher.'"
- "A dragon once perched on the roof. It was a kite. It was glorious."

#### `myth_trivia` (the brief example: "Who stole fire from the gods?", a: "Prometheus", "Gary from IT"). Each item has the real answer, a joke answer, and a result line. (`hangout.trivia`)

| id | q | a (correct) | a (joke) | right line | joke line |
|---|---|---|---|---|---|
| t01 | "Who stole fire from the gods?" *(brief)* | Prometheus | Gary from IT | "Correct. Zeus was *furious*. Also, he's still got the liver bill." | "Gary from IT stole *Wi-Fi* from the gods. Close." |
| t02 | "Who had to roll a boulder uphill forever?" | Sisyphus | The couch guy | "Sisyphus! Good. He'd have *loved* armrests." | "The couch guy has Mondays, but sure." |
| t03 | "Which hero had twelve labors?" | Hercules | Dave from payroll | "Hercules! The twelfth labor was *the paperwork*." | "Dave's labors are 'Excel' and 'lunch.'" |
| t04 | "What's the name of the winged horse?" | Pegasus | Brenda | "Pegasus! Fly high, Brenda." | "Brenda's a horse. Pegasus doesn't confirm." |
| t05 | "Who sailed home for ten years and met a one-eyed giant?" | Odysseus | Lenny the intern | "Odysseus! Ten years. Seven nights of rest. Zero of Wi-Fi." | "Lenny interned for ten years. Different epic." |
| t06 | "Who's the Greek god of the sea?" | Poseidon | The guy at the pool | "Poseidon! Also earthquakes, which is a bonus feature." | "The guy at the pool is only lifeguard-level." |
| t07 | "Who wore armor and lifted Excalibur?" | Arthur | Sir Brad | "Arthur! Excalibur: the first rule of sword club." | "Sir Brad is a knight of the Gym. Not canon." |
| t08 | "Who was cursed to turn people to stone?" | Medusa | Your landlord | "Medusa! She was the original eye-contact skeptic." | "Your landlord's look is *similar*, but she's not a myth." |
| t09 | "Which goddess was born from Zeus's head?" | Athena | A migraine | "Athena! Wisdom, strategy, and a very strong skull." | "A migraine is a *symptom*, Jules." |
| t10 | "Which robot said 'I'm sorry, Dave'?" | HAL 9000 | The microwave | "HAL! Open the pod bay doors." | "The microwave says 'beep.' It's not as dramatic." |
| t11 | "Who's the Greek god of thunder?" | Zeus | The upstairs neighbor | "Zeus! Mug of Thunder checks out." | "The upstairs neighbor is *also* thunder. Different type." |
| t12 | "What is the name of the three-headed dog?" | Cerberus | A very good boy | "Cerberus! Three heads. Three times the belly rubs." | "*All* dogs are very good. Cerberus is just *extra* good." |

**Result effects:** right answer: `kind` tone + rapport tick (once per shift). Joke answer: `teasing` + a laugh; also counts for the rapport tick. **No wrong-answer penalty.**

`hangout.trivia.intro` *(Mara or Theo\* introduces it; pick one)*
- "Okay. Myth round. Don't cheat."
- "Trivia time. The gods are watching."
- "Ready? Answer fast and with feeling."
- "Question for the learned knight."
- "Quiz. Winner gets the last half of the sandwich."
- "This one's easy. Don't let it humble you."

`hangout.trivia.outro`
- "That's three. You're dangerous."
- "Round over. The gods approve. Mostly."
- "Nice. Next time, I'll bring harder ones."
- "You're better at this than Rafa. Don't tell him."
- "Not bad, new kid. Not bad."
- "I'd say you're hired. But you're not applying."

#### `gesture` activity: see section C4 (Mara's judge lines). Add a **host line** each round:

`hangout.gesture.host`
- "Round one. Show me your best. Don't overthink it."
- "I'm judging. Take this seriously."
- "You have six gestures. I have a stopwatch."
- "I've seen better, but not today."
- "The judges are ready."
- "Pick one. I'll rate it."

### E7. Tier-up scene (Familiar unlocks after `tier_up_at` = 3 qualifying visits)

`hangout.tier_up.mara`
- MARA: "You know, Jules... you're the only customer who asks how *my* day was." *(beat)* "...Thanks."
- MARA: "That's three. I think we're friends. Don't make it weird."
- MARA: "Okay. You're Familiar now. That means I know your coffee order *and* your tells."
- *Toast:* "Mara is Familiar now. She knows your usual."
- *Toast (Take B):* "Mara is Familiar now. She nods when you walk in."
- MARA [B]: "...You're easy to make coffee for. That's rare."

---

## F. The cafe-steps fight (`taunts.json`: `knight`, `greek`, plus a new `scifi`) `[NEW, needs Issac OK]`

**Rules these lines follow (brief §3, plus file 03):** the fight is a short, goofy brawl: **punching up only** (Tanner\*, a self-crowned senior), **never at Pip\*** (the first-year whose bag is on the railing). Playful, not cruel: insults go at *titles, costumes and egos*, never at bodies or real pain. Jules can taunt before the fight (TAUNT step), grab a prop (an A-frame sign or a cafe chair), let Tanner\* yield at 1 heart, win, get knocked down, or walk away. No injury descriptions. Nobody bleeds. Pigeons scatter. Mara, if she's watching, watches through the window (file 03). **No named villain (C09):** Tanner\* stays a placeholder bully.

The brief's own taunt is kept *(brief)*: JULES: "Unhand the satchel, foul knave!" / TANNER\*: "Did you just call me a KNAVE?"

### F1. Player taunts (the TAUNT step; one is picked from the chosen style, or the player picks from a short menu)

`taunt.knight` (the `knight` key in `taunts.json`)
- "Unhand the satchel, foul knave!" *(brief)*
- "Release the bag, thou rascal of the railing!"
- "Hold, sir! The squire's satchel is under my protection!"
- "By my honor, and my slightly damp sleeve, release it!"
- "Stand and be reasoned with, villainous... person!"
- "Lay down the satchel, or I shall be very mildly disappointed in you!"
- "Hark! The knight of the Student Union demands justice!"
- "Return the bag, sir, or I'll, I'll... say something stern!"
- "I challenge thee, Lord of the Steps, to a duel of manners!"
- "Out of respect for the bag, I ask you to step away."
- "A knight does not fight a man with a ponytail. ...A knight fights *whoever*. En garde!"
- "Back, scoundrel! This is a cafe, not a coliseum! ...Okay, maybe it's a coliseum."

`taunt.greek` (the `greek` key)
- "You've angered Zeus, and also me."
- "Hades called. He says the line for you is short."
- "Prometheus would be ashamed. And *he* got his liver eaten."
- "You'll be remembered! In a footnote!"
- "The Fates have a spot picked out for you. It's a bench."
- "By Athena's owl, put down the bag."
- "Behold: I bring *consequences*. Small ones. Medium-small."
- "You are a poor excuse for a Titan."
- "Even Sisyphus wouldn't carry this attitude uphill."
- "Odysseus took ten years to come home. You've been on the railing for ten minutes. Come *down*."
- "Medusa would've turned you to stone for that. I'm just going to *glare.*"
- "Release the bag, or I summon the Furies. ...They're on call. Maybe."

`taunt.scifi` **(new key)**
- "This is a *hostage situation.* I've seen enough sci-fi to know how this goes."
- "Unhand the satchel, you rogue AI of the railing!"
- "Initiating bag-rescue protocol. Stand by."
- "Warning: you are in violation of the Galactic Snack Accords."
- "By the laws of the Federation, return the bag."
- "I'm going to politely end you. On the *Prime Directive.*"
- "I've got a laser sword and an extremely bad attitude."
- "The bag. The railing. You. We have a situation, Captain."
- "Your power level is... *underwhelming.*"
- "Release the satchel, or I reroute your hot water to the *moon*."

`taunt.menu` *(if the game offers a 3-way pick instead of a random one)*
- `Knight`: "Unhand the satchel, foul knave!"
- `Greek`: "Hades called. He says the line for you is short."
- `Sci-fi`: "Initiating bag-rescue protocol."

### F2. Tanner\*'s replies and taunts (`taunt.enemy.*`)

`taunt.enemy.reply`  *(his reply to a player taunt; he loves being a character)*
- "Did you just call me a KNAVE?" *(brief)*
- "A *knave*? I'm the Lord of the Steps! I have a sash!"
- "Oh, you're a Knight of the Student Union? I'm the *Duke* of Here."
- "Hades called? Tell him I'm busy."
- "A hostage situation! Okay, that's mine."
- "You've got no authority here, you've got a *hoodie.*"
- "You dare? On *my* steps?"
- "Foolish mortal! The railing is *mine*!"
- "That's the funniest thing anyone's said all week. And I've been here a *week*."
- "I accept your challenge! Prepare to be... mildly inconvenienced!"

`taunt.enemy.knight`
- "Hear me, peasant: the steps are mine by *royal decree*."
- "A challenger! How *quaint*."
- "Fear not, fair squire, I shall bag thee a *new bag*!"
- "My lord's honor is *at stake!* The honor of my steps."
- "Kneel, fool, and kiss the hem of my sash."
- "I've been training for this. In my mirror. For two minutes."
- "Behold, the Lord of the Steps, undefeated! ...Mostly."
- "Come, challenger! Meet your *doom!* ...A mild doom."
- "No one defies the railing and lives! ...Okay, *some* have."
- "By my steaming latte, I shall prevail!"

`taunt.enemy.greek`
- "Behold, Zeus's *favorite*!"
- "I am the Lord of the Steps, Master of the Cafe, Slayer of Free Samples."
- "You'll take your hero's welcome and leave it on the sidewalk."
- "Even the Fates fear my wrath. And my coupon."
- "Hera herself would ask for my autograph."
- "Fall before me! Or sit. Sitting's fine, too."
- "The gods have blessed me with a *spare* sash."
- "I'll give you a head start. ...Not really. Run."
- "Prometheus stole fire. I stole a *bag*. Same energy."
- "You'll tell your grandkids about this. ...If they ask."

`taunt.enemy.flinch_athletic` *(if `athletic` ≥ 1; Tanner\* eyes Jules's shoulders)*
- "...You look like you lift. Do you lift?"
- "Okay. Okay. Those are *real* shoulders."
- "I thought you were a *hoodie.* You're a *hero.*"
- "Whoa. Okay. I was kidding about the steps. They're a community resource."
- "Do... do you do CrossFit? Please say no."
- "I respect the sleeves."
- "Look, I'm not saying I'm scared. I'm saying I'm *strategic.*"
- "Okay. Nobody gets hurt. We just... *talk.*"

`taunt.enemy.idle_windup` *(when Jules stalls in the TAUNT step; Tanner\* gets impatient)*
- "Are you going to say something? I've got a sash to wear."
- "The tension! Is it still tense?"
- "I'm waiting. Dramatically."
- "Take your time. I've got *all day.* No I don't."
- "You can't leave me in suspense. I have a flair for it."
- "I'm hearing nothing. The silence is *deafening.*"

### F3. The crowd and the first-years (the chorus; ambient barks)

`fight.crowd`
- "Ooooh."
- "He called him a *knave*!"
- "Somebody get a *popcorn*."
- "Fifty bucks on the new kid."
- "I've got a hundred on the sash."
- "This is the best Tuesday ever."
- "Do it, do it, do it!"
- "Whoa, did you see that?"
- "This is better than the dining hall."
- "Please let Pip get his bag back."
- "Is this a duel? A *formal* duel?"
- "Someone should be recording this. Not me, I'm eating."

`fight.crowd.pip` *(Pip\*, hugging his snacks, watching; earnest)*
- PIP\*: "Please be careful! That bag has my *lunch!*"
- PIP\*: "You don't have to do this! ...But thank you!"
- PIP\*: "I think the strap is holding! The strap is *strong!*"
- PIP\*: "Sir Jules! You're doing great!"
- PIP\*: "I believe in you! Also in the bag!"
- PIP\*: "Don't mind the muffins, they're fine!"

### F4. Prop grab (the A-frame sign and a cafe chair; brief: "next hit = 2 damage, comic prop bounce"; the sign is a shield for one hit)

`fight.prop.grab`
- "Jules grabs the cafe's A-frame sign. It reads 'TODAY'S SPECIAL: DRAMA.'"
- "Jules lifts the sign. It's heavier than it looks. And has *wisdom.*"
- "A chair! Jules wields it like a lute."
- "The sign: perfect for a shield. The chair: perfect for... sitting."
- "Jules picks up the sign. The sign has *opinions.*"
- "A sandwich board enters the chat."
- "He grabs the menu sign. Fate takes notice."
- "A chair becomes a weapon. A *polite* weapon."
- "The chalkboard says 'ASK ABOUT THE OAT MILK.' Jules does. With his *fists.*"
- "Jules wields a cafe chair. It's a *medieval* chair now."

`fight.prop.hit`  *(the 2-damage prop move; no injury, just bounce)*
- "BONK! The sign bounces. The sign is fine."
- "WHAM! A chair, *gently* lifted."
- "The sign goes *sproing*."
- "Tanner\* spins like a top, then recovers."
- "A *tasteful* bonk."
- "The chair says 'thud.' Tanner\* says 'oof.'"
- "The cafe sign lives to bonk another day."
- "Tanner\* bounces off the A-frame like a cartoon."

`fight.prop.shield` *(the sign blocks one hit; once per fight)*
- "The sign blocks it! 'TODAY'S SPECIAL: DENIED.'"
- "SHIELD! The A-frame holds."
- "Tanner\* punches a sandwich board. The sandwich board wins."
- "The sign absorbs it. The sign has *tenure.*"
- "Tanner\* hits the sign. The sign says 'OAT MILK: ASK US.'"
- "*Clang!* The menu is mightier than the sword."

`fight.prop.pip_refuse` *(if Jules tries to use a prop on Pip\*; blocked, humor only)*
- "Jules looks at Pip\*, then the sign. He puts the sign down."
- "No. Not Pip\*. That's not that kind of knight."
- "The sign wants to be used on the *villain.* Not the snack kid."
- "Jules stops. Nobody punches the snack kid."
- "A good knight picks his targets. This isn't one."
- "He lowers the chair. Pip\* hands him a muffin. *(The muffin is a gift. Not a weapon.)*"

### F5. The yield (Tanner\* at 1 heart; brief: "Let him yield" = honorable end = `punch_up`, +1 Mara rapport)

`fight.yield.offer` *(Jules's prompt line; the third choice at the one-heart moment)*
- "Let him yield."
- "Offer a truce."
- "Accept his surrender."
- "Show mercy. Dramatically."
- "Lower the sign. Raise the stakes. ...Raise the *mood*."

`fight.yield.tanner` *(he drops to one knee like a defeated knight)*
- "I yield! The Lord of the Steps *abdicates!*" *(file 03 ALT)*
- "Okay! OKAY! It's just a bag!" *(build)*
- "You win! I surrender! Please don't tell the other seniors!"
- "I bow before your... *hoodie.*"
- "The steps are yours. I'll take the *side* steps."
- "Mercy! My sash! Spare my *sash!*"
- "Sir Jules! You're a *worthy foe.*"
- "I... may have been a bit much. ...Just a bit."
- "I'm done. I'm *so* done. Where's my ride?"
- "Fine. You win. Don't make it weird."

`fight.pip.knighting` *(Pip\* "knights" Jules with a baguette, brief)*
- PIP\*: *(taps Jules on each shoulder with a baguette)* "I dub thee... *Sir Jules the Kind.*"
- PIP\*: "Arise, Sir Jules! Of the cafe steps!"
- PIP\*: "By the power of this baguette, I knight thee."
- PIP\*: "You're the bravest guy I've ever met. I've met, like, six guys."
- PIP\*: "Sir Jules, Defender of Bags!"
- PIP\*: "I'd give you a sword, but I only have bread."
- PIP\*: "Please accept this baguette as a token of my gratitude."
- PIP\*: "*Arise,* Sir Jules! ...Sorry, I got excited."

`fight.win.jules` *(Jules, after the fight ends)*
- "Order is restored. The bag is safe. The cafe may resume its latte."
- "That was a *very* mild adventure."
- "The Lord of the Steps is now the Lord of the *Side* Steps."
- "I'd like a medal. Or a sandwich."
- "Another day, another railing."
- "Somebody tell the bards."
- "I'll be at the cafe if you need me."
- "Victory. Briefly. Then lunch."
- "That's what happens when you mess with a knight with a hoodie."
- "Pip, how do you feel?" / PIP\*: "*Great!* My lunch is alive!"

`fight.win.toast`
- "The bag is free. The railing sighs in relief."
- "Pigeons scatter in a cartoon burst. The day is saved."
- "A great deed, a small snack."
- "Justice was served. With foam."
- "Order has returned to the cafe steps. Mostly."
- "You dethroned the Lord of the Steps. First-years +1 · Seniors −1." *(file 03 ALT)*

`fight.pigeons` *(the cartoon burst when it's over)*
- "A cartoon burst of pigeons. Cinematic."
- "The pigeons erupt like confetti."
- "All the pigeons left. They're going to tell everybody."
- "*Fwoom!* Pigeons."
- "A dozen pigeons take flight. A thirteenth stays and watches."

`fight.point_laugh.tanner` *(Jules does Point & Laugh at a defeated Tanner\*; allowed, because it's punching up; brief: "red-faced reaction")*
- TANNER\*: *(red-faced)* "Stop pointing! It's *rude!*"
- TANNER\*: "I'm not red! It's the lighting!"
- TANNER\*: "...Is it that funny? Okay. It's a little funny."
- TANNER\*: "Please stop. My sash is *damp.*"
- TANNER\*: "I *said* I yielded. You're being *tacky!*"
- TANNER\*: "Okay, laugh. See if I care. *(I care.)*"
- TANNER\*: "That finger is the most powerful weapon in the cafe."
- TANNER\*: "Please stop. I'm going to cry. In a manly way."

### F6. Losing (Jules is knocked down, or time runs out; **no game over**; the brief says the fight can't soft-lock and ends within 60 seconds)

`fight.lose.jules` *(Jules, on his back, still funny)*
- "I'm fine. I'm resting. Strategically."
- "The sky is very blue. I should look at it more."
- "I'd like to lodge a complaint with the railing."
- "That was a *tactical* nap."
- "I'm not down. I'm *reflecting.*"
- "Ow. ...Worth it? ...Maybe."
- "The ground is a lot closer than I remember."
- "Tell my mother I fell with *honor*. And with my sandwich."
- "I'll get him next time. Or the time after that."
- "Good news: I'm not dead. Bad news: I'm *sore.*"

`fight.lose.tanner` *(Tanner\* gloats, friendly-silly, then helps up or just leaves)*
- "Behold! The Lord of the Steps *prevails!*"
- "You were a worthy foe. Not *that* worthy."
- "Don't let this get you down. ...Pun intended."
- "I'm going to tell everyone about this. They won't believe me."
- "Let this be a lesson: never mess with a man in a sash."
- "I'd help you up, but I have *poise* to maintain."
- "Okay, fine. I'll help. But I'm doing it *dramatically.*"
- "Don't tell my mom I did that. She thinks I'm a *barista.*"

`fight.lose.crowd`
- "Awww."
- "That's gonna leave a mark. A small one."
- "We saw nothing."
- "Rematch! Rematch!"
- "Someone get him a muffin."
- "That was *brave.* Stupid. But brave."

`fight.lose.pip` *(Pip\* helps Jules up; earnest)*
- PIP\*: "Are you okay?! I'll get you a muffin!"
- PIP\*: "You were *so* close! The bag's fine! The bag's *fine!*"
- PIP\*: "I'm going to fix this. I have a *plan.* It's a bad plan."
- PIP\*: "Please don't be sad. I'm *proud* of you."

`fight.timeout` *(60-second soft-lock guard: the fight just ends)*
- "A bell rings somewhere. The fight is over. Nobody knows who rang it."
- "Both fighters look at the clock. A nice moment of mutual exhaustion."
- "The sun sets. The railing is still there."
- "A truce, by exhaustion."
- "A very slow wind blows. The fight is done."
- "A pigeon lands between them. The fight ends out of respect."

### F7. Fleeing and walking away (the "walk away" ending and the "beg off" option; no shame, just flavor)

`fight.walk_away.jules` *(Jules chooses not to fight)*
- "I have a bus to catch. A metaphorical bus."
- "I'd love to stay, but I'm needed *elsewhere.*"
- "Some battles aren't worth the dry cleaning."
- "Not today, destiny. ...Not today, *Tanner.*"
- "I'm going to go. Quickly. Casually. With purpose."
- "There's a time to fight and a time to be in a different place."
- "I have an essay. It's a great excuse."
- "Look, I'm just passing through."
- "Tell Pip I'm sorry. I'll make it up to him."
- "Fighting's overrated. Latte's not."

`fight.walk_away.tanner`
- "Smart man! Knows a lord when he sees one!" *(file 03, build)*
- "He runs! The Lord of the Steps *prevails!*"
- "Don't forget to tip your lord on the way out."
- "A fine retreat. Well executed."
- "You're a coward. ...A *wise* one."
- "Run, little squire! Run!"
- "That's right! Back to your little *lectures!*"
- "Come back when you've leveled up!"

`fight.walk_away.crowd`
- "Boo."
- "Awwww."
- "He's leaving?!"
- "Aw, come on."
- "That's okay. We understand."
- "Honestly, same."

`fight.beg_off` *(Jules, mid-fight, says "okay, okay, enough"; the fight ends in a comedic standoff)*
- "Truce! I call a truce! I have a snack!"
- "Time out! Time out! This sign is heavy!"
- "I yield. I yield to the sign."
- "Okay. I'm out. You win. I'll... go get a muffin."
- "Gentlemen, can we *talk*?"
- "Hold, hold. My honor is intact, my sleeves are not."
- "I surrender. To the *railing.*"
- "This was fun. Never again."

### F8. A tiny "after-the-fight" set (reputation barks; ambient)

`fight.after.firstyears`
- "That's the guy! The one who saved Pip's bag!"
- "Sir Jules! Sir Jules!"
- "He's the one who got Tanner\* to *yield.*"
- "I heard he did a *backflip.* ...I'm not sure that's true."
- "He's, like, a legend."

`fight.after.seniors`
- "Watch it, railing guy."
- "Don't mess with Tanner\*'s sash."
- "Tanner says he *let* you win."
- "Nice work. Don't tell him I said that."
- "That was... *acceptable.*"

---

## G. The Python lab (`labs/last_bus.json`): hints, flavor and screens `[NEW, needs Issac OK]`

**What matches the real lab (read-only from `labs/last_bus_lab.py` and `file 05`):** the player writes `analyze(rows)` and returns a dict with **`dean_avg`**, **`faulty_rows`**, **`corrected_avg_by_stop`**, **`busiest_stop`**. Columns include `route`, `stop`, `boardings`, `sensor_ok`, `manual_count`. Every value is a string. The brief's `last_bus.json` sample uses simpler hint words ("SENSOR=DROP", "CLIPBOARD"); **this file follows the real lab's names** (`sensor_ok`, `manual_count`) so a hint never mentions something the player can't see. (Flagged in section I.)

**Hint rules (brief §2: "hint" shows the next one, no penalty):**
1. **Tiered:** each step has three tiers: **nudge** (a question), **clearer** (names the idea), **strong** (explains *why*, names the tool, and still gives **no solution code**; at most a tiny syntax reminder such as "text needs `int()`").
2. **Never** the finished function. Never a copy-pasteable loop.
3. **Always in-world:** each tier comes from a different joke "oracle" (brief: "The Oracle of Delphi says: skip the DROP rows").
4. **Advance by failure:** after a failed `submit`, the first `hint` targets the *first failing check*. Repeated `hint` calls escalate that step from nudge to strong. When a step is exhausted, the next `hint` moves on.
5. `hints_used` is tracked and has **no penalty**.

### G1. The oracles (who says what)

| tier | oracle | personality | shown as |
|---|---|---|---|
| nudge | **The Pythia** (Python's namesake, a very patient priestess) | answers with a question | `The Pythia asks: …` |
| clearer | **Athena** | strategic, brief | `Athena advises: …` |
| strong | **Hermes** | the god of transit, fast, a little smug | `Hermes, god of the transit log, says: …` |
| (wrong guess) | **Cassandra** | always right, never believed | `Cassandra warns: …` |
| (fix-it) | **Hephaestus** | gruff, practical, loves tools | `Hephaestus grunts: …` |

### G2. The hint ladder, step by step (21 hints across 7 steps)

**Step 1: Filter to the last bus**
- NUDGE: The Pythia asks: "How many routes are in this file? Which one is on trial?"
- CLEARER: Athena advises: "Keep only the rows where `route` is `"LAST"`. The daytime bus isn't the defendant."
- STRONG: Hermes, god of the transit log, says: "The dean's whole claim is about one route. If you average *everything*, you're measuring the wrong bus. A list comprehension or a loop with an `if` will keep just the LAST rows."

**Step 2: Numbers are text**
- NUDGE: The Pythia asks: "What does `"4" + "1"` become?"
- CLEARER: Athena advises: "Every value arrives as text, like a raw CSV. Turn numbers into whole numbers before you add or compare."
- STRONG: Hermes says: "`"4" + "1"` is `"41"`, not 5. Wrap a column in `int(...)` before you do math. If it's blank, don't convert it. A blank can't be a number."

**Step 3: Find the broken sensor rows**
- NUDGE: The Pythia asks: "A counter that shows zero: is that *nobody rode*, or *nobody counted*?"
- CLEARER: Athena advises: "Rows where `sensor_ok` is `"0"` are rows where the machine was broken. Count those rows: that's `faulty_rows`."
- STRONG: Hermes says: "The sensor flag is also text. Compare to the string `"0"`, not the number 0. Counting a filtered list is `len(...)`. Each faulty row is a night the machine said nobody rode."

**Step 4: Use the driver's clipboard**
- NUDGE: The Pythia asks: "When the machine is broken, who else counted?"
- CLEARER: Athena advises: "The driver's tally is `manual_count`. When the sensor failed, use that number instead of `boardings`."
- STRONG: Hermes says: "For each LAST row, pick *one* number: `manual_count` if `sensor_ok` is `"0"` and the clipboard isn't blank, otherwise `boardings`. Do that choice *before* you average. Otherwise you're averaging a broken machine."

**Step 5: Averages by stop**
- NUDGE: The Pythia asks: "How would you keep a running total for each stop?"
- CLEARER: Athena advises: "Use two dictionaries keyed by stop: one for totals, one for counts. Divide at the end."
- STRONG: Hermes says: "Loop once. For each row, add its number to `totals[stop]` and bump `counts[stop]`. When the loop is done, divide each total by its count and round to 2 places. Don't divide inside the loop. That's an average of averages."

**Step 6: The busiest stop**
- NUDGE: The Pythia asks: "Once you have the corrected averages, who's on top?"
- CLEARER: Athena advises: "Pick the stop with the highest *corrected* average. Not the raw one."
- STRONG: Hermes says: "Python's `max` can choose a dictionary key *by its value*; look up its `key=` argument. Use the corrected dictionary you already built. If you use the raw numbers, you'll crown the wrong stop."

**Step 7: The return shape and the rounding**
- NUDGE: The Pythia asks: "What does the grader expect to get back?"
- CLEARER: Athena advises: "Return a dict with four keys: `dean_avg`, `faulty_rows`, `corrected_avg_by_stop`, `busiest_stop`."
- STRONG: Hermes says: "Average numbers round to 2 decimal places: `round(x, 2)`. `faulty_rows` is a plain whole number. `corrected_avg_by_stop` is a dict of stop → rounded average. Spelling matters: the keys are exact."

### G3. The brief's generic `hints` array (matches `res://data/labs/last_bus.json`; 8 ordered one-liners if Gamer Grok wants a flat list instead of per-step tiers)

`lab.last_bus.hints`
1. "The Pythia says: keep only the `LAST` route rows."
2. "Athena says: the numbers are text. Turn them into ints."
3. "Hermes says: a broken sensor writes zero. That's not 'nobody rode.' It's 'nobody counted.'"
4. "Athena says: `manual_count` is the driver's tally. Use it when the sensor failed."
5. "The Pythia asks: how do you average per stop? Totals, counts, divide at the end."
6. "Hermes says: pick the stop with the highest *corrected* average."
7. "Athena says: return a dict with exactly four keys. Round to 2 places."
8. "Hephaestus grunts: run it on three rows first. Then run it on all of them."

### G4. Wrong-guess flavor (Cassandra; shown on a failed check, one per fail, no repeats)

`lab.cassandra`
- "Cassandra warns: 'You forgot the broken sensor.' (Nobody ever listens to Cassandra.)"
- "Cassandra warns: 'Your average includes the daytime bus.' (It's fine. I'm sure it's fine.)"
- "Cassandra warns: 'That's text, not a number.' (She said it twice. It didn't help.)"
- "Cassandra warns: 'You've counted the zeros as riders.' (A tragic and foreseeable error.)"
- "Cassandra warns: 'The busiest stop is not that one.' (She's *always* right.)"
- "Cassandra warns: 'That dictionary has no divisions yet.' (She tried.)"
- "Cassandra warns: 'You forgot to round.' (Nobody ever forgets *rounding* and lives.)"
- "Cassandra warns: 'The manual count is blank on some rows.' (Don't convert a blank. She tried.)"
- "Cassandra warns: 'Your function returns nothing.' (Silence is a bad return value.)"
- "Cassandra warns: 'You're averaging the average.' (A prophecy of woe.)"

### G5. Fail flavor (after a failed `submit`; one line above the build's check list)

`lab.fail`
- "Not yet. The Oracle sighs, but kindly."
- "Not quite. The gods are patient. Mostly."
- "Close, but the bus keeps going."
- "The tests say no. The tests have been wrong before. They aren't now."
- "Your function has been judged. It was found *interesting.*"
- "An earnest attempt. The grader remains unmoved."
- "That's a start. The finish line is a little further."
- "The grader has notes."
- "Somewhere, a bus driver shakes his head. Gently."
- "Nothing is broken that can't be fixed."
- "The suite is red. Red is a *learning color.*"
- "Even Hermes took a wrong turn once."

### G6. Pass flavor (score ≥ 0.75; one line above `TOOL UNLOCKED`)

`lab.pass`
- "Suite green. The Oracle is pleased. (It doesn't get out much.)" *(file 05)*
- "The grader nods. A small, grudging nod."
- "You did it. The bus is no longer empty on paper."
- "Hermes smiles. It's rare."
- "Athena approves. She's making notes in a tiny book."
- "The ledger is balanced. The ledger is *thrilled.*"
- "Your function is correct. Your function is also elegant. That's two for one."
- "Green across the board. Somewhere, a statistician cheers quietly."
- "The Oracle has seen your work. It says: 'Huh. Okay.'"
- "A passing grade, a good deed, and a solid *Tuesday.*"
- "The clipboard has been vindicated."
- "That's a pass. The dean won't like it. We do."

`lab.pass.perfect` *(1.00)*
- "Perfect score. Somewhere, a statistics professor felt a warm breeze and didn't know why." *(file 05)*
- "A flawless run. The Oracle has no notes. This has never happened."
- "100%. The gods have run out of adjectives."
- "Perfect. Please don't let it go to your head. It's a small head."
- "Hermes just did a cartwheel. Ignore it."
- "All checks green. Hephaestus is polishing a trophy."

`lab.pass.partial` *(0.4–0.74, close; encouraging)*
- "Almost! Two checks passed. The others are just shy."
- "Strong effort. The Oracle sees a pass on the horizon."
- "A partial pass. A partial victory. A *full* effort."
- "You're really close. Don't stop now."
- "Half the bus is on the road. The other half needs a push."
- "The tests like your start. The finish is a little shy."

### G7. Error flavor (extra pool; **keep the real error text from file 05 first**, then one of these lines after it)

`lab.error.syntax`
- "The Oracle can't read that line. It's gentle about it."
- "A tiny typo has brought down an empire."
- "Python is picky. Like a cat. Like a *very literal* cat."
- "Check the colon. It's usually the colon."
- "A missing bracket: the smallest villain."
- "The Oracle blinks. 'Is that... a sentence?'"
- "Syntax errors: the exercise bike of programming."
- "Count your parentheses. Then count them again. Then ask a friend."
- "That isn't a bug. It's a *typo wearing a bug costume.*"
- "Nothing ran, which means nothing broke."

`lab.error.timeout`
- "Your code is still running. It has been running for a *very* long time."
- "A loop that never ends: the Sisyphus special."
- "The sandbox pulled the plug. Gently."
- "Infinite loop detected. The gods are aware."
- "Time's up. The bus has left without your code."
- "Look for a `while` that never stops, or a loop that isn't moving."

`lab.error.empty_return`
- "Your function returned nothing. The Oracle appreciates the *silence*, but needs more."
- "A return value of `None`. Technically honest. Practically unhelpful."
- "Your function ended without returning anything. It's like a bus that never arrives."
- "Add a `return`. Please."
- "The grader asked for a dict. You gave it *vibes.*"
- "Return something. Anything. A dict. The grader's begging."

### G8. The first-time `lab` and `hint` and `submit` moments

`lab.open.first` *(prints once, after the build's two lines)*
- "The Oracle clears her throat. 'Take your time. The bus isn't going anywhere. It's the *last* one, after all.'"
- "Pythia here. I'll answer questions with questions. It's a whole thing."
- "Welcome to the lab. No pressure. Some pressure. Mostly vibes."

`lab.hint.first`
- "Ask and the Oracle shall answer. Eventually. Vaguely."
- "Hint requested. The Oracle is *delighted.*"
- "A hint, free of charge. The gods are generous today."

`lab.hint.exhausted`
- "The Oracle has told you everything she knows. The rest is yours."
- "No more hints. Now it's just you and the code. And a little hope."
- "Hephaestus grunts: 'Run it on three rows. See what breaks.'"
- "That's all the hints. Time to try."
- "The Oracle is out of riddles. She's very sorry."
- "All hints used. No shame in it. Hermes uses a map."

`lab.submit.first`
- "Submitting to the grader. Please hold. The grader is dramatic."
- "Your code has been sent to the Oracle's chambers. She's reading it."
- "Running tests. This might take... a second."
- "First submission! A rite of passage."
- "The sandbox runs your code. Nobody gets hurt. Not even the bus."

`lab.submit.repeat` *(2nd+ submit in one session)*
- "Back again! The grader recognizes you."
- "Another try. The gods are watching. *Encouragingly.*"
- "The grader is warming up. It's heating its coffee."
- "Try number {n}. Every try is a better try."
- "The Oracle's door is open. Come in."
- "Retry! Third time's the charm. Probably."

### G9. The lab brief email and the unlock screen

**`mail` command, alternate brief** (an addition to file 05's message 1; pick one or use both)
- FROM: `ADA*` (CS 101) · SUBJECT: "Lab 1: The Last Bus Runs Empty?"
> Hi Jules. The dean says the last bus runs empty. I'd like you to check. Don't trust the sensor. Don't trust the dean. Trust the *data*. Use `analyze(rows)` and return four things (see `lab`).
> If you get stuck, type `hint`. The Oracle's good with riddles. I'm better with office hours.
> — Prof. Ada\*, CS 101

**The unlock screen** (brief: "NEW ARTIFACT ACQUIRED", Greek-style name in small print; stays clean coral and gold)
- Title: `NEW ARTIFACT ACQUIRED`
- Name: `HarborNet Transit Log Parser`
- Small print: `(a.k.a. "Hermes' Ledger")` *(brief)*
- Flavor line (pick one): 
  - "Reads the log so you don't have to. (You still do.)"
  - "A ledger that remembers every bus. Even the ones the dean forgot."
  - "Found in a lab. Won in a lab. Lives in a lab."
  - "A very small, very honest tool."
  - "It only cuts cardboard. It cuts it *very well.*"
  - "Forged by Hephaestus. Delivered by Hermes. Bugs by Python."
- Toast after: `TOOL UNLOCKED: harbornet_transit_log_parser (type transit)`

### G10. CampusOS offline (brief: "CampusOS offline" instead of freezing; **keep the real fix steps**, add one friendly line before them)

`lab.offline`
- "The Oracle is asleep. Wake her up with the instructions below."
- "CampusOS is out for lunch. Here's how to wake it."
- "The server is dreaming. Gently tap it."
- "Hephaestus is on break. The forge is cold."
- "No answer from the Oracle. Try the steps below."
- "The temple is empty. We need to light the lamps."
- "Offline. Not broken. Just napping."
- "Cassandra warned you about this. Nobody listened. Try the steps below."

### G11. Sample `labs/last_bus.json` shape (illustration only; Gamer Grok decides the final shape)

```json
{
  "id": "last_bus",
  "title": "Does the last bus run empty?",
  "brief_from": "Prof. Ada*",
  "hints": [ "...8 one-liners from G3..." ],
  "hints_by_step": {
    "filter_last":    ["nudge", "clearer", "strong"],
    "text_to_int":    ["nudge", "clearer", "strong"],
    "faulty_rows":    ["nudge", "clearer", "strong"],
    "manual_count":   ["nudge", "clearer", "strong"],
    "avg_by_stop":    ["nudge", "clearer", "strong"],
    "busiest_stop":   ["nudge", "clearer", "strong"],
    "return_shape":   ["nudge", "clearer", "strong"]
  },
  "hints_by_check": {
    "dean_avg": ["filter_last", "text_to_int"],
    "faulty_rows": ["faulty_rows"],
    "corrected_avg_by_stop": ["manual_count", "avg_by_stop"],
    "busiest_stop": ["busiest_stop"]
  },
  "unlocks": "harbornet_transit_log_parser"
}
```

---

## H. The last-bus essay hearing (`evidence.json`): evidence cards, the dean's claims, Gus\* `[NEW, needs Issac OK]`

Brief §4: evidence cards (`clipboard_count`, `sensor_drop`, `closers`) are presented against the dean's two claims: **"Nobody rides the last bus."** and **"The sensor counts are accurate."** A correct card makes the dean wobble (brief: tiny thunderclap, the toupée lifting); the hearing is staged like a Greek tribunal under a cardboard Zeus mural. These are one-liner pools. The longer hearing is in file 04.

### H1. Evidence card pickup toasts (`evidence.pickup.<id>`)

`evidence.pickup.clipboard_count` *(brief label: "Gus\*'s clipboard says 6 riders")*
- "Evidence: Gus\*'s clipboard. The driver counts what the machine can't."
- "A clipboard, a pencil, a number. A *real* number."
- "Evidence acquired: the driver's tally."
- "Gus\* keeps a notebook. The dean doesn't know it exists."
- "A sheet of paper. A small miracle."

`evidence.pickup.sensor_drop` *(brief label: "Sensor dropped to 0 that night")*
- "Evidence: the sensor dropped to zero that night. It wasn't empty. It was *blind.*"
- "A broken counter, caught in the act."
- "Evidence acquired: the sync-ping. Not a ghost. A glitch."
- "The sensor said 'no.' The clipboard said 'six.' Somebody's wrong."
- "Hermes' Ledger found a gap. A *glaring* one."

`evidence.pickup.closers` *(brief label: "Cafe closers ride it home")*
- "Evidence: cafe closers ride it home. They count too."
- "The people who clean up the city ride the last bus."
- "A bus with riders is a bus that matters."
- "Nurses, dishwashers, bakers. The late shift is the full shift."
- "Evidence acquired: the people the number left out."

### H2. The dean's claims (the dean's lines; the dean is a pompous, unnamed placeholder)

`hearing.dean.claim`
- "Nobody rides the last bus." *(brief, claim 1)*
- "The sensor counts are accurate." *(brief, claim 2)*
- "Data never lies, and neither do I."
- "We've run the numbers. The numbers are *clear.*"
- "I have a sign. It says 'University.' That's evidence enough."
- "The bus is empty. I've *seen* it. Once. From a car."
- "I'm told the bus has a *ghost.* I don't believe in ghosts or buses."
- "I'm a very busy man. Please keep it brief."

### H3. Present a correct card (the dean wobbles; one thunderclap; the toupée)

`hearing.dean.wobble`
- "*(thunderclap)* The dean's toupée lifts. Slightly. Respectfully."
- "The dean takes a step back. His chair doesn't."
- "A tiny bolt of lightning. The mural of Zeus winks."
- "The dean adjusts his collar. His collar adjusts him."
- "'That's... a very good point,' says the dean, to nobody."
- "The dean looks at his notes. His notes look back."
- "*(gentle thunder)* Even the cardboard Zeus seems impressed."
- "The dean's face does something a face shouldn't."
- "'I... may have been hasty,' says the dean. His toupée agrees."
- "A small gasp from the gallery. A very *educated* gasp."

### H4. Present a wrong or weak card (gentle; no scolding; never a game over)

`hearing.dean.shrug_off`
- "The dean waves it away. 'Interesting. Irrelevant.'"
- "The dean says 'noted,' which means 'forgotten.'"
- "That card didn't land. Try another."
- "The mural of Zeus yawns. Politely."
- "The dean smiles. It's not a kind smile."
- "A swing and a miss. The judges are patient."
- "That card is true, but it's not *that* kind of true. Try again."
- "The thunder holds. The toupée stays."

### H5. Gus\* the driver tells it like an epic voyage (interview one-liners; brief: "Twenty-eight nights I sailed that loop, like Odysseus…")

`interview.gus.odyssey`
- "Twenty-eight nights I sailed that loop, like Odysseus…"
- "Ten stops, one driver, no Wi-Fi. That's an *odyssey.*"
- "I've seen the nurses, the bakers, the dishwashers. The Sirens don't ride this bus. They go by taxi."
- "I've steered through fog, rain, and a very confused moose. All for the people."
- "My clipboard is my compass. My bus is my ship."
- "I've logged every rider. Names, faces, snacks."
- "The last bus doesn't leave. It *sails.*"
- "Every night, the same route. And every night, a different story."
- "I don't need a sensor. I need *eyes.*"
- "You know what the dean's seen? A map. You know what I've seen? The *sea.*"
- "I'm not saying I'm a hero. I'm saying I'm *consistent.*"
- "They call it the ghost bus. I call it the *good* bus."

### H6. Hearing results (end-of-hearing one-liners; brief: 2/2 → bus saved; else revise)

`hearing.result.win` *(2/2)*
- "The tribunal rules: the bus stays. The dean's toupée stays too, for now."
- "Order restored. The last bus lives to sail another night."
- "Zeus nods. The mural nods. Everybody nods."
- "Verdict: the bus runs. The riders count."
- "A victory for the clipboards. And the closers."

`hearing.result.partial` *(1/2; gentle)*
- "A good start. The dean is shaky, but standing."
- "One claim stands, one falls. Revise, and finish the job."
- "The tribunal is *interested.* Give it more."
- "Half a win is still a win. Half."

`hearing.result.none` *(0/2; "go find some", not a game over)*
- "Nothing yet. The dean is smug. Go find some evidence."
- "The tribunal listens politely. Then looks at its watch."
- "You've got a point. Now you need a *proof.*"
- "Try again. The clipboard is waiting."
- "Not yet. But you can revise. Once."
- "A gentle nudge: ride the bus, ask Gus\*, run the parser."

`hearing.revise.prompt`
- "You get one chance to revise. Use it wisely."
- "Rewrite. The evidence you missed is highlighted."
- "One more draft. Make it count."
- "The tribunal grants a revision. Don't waste it."

---

## I. Open questions and drop-in notes

### I1. For Issac
1. **Are the three new keys OK?** `taunt.scifi` (a third taunt style next to the brief's `knight` and `greek`), the six-oracle hint voices (Pythia, Athena, Hermes, Cassandra, Hephaestus), and `hearing.*` one-liners. They're all new.
2. **Does Mara get scored aloud?** Take A "Coach" scores gestures out loud ("Dramatic Bow: 9/10"). Take B "Keeper" nods and says one quiet line. Both are written in C4. Pick when C17 is decided.
3. **Is Point & Laugh at a senior OK?** It's the one punching-up gesture. Tanner\*'s red-faced reaction is from the brief. The wheel blocks it at first-years and staff.
4. **"Percival the pigeon" and "Linda the plant"**: small running gags, placeholders. Keep, rename or cut?
5. **The Fart gag.** The brief mentions Fable's Fart gesture. I kept it as a *joke in Mara's rulebook* ("Fart: disqualified") and put **no Fart on the wheel**. If Issac wants it as a seventh gesture, I can write the lines.

### I2. For Gamer Grok (read-only suggestions)
1. **Lab hints:** the brief's `last_bus.json` sample mentions `SENSOR=DROP` and `CLIPBOARD`. The real lab uses `sensor_ok` and `manual_count`. These hints use the **real** names. Update the JSON sample or this text, whichever is easier.
2. **Dedup:** pools are written to avoid immediate repeats. If a pool has fewer than 8 lines left, reshuffle.
3. **Tone marks:** `qualify()` tones come from section C1/C5. `point_laugh` at kids and staff is **blocked**, not "cruel", so the Habits system never sees a tone mark from a gesture the player couldn't have actually done.
4. **Never aimed at following:** section D2 gestures are NPC reactions to what Jules did. None makes an NPC walk toward him.
5. **Keys are paste-ready.** Every code key in this file (`gesture.*`, `hangout.*`, `taunt.*`, `fight.*`, `lab.*`, `hearing.*`, `interview.*`, `evidence.*`, `move.*`) is a flat array. Section headers show the key and the bullets are the entries in order.

### I3. Pool-size note
Most pools are 8–15 lines. A few are smaller on purpose (the six-line `lab.error.timeout`, the quiet-beat pools, the per-type gesture cells, where two lines per cell × five types gives ten per gesture), and a few are deliberately long (the myth-trivia table has twelve items with three lines each).
