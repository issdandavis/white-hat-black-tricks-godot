# Story canon conflicts: Arrival chapters vs. the design doc

Written by Peyton (research), Fri Dec 4, 2026 (PT). Read-only comparison; nothing else was edited.

**Sources compared**
- `Chapters/01_Arrival/00_Overview.md` to `11_Chief_Reveal.md` (the only chapter folder), `PROLOGUE_AND_DORM_SPEC.md`, `README.md`
- `docs/designs/white-hat-black-tricks-design-doc.md` (the canon, per the team board) and its backups v1 to v5
- Context: `godot_slice/project.godot`, `docs/lore/lore_and_tone_bible.md`, `lore/issac_lore.txt`, `docs/TEAM_BOARD.md`

**Big picture.** The Arrival chapters were written first, for an Unreal 5.4 kit that was never built. The design doc came later and never mentions most of the chapter cast (Ski, Amari, Holland, Cassian, Wren), the fight club, the gym basement, the frat hook, or CSSID. The live game is a Godot 4.7 one-block slice that follows the design doc. So most conflicts are "the chapters say X, the design doc is silent or says Y."

`lore/issac_lore.txt` is a math/architecture manuscript with no game characters or places, so it caused no conflicts. The lore bible adds one (C17).

**Labels.** **ISSAC** = needs Issac's decision. **SAFE** = a safe fix the team can make without him (still a recommendation; no files were changed).

**Count: 24 conflicts. 8 need Issac, 16 are safe fixes.**

**Status (Dec 4, 3 PM PT):** 13 APPLIED in `Chapters/01_Arrival/` (backups `*.bak-2026-12-04`), 3 HANDED TO GAMER GROK (`docs/research/safe_fixes_for_gamer_grok.md`), 8 WAITING ON ISSAC. Chapter line numbers in the quotes below are from before the fixes.

---

## Top 5 (most important)
1. **C01 Engine:** the chapters say Unreal 5.4+, the design doc says Unreal 5.8, and the real build is Godot 4.7. ISSAC (for the canon line); the doc text fix is safe (C02).
2. **C05 Dorm history (APPLIED Dec 4: under the frat house, coal-chute entry):** a "decommissioned frat" under the gym doesn't fit a college that is opening dorms for the first time. ISSAC
3. **C09 Villains:** the chapters' Act I antagonist (Cassian) and true villain (Wren) don't exist in the design doc, which has its own Act I threats. ISSAC
4. **C12 Where Jules lives / what's the first playable:** the chapters start in the gym basement and say Chapter 1 is "the first playable slice"; the design doc's slice opens on moving day at the laundromat apartment. ISSAC
5. **C08 Jules as "faculty chief":** the chapters make Jules publicly the building's faculty chief, while the design doc treats him as an ordinary first-year with grades on the line. ISSAC

---

## A. Engine and build details

### C01: Which engine is canon (ISSAC)
- **Status:** WAITING ON ISSAC
- Chapters: `00_Overview.md:5` "Engine: **Unreal Engine 5.4+**"; `PROLOGUE_AND_DORM_SPEC.md:7` "Unreal Engine 5.4+ (this repo is unbuilt source…)"; `README.md:3` "Open it in **UE 5.4 or later**".
- Design doc: `white-hat-black-tricks-design-doc.md:15` "**Engine:** Unreal Engine 5, decided"; same line in v2 to v5 (line 15).
- Reality: `godot_slice/project.godot:6,9` "White Hat, Black Tricks - One-Block Slice", `config/features=PackedStringArray("4.7", …)`.
- Why it matters: three engines on paper. Every team member reads a different "truth," and Unreal-only plans (Megascans, Motion Matching) waste effort.
- Fix: Make Godot 4.7 the engine for the current build, and write that down in the design doc. Keep Unreal as "possible later port" only if Issac still wants it. Issac's saved profile also says Unreal 5.8, so he should confirm.

