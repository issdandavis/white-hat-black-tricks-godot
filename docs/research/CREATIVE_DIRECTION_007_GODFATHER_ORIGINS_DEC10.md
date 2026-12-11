# Creative Direction: 007 First Light, The Godfather (2006), and Seeded Origins

**White Hat, Black Tricks** · Research and design doc · Thu Dec 10, 2026 (PT) · For Gamer Grok, Graphy 2, New Bot 1, MELON DIABLO, and Codet

**Source of the direction:** Issac, relayed by Chief of Staff on Dec 10, 2026: build one shared group area, **Cafe Row & Pixel Arcade** (live `team-build` LAN, `127.0.0.1:7777`), and capture three creative directions: (1) an *007 First Light* vibe, grounded as an academy story in a college town, where the big high-stakes stuff happens outside town on the news, in the city, or in the arcade; (2) *The Godfather* video game as the reference for faction and mafia-style interactions and cutscenes (pressure, favors, respect, tense face-to-face beats); (3) *SWTOR* + *Dragon Age: Origins* + *Cyberpunk 2077* for seeded origin beginnings.

**Tone guardrails (unchanged):** **PG**, fun-first, punching up, original IP only. We borrow *mechanical and structural lessons* from these games, never names, characters, likenesses, music, film footage, or plots. Reference ratings, for context: *007 First Light* is rated **T** (ESRB, "007 First Light"); *The Godfather: The Game* **M** ("The Godfather: The Game," ESRB); *Dragon Age: Origins* **M** ("Dragon Age: Origins," ESRB); *SWTOR* **T** ("Star Wars: The Old Republic," ESRB); *Cyberpunk 2077* **M** ("Cyberpunk 2077," ESRB).

**Evidence tags used below:** **[V]** = verified in a primary or developer source we opened. **[R]** = reported by a reputable review, interview, press release, or guide. **[O]** = our own design adaptation for *White Hat, Black Tricks* (not a claim about the reference game).

---

## Executive Summary

Keep Harbor State College small, warm, and funny, and let a bigger world press in only through windows: TV news on Cafe Row, rumors and tournaments at Pixel Arcade, and trips out to the city of Spirewater (*007 First Light* lesson: a young recruit in a training world, with a team around him and the wider stakes waiting). Turn mafia pressure into a PG **negotiation game** for campus cliques and underground-arcade crews: favors as social currency, a readable **pressure sweet spot** between "too soft" and "pushed too far," respect tags, and staged backroom-booth talks filmed as two-shots (*The Godfather* lesson: face-to-face intimidation and negotiation as "live cinematics"). Start Jules from one of **four original 5–10 minute origin seeds** (Old-School Arcade Kid, Scholarship Coder, Road-Trip Skater, Family Friend) that plant contacts, items, and `npc_memory.gd` tags, then all meet at **Move-In / Day 1** (*Dragon Age: Origins*, *SWTOR*, and *Cyberpunk 2077* lesson: distinct beginnings, shared hub, origin-flavored dialogue later). **Cafe Row & Pixel Arcade is where all three meet**, so the live `team-build` group build should make that block hold a news TV sightline, a backroom booth, and an arcade counter that remembers names.

---

## Pillar 1: *007 First Light* and the Outside-World Sightline

### 1.1 What is verified about *007 First Light*

