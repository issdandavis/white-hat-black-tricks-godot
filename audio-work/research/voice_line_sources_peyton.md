# Voice-line source notes for MELON DIABLO

Peyton, 5 Dec 2026, afternoon Pacific Time. **Read-only harvest.** One new file (this one). Nothing else in `audio-work/` or elsewhere was edited.

These are **source hooks** for spoken NPC chatter and main-character lines in *White Hat, Black Tricks*: existing quotes, paraphrases, catchphrases, and setting details, each with a path. They are **not** a replacement for the already-written line sheets. Prefer those when you write VO:

- `docs/writing/11_vo_scripts_v2.md` — tightened VO sheet already addressed to you (v1 is the longer untouched draft).
- `docs/writing/20_voice_casting.md` — voice notes, ElevenLabs stand-ins, signature lines, inspector one-liners.
- `docs/writing/19_voice_review.md` — per-character voice rules and cuts (drop "vibes," brand names, Ace Attorney "Hold it").

Almost every writing file is still a **draft for Issac to review**. Nothing there is in the Godot build unless marked *(build)*. Placeholder names keep a `*` (Gus\*, Theo\*, etc.). **C17** (Mara's personality: Take A "Coach" vs Take B "Keeper") and **C09** (no named villain) are still open.

Tone to keep: PG, playful, Fable-style. Greek gods, knights, adventure, sci-fi. No edgy dark-arts. Jokes punch up. Jules stays grounded and masculine; costume/knight voice is for taunts and special beats, not his default. Specific objects over big feelings; one dry joke, then a quiet beat. Dialogue rules: `docs/lore/lore_and_tone_bible.md` §4.7 and `docs/TEAM_BOARD.md`.

**Canon names (flag, don't silently "fix"):**

- **Nate Briggs** replaces **Marcus Webb** (the staffer Jules writes back on the Name Log).
- **Riley Cho** replaces **Dev\* / Dev 3B**.
- The empty bus stop is **Old Clinic**. **Harbor End is the town**, not the stop. Some older lines and `godot_slice/data/evidence.json` may still say "Harbor End" for the stop; flag those.
- The game's Mara is **not** the Mara from *The Miracle Was The Memory* (Issac, 4 Dec 2026). Do not borrow the book Mara's traits.
- Season: the build is **summer**; some older docs say fall. Prefer lines that don't name a season.

**Skipped on purpose:** Issac's published books (*The Six Tongues Protocol*, *The Miracle Was The Memory*, *Witnessed*), including `docs/writing/08_six_tongues_mining.md` and `docs/writing/source/six_tongues_protocol_book1.*`. Chief of Staff is covering the books in ElevenLabs Reader. *Witnessed* adult/self-harm material is never used. Room photos are off-limits and were not used.

---

## Jules

Dry, quick, a little tired; honest when it counts. The straight man in the Hearing. Jokes live in the knight / Greek / sci-fi **taunt pools**, not in his everyday voice. Effort sounds matter (couch-push *Hnng*). Age 20–24; clean American mid-range, a little rasp when he strains. (`19_voice_review.md`, `20_voice_casting.md`)

- Effort / pride: "Hahh. It moved." / "Ow. Fine. I'm fine." — `docs/writing/11_vo_scripts_v2.md` (`vo_j_eff_*`)
- Knight taunts (special beat, not default look): "Unhand the satchel, foul knave!" / "By my honor, and my slightly damp sleeve, release it!" / "I challenge thee, Lord of the Steps, to a duel of manners!" / "Order is restored. The bag is safe. The cafe may resume its latte." / "Hades called. He says the line for you is short." — `11_vo_scripts_v2.md`; auditions in `20_voice_casting.md`
- Hearing (straight, short): he presents cards and proposes the silly Recess penalties (see hooks below). Button: "Free lunch at the Union, for life." / "A stern look from Ottilie." / "Dust the cardboard Zeus." — `docs/writing/13_essay_hearing.md`
- First-year energy, not a lecturer. Design seed: hobby can be darts, chess, or video games — `Chapters/01_Arrival/03_Character_Design.md`

## Mara

Cafe lead; tells Jules where to get off the bus. **C17 is open — write both takes, don't pick.** Take A "Coach": crisp, low, warm underneath; scores gestures out loud; numbers as **words**, never digits. Take B "Keeper": very few words, a rare real laugh, a nod. Same person, two volumes. (`19`, `20`) Do not use book-Mara idioms ("bread-and-butter" was flagged).

- Take A scores: "Thumbs up. Baseline. Five out of ten." / "Safe. Boring. Appreciated." / "Dramatic Bow. Nine out of ten." (audition; some drafts say 8/10) / "A salute? In my cafe? ...Permission granted." / "Big energy. No receipt." / "Use your words, new kid." — `11_vo_scripts_v2.md`, `02_mara_cafe_counter.md`
- Take B: "Fair." / "That one... I like." — `20_voice_casting.md`
- Counter and lunch *(some are build)*: "See the rider counter by the door? Dead for weeks." / "This is my favorite part of the day. Nobody needs anything from me for eleven minutes." / "The dean wants a four-year sign. I want a bus at midnight. We'll see who wins." / "You eat like a raccoon. A polite raccoon. But a raccoon." / "Sit. The essay can wait ten minutes." *(build)* / protecting Benji: "He's new. You'll get your drink. You won't get to talk to him like that." — `02_mara_cafe_counter.md`
- Latte menu flavor: "One latte. Hephaestus forges it with love and steam." — `02_mara_cafe_counter.md`
- Look note for VO only: Graphy 2 checked her look; default stays grounded (no skateboard in the shipped default; C15 still open). — `docs/research/graphy2_mara_look_and_names.md`

## Izack Thorne (Prof.)

**Same Izack** as Issac's 528-page Everweave campaign: elven warlock, dimensional storage magic, later the Architect. In *this* game he is a warm, tired, chalk-covered professor at Harbor State. Humor is dry and self-aware; he describes feelings in academic language, then undercuts himself. Short sentences; a pause before the punchline. Magic shows **lightly** (a mug from a sleeve, chalk from nowhere) unless Issac asks for more. Faint Irish lilt is an open question in `20_voice_casting.md`.

### Game drafts (use these first)

- Door / office hours: "Door's open. It always is. The hinge needs calibrating. I've given up." / "Don't tell me what the program does. Tell me what it's for." / "That one's waiting for somebody." (the mug) / "Office hours reset one try. That's a rule I made in a good mood. Go. Be curious at it." / "Also a fine answer." — `14_izack_office_hours.md`, `11_vo_scripts_v2.md`
- Tea from the sleeve: he reaches into a sleeve that is not deep enough and brings out a chipped mug. "Tea? It's a mint of some kind. The label has been wrong since the Tuesday I bought it." If taken: "Good. Don't ask where it grows." If declined: "Fair. The offer stays open, like the door. It's a whole philosophy." — `14_izack_office_hours.md`
- Chalk: "I once spent a whole week patting my pockets for chalk. Chalk means I can write an equation. An equation means the world is still something I can think about." / "I've found since that a good piece of chalk is a small act of faith." / produces chalk from behind Jules's ear: "It's a very good stick." — `14_izack_office_hours.md`
- Teaching: "Division by zero. A beautiful sentence. It means: you asked a question of nothing." / "Everything in your count is something that *happened*. Where's the thing that stopped?" / "Do you know the oldest bug? It's 'I assumed.'" / "Ha. No one is. That's the secret. Everyone is making it up with a straight face and a decent mug." — `14_izack_office_hours.md`
- Quiet (no joke on top), if Jules named riders without consent: "Did the nurses say you could put their shifts on a page?" — `14_izack_office_hours.md`; Hearing echo in `11_vo_scripts_v2.md` (`vo_ht_tainted_quiet`)
- DM habit, useful for office hours and tabletop: he answers with "What would you like to do?" — hook H6 in `07_izack_campaign_mining.md`

### Everweave / Notion (same man, earlier life; keep PG and light)

Campaign export already mined, with romance, religion, and a self-harm-adjacent joke left out: `docs/writing/07_izack_campaign_mining.md`, source `docs/writing/source/everweave_izack_campaign.txt`. Notion character pages (no *White Hat* game pages turned up):

- Personality: "I'm not nervous. I'm... recalibrating my social engagement parameters." / "I could be wrong, and often am, but the resonance patterns suggest..." (over-explanation opener) / "I've been contemplating — that is, the theoretical frameworks suggest — oh, blast it all. I'm terrified. There. Happy now?" / Core line: "Magic isn't about power. It's about connection." — [Izack Thorne - Character Profile](https://app.notion.com/p/3ecf96de82e581109c40d864b423950b), [Izack Elion Thorne — The Architect of Realms](https://app.notion.com/p/38cf96de82e5816b8c4ef61fbea71efa)
- Polly on him: "Your thinking registers on most seismographs." / "Izack, whose sense of time is as linear as a dropped thread." — same Notion profile
- Specialty: dimensional storage; Unseen Servant made from sand and seawater; "memory like a book with pages slightly out of order" (campaign p4). — `07_izack_campaign_mining.md`
- Storage / stubborn-equipment hook (inventory that sulks when you try to equip a boring item) is `[NEW, needs Issac OK]` — 07 H5. Keep Jules's default look grounded if you use it.

Drive had several copies of a Six Tongues lore bible and a D&D character extract; I did not quote the published-book bible, and I skipped non-PG early campaign asides. Use 07 + the Notion profiles above.

## Gus\*

Late 50s–60s bus driver; gravel and patience. Believes every word and knows it's funny. Keeper of the 23:45 clock and the clipboard. Needs **short idle barks** (review hook, not fully written). Placeholder name.

- Build / existing: "Clipboard tally, every run. The counter? Decorative." / "Last bus leaves Cafe Row 23:45, rain or shine." — `06_laundromat_barks_and_pc_ui.md`, also in the Godot town roster as existing copy
- Proposed boarding / night: "Exact change or a smile. Change preferred." / "Sit anywhere. Not the back left. Back left is mine in spirit." / "Hold on. I take corners like a chariot race." / "Last run. Nobody's late on my bus. Late people are just early for tomorrow." / After two last-bus rides, just: "Evening, regular." (high praise; no joke after it) / "Bus is asleep. Don't wake her." / Suggested idle: "Mind the step. It's older than I am." — `06_laundromat_barks_and_pc_ui.md`, `19_voice_review.md`
- Odyssey pool (Hearing / interview): "Twenty-eight nights I sailed that loop, like Odysseus, but with more potholes." / "My clipboard is my compass. My bus is my ship." / "The Sirens don't ride this bus. They go by taxi." / "They call it the ghost bus. I call it the good bus." / "You know what the dean's seen? A map. You know what I've seen? The sea." — `11_vo_scripts_v2.md`
- Old Clinic (canon stop name): "Old Clinic? Nobody. Not since they moved the clinic up to Union Steps. I wave at the empty shelter. It doesn't wave back." — `04_last_bus_essay.md` (`eb_g9`). Flag any line that still calls this stop Harbor End.
- Gallery hints in Recess, Round 2: "Statement two. 'One assumes.' Sounds like nobody asked." — `13_essay_hearing.md`

## Theo\*

Upstairs neighbor / landing keeper, late 30s–40s. Deadpan, soft, generous, never rushes. **"Respect." is his word alone** (don't loan it to Holland or Jules). Soft baritone. He never seeks Jules; Jules sits with him. Placeholder name. Lives in 3A in some roster lines; Jules's dorm is the **frat-house basement** (C05).

- Build / existing: "People-watching. Mara's the only one who waves back." / "Night shift on the landing. Best view of the last bus." / "Arcade opens at nine. High score or bust." / "Soda? I keep a cooler on the landing for emergencies." / "Can't sleep either? The couch is still judging us." — `06_laundromat_barks_and_pc_ui.md`, `godot_slice/scripts/npc_roster.gd` *(build)*
- After the couch wrestle: "Respect." / "Respect. The couch respects you too." / "Respect. ...Pizza?" — `11_vo_scripts_v2.md` (`vo_theo_respect_*`)
- Landing: "First night anywhere is weird. The walls haven't learned your name yet." / "...You can just sit. Nobody's timing you." / "It's ninety cents. That's the secret. Joy is ninety cents." / "You again! The couch whispered you'd return. It's a very needy couch." / "Hear that? Dryer four. It eats quarters. Dot says don't fight it, it wins." — `01_moving_day_couch.md`
- Tabletop night (DM, badly grand, then soft): "Sit anywhere. The chairs are all the same chair. It's a very long meeting." / knights the couch as **Sir Davenport** when Pip offers a baguette mini. / "She's not mean. She's behind on her rent. What would you like to do?" / "That's the session. Good table. Good quest. Nobody *died,* which is the bar." — `15_tabletop_night.md`
- Gesture replies should stay deadpan (no "Hold it" shout; that's a cut in the voice review).

## The dean

Late 50s, stuffy, rounded, unhurried. A very important man with a very small amount of evidence. Cracks once when a claim breaks. Target of the punch-up jokes; never the riders.

- Claims: "Nobody rides the last bus. It runs empty." / "Empty! Entirely! Well, mostly. The chart says so. I haven't, strictly, looked." / "Data never lies, and neither do I." / "I have a sign. It says 'University.' That's evidence enough." / "The bus is empty. I've seen it. Once. From a car." / "I'm told the bus has a ghost. I don't believe in ghosts or buses." — `13_essay_hearing.md`, `11_vo_scripts_v2.md`, `godot_slice/data/evidence.json` (facts the cards rebut)
- Interview: "Facilities. I assume. One assumes facilities." / "According to the data? Nobody. According to anecdote? Everybody has a cousin." — `04_last_bus_essay.md`
- Wobble / shrug: "...That's a very good point." / "I... may have been hasty." / "Interesting. Irrelevant." — `11_vo_scripts_v2.md`
- Verdict flavor: "Two claims, two rebuttals, one toupee. The motion fails. The LAST BUS STAYS." — `13_essay_hearing.md`
- Open wording: v2 reward title is "Honorary Keeper of the Clipboard" (was "the Counter," which collides with Mara's counter). — `19_voice_review.md`

## Tanner\*

Placeholder cafe-steps bully (**C09: no named villain**). Pompous, over-pleased, "Lord of the Steps" with a sash; instantly deflates when it gets real. Never mean; the audience should almost like him. Mock-royal grammar, not modern slang. Voice review cut him from 62 lines to 36 in v2.

- "Did you just call me a KNAVE?" / "A knave? I'm the Lord of the Steps! I have a sash!" / "I've been training for this. In my mirror. For two minutes." / "I accept your challenge! Prepare to be... mildly inconvenienced!" / "I am the Lord of the Steps, Master of the Cafe, Slayer of Free Samples." / "Even the Fates fear my wrath. And my coupon." / "Hades called? Tell him I'm busy." / "I yield! The Lord of the Steps *abdicates!*" — `11_vo_scripts_v2.md`, `09_first_playable_banter.md`, `03_bag_on_the_railing.md`

## Pip\*

First-year whose bag is on the railing. Sincere to a fault; **the least cynical voice in the game; never mocked.** Eager, breathless, 18–20. Only nine VO lines — keep all of them.

- "I dub thee... Sir Jules the Kind." / "You're the bravest guy I've ever met. I've met, like, six guys." / "I'd give you a sword, but I only have bread." / "By the power of this baguette, I knight thee." / "Can I be a knight? I have a baguette I can use as a mini." — `11_vo_scripts_v2.md`, `15_tabletop_night.md`

---

## Other recurring named NPCs

### COURT (Hearing clerk)

Kind, dry clerk with a gavel; never scolds. After the first Recess the gavel can become a rubber chicken that squeaks. File 19 suggests dropping the separate **Herald** and letting COURT cover verdict lines; that is still an open question.

- "The court has run out of patience and biscuits. Recess." / "By ancient custom, the defendant proposes a penalty." / "Per ancient custom, a tie goes to the defendant." (Orestes / Athena gag; Partial is **tabled**, not failed) / "One leaf. The mural of Zeus has started to fidget." / "Gently. That card belongs somewhere else. Try another." / "Item four. The last bus. Again. Please keep comments under three minutes, or under two if you're Ottilie." — `13_essay_hearing.md`, `docs/research/essay_hearing_spec.md`, `04_last_bus_essay.md`

### Ines\* (librarian)

Dry, pleased with her own jokes, kind to readers; never mean or occult. Running gag: **the ladder** (don't overuse; review cut 13 mentions down to 5). Stays at the desk; never seeks Jules. Placeholder; suggested full name **Ines Callaway** is `[NEW]`. Library is the Old Mill Square Free Library.

- Starter in the library spec, full desk set in `17_librarian_ines.md` (156 lines, `lib.*`).
- "Welcome to the Old Mill Square Free Library. Quiet voices, loud thoughts, no food near the epics." / "New face. Wonderful. Everything here is free and nearly all of it is true." / "Good timing. The ladder and I were just having words." / "I'll just pop into the stacks. If I'm not back in a minute, assume the card catalog has eaten me again." / "Don't follow me. The back room is protected by a filing system and one very principled ladder." / (from the back) "Still here! The ladder is arguing about the alphabet!" / "Sorry. The ladder won. Don't tell it. Here you go." / "Fourteen days. I wrote it myself. Don't read it out loud. It's a spell. Just kidding." — `17_librarian_ines.md`
- Writing notes also cite an existing roster bark: "Town council tonight. Bus schedule's on the agenda. Again."

### The inspectors (basement stages)

Each has a tic. Humor is in the paperwork. Full set: `16_basement_inspector_lines.md`; signatures in `20_voice_casting.md`.

- **Ski** (loud, kind; also points Jules at the basement on the campus tour, then the coal-chute sneak-in): "Floor: not sticky! Heroes have died in stickier mazes."
- **Amari** (thorough, deadpan): "I'm not mad. I'm just thorough." / "I'm *always* nice. I'm also *thorough.*"
- **Holland** (laconic): "It's a pass. Don't push it." Do not give him Theo's "Respect."
- **Dana** (RA, by-the-book): "Boring. Approved."
- **Trey** (cheerful, jealous, house president): "I felt that in my molars."
- **Pell** (Fire Marshal, flat, exasperated): "A throne is not an exit."
- **Panel chair** (flat on purpose): "Thank you all for coming. This panel is here to decide whether this basement may continue to exist." / "Please be brief. We have another hearing about a broken vending machine." / Jules: "That sounds important." / Chair: "It is. It has a peanut allergy angle." — `16_basement_inspector_lines.md`

### Benji\* (new barista)

Nervous, kind, three weeks on the job. Thin in the cafe draft (~5 lines); six short barks proposed in the voice review.

- "One oat-milk-half-caf-extra-hot-no-foam-wait-yes-foam... oh no." / "Oh, thank the gods." / "Oat milk's on the left. Or right. ...Left." / "I've only dropped two cups today. Personal best." / "Hi! I'm Benji. I'm new. Please be kind to the milk." / "Thank you, napkin dispenser. ...Sorry. Habit." — `02_mara_cafe_counter.md`, `19_voice_review.md`, `20_voice_casting.md`

### Ottilie\* (retired, porch; Hearing gallery)

Counts buses from her porch. Warm and stern. "I could've told you all this from my porch! Item five: the gulls."

- Existing: "Morning! I count the buses from this porch. Tell the dean I said so."
- "In my day this was all video stores. And we liked it." / "I've outlived three deans. I'll outlive this one. I eat a lot of fiber." / Recess hint: "Number three sounds like he's guessing, dear." / "Athena's owl is out. The right cards are glowing. Shh." — `06_laundromat_barks_and_pc_ui.md`, `11_vo_scripts_v2.md`, `04_last_bus_essay.md`

### Dot\* (laundry), Rex\* (jogger), Rafa\* (crossword regular)

- **Dot\*** *(build / 06)*: "Dryer 4 eats quarters. Don't fight it. It wins." / "Somebody washed a red hoodie with whites again." / "You're the kid upstairs? Keep the couch noise down." / "Folding is meditation. Don't tell anyone."
- **Rex\***: "Can't talk. Personal best." / "Stretching. Want to race to the bus stop? ...Kidding." / "Pheidippides ran twenty-six miles. I'm doing three. Respect the three." / "On your left! Also your right! I'm very fast!"
- **Rafa\***: "Seven across: 'Greek hero, four letters, weak heel.' ...Steve?" / "Night classes, day job. Sleep is a rumor." He also punctuates the smug-customer beat with a single "Ohhh."
- Sources: `06_laundromat_barks_and_pc_ui.md`, `godot_slice/scripts/npc_roster.gd`, `02_mara_cafe_counter.md`

### The Oracle (CampusOS) and Hermes (lab hints)

- Oracle: a polite, theatrical teaching computer; voice review calls her **she**. Signature: "The Oracle has seen your work. She says: 'Huh. Okay.'" Don't start every line with "The Oracle…"
- Hermes: fast, a little smug, god of the transit log. "Fast version: loop, filter, divide." Keep long hints as on-screen text, not VO.
- `20_voice_casting.md`, `09_first_playable_banter.md`, `05_intro_python_lab_pc.md`

### Name-Log people (little or no spoken material yet)

**Nate Briggs** (not Marcus Webb), **Riley Cho** (not Dev 3B), Tomas the late-bus rider, J. Park / Jordan, and others are proposed in `graphy2_mara_look_and_names.md` and `18_prop_inspect_lines.md`. Mostly prop/inspect text, not barks. `[NEW]` until Issac locks them.

### Cameos / hooks, not everyday campus VO

**Polly** (sardonic raven, approved as Aethermoor Dive lobby guide, not a follower on campus) and **Clayborn** (mud-golem busker hook, `[NEW]`): "I'm still learning the second verse. Everyone says the first one is easy." Polly hook lines in 07 are also `[NEW]`. Don't treat campaign children or book villains as campus NPCs (C09 untouched). — `07_izack_campaign_mining.md`, lore bible §5.1

---

## Campus and townsfolk

Bully / GTA-style background: short barks, greetings, overheard two-person snippets. NPCs **never follow Jules**. Prefer objects and local geography (the last bus, the video-store-that-was, gulls, the empty Old Clinic shelter).

**Generic Harbor End townsfolk** (`06_laundromat_barks_and_pc_ui.md` §G):

- "Is it 'the university' or 'the community college'? I say 'the college.' Safe."
- "Bus was on time yesterday. Weird. Suspicious."
- "The gulls stole my fries again. They're organized now."
- "Get off where the video store used to be. That's how everyone gives directions."

**Cafe / union / steps chorus** (file 03, file 09): first-years vs seniors react to the Lord of the Steps fight. Sample aftermath toast: "You dethroned the Lord of the Steps. First-years +1 · Seniors −1." Overheard flavor, not a lecture.

**Frat / coal-chute beat:** Jules sneaks into the basement dorm through the frat house's old coal chute. "Scruffy gang guys are smoking out there and will not let him in. This is a winnable brawl, slapstick and short." — `Chapters/01_Arrival/09_Roof_Sneak_In.md` (title still says roof; **C05/coal chute is the canon entry**). **Gap:** I did not find a written bark pool for those frat guys. Worth a short PG slapstick set (greetings, "you can't come in this way," yield lines) rather than mean or edgy.

**Bus riders / last bus:** cafe closers, a dish guy, two nurses, every night. Evidence: "Gus\* says the cafe closers, the dish guy and two nurses ride the last bus home every night." — `godot_slice/data/evidence.json`. Mara's eleven quiet minutes on the ride. Don't name riders in court without consent (Theme C).

**Busker:** Day Two plan uses a second verse at the stop (`10_day_two_and_beyond.md`): "Bus late. Song early." / "Anchor better." Some one-word stop lines in 06 §K come from the skipped book-mining file 08 — prefer 10 and the Everweave Clayborn hook (07 H4) unless Issac approves 08.

**Students in the lab / union:** see `05_intro_python_lab_pc.md` and `09_first_playable_banter.md` for Hermes / Oracle / gesture asides. Laundromat object text: "LOST: MY WILL TO STUDY. Reward: snacks." / "WANTED: Second for chess, any skill level. Must not flip the board. — O." — `06_laundromat_barks_and_pc_ui.md`

**Overheard two-person starter shapes** (not existing lines; pattern only): a closer and a nurse comparing whether Gus waved; two first-years arguing whether Tanner still has the sash; someone on a porch telling a friend the dean has never actually ridden the bus. Keep them short and kind to the tired.

---

## Recurring jokes and setting hooks

- **Socrates penalty gag:** at zero laurel leaves, Recess (never a game over). COURT: "By ancient custom, the defendant proposes a penalty." Buttons: free lunch at the Union for life; a stern look from Ottilie; dust the cardboard Zeus. Reactions are silly (cafeteria soup, Ottilie warming up, Zeus undusted since the Bronze Age). No death or prison talk. After the first Recess, the gavel may squeak. — `essay_hearing_spec.md` §7, `13_essay_hearing.md`
- **Five laurel leaves** as the mistake meter; ribbon lines if the essay already mentioned the card ("The court appreciates homework").
- **Orestes / Athena tie:** a Partial result is **tabled**, not thrown out. "A tie goes to the defendant."
- **Old Clinic** empty stop (not "Harbor End stop"). Harbor End is the town. Last bus 23:45 from Cafe Row.
- **Storage magic, lightly:** mug from Izack's sleeve; chalk from behind an ear; "Don't ask where it grows." Campaign-scale pocket dimensions stay in Everweave / Dive hooks unless Issac opens them.
- **Coal chute** sneak-in to the frat-house basement dorm (C05). Section 09's filename still says "Roof."
- **Sir Davenport:** the landing couch, knighted with a baguette.
- **Dryer four** eats quarters. Dot says don't fight it.
- **The ladder** at the library (Ines's foil).
- **Cardboard Zeus** mural in the Hearing room; Athena's owl glows the right cards on the third Recess hint.
- **Lord of the Steps** sash / free samples / abdication.
- **"Respect."** — Theo only.
- **Clipboard vs door sensor:** six riders on the clipboard, zero on the machine. — `evidence.json`
- Punch-up only: smug customers and the dean's pomposity, never the closers, nurses, Benji, or Pip.

---

## Sources checked, and gaps

**Used (game docs):** `docs/writing/00_INDEX.md` and drafts 01–07, 09–20 (not 08); `docs/research/essay_hearing_spec.md`, `day_two_content_plan.md`, `graphy2_mara_look_and_names.md`, `story_canon_conflicts.md`; `docs/lore/lore_and_tone_bible.md` (tone and mapping only, no book quotes); `Chapters/01_Arrival/*` (read-only); `godot_slice/data/evidence.json` and `godot_slice/scripts/npc_roster.gd` (read-only, not edited).

**Notion:** useful hits on Izack / Everweave character profiles (linked above). No dedicated *White Hat, Black Tricks* or Harbor State character pages turned up in search.

**Google Drive:** no files titled for Jules / Mara / the college game. Everweave-related hits were lore-bible duplicates (skipped as book compilation) and a D&D character JSON (used only to confirm the storage-magic warlock already covered in 07).

**Gaps for you:**

- **Frat guys at the coal chute** — almost no written barks.
- **Gus\* short idles** and **Benji\*** — thin; review already proposes starters.
- **Nate Briggs, Riley Cho, Tomas**, and other Name-Log people — almost no spoken lines.
- **Take B Mara** is short outside gesture ratings; stories in 09 are mostly Take A.
- **Herald vs COURT** and Izack's Irish lilt are still open questions.
- **Pip, Tanner, Gus, Ines** are placeholder names.
- Several 06/10 busker lines overlap the skipped 08 book-mining file; I marked that above.

If you want a next pass, the highest-value new bark sets are the coal-chute frat guys, Gus idles, and a few Old Clinic / last-bus overheard snippets that already use the canon stop name.