### C02: Design doc MVP section still says Unreal 5.8 and Unreal-only tools (SAFE)
- **Status:** HANDED TO GAMER GROK (safe_fixes_for_gamer_grok.md)
- Design doc: `:591` "The first vertical slice is one small block of Harbor State in **Unreal Engine 5.8**"; `:593` "World Partition and day and night Data Layers wait until after the slice"; `:595` "small Motion Matching database, Control Rig for sitting… and Chaos knockback"; `:603` "add… World Partition, day and night Data Layers".
- Reality: `godot_slice/project.godot:9` Godot "4.7"; the slice exists and is being built in Godot.
- Why it matters: the gameplay brief and Gamer Grok's plan follow this section. The names point to tools that don't exist in Godot.
- Fix: Reword the MVP section with plain stand-ins: "Godot 4.7" for the engine, "streaming town chunks" for World Partition, "day/night lighting presets" for Data Layers, "simple animation blending + IK" for Motion Matching/Control Rig, and "Godot physics knockback" for Chaos. The design goals (moving day, one lab, one cafe-steps fight, last-bus essay, hanging out) stay the same. This is the same pattern as the rest of the doc's "UE5 adaptations" (`:86`), so the headings there should be noted as "Unreal reference; Godot equivalent TBD."

### C03: Chapter files are written around Unreal parts (SAFE)
- **Status:** APPLIED (00_Overview.md:6)
- Chapters: `07_Cutscenes_and_Assets.md:5` "Level Sequences… under `Content/Cinematics/Chapter01/`"; `:38` "Prefer **Fab** free and **Megascans / Quixel**"; `:87` Enhanced Input assets `IMC_OnFoot…`; `:114-125` C++ classes `ACHPrologueGameMode`, `ACHTourGuideNPC`…; `06_Gym_Basement_Dorm.md:45` "Unreal units: 1 m = 100 uu"; `02_Prologue.md:40` `UCHCyberspaceColorFillController`.
- Design doc / build: Godot 4.7 (`project.godot:9`).
- Why it matters: anyone building from the chapters will look for files and classes that will never exist.
- Fix: Keep the story beats; add a note at the top of the chapters folder: "Unreal names are placeholders; in Godot use scenes/scripts with the same jobs." Meter measurements in the basement greybox carry over as-is (Godot uses 1 unit = 1 m). Megascans licenses don't apply in Godot; use the license log on the team board instead.

### C04: Hardware and lighting targets (SAFE)
- **Status:** APPLIED (02_Prologue.md:47; 04_Arrival_Action.md:48)
- Chapters: `02_Prologue.md:47` "30+ on the target 1660 Ti laptop at 1080p Medium, Lumen off"; `04_Arrival_Action.md:48` "Gameplay target is 30–60 at 1080p Medium, Lumen off."
- Design doc: `:237` "Put a look-dev gate in the slice: Lumen or Lumen Lite… versus baked or simpler stylized lighting."
- Why it matters: Lumen is Unreal-only; the 1660 Ti target may also be stale (Issac is upgrading parts).
- Fix: Keep "30–60 fps at 1080p on Issac's laptop" as the target; drop "Lumen," and test Godot's lighting options (baked vs. live global light) instead.

## B. Setting