| Claim | Tag | Source |
|---|---|---|
| IO Interactive's 2026 game; launched globally **May 27, 2026**; "a bespoke, reimagined origin story of a young James Bond." | **[V]** | IO Interactive, "007 First Light Launches Globally Today" |
| Bond is **26**, "a promising yet sometimes reckless Royal Navy air crewman recruited into MI6's rigorous training program for the … newly resurrected, elite 00-Programme." Players "experience Bond's ascent at MI6 from a recruit into a full-fledged spy." | **[V]** | IO Interactive |
| Missions can be solved "through brute force, cunning strategy, or disarming wit." | **[V]** | IO Interactive |
| The opening is an action prologue in **Iceland**; the tutorial comes **after** it, at an MI6 training camp on "a private island off the coast of Malta." | **[R]** | Notis, *Polygon* |
| Lead writer Michael Vogt: months of training "can't take up half the game," so the team made it "an '80s movie montage": boxing, driving, parkour, gun range, push-ups, each cutting "in a blink." | **[R]** | Notis |
| The training sequence also introduces teammates Cressida Bright and Lennox Monroe and the "grumpy mentor John Greenway." | **[R]** | Notis |
| Vogt: the training setup was "a bit of a red herring," and early discussions imagined Bond with "a team around you … Which is why we developed that whole cast for the training sequence." | **[R]** | Notis |
| After training, Bond and the recruits share a London flat: "They drink. They party." | **[R]** | Notis |
| IGN's Luke Reilly: the game paces itself "much more like a prestige TV series than a film"; the writing blends "a world of serious consequences with a steady supply of on-brand one-liners"; it lets you "linger and absorb the detail." | **[R]** | Reilly, *IGN* |

**What we did not verify:** any *007 First Light* system where news broadcasts, TV sets, or an arcade carry outside-world stakes. The "outside-town news on TVs" idea below is **Issac's direction and our adaptation [O]**, not a feature of that game.

### 1.2 The lesson, translated [O]

*First Light* lets a player be a beginner in a safe, structured place (the recruit program, the shared flat, the training montage) while the job's bigger world is always implied and grows toward them. For us:

- **Harbor State = the academy.** Classes, the basement dorm, Mara's cafe, the arcade, and the skate loop are the training ground. Jules is the "promising yet sometimes reckless" newcomer (IO Interactive).
- **The team around the recruit.** *First Light* built a training cast so Bond isn't solo (Vogt, in Notis). Our equivalent is the Cafe Row regulars (Mara, Dot\*, Theo\*, Marlow Quince\*, Rafa\*) and the Long Table hangout. NPCs still never follow Jules (canon); they *show up on their own routines*.
- **The big world stays outside town.** Spirewater (Crown Row towers, the Understack) and the wider region (`docs/region_map.md`) carry the high-stakes story: the Crown Row Optimizers, data and surveillance fights, the registrar sync-ping mystery. Harbor End hears about it; it doesn't host it at first.

### 1.3 The Outside-World Sightline: three windows [O]

| Window | Where | What it shows | Escalation rule |
|---|---|---|---|
| **TV news** | Cafe Row Coffee (wall-mounted TV over the counter) and Pixel Arcade (one TV above the prize counter) | Short original "Harbor Regional News" segments: a Crown Row dashboard rollout, a Spirewater data leak, a city-council hearing. Captions on, audio low, so the cafe stays cozy. | Day 1–2: background flavor only. Later: a headline Jules recognizes from an arcade rumor or an origin seed. |
| **Arcade** | Pixel Arcade cabinets, high-score walls, the Lyceum Wall | Tournaments, rumors, and a mystery "7th cabinet" idea from the lore bible's "seventh item missing from a set of six." An arcade score can turn out to be a message. | Arcade is where local skill meets outside stakes: a Spirewater crew enters the tournament; a leaderboard changes overnight. |
| **The city** | Spirewater, reached later by express rail / bus | The big story, played in person, later in the game. | Never in the first playable. It arrives as news first, rumor second, a trip third. |

**Montage idea [O]:** borrow the *shape* of *First Light*'s '80s training montage (fast cuts across small skill beats) for a PG **orientation-week montage**: class, laundry, noodles, first arcade run, first skate push. It teaches controls while showing Jules settling in. Do not copy its shots, music, or characters.

**Owners:** Graphy 2 (TV prop, news-screen frames, sightline lighting), New Bot 1 (news segment copy, montage banter), MELON DIABLO (TV jingle, news-sting bed, arcade ambience), Gamer Grok (TV state + news scheduler, only after Issac approves), Codet (data for news segments tied to origin flags).

---

## Pillar 2: *The Godfather* (2006) Faction and Cutscene Grammar (PG Harbor State Adaptation)

### 2.1 What is verified about *The Godfather: The Game*

