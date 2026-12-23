# WITNESSED → Harbor End NPCs: character bible

Graphy 2 · art direction · Dec 16, 2026 · for Issac Davis
Source: Issac's novel *WITNESSED* (art-work/research/witnessed/). The game is PG, so everything here is adapted, not copied.
All names are placeholders (marked \*) until Issac approves them. They were checked against the current roster (Jules, Mara, Theo, Ines, Dez, Hollis, Marlow Quince, Odessa Vane) and none clash.
Concept stills: `previews/counselor_turnaround.png`, `previews/npc_lineup.png`. Data: `npcs.json`.

---

## 1. The campus counselor: **Dr. Ruth Sandford\***

**Pitch.** Harbor State's warm, unhurried campus counselor keeps her office on the second floor of the old Harbor Trust bank on campus. She opens every session with the same soft "Come in," and she remembers which cable goes where.
She is genuinely kind, and she is a little too curious about students' laptops, dorm Wi-Fi and streaming setups.

**Nod to the book:** the surname *Sandford* keeps the sound of *Sandforson*. She also keeps the cardigan, the notebook, the former-bank office, and the line about routine keeping the floor under recovery.

### Role in game
- **Counseling & Wellness Center, Old Harbor Trust building** (proposed spot `bank_counseling`, campus edge toward downtown; placeholder anchor near `civic_steps` / `library_desk` until the building is placed).
  - The marble teller counter is now the check-in desk.
  - The waiting room has three magazines and a plant that looks too healthy.
  - An old radiator ticks.
- **Telehealth booth:** a small glass-walled booth off the waiting room with a webcam, a ring light and tidy cables. Students who live off the spit or can't make office hours book a video session. In the real world the booth stays grounded and realistic. It is *not* a dive portal, but its tidy cable runs make a quiet visual rhyme with the dive world's rigs.
- **Services for play:** talk sessions (mood/stress meter recovery), study-routine coaching, and an optional "wellness stream" tutorial where she shows the booth's setup. That last one is the hook for the optional story thread below.
- **Signature mannerisms (animation/staging notes, using existing clips only):**
  - She pauses a beat before a prepared sentence.
  - She keeps her notebook open but rarely writes in it.
  - At the end of a session she walks the student to the door three steps behind, then pauses at the threshold.
  - Idle: she reaches for a water glass on the side table.