### C05: A decommissioned frat in a college that is just opening dorms (ISSAC)
- **Status:** APPLIED (Dec 4, 3:35 PM PT; backups `*.bak-2026-12-04c`). The Section 09 sneak-in now uses the frat house's old coal chute (Issac). Edited: `00_Overview.md:9,13,24,27,31`; `01_Intro.md:7,25,30,34`; `02_Prologue.md:65,82,94`; `04_Arrival_Action.md:28,34,37,57`; `05_Cafe_and_Hat_Chase.md:3`; `06_Gym_Basement_Dorm.md:1,3,7,11,13,18,45,49,55,118,122,123,126,132`; `07_Cutscenes_and_Assets.md:19,27,28,47,68,83,94,95,108,110`; `08_Campus_Tour.md:23,26,27,32,33,35`; `09_Roof_Sneak_In.md` (whole section, beats kept); `10_Fight_Club.md:15,17,25`; `11_Chief_Reveal.md:7`; `docs/research/dorm_purchase_props_spec.md:11`; `docs/writing/00_INDEX.md:39`; `docs/writing/01_moving_day_couch.md:15`. Asset names (`GymBasement_Unlisted`, `L_GymBasement`, `CS_01_RoofBrawlEnd`) and file names were left alone and given notes, because they are tied to C01.
- Earlier: DECIDED BY ISSAC (Dec 4): Jules's basement dorm is under the frat house, not the gym. ("yeah he lives under the frat house in the basement dorm," Issac, Dec 4, 2026.) The frat house is a real house in Harbor End, which also gets around the "new dorms, old frat" problem: the house is older than the college's dorms. Chapter prose is not edited yet. The lines that still say "under the gym" are listed in `frat_basement_dorm_reference.md` under "Canon updates needed." No `docs/designs/` hits.
- Chapters: `06_Gym_Basement_Dorm.md:3` "a **decommissioned frat space under the gym**… It was for Greek life, then taken offline."
- Design doc: `:43` "The game is set in the first year Harbor State offers four-year degrees and opens its dorms" (same in v1 line 42, v2–v5 line 42); `:594` couch "stamped Property of Harbor Community College."
- Why it matters: a former community college opening its first dorms wouldn't have an old frat house. Players and writers will notice.
- Fix options: (a) It was a short-lived "booster club / athletics lounge" from the community-college days, never a legal dorm, which keeps the "not a legal single" and "start a frat to keep it" hooks; or (b) the college hurried to list every room it owns, including this one. Recommend (a). Issac picks.