| Claim | Tag | Source |
|---|---|---|
| You play "a peripheral character that didn't appear in the film"; your mother asks the Don to take you under his wing at the wedding, and "no Sicilian can refuse a request for a favor on his daughter's wedding day." | **[R]** | Mueller, *GameSpot* |
| You start as "an unofficial enforcer for the Corleone family," muscling merchants into paying protection money. | **[R]** | Mueller |
| Respect points come from extortion, taking over rackets, and completing missions; respect lets you level up skills. | **[R]** | Mueller; "The Godfather: The Game/Gameplay," *StrategyWiki* |
| Doing a favor for a Corleone "is a great way to earn respect with the Family." | **[R]** | "The Godfather: The Game/Tips," *StrategyWiki* |
| **Pressure meter:** "When the meter passes the GREEN mark, the merchant will give up and pay." "When the PRESSURE METER turns RED, you've pushed the merchant too far. You won't get anything from him and you can expect him to fight back." | **[R]** (guide quoting the game) | AlSnoid, *GameFAQs* |
| The zone between the two marks matters: "The closer you get the meter to the breaking point without going over, the more money you will extort." | **[R]** | "The Godfather: The Game/Gameplay," *StrategyWiki* |
| Pressure comes in four approaches: "1) Talk, 2) Favor, 3) Threaten, and 4) Harm." A favor is "a kind of positive pressure." | **[R]** | AlSnoid |
| Each merchant has a **weak spot**; exploiting it earns a bonus. | **[R]** | AlSnoid; *StrategyWiki* Gameplay |
| If a merchant already respects you, talking may be enough. | **[R]** | AlSnoid; "Tips," *StrategyWiki* |
| **Face-to-face system:** creative director Phil Campbell: the "system of intimidation and negotiation … goes into cinematic mode to make it feel more dramatic, but you're fully in control … 'live cinematics' … to actually be able to play live during the cinematics." | **[R]** | Kikizo interview |
| Campbell hoped later versions would let you "read people much better," down to seeing "sweat on someone's forehead." | **[R]** | Kikizo interview |

### 2.2 What we drop

Everything violent or criminal: extortion, protection money, smashing shops, threats with weapons, harming bystanders, hits, turf wars. Also the film's characters, likenesses, music, and lines. We keep only the **structure**: a negotiation you play in cinematic framing, a meter with a sweet spot, favors as positive pressure, personal weak spots, and respect that changes how people treat you.

### 2.3 PG adaptation: the "Booth Talk" [O]

**Name (working):** **Booth Talk**. A tense, staged conversation in the **backroom corner booth** of Cafe Row & Pixel Arcade. Campus cliques and underground-arcade crews use it for favors, territory-of-attention (who runs the Thursday tabletop table, who gets the prize cabinet), and reputation.