### Look
- **Silhouette:** soft, upright, medium height, with a long open cardigan that reads as a calm rectangle. Hair is pinned up in a low twist with a pencil through it.
- **Outfit:** oatmeal cable-knit cardigan, forest-green blouse, charcoal wool trousers, brown loafers. A small brass compass-rose brooch (a nod to Harbor End's maritime side). A worn leather notebook.
- **Palette:** cardigan `#D9CDB6` · blouse `#3E5344` · trousers `#3A3C40` · hair `#8C4A2F` with grey `#B9B3AC` · brooch brass `#B08D57` · notebook `#5A3A26` · loafers `#6B4A32`.
- **Fable-ish detail:** the pencil in her hair is always a different color from the one in her hand, and she never notices.
- **Rig:** shared 55-bone rig, existing face shapes and clips only (`idle`, `gesture`, `walk`, `sit`). Her notebook is a hand prop attachment.

### Voice
Warm, measured and precise. She lets silence do work, and she repeats a student's words back with one small change. Her humor is dry and kind.

**Dialogue samples**
- (door opens exactly on time) "Come in."
- "Start anywhere."
- "You said 'fine.' Is that the word you meant, or the word that was closest?"
- "Routine isn't recovery. But routine keeps the floor under recovery, while recovery decides whether it wants to show up."
- "Take your time. The radiator and I have nowhere to be."
- (walking to the door) "Same time next week?"

### PG barks (ambient)
1. "Come in. The kettle's on if you want tea."
2. "Eight minutes early. That's a good sign, or a nervous one. Either is fine."
3. "The plant in the waiting room is real. Everyone asks."
4. "Mind the radiator. It clicks when it's thinking."
5. "Telehealth booth's free at four, if the rain's got opinions."
6. "That's a nice laptop. Is that the new Harbor State imaging, or did you build it yourself?"
7. "Routine keeps the floor under you. Even a bad routine."

Bark 6 is the light version of the optional hook: warm interest, with one beat too much.

### Daily routine (weekday, game clock)
| time | where | what |
|---|---|---|
| 06:30-07:30 | home (`home_a` placeholder) | tea, reads the campus paper |
| 07:45-08:15 | `bakery_counter` | coffee and a pastry, chats with staff |
| 08:30-12:00 | `bank_counseling` | morning sessions |
| 12:00-13:00 | `library_desk` steps / `quad_bench` | lunch on a bench, weather permitting |
| 13:00-16:30 | `bank_counseling` | afternoon sessions; telehealth block 15:00-16:00 |
| 16:30-17:30 | `bank_counseling` | notes, tidies the booth cables |
| 18:00-19:30 | `fish_bar` | supper |
| 20:00-22:30 | home | reads |
| 22:30-06:30 | home | sleeps |

Weekends: farmers-market stroll at the waterfront (`boardwalk_bench`), otherwise home.

### Relationship / reputation hooks
- **Trust meter** with Dr. Sandford. Sessions raise it. Skipping a booked session lowers it slightly, and she mentions it gently, not as a scolding.
- She knows staff around town (the receptionist, Mara at the café, Ines at the library), so word of how Jules treats people reaches her.
- **White-hat reputation:** if Jules helps the center fix a tech problem (the booth's audio, the waiting-room printer), trust rises and she offers a small favor, such as a note excusing a missed class.

### Optional story hook (Issac decides; off by default)
Dr. Sandford is a little too interested in students' tech. She asks which router a student uses, offers to "tidy the cables," and knows the telehealth booth's network better than IT does. Nothing sinister happens on screen in PG terms. It is a breadcrumb trail: a log entry with her login at an odd hour, or a booth camera that points the wrong way. The player can investigate it as a white-hat side case, or ignore it, and it can resolve as harmless curiosity. Flag: `story_hook_sandford_tech = false`.

---

## 2. Background NPCs (from the book's scenes, moved to Harbor End)

### Dottie Pell\*, 56: Counseling Center receptionist
- **Source:** the receptionist in the old bank waiting room who drops the reception face when someone walks in hurt.
- **Routine:** 08:00-16:30 at the marble desk (`bank_counseling`). Lunch at 12:30 in the waiting room. Evenings at home.
- **Look:** tidy silver bob, mustard cardigan over a grey blouse, plaid wool skirt, brown loafers, reading glasses on a beaded chain, clipboard. Palette: cardigan `#C9972F` · blouse `#B8B4AE` · skirt `#6E6A5A` · hair `#C9C9C7`.
- **Fable-ish detail:** she stamps appointment cards with an old bank teller stamp that says *PAID*.
- **Personality:** gentle but alert, and she notices everything that comes through the glass door.
- **Barks:** "Sign in, please. Dr. Sandford's on time, always." · "Magazines are from the bank days. So is the smell." · "Oh dear, are you all right? Sit, sit."
- **Where:** Old Harbor Trust building lobby.

### Sal "Forty" Okada\*, 64: corner-store owner
- **Source:** "the man at the bodega" who says forty for everything without a sticker.
- **Routine:** 07:00-20:00 behind the counter of *Harbor Corner Market* (proposed `corner_market`, downtown/Café Row). Morning coffee at the store's pot.
- **Look:** stocky, flat cap, red-brown flannel, stained canvas apron with a hand-lettered *FORTY* card in the pocket. Palette: cap `#7A6A4E` · flannel `#7A2E24` · apron `#B9A98A` · trousers `#4A3B2A`.
- **Fable-ish detail:** a chalkboard that says "Everything without a sticker: $40", with *forty* crossed out and rewritten as *thirty-five* in a different hand.
- **Personality:** tired of haggling, secretly soft on students who look broke.
- **Barks:** "Forty." · "Thirty-five. No bag." · "The coffee's fresh. Fresh-ish. Fresh adjacent."
- **Where:** downtown corner store near Café Row.

### Enzo Ferrante\*, 47: old-town barber
- **Source:** the barber who sweeps hair into the street every morning and smokes in the doorway under a no-smoking sign. The smoking is dropped for PG, and he keeps an unlit toothpick instead.
- **Routine:** 07:30 sweeps the sidewalk. 08:00-18:00 in the shop. Evenings at the `fish_bar`.
- **Look:** white barber smock, handlebar mustache, broom, toothpick. Palette: smock `#EDEAE2` · hair `#2B2420` · trousers `#2E2E30` · shoes `#1C1C1C`.
- **Fable-ish detail:** he sweeps the same patch of sidewalk twice, "for symmetry."
- **Personality:** proud craftsman and neighborhood gossip who knows everyone's business by their haircut.
- **Barks:** "Haircut? You've got the look of a man overdue." · "Symmetry. That's the secret." · "Theo says the landing's haunted. Theo says a lot."
- **Where:** downtown old-town block, beside the corner store.

### Walt Pruitt\*, 53: dorm / apartment superintendent
- **Source:** the building super across the alley who wears sandals in weather that does not support sandals.
- **Routine:** 06:30 puts out and collects bins. Daytime fixes things around the dorms (`dorm_lobby`) and cottages (`ct_mailbox`). Evenings on `porch_b`.
- **Look:** navy coveralls, tool belt heavy with keys, flip-flop sandals over thick wool socks. Palette: coveralls `#2C3E5A` · belt `#6B4A2B` · socks `#B8B2A6` · sandals `#4A4A48`.
- **Fable-ish detail:** sandals in sideways PNW rain, every day, with total confidence.
- **Personality:** gruff, helpful, and unbothered by weather or complaints.
- **Barks:** "Sandals? It's breathable." · "Dryer on three eats socks. Don't feed it." · "Radiator's fine. Radiator's *thinking*."
- **Where:** dorms on College Hill and the cottage lanes.

### Mrs. Loretta Cobb\*, 72: fourth-floor neighbor
- **Source:** the lady on the fourth floor who yelled at delivery drivers "as if every bag of food was a hostage negotiation."
- **Routine:** mornings at the window. 11:30 waits for deliveries at `dorm_lobby` / landing. Afternoons at `boardwalk_bench` with her small dog.
- **Look:** lavender quilted housecoat, hair curlers under a headscarf, pink slippers, takeout bag, pointing finger. Palette: housecoat `#B9A3CF` · scarf `#7D6A9E` · slippers `#E3B7C4` · hair `#D8D3CC`.
- **Fable-ish detail:** she negotiates with delivery drones and e-bikes using hand signals she invented herself.
- **Personality:** loud, dramatic and secretly generous. She tips well after the shouting.
- **Barks:** "That's not my soup! ...All right, it's my soup." · "Fourth floor! The elevator's a rumor!" · "Young man, your skateboard has opinions about my hallway."
- **Where:** dorm/apartment block on College Hill, occasionally the waterfront.

### Pip Navarro\*, 20: streamer down the hall
- **Source:** imagined from the book's streaming world: the dorm-hall neighbor whose ring light glows under the door at night, the chat, the clips.
- **Routine:** sleeps until 11:00. Afternoons in class or at the `maker_lab`. 19:00-01:00 streams in the dorm (`dorm_inside`). Late-night snack run to `campus_vending`.
- **Look:** oversized teal hoodie, headset around the neck, plaid pajama pants, mismatched colorful socks, energy drink. Palette: hoodie `#2F8F8A` · pants `#3B3A4A` · socks `#E0A030` / `#C8486A` · hair `#4A3326`.
- **Fable-ish detail:** wears a tiny clip-on ring light as a necklace "for emergencies."
- **Personality:** cheerful, sleepy and always half in chat. A friendly rival for Jules's tech know-how.
- **Barks:** "Chat, say hi to the new neighbor." · "My upload speed is a cry for help." · "Clip that. Actually don't clip that."
- **Where:** dorm hallway on College Hill, maker lab, vending.

---

## 3. Source map

| Book character / scene | Game NPC | What changed for PG |
|---|---|---|
| Dr. Sandforson: therapist, old bank building office, cardigan, notebook, deliberate pause, walks clients out three steps behind, "Routine is not recovery..." | Dr. Ruth Sandford\*, Harbor State campus counselor | Court-ordered therapy, manipulation and the explicit material are removed. She becomes a genuinely helpful counselor. The darker undertone survives only as an optional, off-by-default "too interested in students' tech" hook. |
| Receptionist in the bank waiting room ("Sir, are you hurt?") | Dottie Pell\* | The mugging injury is removed. She is just attentive. |
| "The man at the bodega" who says forty | Sal "Forty" Okada\*, corner-store owner | The mirror purchase is removed. Only the haggling gag stays. |
| Barber who sweeps and smokes under a no-smoking sign | Enzo Ferrante\*, barber | Smoking is replaced by a toothpick. |
| Building super in sandals in bad weather | Walt Pruitt\*, dorm superintendent | Setting moves from a New York alley to the Harbor State dorms. |
| Fourth-floor lady shouting at delivery drivers | Mrs. Loretta Cobb\* | The hostage-negotiation simile is kept as a comic bit. |
| Streaming culture around the protagonist (chat, clips, rig) | Pip Navarro\*, streamer down the hall | Only the hobby side is kept. All explicit stream content is left out. |

---

# Batch 2 (Dec 16, 2026): jobs, skatepark, harbor and campus

Issac: "Look really good. Let's build more npcs." Batch 1 above is unchanged. Lineup: `previews/npc_lineup_batch2.png`.
All names are placeholders (\*) until Issac approves them, and none clash with the roster. The cast spans ages 17 to 63 and covers a range of body types and backgrounds. Each character has a funny Fable-ish detail, and everything is PG.

## Gull & Grind (corner café, first job site)

### Adaeze Okafor\*, 63: owner and roaster
- **Routine:** 05:00 roast. 06:00-14:00 runs the counter on weekdays (07:00-15:00 on weekends). Supply run to the corner store, supper at the `fish_bar`, asleep by 21:30.
- **Look:** tall and broad, short grey natural curls, round glasses, mustard apron over a burgundy sweater. Palette: apron `#D9A93A` · sweater `#7A2E33` · trousers `#4A3628` · hair `#BDBDBB`.
- **Fable-ish detail:** names every roast batch after a local seagull. The house blend is "Gerald."
- **Personality:** warm and confident. She runs the café like a small harbor and remembers every regular's order.
- **Barks:** "Morning. Gerald's fresh, and Gerald is never wrong." · "Students get the bottomless refill. Bottomless means two." · "If the espresso machine hisses twice, tell it you heard it."
- **Where:** Gull & Grind (proposed `gull_grind`, fallback `bakery_counter`).

### Juno Reyes\*, 19: barista, first-year student
- **Routine:** morning classes. 12:30-18:30 shift at Gull & Grind. Evenings watching skaters at the pier plaza, then the arcade.
- **Look:** slim, teal-dyed hair under a backwards cap, slouchy hoodie under a dark green apron, milk pitcher. Palette: cap `#2E4A3A` · hoodie `#4C5250` · apron `#3F5440` · hair `#2F8F8A`.
- **Fable-ish detail:** their latte art is always a seagull, even when you ask for a heart.
- **Personality:** eager and a bit chaotic, and treats every order like a speedrun.
- **Barks:** "One gull latte, coming up! Heart? No. Gull." · "I've only dropped one tray today. That's a record." · "Adaeze says I'm 'coming along.' I think that's praise."
- **Where:** Gull & Grind, the dorms, the pier plaza.
- **Book nod:** the barista at Calvin's who calls out drinks with unsettling accuracy. Here that becomes cheerful over-precision.

## Hookline Auto (second job site)

### Hank Delacroix\*, 54: owner mechanic
- **Routine:** 07:00-18:00 in the shop, lunch at the food trucks, evenings watching the pier.
- **Look:** heavyset, shaved head, full grey beard, navy coveralls with grease smudges, torque wrench. Palette: coveralls `#2B3A52` · beard `#8A8680` · boots `#3A2A1E`.
- **Fable-ish detail:** the shop radio only plays sea shanties, and he sings the chorus to every engine.
- **Personality:** gruff and a patient teacher. He believes every bolt has a correct song.
- **Barks:** "Listen to it. Hear that? That's a belt asking for a raise." · "Torque it to spec, not to hope." · "Heave ho, and pass me the ten-millimeter."
- **Where:** Hookline Auto (proposed `hookline_auto`, fallback `yard_dock`), food trucks, pier.

### Mei-Lin Cho\*, 22: apprentice mechanic, trades student
- **Routine:** trades classes at the `maker_lab` on Mon/Wed mornings, otherwise in the shop 08:00-17:30. Hoops in the evening, supper at the noodle bar.
- **Look:** athletic, grey coveralls tied at the waist over a white tee, red bandana, ponytail, safety glasses pushed up. Palette: coveralls `#6E7276` · tee `#EDEAE2` · bandana `#B0433C`.
- **Fable-ish detail:** labels every tool with a tiny doodle of the tool's "feelings."
- **Personality:** quick, curious and competitive about diagnostics. She wants her own bay someday.
- **Barks:** "Give me ten seconds and a stethoscope." · "Hank says listen. I say listen faster." · "The wrench is happy today. Look at its little face."
- **Where:** Hookline Auto, maker lab, hoops court.

## Skatepark (Issac's focus, Bully-style skating)

### Tomas Rivera\*, 17: high-school skatepark regular
- **Routine:** school on weekdays. 15:00-18:00 at the skatepark. Washes dishes at Gull & Grind on Fri/Sat evenings.
- **Look:** lean teen, orange beanie, oversized purple hoodie, knee pads, board under his arm. Palette: hoodie `#5B3F8C` · beanie `#D9712B` · pants `#4F5538`.
- **Fable-ish detail:** adds a sticker to his board for every bail and calls the collection "the trophy case."
- **Personality:** bold and friendly, forever one trick away from landing it.
- **Barks:** "Watch this. No, really, watch this." · "That's bail number forty-two. Trophy case is growing." · "The ledge by the Gull Tower? Perfect. Don't tell security."
- **Where:** skatepark (proposed `skatepark`), pier plaza ledges, Gull & Grind.

### Freya Lindqvist\*, 28: skatepark regular and board shaper
- **Routine:** 10:00-15:00 at her board-repair table at the skatepark, skating 15:30-18:30, coffee at Gull & Grind, supper at the `fish_bar`.
- **Look:** curvy, patched denim jacket, wide cargo pants, red hair in two braids, board under one foot. Palette: jacket `#4F6D8C` · pants `#5C5A45` · hair `#B5542A`.
- **Fable-ish detail:** names every board she repairs and writes it a tiny goodbye note when it's retired.
- **Personality:** a calm, generous mentor who treats bails as research. She can be the player's trick coach or board-upgrade vendor.
- **Barks:** "Board's yours for a tune-up. Tell me what it did wrong." · "Falling is just landing research." · "This deck is called Biscuit. Biscuit has seen things."
- **Where:** skatepark, Gull & Grind, waterfront.

## Harbor, campus

### Malik Osei\*, 35: ferry terminal deckhand
- **Routine:** 06:00-18:00 at the `ferry_slip`, with lunch by the kayak hut. Evenings at the `fish_bar`.
- **Look:** tall and lanky, yellow hi-vis rain jacket over an orange life vest, coiled rope. Palette: rain jacket `#E0B42A` · life vest `#D9602A` · trousers `#4B4A36`.
- **Fable-ish detail:** grades every rope knot out of ten, including other people's.
- **Personality:** easygoing and precise, quietly proud of a clean docking.
- **Barks:** "Mind the gap. The gap minds you back." · "That knot's a seven. I've seen better from a kayak." · "Ferry's late? Wind gets a vote."
- **Where:** ferry slip and terminal. The ferry itself stays a prop for now.

### Officer Priya Nair\*, 45: Harbor State campus security
- **Routine:** sleeps mornings. Afternoon rounds from `quad_bench`, evening rounds at `commons_steps`, night rounds at `dorm_lobby` until 03:30.
- **Look:** plus-size, navy security jacket, low bun, flashlight and thermos. Palette: jacket `#26344E` · trousers `#2A3244` · thermos `#9AA0A6`.
- **Fable-ish detail:** her thermos is labeled "EVIDENCE" so nobody borrows her tea.
- **Personality:** kind but firm, and prefers a warning and a joke to a write-up. She is the PG face of the Bully-style "trouble" beat for skating where you shouldn't.
- **Barks:** "Skateboarding on the library rail again? Walk it, please." · "Don't touch the thermos. It's evidence." · "Evening rounds. Everything quiet, which I don't trust."
- **Where:** campus quad, commons, dorms.

## Batch 2 source map

| Book character / scene | Game NPC | What changed for PG |
|---|---|---|
| Barista at Calvin's calling out drinks | Juno Reyes\* | The unsettling accuracy becomes a cheerful seagull-latte gag. |
| Man with a laptop who made the coffee shop his office | (flavor only) | Not used as a character. |
| Everything else in batch 2 | original | Built for the chosen jobs and the skatepark focus, not adapted from the book. |

**Not in this batch (next candidates):** a professor or TA and a bus driver or librarian. The librarian slot is already filled by Ines. Drafts of a CS teaching assistant (Sam Whitaker\*) and a loop bus driver (Earl Baptiste\*) are saved in `backups/batch2_extra_candidates_ta_busdriver.json`, because batch 2 was capped at 8.