### C06: Harbor State vs. Harbor End naming (SAFE)
- **Status:** APPLIED (00_Overview.md:4; 04_Arrival_Action.md:16)
- Chapters: `00_Overview.md:4` "Setting: **Harbor State College**"; `04_Arrival_Action.md:16` "Harbor State as a little city"; `07:94` map named `L_HarborBlock`. Harbor End never appears.
- Design doc: `:30` "Harbor End, the college town by the river"; `:350` "Harbor End… Harbor State College on College Hill, Cafe Row…". Older versions v1–v5 have no Harbor End (it arrived in the Region and Dive pass, `:687`).
- Why it matters: the team (and Gamer Grok's messages) use "Harbor State town." The school and the town are different things now.
- Fix: Harbor State College = the school on College Hill. Harbor End = the town. Fix wording in the chapters when they're next revised.

### C07: Campus size and layout (SAFE)
- **Status:** APPLIED (01_Intro.md:7; 05_Cafe_and_Hat_Chase.md:3)
- Chapters: `01_Intro.md:7` "one persistent, compact campus: quad, Student Union cafe, classrooms, a PC lab, dorms packed like a little city, and a gym"; `05_Cafe_and_Hat_Chase.md:3` "moves across the big campus"; `02_Prologue.md:39` density like "Fable 2… Assassin's Creed rooftops, Hogwarts Legacy grounds."
- Design doc: `:365` "Harbor End is about half a kilometer across in the current greybox"; `:350` campus on College Hill, cafe/laundromat/arcade on Cafe Row; `:43` first year with dorms.
- Why it matters: "dorm stacks like a little city" doesn't match a brand-new, small dorm program in a half-kilometer town.
- Fix: Use the design doc's map. Describe the dorms as one or two new halls on College Hill plus the gym; the "little city" feeling comes from the town around it.

### C11: Where Mara's cafe is (SAFE)
- **Status:** APPLIED (01_Intro.md:7; 04_Arrival_Action.md:28,57; 05_Cafe_and_Hat_Chase.md:3,8,13; 07_Cutscenes_and_Assets.md:94; 08_Campus_Tour.md:15); design-doc half HANDED TO GAMER GROK
- Chapters: `05_Cafe_and_Hat_Chase.md:8` "**Mara** — cafe regular at the Student Union counter (from the design doc)"; `08_Campus_Tour.md:15` "The quad and the union (Mara's cafe in the background…)".
- Design doc (disagrees with itself): `:551` "Mara at the Student Union coffee counter"; `:273` "meet Mara at the coffee counter" (Student Union cafe); but `:327` "The last-bus stop sits on the same block as Mara's cafe and the laundromat" and `:350` Cafe Row holds "the laundromat, the cafe, and the arcade."
- Why it matters: the Godot slice is built around Cafe Row (66 mentions) and the last-bus stop; New Bot 1 is writing "Mara at the cafe" now.
- Fix: Mara's main job is the Cafe Row cafe next to the laundromat and last-bus stop. If the Student Union counter is kept, make it a second short shift or drop it. Update chapter 05/08 to send Jules into town for coffee.

### C16: Car arrival vs. bus directions (SAFE)
- **Status:** APPLIED (05_Cafe_and_Hat_Chase.md:8)
- Chapters: `02_Prologue.md:3` "Jules is already in the car, on the road to Harbor State"; `04_Arrival_Action.md:11` car-exit cinematic.
- Design doc: `:45` "In Jules's first week, Mara says to get off where the old video store used to be."
- Why it matters: small, but it reads as if Jules arrived by bus.
- Fix: Both work: he's driven in on move-in day, and Mara's bus directions come later that week. Note this in the chapter.

## C. Characters

### C08: Jules as the building's "faculty chief" (ISSAC)
- **Status:** WAITING ON ISSAC
- Chapters: `02_Prologue.md:102` "Jules invents a campus-facing identity so the unlisted basement has a **faculty chief** — him… **Cyber Security Special Infiltration Division** (CSSID)"; `11_Chief_Reveal.md:34` "the room understands he is the chief they were just promised."
- Design doc: `:14` Jules is a "former black-hat kid who has turned white hat"; `:26` "Classes are real mini-games with real grades"; `:33` hacking stays on made-up Harbor State systems. The doc never mentions CSSID or a faculty title; `:614` leaves the Act II unit's name open.
- Why it matters: a student who has publicly faked a staff title changes his whole first year (does admin know? why isn't he expelled?). It also clashes with the "white hat" pitch.
- Fix: Keep it as a joke title that only students believe, and have it come back to bite him (a hearing, or Wren using it). Or tie CSSID into the Act II unit's name as a twist. Issac picks.

### C09: Who the villains are (ISSAC)
- **Status:** WAITING ON ISSAC
- Chapters: `11_Chief_Reveal.md:8` "**Cassian Whitlock ("Cass")** — … the **Act I antagonist**"; `:10` "**Wren Calder** — … The **true villain**".
- Design doc: no Cassian or Wren. Act I threats are `:279` "the senior who has tied someone's bag (or hands) to a railing", `:296` "The one who ties people up", `:295` the skimming treasurer, `:311` "the organizer who will actually hurt people" (registrar incident ends Act I).
- Lore bible: `lore_and_tone_bible.md:145` "Kael's belief… is the villain's thesis" (Crown Row, Spirewater).
- Why it matters: three villain lists with no links. Writers can't plan Act I.
- Fix (merge): Cassian = the face of the Harbor Charter and the railing senior / ranking-board rival; Wren = the registrar-incident organizer behind the doxxing threat; Kael-style ideas = Wren's Spirewater backers in Crown Row. Issac confirms.

### C10: Chapter cast missing from the design doc (SAFE)
- **Status:** HANDED TO GAMER GROK (safe_fixes_for_gamer_grok.md)
- Chapters: `05:9` Ski (first-year skater, tour guide); `10_Fight_Club.md:9-10` Amari ("Jules's future #2") and Holland (old fight-club leader); `11:7` the Harbor Charter (prestige clique); `09:14` roof smokers.
- Design doc: `:18` and `:266` only say "rival crews," "pick a crew"; named cast is Jules, Mara, the upstairs neighbor (`:306`), the dean.
- Why it matters: if the design doc is canon, these people technically don't exist.
- Fix: Add a short "Cast from Chapter 1" list to the design doc (Ski, Amari, Holland, Cassian/Harbor Charter, Wren), with the Charter as one of the "rival crews." Safe because it adds without contradicting, as long as C09 is settled.

### C13: Who can join the frat (SAFE)
- **Status:** APPLIED (06_Gym_Basement_Dorm.md:133)
- Chapters: `06_Gym_Basement_Dorm.md:25` "Amari, Holland, and Ski make that suddenly plausible"; but `:132` "with Amari and Holland as plausible first members" (Ski left out).
- Why it matters: small mismatch inside the chapter file; the dorm props spec (`docs/research/dorm_purchase_props_spec.md:94`) lists all three.
- Fix: List all three in both places.

### C14: Ski tags along vs. the "no one follows Jules" rule (SAFE)
- **Status:** APPLIED (08_Campus_Tour.md:34; 10_Fight_Club.md:17)
- Chapters: `08_Campus_Tour.md:34` "He can wait nearby for the roof climb… or hold at the roof edge"; `09_Roof_Sneak_In.md:28` "Jules (and Ski, if present) can open the hatch"; `10_Fight_Club.md:17` "Ski can stay in the loft."
- Design doc: `:551` regulars "will not leave the counter to find him, will not walk him home"; `:367` "Nobody follows Jules between towns."
- Why it matters: the no-stalking rule is a core promise; Ski entering the basement with Jules looks like following.
- Fix: Make Ski a fight-club regular who is going there anyway (his own routine), so he's present on his own terms.

### C15: Jules's look and how it's chosen (ISSAC)
- **Status:** WAITING ON ISSAC
- Chapters: `03_Character_Design.md:9-12` six ancestry presets, height 150–205 cm, Slim/Average/Heavy, hobby darts/chess/video games, all picked during the hack.
- Design doc: no character creator; Jules is one fixed person (`:14`). Team board tone note (Issac, Dec 4): "Jules's default look is grounded and masculine, with no flamboyant fashion."
- Why it matters: a fixed hero vs. a player-made hero changes art, voice and cutscenes.
- Fix: Keep a fixed default Jules (per Issac's note) and treat the seed as optional small tweaks (height, build, hobby). Issac picks how much choice players get.

### C17: Mara's personality source (ISSAC; already open in the lore bible)
- **Status:** WAITING ON ISSAC
- Design doc: `:45`, `:551` Mara as cafe regular who gives bus directions.
- Lore bible: `lore_and_tone_bible.md:158` suggests modeling her on the MWM Mara who "moves bread and water"; open question at `:297`.
- Chapters: `05:14` just "takes an order or a 'you look new' line."
- Fix: Issac answers lore-bible question 1. No chapter change needed until then.

## D. Order of events

### C12: Where Jules lives and what the first playable section is (ISSAC)
- **Status:** WAITING ON ISSAC
- Chapters: `00_Overview.md:8` "This chapter is the first playable slice of the game"; the basement is his home from day one (`06:3`).
- Design doc: `:591` slice = "the laundromat building with Jules's apartment, plus Mara's cafe and the last-bus stop… moving day as the opening"; `:262` "In Summer he leaves the dorm for the apartment above the laundromat"; `:269` orientation gets him "a dorm key." v1 (`v1:262`) said "dorm or first apartment"; v2 onward made it the laundromat.
- Why it matters: the team board build order (graphics, gameplay, story) is already following the design doc's slice. The chapters' story also raises a question: if he founds a frat to keep the basement, why move out in Summer?
- Fix: Keep the design doc's slice as the build target, and treat Chapter 1 as the story's start, built later. Give a reason for the Summer move (housing finally closes the basement, or the frat takes the space and he gets his own place). Issac decides.

### C18: Hacked room vs. orientation week (SAFE)
- **Status:** APPLIED (00_Overview.md:31)
- Chapters: room comes from the hack (`02:70` "The room assignment always succeeds"); no orientation scene.
- Design doc: beat 1 `:268-269` "Orientation week… get a student ID, a dorm key."
- Fix: Arrival happens the day before orientation; at orientation the dorm key turns out to be for the basement, which pays off the hack.

### C19: Which fight comes first (SAFE)
- **Status:** APPLIED (09_Roof_Sneak_In.md:16)
- Chapters: hat chase QTE (05), then `09_Roof_Sneak_In.md:16` "This is the first real melee after the arrival", then the gauntlet (10).
- Design doc: beat 3 `:276-278` cafe-steps bag on the railing "Introduces: melee and social confrontation"; MVP `:600` "One punch-up: the bag-on-the-railing confrontation."
- Fix: In story order, the roof brawl teaches fists; the cafe steps become the first *moral-choice* fight (punch up, walk away, pile on). In the slice (out of story order) the cafe steps stay the tutorial.

### C20: Parkour timing (SAFE)
- **Status:** APPLIED (00_Overview.md:31)
- Chapters: parkour is taught on day one (`05:51`, `09:8`).
- Design doc: `:595` "Parkour and climbing wait until after the slice."
- Fix: No story change: it's a build-order note. Chapter 1 parkour comes after the slice ships.

### C21: When the water cutscene plays (SAFE)
- **Status:** APPLIED (02_Prologue.md:121,126)
- Chapters: `02_Prologue.md:121` "Jules notices the water is off on the way in"; `:126` plays "the first time Jules enters the utility alcove"; vs `06_Gym_Basement_Dorm.md:14` "fires the first time Jules, as owner, reaches the utility alcove… after Section 11."
- Fix: Use the 06 version (after Section 11), since he enters through the roof into a fight club; reword 02.

### C22: Basement floor plan doesn't add up (SAFE)
- **Status:** APPLIED (06_Gym_Basement_Dorm.md:59)
- Chapters: `06:56` main hall "13.0 × 8.0" at (0,4); `:55` chapter room 9×6 at (13,10); `:59` bike alcove ends at y=4. That leaves an unassigned 9 m × 6 m gap (x 13–22, y 4–10). The ASCII plan (`:79-80`) shows the hall filling it ("chapter overlap on the east").
- Why it matters: Gamer Grok and the dorm props spec use this layout.
- Fix: Make the main hall 22 × 6 m plus the west strip, or label the gap "east hall / ring area." Pick the ASCII version.

### C23: The chapter file list is out of date (SAFE)
- **Status:** HANDED TO GAMER GROK (safe_fixes_for_gamer_grok.md)
- `README.md:13` lists only sections "(Intro, Prologue, Character Design, Arrival Action, Cafe and Hat Chase, Gym Basement Dorm, Cutscenes and Assets)", while 08–11 exist and `PROLOGUE_AND_DORM_SPEC.md:21-24` lists them.
- Fix: Add 08–11 to the README list.

## E. Tone and look

### C24: Humor and look don't agree (ISSAC)
- **Status:** WAITING ON ISSAC
- Chapters: `00_Overview.md:34` "Bully — stylized, cartoon-but-real… slapstick-safe"; `04:16` "Bully-bright."
- Design doc: `:47` humor "sharp, adult, and unapologetic, not sanded down" (Conker); `:231` "slightly cartoon"; `:233` toon/cel shading.
- Newer direction: team board tone note (Issac, Dec 4) "Fable-style humor: playful, a little ridiculous"; `docs/research/next_gen_look_reference.md` grounded, stylized-realistic, not flat or "Simpsons-like."
- Why it matters: art, writing and sound need one target.
- Fix: Fable-playful humor with some sharp jokes; a grounded, stylized-realistic look (no flat toon shading). Update the design doc's `:47` and `:233` once Issac confirms.

---

## Decisions for Issac (batched; don't send on a test day)
C01 engine canon · C05 dorm history · C08 faculty-chief title · C09 villains · C12 first playable / Summer move · C15 how much player choice for Jules's look · C17 Mara's personality · C24 humor and look.

Safe fixes (16): C02, C03, C04, C06, C07, C10 (after C09), C11, C13, C14, C16, C18, C19, C20, C21, C22, C23.