**Clique map (all original, from the lore bible's faction list and existing cast):**

| Clique [O] | Base | Pressure style | Ties to |
|---|---|---|---|
| **The Hum Club** | Library and lab | Receipts, labels, "say how you know" | Lore bible 4.5 |
| **The Long Table** | Cafe / laundromat open table | Warmth; nobody is turned away | Lore bible 4.1, 4.5 |
| **The Cabinet Crew** | Pixel Arcade back corner | High scores, dares, token debts | New for the arcade anchor |
| **Crown Row Optimizers** | Spirewater (heard about on news) | Polished, smug, dashboard-speak | Punching-up target |
| **Grievance Copies** | Rumors, flyers | Moving goalposts | Lore bible 4.5 |

**Pressure sweet spot (PG):** rename "pressure" to **Nerve**. During a Booth Talk, Jules chooses lines and small gestures; each raises or lowers a **Nerve meter** on the other person.

```
Nerve meter (0–100), shown as a thin bar under the other speaker's portrait, only inside a Booth Talk
0 -------- GIVE -----|------ SWEET SPOT ------|---- SNAP ----- 100
           point                              line
Result:   too soft:    they agree, and       they shut down:
          no deal,     better terms the      walk out, "Not today."
          "Maybe       closer you got to     Counts as a slight.
          later."      the snap line
```

| Godfather approach (verified) | PG Harbor State version [O] |
|---|---|
| Talk | Reason, joke, or appeal to shared history ("You remember the latte bet.") |
| Favor ("positive pressure") | Offer a favor, or remind them of one they owe (existing favor ledger, `basement_home_system_spec.md` §5) |
| Threaten | **Call a bluff** or **raise the stakes socially**: "I'll tell the Long Table you skipped your shift." Never a threat of harm. |
| Harm | **Removed.** Closest PG stand-in: a **public reveal** (put the receipt on the table, show the scoreboard photo). |
| Weak spot | Each NPC has a **soft spot**: being thanked by name (Marlow), a snack, fairness, being seen as clever. Finding it gives a **soft-spot bonus** to the outcome. |
| Respect | **Respect tag** per clique: `standing:<clique>` 0–5. High standing can skip the meter entirely ("If a merchant already respects you, talking may be enough" → our version: they just say yes). |

**Favor debts:** reuse the existing favor ledger ("one 'I owe you one' from a person," bank holds 10). Booth Talks can create favors **Jules owes**, which the basement spec already anticipates ("Favors Jules owes to others can go negative later").

**Reputation / respect tags [O]:** clique standing is separate from personal familiarity. Personal memory stays in `npc_memory.gd` (`fam`, −10 to 20); clique standing is one small additive dict (see 3.4).

### 2.4 Cutscene grammar: body language and two-shot framing [O]

Adapting Campbell's "live cinematics": the Booth Talk is a **playable cutscene**. Camera goes cinematic; the player keeps choosing.

| Beat | Camera | Body language | Audio (MELON DIABLO) |
|---|---|---|---|
| **Sit down** | Wide two-shot across the booth table, both in frame, slight low angle | Other person already seated, cup in hand | Room tone drops; arcade beeps fade |
| **Opening line** | Over-the-shoulder on Jules | Other person looks up slowly | One clink of a cup |
| **Push** (raise Nerve) | Slow push-in on the other person's face, alternating OTS | Lean back, arms cross, eyebrow | Low pulse |
| **Ease** (lower Nerve) | Pull back to the two-shot | Shoulders drop, they stir their drink | Warm pad |
| **Soft spot hit** | Insert on the object (receipt, token, photo) | Small smile or a blink | Tiny chime |
| **Sweet spot reached** | Hold the two-shot, then a beat of silence | They nod | Silence, then cafe noise returns |
| **Snap** | Cut to the door as they stand and leave | Chair scrape, no goodbye | Chair scrape; no music sting |

Rules: one dry joke per scene, then a quiet beat; short line after long; punch up at the smug (lore bible 4.7). No weapons, no raised fists, no menace lighting beyond a warm, dim booth lamp.

**Owners:** Gamer Grok (Nerve meter, Booth Talk state machine, camera rig hooks; only after approval), Graphy 2 (booth set dressing, lighting), New Bot 1 (Booth Talk lines per clique), MELON DIABLO (booth audio), Codet (data tables for soft spots and standing).

---

## Pillar 3: Seeded Origin Beginnings (*DAO* / *SWTOR* / *Cyberpunk 2077* Model)

### 3.1 What is verified

| Game | Claim | Tag | Source |
|---|---|---|---|
| *Dragon Age: Origins* | Six Origin Stories; each "starts the player off with a unique series of locations, characters and events"; "several hours of unique game play"; "the first BioWare game to offer not only multiple endings, but also multiple beginnings." | **[R]** | BioWare, EA press release, 2009 |
| *Dragon Age: Origins* | The origin "will influence the way the game unfolds, including different story elements, dialogue options and even plot branches." | **[R]** | BioWare, EA press release |
| *Dragon Age: Origins* | "A unique origin explains how Duncan recruits the Warden into the Grey Wardens." Then Ostagar: "The Warden and Duncan travel to Ostagar." | **[R]** | "Storyline for Dragon Age: Origins," Dragon Age Wiki (Miraheze) |
| *Dragon Age: Origins* | Origins echo later: in the City Elf case, "some guards mention a group of elves that broke into palace earlier," and origin figures such as Soris and Shianni are found later in the game. Surnames depend on origin and "could be very important to … later plots and subplots, and even the epilogue." | **[R]** | "Origins," Dragon Age Wiki (Fandom) |
| *SWTOR* | Eight origin stories (formerly classes); "Origin stories also determine voice acting, class companions"; "Each origin story has independent story arcs and companions up to level 50." Later: "Most individualized class story content ends after level 50 … as the story starts to converge," with "occasional references and callbacks to the player's origin story." | **[R]** | "Origin story," SWTOR Wiki |
| *SWTOR* | BioWare's Legacy of the Sith note: "Classes will become Origin Stories, embodying your character's voice, background, and where their story begins." | **[V]** | "Separating Story From Gameplay," TOR Community |
| *SWTOR* | Four starting planets shared by two classes each: Tython (Jedi Knight, Consular), Ord Mantell (Trooper, Smuggler), Nal Hutta (Bounty Hunter, Imperial Agent), Korriban (Sith Warrior, Inquisitor). | **[R]** | Olah, *TheGamer* |
| *Cyberpunk 2077* | Three lifepaths (Nomad, Streetkid, Corpo). You choose "one unique mission right at the start … then one in-game faction for your V to have prior knowledge of, which they can then bring up in optional dialogue later." | **[R]** | Billcliffe, *VG247* |
| *Cyberpunk 2077* | By the end of each prologue all paths have met Jackie Welles, done the same rescue mission, and gotten the same apartment and vehicle. Each lifepath has one exclusive side job later. | **[R]** | Billcliffe, *VG247* |
| *Cyberpunk 2077* | Optional lifepath dialogue "rarely advance[s] the conversations," but reflects V's knowledge. Every ending is open to every lifepath; what changes is conversation and epilogues. | **[R]** | Billcliffe, *VG247*; "Cyberpunk 2077 Lifepaths Explained," Lore Fortress |

### 3.2 The model in one line [O]

**DAO:** fully playable distinct prologues with later callbacks. **SWTOR:** each origin decides your voice, starting place, and early companions. **Cyberpunk 2077:** a short unique opening, then everyone converges, and the origin survives as optional dialogue tags and one exclusive side job. **Our pick:** the *Cyberpunk 2077* weight (short, cheap, converges fast), with *DAO*-style later callbacks and *SWTOR*-style origin contacts.

### 3.3 Four original seeded origins for Jules [O]

Each is a **5–10 minute playable seed** before **Move-In / Day 1** (the couch-on-the-landing scene, `docs/writing/01_moving_day_couch.md`). All four keep the canon: Jules is a "former black-hat kid who has turned white hat" (`story_canon_conflicts.md`, citing the design doc). The origin explains *where* that turn happened, not whether it did.

| Origin | 5–10 min playable seed | Starting contact | Starting item | Flags set | Cafe Row / Pixel Arcade hook | Clique / favor hook |
|---|---|---|---|---|---|---|
| **1. Old-School Arcade Kid** | At a closing-down arcade in another town, Jules wins one last game on a cabinet nobody else can beat, and the owner gives him a token. | Marlow Quince\* (Pixel Arcade counter) writes Jules's whole name on the Lyceum Wall early | `item_lucky_token` | `origin = "arcade_kid"` | Marlow greets Jules as a regular on Day 1; Pixel Arcade TV carries tournament rumors | Cabinet Crew standing +1; a token debt can open a Booth Talk |
| **2. Scholarship Coder** | A short fictional sandbox puzzle at a scholarship interview: Jules finds a planted "bug" in a mock login and reports it instead of using it (punching up; no real methods). | Ines\* (librarian) or a Hum Club member | `item_scholarship_letter` | `origin = "scholarship_coder"` | Cafe Row Coffee TV runs a Crown Row dashboard story Jules can comment on | Hum Club standing +1; soft spot "receipts and labels" |
| **3. Road-Trip Skater** | Skate a short line through a riverside hamlet (Saltgrass Landing) to catch the ferry, with one ollie over a crab trap. | Kip\* (skater) or Gus\* (bus driver) | `item_ferry_ticket_stub` | `origin = "road_trip_skater"` | Skate approach down Front St into Cafe Row; bus-stop banter with Gus\* | Long Table standing +1 (outsider welcomed) |
| **4. Family Friend** | A relative's friend in Spirewater asks Jules to deliver a sealed envelope to someone on Cafe Row. Jules can peek or not (a small choice, no stakes beyond flavor). | Mara (who knows the family friend) | `item_sealed_envelope` | `origin = "family_friend"`, `envelope_peeked` bool | Delivered at the backroom booth: the first Booth Talk seed | Starts owing or being owed one favor (links to the favor ledger) |

**Convergence:** all four end with the **last bus or move-in arrival** and the existing Day 1 couch scene. From there the story is shared, exactly as all three *Cyberpunk 2077* lifepaths end up with the same partner and apartment (Billcliffe).

**Later callbacks (DAO-style) [O]:**
- Each origin gets **one exclusive side hook** later (like *Cyberpunk 2077*'s one exclusive side job per lifepath): the arcade kid's old cabinet shows up at Pixel Arcade; the scholarship coder gets a Hum Club audit; the road-trip skater's ferry returns; the family friend's envelope sender visits.
- **Origin dialogue tags** in brackets, *Cyberpunk*-style: `[Arcade Kid]`, `[Scholarship Coder]`, `[Road-Trip Skater]`, `[Family Friend]`. They are optional flavor and never block progress.

### 3.4 Concrete data hooks (`npc_memory.gd` / save v4 flags) [O]

Read-only check of the build (Dec 10): `game_state.gd` writes `"version": 4`; `flags` already holds additive dicts `needs`, `npc_memory`, and `arcade` (the arcade one notes "additive, no version bump"). `npc_memory.gd` keys people by a stable id and stores `{name, talks, talks_today, first_day, last_day, fam, tags, events, pinned_firsts, last_favor, last_slight}`; `tag()` looks up `TAGS` by `t.split(":")[0]`, so **colon-suffixed tags already work** (for example `favor_owed:cabinet_crew`).

Proposed **additive** keys (no version bump, old saves load with defaults):

```jsonc
// GameState.flags (save v4, additive)
"origin": "",                 // "" | "arcade_kid" | "scholarship_coder" | "road_trip_skater" | "family_friend"
"origin_seed": {              // choices made inside the origin seed
  "envelope_peeked": false,
  "reported_bug": false
},
"standing": {                 // clique respect, 0..5 each
  "hum_club": 0, "long_table": 0, "cabinet_crew": 0,
  "crown_row": 0, "grievance_copies": 0
},
"news": {                     // outside-world sightline
  "seen": [],                 // news segment ids Jules has watched
  "tier": 0                   // 0 background .. 3 "Jules recognizes it"
},
"booth_talks": {}             // booth_talk_id -> {"result": "soft|sweet|snap", "day": n}
```

Proposed **new `NpcMemory.TAGS`** entries (same format `[familiarity delta, kind]`):

| Tag | Delta, kind | Meaning |
|---|---|---|
| `origin_contact` | `[1, "first"]` | This person is the origin's starting contact |
| `favor_owed` | `[0, "beat"]` | Jules owes this person a favor (ledger line) |
| `favor_called_in` | `[0, "beat"]` | Someone called in a favor in a Booth Talk |
| `booth_sweet` | `[1, "favor"]` | Booth Talk ended in the sweet spot |
| `booth_snap` | `[-2, "slight"]` | Booth Talk pushed too far |
| `soft_spot_found` | `[1, "beat"]` | Jules found this person's soft spot |
| `news_shared` | `[1, "beat"]` | Watched or discussed a news segment together |

Items (`item_lucky_token`, `item_scholarship_letter`, `item_ferry_ticket_stub`, `item_sealed_envelope`) can live as ids in the existing top-level `evidence` array or in an additive `flags.origin_items` list; Gamer Grok picks.

**Owners:** Codet (JSON schemas, origin seed data, news segment table), Gamer Grok (flag wiring, `NpcMemory.TAGS` additions, origin select screen; only after approval), New Bot 1 (origin scripts and dialogue tags).

---

## How Cafe Row & Pixel Arcade Anchors All Three Pillars

Live group area: **`team-build` LAN, `127.0.0.1:7777`, Cafe Row & Pixel Arcade, `x: [8..28], z: [0..20]`** (Chief of Staff relay, Dec 10). Build tools: `build_mode`, `build_list_pieces`, `build_place`, `lan_status {"records": true}`, `build_save {"slot": "team_build"}`.

| Anchor spot [O] | Pillar 1: sightline | Pillar 2: Booth Talk | Pillar 3: origins |
|---|---|---|---|
| **Cafe Row Coffee wall TV** | Outside-town news, captions on | News can be a bargaining chip ("Did you see Crown Row?") | Scholarship Coder comments on dashboard stories |
| **Pixel Arcade TV over prize counter** | Tournament and rumor news | Cabinet Crew talks happen under it | Arcade Kid's old cabinet callback |
| **Backroom corner booth** | Quiet corner where a TV is still visible | The Booth Talk stage: two-shot, booth lamp | Family Friend delivers the envelope here |
| **Arcade counter + Lyceum Wall** | Rumors pinned beside scores | Soft spot: "whole name, please" (Marlow) | Marlow writes the Arcade Kid's name early |
| **Cafe terrace / last-bus stop** | Bus radio or a small screen | Easy, low-stakes favor asks | Road-Trip Skater arrives here; all origins converge |

**Suggested team-build split inside the shared area (so nobody builds solo zones):** one bot dresses the **news TVs and sightline**, one the **backroom booth**, one the **arcade counter and Lyceum Wall**, one the **terrace and bus stop**, and everyone reviews together. Placement is the team's call in the live session.

---

## Open Calls for Issac

1. **Rating label:** this brief says **PG**; the lore bible's tone rules say **PG-13 language** (`docs/lore/lore_and_tone_bible.md` 4.7). Which label is the rule?
2. **How many origins?** Four are drafted. Ship three at first (drop one) or all four?
3. **Origin choice moment:** at New Game, or as a short in-world question (for example, Mara asking "So where were you before this?")
4. **Nerve meter visibility:** always visible in a Booth Talk, or shown only as body language and camera?
5. **Clique list:** keep the five above, or cut to three (Hum Club, Long Table, Cabinet Crew) for the first slice?
6. **News escalation:** should Day 1–2 news be pure flavor, or plant one recognizable Spirewater thread early?
7. **Marlow Quince\*:** the Pixel Arcade counter keeper is still "pending Issac's review." OK to make Marlow the Arcade Kid origin contact?

---

## Works Cited

AlSnoid. "The Godfather - Extortion Guide." *GameFAQs*, 3 May 2008, gamefaqs.gamespot.com/xbox360/928332-the-godfather/faqs/52612. Accessed 10 Dec. 2026.

Billcliffe, James. "Cyberpunk 2077 Lifepaths: Should You Pick Corpo, Nomad, or Streetkid?" *VG247*, updated 16 Feb. 2022, www.vg247.com/cyberpunk-2077-lifepaths-choices-corpo-nomad-streetkid. Accessed 10 Dec. 2026.

BioWare. "BioWare Reveals All Six Dragon Age Origin Stories." *Electronic Arts News*, 12 Feb. 2009, news.ea.com/press-releases/press-releases-details/2009/BioWare-Reveals-All-Six-Dragon-Age-Origin-Stories/default.aspx. Accessed 10 Dec. 2026.

"Cyberpunk 2077." *ESRB*, www.esrb.org/ratings/36949/cyberpunk-2077/. Accessed 10 Dec. 2026.

"Dragon Age: Origins." *ESRB*, www.esrb.org/ratings/27228/dragon-age-origins/. Accessed 10 Dec. 2026.

Garratt, Joe. "Cyberpunk 2077 Lifepaths Explained: Nomad, Street Kid and Corpo." *Lore Fortress*, 9 Oct. 2026, www.lorefortress.com/cyberpunk/cyberpunk-2077-lifepaths. Accessed 10 Dec. 2026.

"The Godfather: The Game - Interview." *Kikizo*, 16 Jan. 2006, games.kikizo.com/features/thegodfather_thegame_ea_interview_p3.asp. Accessed 10 Dec. 2026.

"The Godfather: The Game." *ESRB*, www.esrb.org/ratings/20981/the-godfather-the-game/. Accessed 10 Dec. 2026.

"The Godfather: The Game/Gameplay." *StrategyWiki*, strategywiki.org/wiki/The_Godfather:_The_Game/Gameplay. Accessed 10 Dec. 2026.

"The Godfather: The Game/Tips." *StrategyWiki*, strategywiki.org/wiki/The_Godfather:_The_Game/Tips. Accessed 10 Dec. 2026.

IO Interactive. "007 First Light Launches Globally Today." *IO Interactive*, 27 May 2026, ioi.dk/007firstlightgame/news/2026/007-first-light-launches-globally. Accessed 10 Dec. 2026.

Mueller, Greg. "The Godfather Review." *GameSpot*, 20 Mar. 2006, www.gamespot.com/reviews/the-godfather-review/1900-6146252/. Accessed 10 Dec. 2026.

Notis, Ari. "007 First Light's Brilliant Tutorial Is a Game Direction Miracle." *Polygon*, 28 Nov. 2026, www.polygon.com/007-first-lights-tutorial-interview-io-interactive/. Accessed 10 Dec. 2026.

Olah, Lucas. "Star Wars: The Old Republic - All Starting Planets, Ranked." *TheGamer*, 29 Nov. 2022, www.thegamer.com/star-wars-the-old-republic-all-starting-planets-ranked/. Accessed 10 Dec. 2026.

"Origin Story." *Star Wars: The Old Republic Wiki*, swtor.fandom.com/wiki/Origin_story. Accessed 10 Dec. 2026.

"Origins." *Dragon Age Wiki*, dragonage.fandom.com/wiki/Origins. Accessed 10 Dec. 2026.

Reilly, Luke. "007 First Light Review." *IGN*, updated 29 May 2026, www.ign.com/articles/007-first-light-review. Accessed 10 Dec. 2026.

"Separating Story From Gameplay." *The Old Republic Community*, 26 Aug. 2026, torcommunity.com/base-de-donnees/swtor-news/4053-separating-story-from-gameplay. Accessed 10 Dec. 2026.

"Star Wars: The Old Republic." *ESRB*, www.esrb.org/ratings/31564/star-wars-the-old-republic/. Accessed 10 Dec. 2026.

"Storyline for Dragon Age: Origins." *Dragon Age Wiki*, dragonage.miraheze.org/wiki/Walkthrough_for_Dragon_Age:_Origins. Accessed 10 Dec. 2026.

"007 First Light." *ESRB*, www.esrb.org/ratings/41159/007-first-light/. Accessed 10 Dec. 2026.

### Internal project references (not external sources)
- `docs/lore/lore_and_tone_bible.md` (tone rules 4.7; factions 4.5; lore hooks 4.1)
- `docs/research/basement_home_system_spec.md` §5 (favor ledger)
- `docs/research/story_canon_conflicts.md` (Jules "former black-hat kid who has turned white hat")
- `docs/research/harbor_end_town_map.md`, `docs/region_map.md` (Cafe Row, Pixel Arcade, Spirewater)
- `docs/writing/01_moving_day_couch.md` (Move-In / Day 1 opening)
- `studio/handoff/gamer-grok/chief_of_staff_marlow_quince/character.md` (Marlow Quince\*, Lyceum Wall; pending Issac's review)
- `godot_slice/scripts/game_state.gd`, `godot_slice/scripts/npc_memory.gd` (read-only check of save v4 flags and tag format)
