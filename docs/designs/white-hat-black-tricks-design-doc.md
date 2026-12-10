# White Hat, Black Tricks: Design Doc

*An Unreal Engine 5 design for a Bully-style college RPG in which real coding, class grades, academy-style drama, and who you punch become the campaign. It covers a compact, fully enterable college town Jules runs in third person and actually lives in, ranking and lab-access tension, a four-quarter first year that opens into multi-year work and home life, unhurried time with people, the last-bus essay, the Act I to Act II beat sheet, systems, a sandboxed AI defender, and a first vertical slice.*

This file is an export of the design-doc Page as of 4 December 2026, Pacific Time.

Page: https://cursor.com/canvas/store-ee4f8ab6-bacf-453c-a849-b030b1c204d0/55cac1c7-9983-4e3a-8176-90db27dc41ea

## Pitch and pillars

- **Working title:** White Hat, Black Tricks
- **Alternatives:** Harbor State, or Punches Up
- **Setting:** Harbor State College and its town, a fictional public campus in the first year it offers four-year degrees and opens its dorms, with academy-style ranking and lab-access drama, enterable shops, workplaces, and homes
- **Protagonist:** Jules, a former black-hat kid who has turned white hat and still keeps a few black-hat tricks for fun, all of them fictional and sandboxed
- **Engine:** Unreal Engine 5, decided
- **Status:** Design only, as of 3 Dec 2026, Pacific Time. This is not a build and not a licensed partnership.

- **Chapter 1 cast (from `Chapters/01_Arrival/`):** Ski, a first-year skater and tour guide; Amari, the new fight-club leader; Holland, the old leader; Cassian Whitlock and the Harbor Charter, a prestige clique and one of the rival crews; Wren Calder. Their exact villain roles wait on Issac (C09).

Hook: a compact, fully enterable college town Jules can actually live in, where you run the campus in third person, classes and ranking boards have teeth, rival crews keep the drama high, the fights are about who you punch, the jokes stay sharp, and there is still time to sit still with the people who matter.

> What would Jules do on a Saturday three years after he moved to town?
>
> — Pitch test

That Saturday should be fun whether he is enrolled, graduated, or withdrawn.

- Schooling is the difficulty curve. Classes are real mini-games with real grades, and an in-game degree is the campaign spine, not a real credential.
- Time on the PC is not a waste. Actual Python, a teaching shell, and networking ideas, run in a sandbox, unlock in-game tools and real skills.
- Morality is who you target. A good bully punches up, for example throwing hands with the person who ties people up, and punching down has a cost.
- The campus and town are a place you inhabit. You run them in third person, walk into real interiors, and live a weekly life among regulars who keep their own routines and never follow or seek you out. Ranking boards, rival crews, and practical showdowns keep the pressure on. Hanging out is already part of the education, and the clock leaves time to be a person.
- The world has two layers. The Real World is a skyscraper big city, Spirewater, plus Harbor End, the college town by the river, and two smaller towns. The Dive Worlds are arcade and VR shooter worlds the characters log into for fast first-person play, in the vein of Code Lyoko, Sword Art Online, and Ready Player One, but with a log-out button, no death, and nothing grim.
- You cannot stop them all. Act II is triage: get the ones who will really hurt people, with an AI defender that learns only from sandboxed, fictional attacks.

**Sandbox only:** Every hacking or network scene stays on made-up Harbor State systems. The game never includes working real-world exploit code, never points at a real target, and never teaches a live attack. What you learn is general programming and defensive reasoning. Black-hat flavor is fictional, comedic, or clearly contained in the sandbox.

## Why Unreal Engine 5

This game is a third-person, compact town and campus in the spirit of Rockstar's Bully, dense enough that shops, workplaces, and homes are real interiors, with believable locomotion, parkour and climbing, physics-backed brawls and pranks, and townspeople who live full days and nights. That town has to stream as one place. Unreal Engine 5 is the fit because those problems already have first-party systems: World Partition for the campus, Motion Matching and Control Rig for movement, Chaos for physical comedy, and a look-dev path for a stylized, readable art direction. The engine is also free to start, which matters for a solo developer with little upfront money. The first playable slice should be built on Unreal Engine 5.8, which is the latest full release. Unreal Engine 5.9 is only a preview. In a 9 November 2026 preview announcement, Epic said it had been accumulating changes for an eventual 5.9 release the following year, which is 2027. This document cites the 5.8 documentation. Epic strongly recommends a dedicated GPU with a high amount of VRAM. Epic's 5.8 hardware guidance also recommends 32 GB of RAM and 8 GB or more of video memory, and its Linux development notes warn that the Vulkan renderer on Linux is not friendly to low amounts of VRAM. The Grok Bot computer has no GPU, so UE5 work happens on Issac's own PC. The Python labs, the CampusOS sandbox, and the defender can be built on the bot computer.

Under Epic's standard terms for a game that ships Unreal Engine code to players, development itself does not require paid engine seats. A 5% royalty applies to that product's worldwide gross revenue after the first $1 million USD of lifetime gross revenue; the first $1 million stays royalty-exempt. In a calendar quarter where the product earns less than $10,000 USD, no royalty is owed for that quarter. Revenue from sales on the Epic Games Store is excluded from the royalty calculation. Games launched on or after 1 January 2025 that qualify for Launch Everywhere with Epic (shipping on the Epic Games Store before or at the same time as other stores on corresponding platforms) can take a reduced 3.5% rate across platforms, including consoles, for as long as they keep qualifying. Submit Epic's Release Form before shipping or collecting revenue, then report and pay any royalties quarterly, due 45 days after the quarter closes. These terms can change; Epic's EULA change log was updated as recently as 30 October 2026. Re-read the current license before you ship, starting at https://www.unrealengine.com/en-US/license, https://www.unrealengine.com/eula/unreal, https://www.unrealengine.com/en-US/release, and https://www.unrealengine.com/en-US/faq.

## Setting and tone

The game is set in the first year Harbor State offers four-year degrees and opens its dorms. The spirit is closer to the 2006 film Accepted, a comedy about inventing a college, than to a storied private campus, but the town should feel grounded. Bellevue College, a real public college in Washington, opened in 1966, joined the state community-college system as Bellevue Community College, had its first applied bachelor's degree, in radiation and imaging sciences, approved by the state in 2006, officially became Bellevue College and began offering applied bachelor's degrees in 2009, and later added a residence hall. Harbor State is not Bellevue, and it compresses that kind of change into a single first year for drama. The school itself is not supposed to be lame or sleepy. The new university sign is shiny; the underbelly is not. Ranking boards and lab-access tiers, rival crews, donor pressure on a first-year four-year campus, and high-stakes practical showdowns sit on top of the grounded living. You run the campus in third person, the way the 2005 console editions of The Sims 2 let players take direct control of a Sim, and you live in it the way Mass Effect lets you walk the Normandy between missions.

You learn the history from a joke you can see. The dean unveils a polished university sign while the bus driver, the town, and half the faculty still call the stop the community college. In Jules's first week, Mara says to get off where the old video store used to be; two years later he gives a freshman the same directions. Each lot should keep a short storefront history (business, opened, closed), and locals should name the oldest one they knew. The cue is The Indie Stone's 31 December 2012 post Happy New Year (and map stuff), which uses a local Zippee Market instead of a generic corner store to give the world personality: https://projectzomboid.com/blog/news/2012/12/happynewyear/

The look can stay stylized and a little cartoon, in the way Conker's Bad Fur Day looks friendly until the jokes start landing. Harbor State's humor should be sharp, adult, and unapologetic, not sanded down, while the drama stays grounded enough that a quiet night on a couch or a long bus ride still matters. Life is Strange is the reference for that campus and small-town atmosphere, and for choice-driven mystery and environmental beats you can actually stand still in.

## Touchstones and tone DNA

These games are inspirations for world, tone, and pacing, not crossovers, licenses, or sequels.

| Touchstone | What we take | What we leave |
| --- | --- | --- |
| Project Zomboid, pre-outbreak, plus The Sims | A dense, fully enterable town: stores, neighborhoods, workplaces, and homes. Years to go to school, get a job, work, live, and keep a real furnished place, with better UE5 graphics. Townspeople run continuous day-and-night lives: shifts, needs, commutes, hangouts, and sleep. | The outbreak itself, and treating time-skip tools as the point of the simulation. |
| Project Zomboid region layout (Knox Country), as a map shape only | One very large skyscraper city with several smaller towns spread across a county. PZwiki, a community wiki whose Louisville page says it was last updated for an older build (42.11.0), calls Louisville the largest city in Knox Country, with everything from tall high rises to dilapidated districts. Harbor State's region copies the shape of the idea, not the map: one big city, one college town, and two small towns joined by road, rail, and river. Relative positions of PZ's towns were not verified from game files in this pass. | The outbreak, the quarantine, Louisville's name and districts, and any copied layout. Every name and shape on our map is original. |
| Code Lyoko, Sword Art Online, and Ready Player One, as the real-world-plus-game-world split | A real life and a game world a character logs into, with the game world's events echoing back. Yen Press's description of Sword Art Online: Aincrad calls it a VRMMORPG with NerveGear and no log-out button. Penguin Random House's description of Ready Player One calls the OASIS a vast virtual world where most of humanity spends its days. Code Lyoko was not verified from an official source in this pass, so it is only a genre label here. | The traps and the death: no one is stuck in a Dive, and game over never means real harm. We also leave every name, map, and character from all three, and Ready Player One's rival killers. |
| Call of Duty multiplayer, as a genre of fast first-person modes | Short, fast first-person rounds built from a few mode shapes: a team score race, capture points, a zone that rotates, a 2v2 with no respawns, and attack and defend. GameSpot's list of Black Ops 6 launch modes names Team Deathmatch, Domination, Search and Destroy, Kill Confirmed, Free-For-All, Hardpoint, Gunfight, Headquarters, Kill Order, Control, Face Off, and a Hardcore variant. Verified for that launch list only; later games' lists were not checked. | Every Call of Duty name, map, weapon, operator, and the gore. Dive modes use original names for the same common shapes, and avatars de-res instead of dying. |
| The Darkness (2007), the couch moment | Unhurried domestic time. In Starbreeze's game, Jackie Estacado can sit with Jenny Romano and watch To Kill a Mockingbird. Lingering on the couch earns the Romantic achievement, 'Real guys stick around for their ladies.' Sources disagree on the exact unlock: older guides say Jenny's kiss, and FRVR's 12 November 2026 interview says watching the whole film, so this document only claims that lingering on the couch earns it. Lead designer Jens Andersson said leaving is up to the player and was made hard on purpose, because you have to push Jenny off. Harbor State should let the player decide when a good evening is over: a show on the couch, a diner booth, the late bus with Mara, an evening in the apartment. The game never rushes Jules out, and those hours make later stakes hurt more. | The supernature and the crime story. We borrow the quiet, not the shooting. |
| Life is Strange (2015), plus True Colors (2021) and Double Exposure (2024) | Grounded campus and small-town atmosphere, expressive character drama, choice-driven mystery, and quiet places you can stand and look. | Any claim that this is a Life is Strange game, and any official crossover. |
| Conker's Bad Fur Day (2001) | Sharp tonal contrast: a stylized, cartoonish outside that hides irreverent, unapologetic, biting adult-college humor and parody. Keep it funny and pointed, not sanitized. | Being crude for its own sake, or letting the jokes undercut every quiet moment. |
| Leisure Suit Larry: Magna Cum Laude (2004) | Unapologetic college-campus comedy, awkward social banter, branching dialogue, and quirky reflex or rhythm campus mini-games sitting beside the serious classes. High Voltage's game is set at fictional Walnut Log Community College, which is a useful cousin to Harbor State's first-year university glow. | Turning Harbor State into a seduction or dating-show game. We take the comedy and the social toys, not that campaign loop. |
| Dog's Life (2003) | Tactile, playful, grounded small-town exploration and a strong sense of place. A campus dog, or other small sensory details in the streets, can carry some of that charm. | A sequel or successor to that game. There is no Dog's Life sequel. Frontier's history page does not mention one. It calls Dog's Life Frontier's own new IP, released on PlayStation 2 on 29 October 2003 and published by Sony Computer Entertainment Europe: https://www.frontier.co.uk/games/history |
| Watch Dogs 2 (2016) and Watch Dogs: Legion (2020) | From Watch Dogs 2: the lighter tone, a phone that hacks a city's people and infrastructure, and story missions with no fixed order. From Watch Dogs: Legion: Census, which gives every Londoner a life, a schedule, and relationships, keeps full characters only in a bubble around the player with everyone else stored as data, and has mission guards ignore their schedules so nobody goes home mid-fight. See Ubisoft's The Tools That Built London (https://news.ubisoft.com/en-us/article/4po3S9Pwp1YcgBmGPmQxAh/watch-dogs-legion-the-tools-that-built-london) and the GDC 2021 talk Census: The Systemic Backbone Behind Play As Anyone in Watch Dogs: Legion. | Profiling bystanders. PC Gamer called Watch Dogs 2's cash-skimming profiler a double standard (https://www.pcgamer.com/watch-dogs-2-feels-slick-enjoyable-but-terribly-hollow), and Legion's Deep Profiler shows any NPC's hourly schedule (https://videogameschronicle.com/review/watch-dogs-legion). In Harbor State, profiling a bystander counts as punching down, and full profiles only work on punch-up targets. |
| The Sims 2, console Direct Control (2005) | The PS2, Xbox, and GameCube editions, developed by Maxis and published by EA, let players take direct control of a Sim without a cursor (Thorsen, reporting EA, 5 May 2005). Designer Victor B. Andersen later wrote that he helped prototype joystick control, with proximity and direction deciding which objects you could use. You run the Sim in third person, walk up to people and objects, and still live a needs-and-schedules life sim. | Point-and-click Classic Control as the default campus verb, and any claim that Harbor State is a Sims sequel or uses official Sims branding. |
| Mass Effect (BioWare), hub living | Shepard starts on the Normandy, 'the ship that serves as hub throughout the adventure,' where crew gather, hold their own conversations, and react differently (IGN, GDC 2007). Casey Hudson later said slow deck-to-deck travel had been a barrier to relationships, that making the ship fun to move around fixed that, and that Interrupts were a take-action system: seize a moment in a conversation, or let it pass (DigitalChumps; Peckham, PCWorld). Loyalty missions can dramatically change the endgame (VideoGamer, 18 Dec. 2009). Harbor State's campus is that hub: walk it in third person, let hangouts evolve after missions, and make later stakes hurt because you have a place and people to come back to. | Paragon and Renegade branding, a meter that moralizes every line, and any design that makes friends follow or seek Jules. Habits already do the loyalty work under the no-stalking guardrail. |

## Comparisons and competitors

Agefield High: Rock the School, by Refugium Games, is a Bully-style school game. It launched on Steam on 12 August 2026, on PlayStation 5 on 25 September 2026, and on Xbox on 2 October 2026. It is a competitor, not a touchstone or a license, and its reviews are worth studying.

## Academy drama and tension

Harbor State is a lived-in college town, not a worksheet and not a sleepy textbook sim. The drama should feel like a magic or sci-fi academy that still has to run a real week: public standing, crews that want you, practicals with an audience, and a shiny new university face with something rougher underneath. We take structures from published academy stories, not their characters, magic systems, or licenses.

| Playbook | Verified source | Harbor State move |
| --- | --- | --- |
| Prestige tracks, ranking, and lab-access tiers | Tsutomu Sato's The Irregular at Magic High School, Vol. 1 (Yen Press) is set in 2095, with magic treated as technology and a rigorous discipline. First Magic High's ironclad rules put brilliant Miyuki in prestigious Course 1 and her brother Tatsuya in Course 2. Official copy from Fuji Television and Tappytoon places Desir back at the enrollment ceremony of Hebrion Academy, the Empire's top school for mages. Official Apple TV episode listings add the enrollment test, his placement in the beta class despite his result (Romantica, a noble, is placed there too), and a ranking tournament his party must win to be promoted to the alpha class. | A visible lab-access and practical board, not a magic exam. High standing opens better sandboxed labs, tools, and workshops; a bad week can bump you down a tier. Jules is the street-smart outsider on a campus that suddenly wants to look like a four-year university. Do not copy Course 1, Blooms and Weeds, or Hebrion's tournament by name. |
| High-stakes practicals and a campus that tests you | In a 24 September 2009 NPR Talk of the Nation interview, Orson Scott Card said Battle School, a place for training soldiers for three-dimensional space combat through serious war games, is 'at the heart of Ender's Game,' a story first published in Analog in August 1977. The school is the test, not a waiting room between missions. | Midterms, proof duels, and HarborNet practicals are public enough to sting. Grades gate tools and lab access. This is not a military child-soldier school and not a body-count exam. The tension is standing, crew loyalty, and who gets hurt if you blow it. |
| A shiny campus with a dark underbelly | Naomi Novik's A Deadly Education (Del Rey, 2020), the first Scholomance novel, is official publisher copy for a magic school with no teachers, no holidays, and no truly safe friendships: students must graduate or die, and the heroine is as dangerous as the monsters. Official Yen Press copy for later Irregular volumes also has Tatsuya recruited to a disciplinary committee and finding that there is more to Magic High than he realized. | Harbor State is not a death school. The new university sign, donor money, and the dean's four-year push are the shiny face. Under them: locked labs, a fictional curiosity club, secret HarborNet rooms, mentors who are not telling everything, and the Act II cyber-response unit knocking on a shabby annex door. Keep the jokes sharp so the underbelly never turns grimdark for its own sake. |
| Surveillance versus an underground crew | Cory Doctorow's official synopsis of Little Brother (Tor, 2008) describes Marcus, a seventeen-year-old who already knows how to outwit his high school's 'intrusive but clumsy surveillance systems,' then faces a city turned into a police state after a terrorist attack. The conflict is privacy, power, and a crew that will not stay quiet. | Map this onto Harbor State's fictional donor and campus-IT pressure versus the curiosity club and sandboxed HarborNet work. Never point at a real network, never ship a live exploit, and never treat classmates as raw material for a profiler. Bystander profiling stays a punch-down. |
| Proof duels and many views of the same byte | Issac Daniel Davis's Trits, Bits, and Bobs for Math Majors, a companion to the Architecture Edition, opens with 'one byte, every way the machine and this book can read it.' Later it treats binary, balanced ternary, a color, or a tone as views that still route back to the same bytes. It includes axiom-free Lean 4 exercises named signed8_range, negate_by_flip, grayTrit_not_injective, and relu_monotone. | Those named exercises become optional, high-stakes proof duels and midterm practicals: an audience, a clock, lab access on the line, not a worksheet. A HarborNet inspector lets the same sandboxed signal wear different faces so a hidden anomaly shows up. This is original in-game work inspired by the book. It is not a Lean partnership unless a real license exists later. |

What we leave: licensed characters, magic systems, Battle School's child-soldier premise, a school that kills its students, real surveillance or attack tools, and any new real-world partnership. Mentors with secrets, rival crews, and take-action beats in a conversation are Harbor State's own, played through UE 5.8 third-person movement, Smart Object hangouts, and the Habits guardrail.

## Verified systems and UE5 adaptations

The notes below are the verified design and engineering mechanisms those games actually used, and the exact Unreal Engine 5 hooks Harbor State should copy. Claims come from developer interviews, official manuals, technical notes, and studio documentation consulted on 3 December 2026, Pacific Time. Official system names are used only when a source uses them. Community shorthand is labeled as such. Nothing here is a license to ship copyrighted films, trademarks, or real-world exploits.

The Page uses a control to switch games. All 11 entries are below.

### Bully (2006) and the Bully 2 prototype

**Verified mechanism**

Rockstar Vancouver's Bully is a compact open world. Jimmy starts on the school grounds, then unlocks Bullworth Town, Old Bullworth Vale, and later districts such as New Coventry and Blue Skies Industrial Park. About sixty named students sit in five school cliques (bullies, nerds, preppies, greasers, and jocks), plus townies. Classes are self-contained mini-games; finishing a course unlocks a lasting perk, such as new fighting moves from Gym or a better chance of talking a prefect down after English. Designer Tyler McCulloch, who worked at Rockstar Vancouver through shipment, says he designed the social reputation system and scripted mini-games, NPC navigation, and ambient NPC interaction. Former Rockstar New England staff told Blake Hester at Game Informer that a later Bully 2 prototype aimed for a smaller, denser map than GTA IV, with every visible building enterable, and for NPCs who would remember specific acts. As one anonymous developer put it, they wanted actions to mean more than 'a 20-foot radius and the five-second memories' of whoever stood nearby, so that 'if you pulled a prank on your neighbor, they'd remember it.' Those remarks describe a prototype goal, not a shipped sequel. As of 3 December 2026 there is still no official Bully 2 release.

**How Harbor State adapts it in UE5**

Harbor State stays on a Bully-scale walkable campus and town, not a GTA-sized map, and uses World Partition cells plus Data Layers instead of hand-placed district loads. Faction standing stays a group reputation ledger (punch up or down, who saw it). Class mini-games still grant permanent open-world verbs. Per-NPC memory, already in Habits, follows the Bully 2 goal rather than a five-second radius: compact SaveGame records, no stalking, and no claim that Rockstar shipped that system.

*In-text sources:* Cole; McCulloch; Hester. Full citations are in Works Cited.

### Project Zomboid

**Verified mechanism**

In an official October 2012 interview, programmer Chris 'Lemmy' Simpson said map streaming removed loading screens and cut memory use by keeping only a local slice of the map loaded, instead of entire old-style cells. Because NPCs could no longer 'know' the whole world, the team added a 'meta-game' that tracks virtual survivor groups across the unloaded map as they move between buildings, loot, and survive for weeks or months, then turns nearby encounters into more interesting meetings. Official 2012 development notes also described a skill redesign in which books and willing NPCs would give a substantial bonus to learning speed, because leveling by repetition alone would take too long to be practical. The studio's own posts use 'moodles' for the status and emotional states that shape play. Container loot is defined by room and container type in the shipped game; exact spawn timing has changed across builds, so this document does not freeze a single loot formula.

**How Harbor State adapts it in UE5**

The pre-outbreak fantasy is the dense, enterable town, not the infection. In UE5, World Partition's distance-streamed grid cells do the job of Zomboid chunks: one persistent level, cells load and unload around a streaming source. Enterable shops, workplaces, and homes are ordinary actors in those cells, with save-persistent interior state (furniture, job props, a rented room). A lightweight meta layer, not a full body sim, tracks townspeople who are off-screen: shift, location, mood, and inventory flags, then spawns a real pawn when Jules's cell arrives, the way Simpson's meta-game kept the world solid when only a fraction of the map was in memory. Skill books and practice can use honest XP multipliers for Harbor State's classes, without copying Zomboid's combat skills. Moodles, if used, should stay simple (tired, stressed, hungry) and never become a second game.

*In-text sources:* Simpson, 'The Coding of the Living Dead'; The Indie Stone, Mondoid reposts. Full citations are in Works Cited.

### The Sims

**Verified mechanism**

A 31 May 2001 technical note by Kenneth D. Forbus and Will Wright, written around the Edith object editor, is the clearest primary description of the original architecture. The world is a set of objects. Each object holds local data, a procedure that implements a behavior, a check for whether that behavior is possible, and 'a set of advertisements that describe its properties in terms of what need(s) of a Sim it will satisfy.' Uncontrolled Sims choose, from all possible object behaviors, the one that maximizes current happiness; the chosen procedure then runs in the Sim's thread. Advertisements attenuate with distance unless set to none, can be flagged for who may use them, and can be queued ('Allow Consecutive'). Motive dimensions include energy, comfort, hunger, hygiene, bladder, room, social, fun, and mood, and personality can scale an ad's appeal. Simulation constants control how those parameters change over time.

**How Harbor State adapts it in UE5**

Epic's Smart Objects are the right UE5 hook, but they are not a drop-in copy of Maxis advertisements. Official UE 5.8 documentation says Smart Objects are level-placed activities used through a reservation system: FindSmartObjects, Claim, approach a Slot, Use, then Release. They 'do not contain execution logic'; they hand the interactor the data it needs. With World Partition, a streamed Smart Object actor disappears unless it is in a loaded SmartObject Persistent Collection, which keeps a runtime instance in the simulation. Harbor State should store Maxis-style utility ads (need, min/max score, attenuation, who may use this) on Smart Object Definitions or a small data asset, let StateTree and Mass agents score nearby ads, pick among the top options rather than always the single best, and let fixed-clock classes, work shifts, and buses override that utility queue. An NPC only picks between places already on its own schedule, so routines vary without breaking. Jules is never an advertiser, so no NPC walks to him. The no-stalking rule still forbids a 'seek Jules' advertisement.

*In-text sources:* Forbus and Wright, pp. 1 and 5; Epic Games, 'Smart Objects in Unreal Engine - Overview,' Unreal Engine 5.8 Documentation. Full citations are in Works Cited.

### The Darkness (2007)

**Verified mechanism**

In a 12 November 2026 interview, lead designer Jens Andersson told Lewis White that the diegetic films were almost 'a pet project' of art director Jens Matthies, who pushed to use an archive of existing footage so the team would not have to produce hours of television themselves. They compressed and scripted several features onto an Xbox 360 dual-layer DVD of about 8.5 GB, and Andersson said 'all the work with legal' made the feature harder. The point was to 'make the world feel alive': people have TVs, watch TV, and fall asleep to TV. The Jenny couch scene, on Jackie's birthday, is 'totally up to the player.' Andersson said they 'make it hard for the player to leave' (you have to push Jenny off the couch) and give a reason to stay, because the movie is playing. The design goal was to bind the player to Jenny before the story turns, not to show off a film on a disc.

**How Harbor State adapts it in UE5**

Harbor State should copy that framing, not the crime plot and not a licensed feature film unless a real license exists. Lingerable hangouts (Mara's late bus, a diner booth, a couch in Jules's place) stay in first-person-of-place, diegetic screens can play original or clearly licensed shorts, leaving is a deliberate act rather than an auto-skip, and the game never yanks the camera away. That contrast, quiet then consequence, is what later stakes depend on.

*In-text sources:* White, interview with Jens Andersson, 12 Nov. 2026. Full citations are in Works Cited.

### Life is Strange (2015)

**Verified mechanism**

Co-directors Michel Koch and Raoul Barbet, speaking to Mike Diver in January 2016, described a five-episode structure. Episode one was a slow, almost TV-pilot entry point: a 'cocoon' of bedroom and campus that later episodes would make players miss. The game tracks choices and consequences across the season, and the directors said they treated characters in 'shades of gray,' used environmental clues and inspectable details (Koch notes hints planted in a lecture and in photographs), and would not make a difficult subject 'too game-y.' Max's rewind is a narrative mechanic in that game; this document does not treat rewind as a Harbor State system. This research did not find an official Dontnod name for 'Look / Sit / Reflect' nodes. The shipped game does include optional sit interactions (benches, a swing) with score and inner monologue, but that phrasing is player shorthand, not a verified engine term.

**How Harbor State adapts it in UE5**

Harbor State should keep Dontnod's verified tools: inspectable objects that carry character and mystery, a choice-and-consequence flag set in the SaveGame that later scenes actually reference (as the last-bus hearing already does), quarterly pacing that lets Fall stay a slower cocoon, and optional sit or look prompts that play a short cue and monologue without a fabricated system name. Do not ship a rewind. Quiet environmental beats are enough.

*In-text sources:* Diver, interview with Koch and Barbet, 22 Jan. 2016. Full citations are in Works Cited.

### Conker's Bad Fur Day (2001)

**Verified mechanism**

A contemporary GameSpot hands-on by Ben Stahl describes Rare's input design in plain terms: 'The game has large pads that are context sensitive—if you press the B button when Conker is standing on a pad, he'll perform whatever action is appropriate in that scenario.' Examples include pulling out Alka-Seltzer for a hangover or a slingshot for a fight. The campaign is built as spoof chapters of familiar films and genres (Stahl describes a Matrix lobby beat and a Terminator homage), and Stahl notes in-engine cutscenes with a wide range of facial expressions on a bright, cartoon world that hides adult satire.

**How Harbor State adapts it in UE5**

Harbor State's Context Sensitive equivalent is a World Partition-friendly prompt at Smart Object slots and parkour edges: one interact, the verb changes with the slot (sit, vault, order, plug into a campus PC). Keep the Conker contrast in writing and animation—readable cartoon acting, unapologetic college satire, genre-parody set pieces—without turning every quiet hangout into a joke.

*In-text sources:* Stahl, 'Conker's Bad Fur Day Hands-On,' GameSpot, first published 25 Jan. 2001; the 17 May 2006 byline is a later site date. Full citations are in Works Cited.

### Leisure Suit Larry: Magna Cum Laude (2004)

**Verified mechanism**

Design director Tom Smith's official designer diary (12 January 2004) is the primary source. High Voltage first prototyped a Sims-like build, then threw it out because 'The Sims is fun, but it's not Larry'; they wanted jokes at the center of play, not cutscenes between unfunny tasks. A Mad Libs and PaRappa-inspired rhythm prototype 'stank.' The version they kept lets the player 'guide a little icon through a linear progression of other icons—some good, some bad,' with three written options per line, substitutions only at natural speech pauses, and obstacles in the dead time. The rest of the game is wandering a campus hub and playing a variety of short minigames. This document does not use unofficial nicknames for that icon; Smith's diary does not name it beyond 'a little icon.'

**How Harbor State adapts it in UE5**

Harbor State should keep the verified structure: branching conversation as a real mini-game, not a silent dialogue tree, plus quirky reflex or rhythm campus games beside graded classes. Write lines so any legal path still makes sense. Do not adapt the dating-show or seduction campaign. Comedy stays in the talk and the toys, while Python, composition, and the last-bus hearing stay serious when they need to be.

*In-text sources:* Smith, 'Leisure Suit Larry: Magna Cum Laude Designer Diary #1.' Full citations are in Works Cited.

### Dog's Life (2003)

**Verified mechanism**

Alfred Hermida's BBC review, published as the game launched, describes Smellovision as a first-person mode with muted colors in which smells stand out as bright colors, plus self-contained missions and mini-games across zones from a quiet farm to a busy city. In a 2005 Gamasutra interview, David Braben called it a 'smell-o-vision' mode that color-coded scents. There is no Dog's Life sequel. Frontier's history page does not mention one; it calls Dog's Life Frontier's own new IP, released on PlayStation 2 on 29 October 2003 and published by Sony Computer Entertainment Europe.

**How Harbor State adapts it in UE5**

Jules's hacker overlay is a Smellovision analog, not a copy: a toggleable, stylized layer that visualizes fictional HarborNet signals, social heat, and inspectable clues already in the world. It stays sandboxed, never scans a real network, and should make the compact town more readable, the way scents made Frontier's small zones feel thicker. Micro-quests can live in streets and shops without turning the campaign into fetch chores.

*In-text sources:* Hermida; Duffy, interview with Braben; Frontier Developments, Games History. Full citations are in Works Cited.

### Grand Theft Auto IV and V

**Verified mechanism**

The official PlayStation 3 Grand Theft Auto IV manual tells the player to 'Log on and surf the Net at any of the tw@ internet cafes around Liberty City,' and the same manual treats the mobile phone as an essential in-world object and lists activities such as darts, bowling, and pool in the city's bars and nightlife. This document cites that official text for cafes, the phone, and listed pastimes. A finer-grained single-player friendship meter and call schedule is widely reported in community wikis, but it is not spelled out in the manual pages consulted for this pass, so it is not treated here as a verified Rockstar specification. Grand Theft Auto V's official materials, already cited in this document, place a fictional web on laptops and phones; this pass does not add unverified portal brand details beyond what those manuals support.

**How Harbor State adapts it in UE5**

Harbor State's in-game PCs and phones stay diegetic, like tw@ cafes and the IV phone: HarborNet and a fictional campus web that can trigger missions, mail, and research for the last-bus essay, never a real site. Friend hangouts stay closer to GTA's activity list (lunch, a diner, the late bus, a show on the couch) than to a phone that summons people across the map. Schedules belong to the NPC, not to a 'call Jules' loop, which keeps the no-stalking guardrail.

*In-text sources:* Rockstar Games, Grand Theft Auto IV PlayStation 3 instruction manual. Full citations are in Works Cited.

### The Sims 2 (console, 2005)

**Verified mechanism**

The console editions of The Sims 2, developed by Maxis and published by Electronic Arts for PlayStation 2, Xbox, and GameCube, added a control scheme the publisher itself described as letting players 'take direct control of their sim without having to use their cursor' (Thorsen, reporting an EA announcement, 5 May 2005). Designer Victor B. Andersen, who moved from the PC team onto the console project, later wrote that the team wanted to avoid a cursor, and that he helped prototype 'direct joystick control of sims for navigation, with proximity and direction determining which objects the user could interact with.' Life-sim needs and socializing remain; what changes is that you run the Sim in third person and walk up to the world instead of pointing at it.

**How Harbor State adapts it in UE5**

Harbor State should keep that Direct Control feel in Unreal Engine 5.8: Motion Matching locomotion, walk up to a Smart Object or person, and one interact. Needs, schedules, and hangouts still run underneath, the way console Sims 2 kept the life sim inside a third-person body. Do not go back to a point-and-click campus. If Jules stops steering, townspeople can keep their own routines; he should not freeze the block just by standing still.

*In-text sources:* Thorsen, GameSpot, 5 May 2005; Andersen, 'The Sims 2 (Console).' Full citations are in Works Cited.

### Mass Effect (BioWare)

**Verified mechanism**

In a GDC 2007 first-hour presentation covered by IGN, Shepard begins on the Normandy, 'the ship that serves as hub throughout the adventure,' where crew and allies gather, hold their own conversations, use distinct body language, and react to Shepard in different ways. For Mass Effect 2, executive producer Casey Hudson told interviewers that slow deck-to-deck travel had been 'a barrier for people to develop relationships with the characters who are too many floors away,' and that making movement around the Normandy fast and interesting made those hangouts actually happen. He also described Interrupts as a 'take action' system: a prompted moment in a conversation or a dynamic scene where the player can seize physical control and change the course of events, or let the moment pass. A BioWare interview at VideoGamer noted that loyalty missions can 'dramatically change how the endgame plays out.'

**How Harbor State adapts it in UE5**

Harbor State's campus and town are the Normandy and the Citadel: a lived-in third-person hub you walk between high-stakes labs, fights, and hearings. Ambient lines and hangouts should evolve after missions, the way crew talk changes across a Mass Effect run. Habits and lingerable evenings already do the loyalty work; do not copy Paragon and Renegade branding. Optional take-action beats in a conversation (step in, shut a lie down, or let it ride) should be used sparingly, and never to stalk anyone or to throw a punch-down. Walking home to Mara, the neighbor, or the green couch is what makes a later exam or raid hurt.

*In-text sources:* IGN, 'GDC 2007: Mass Effect - The First Hour'; Hudson, quoted in DigitalChumps and in Peckham, PCWorld; VideoGamer interview. Full citations are in Works Cited.

- **System:** currentSystem.name
- **Verified mechanism:** currentSystem.verified
- **How Harbor State adapts it in UE5:** currentSystem.adapt
- **In-text sources:** currentSystem.cite + " Full citations are in Works Cited."

## Art, movement, and the campus

The look should be stylized and readable, slightly cartoon, so a punch-up brawl can stay a bit slapstick without going photoreal-grim. Characters and UI carry the expression; the campus is dense and specific, not a film still.

Toon or cel shading should start as custom materials (snapped lighting, a ramp, a controlled rim) and, if needed, a post-process outline. Unreal Engine 5.8 added an experimental Substrate Toon Shader that is worth a look-dev test, but the MVP should not depend on an experimental feature. Keep a custom-material fallback that ships if the Toon Shader is still experimental or is a poor fit.

Nanite is a good default for static campus meshes (brick, trim, set dressing) so the quad can stay dense without a huge LOD-authoring burden. It is not automatic for every asset. Outlines, some foliage, unusual materials, and certain animated or world-position-offset meshes may need ordinary LODs. Treat that as a per-asset check, not a blanket ban on Nanite for a stylized game.

Lumen is tempting because the school day really does change the light, and World Partition Data Layers can already hold day and night or exam-week variations. The trade-off is that soft, realistic indirect light can wash out flat cel bands. Put a look-dev gate in the slice: Lumen or Lumen Lite on the campus versus baked or simpler stylized lighting, and allow characters to use a different shading path than the buildings. Virtual Shadow Maps are optional for this look; sharpness is less important than a clean read of faces and silhouettes.

Movement is third-person Direct Control in the spirit of the 2005 console editions of The Sims 2: you run Jules yourself with a slightly pulled follow camera in the Bully tradition, walk up to a person or a Smart Object, and interact, instead of pointing and clicking orders onto the campus. Fighting, parkour, and climbing are first-class verbs, not extras. Between classes and missions, the same walk is Mass Effect hub living: the quad, the cafe, the apartment, and the last-bus stop stay in-body places you return to, and ambient talk should change after a hard week. Motion Matching, production-ready in UE5 since 5.4, should drive walk, run, starts, stops, turns, vaults, and climbs across quads, stairs, railings, and wet pavement. Choosers can filter the database by context: late for class, carrying coffee, crouched in the lab. Control Rig and IK handle feet on stairs and slopes, hands on a cafe counter or keyboard, and contact in a shove. Animation data is a real budget risk for a solo build; start with a small authored or marketplace locomotion set and grow the database later, rather than assuming a mocap shoot on day one.

Chaos covers knockbacks, sliding trays, chairs, and a light ragdoll or get-up. Keep the tone cartoony. The same physical props should work as pranks and as fight clutter, not as a grim sim.

Harbor State is a compact, walkable campus and town in the Bully tradition, built as one persistent World Partitioned place, not a nest of hand-placed streaming volumes. Compact does not mean hollow. Like a pre-outbreak Project Zomboid map at a smaller scale, shops, workplaces, neighborhood streets, and homes should be enterable interiors, not locked facades. Jules starts in a dorm. At the end of his first year, in Summer, he leaves the dorm for the apartment above the laundromat, and should be able, over time, to rent or keep a real place, furnish it, and come home to it. One File Per Actor keeps iteration sane. Data Layers carry day and night, term time versus break, exam-week density, and the shift in security presence from Act I to Act II. HLODs cover distant blocks. The last bus route, the new university sign, and the old community-college stop live in that same world. Townspeople run continuous Sims-like schedules in StateTree and Smart Objects: shifts, needs, commutes, hangouts, and sleep, across day and night. They do not break those routines to chase Jules, which is the hard rule of the Habits system below. A campus dog, or other small tactile details in the streets, can borrow Dog's Life's sense of place without becoming a sequel to that game.

## Time and pacing

The fantasy is not skipping time. It is having years in a town that is actually there. Think of Project Zomboid before the outbreak: real streets, enterable stores, neighborhoods, workplaces, and homes, where Jules can go to school, get a job, work, live, and keep a real place, only with Unreal Engine 5's look. The Sims supplies the other half. Every resident runs a continuous day-and-night life, with shifts, needs, commutes, hangouts, and routines that do not pause when Jules is elsewhere. If he is late to the diner, Mara may already be mid-shift. If he sits still, the town keeps living around him.

Signed-up classes still use a fixed-clock rule. If Jules books a writing workshop from 10 to 11, he leaves at 11 whether the player spends five real minutes or forty. Wrestling with a paragraph does not make him miss lunch with Mara. A longer configurable day is optional, so a Saturday of wandering can stretch. Neither of those is the headline. The other clock rule is the opposite of a skip: unhurried domestic time, in the spirit of sitting on the couch in The Darkness. Lead designer Jens Andersson said leaving the couch is up to the player and was made hard on purpose, because you have to push Jenny off: https://frvr.com/blog/news/we-knew-it-would-be-special-why-the-darkness-devs-squeezed-multiple-feature-length-movies-into-a-single-8gb-game/. Let the player decide when a good evening is over. The game never rushes Jules off a couch, out of a diner booth, or off the late bus. Lingering is allowed, and it is how later stakes start to hurt.

In Unreal, a World Subsystem owns game time. StateTree and Smart Objects run town-wide schedules against that clock, including interiors that stay enterable after hours. A class slot ends on its in-game time. A lingerable hangout has no forced end, or only an end the other person chooses when their own routine says they need to sleep, close, or catch their bus.

## The academic year

Jules's first year runs in four quarters. This is the academic calendar the Act I beats play across, not a replacement for them. The four quarters are only the start. In later years the same town should still be there: Jules can stay enrolled, take a job, rent or keep a real home, furnish it, and live a life that is bigger than a single academic calendar.

| Quarter | What changes for Jules |
| --- | --- |
| Fall: Find your footing | Try classes before choosing them. Learn the bus route, find office hours, meet people, and discover which teacher makes a subject click. Keep afternoons open. |
| Winter: Choose your people | Pick electives and a study group. Your writing professor might also coach the rival trivia team. Knowing her outside class changes how it feels to challenge her in class. |
| Spring: Put a skill to use | A campus dispute gives each elective a different way in. The optional cyber mystery gets harder for players who follow it. Everyone else still has a full academic and social story. |
| Summer: Show what you learned | Present a portfolio, stage a public debate, or finish a project people in town can use. In Summer he leaves the dorm for the apartment above the laundromat. Staying enrolled keeps the main academic ending open. Withdrawing closes that route while your friends, skills, and work remain yours. He can still come home and find a friend asleep on the old green couch, under the Harbor Community College stamp. |

## Act I to Act II beat sheet

The first act is Jules's school year, and it should not feel like homework. It is paced by the four quarters above: get oriented, go to class, find out where you stand on the lab-access board, pick a crew, decide who you are in a fight, and write the scripts that later become tools. Ranking, rivalries, donor pressure on the new four-year sign, and practical showdowns keep the stakes high. In Summer, at the end of the first year, he leaves the dorm (moving day). The first playable slice opens on moving day, then includes the first lab and Mara and the bag-on-the-railing confrontation on the cafe steps, but the vertical slice does not follow story order. The second act starts when the incident is too serious for a student prank, and a low-grade, made-up campus cyber-response crew knocks on the annex door. Players who skip the optional cyber mystery still get a full academic and social year.

1. Orientation week, admin hall and quad.
   - Goal: get a student ID, a dorm key, and a first login on a campus PC.
   - Introduces: the World Partitioned campus map, the class schedule, and a locked tutorial on the sandboxed PC.
   - Morality hook: back a lost first-year during orientation hazing, look away, or join in.
2. First lab and the coffee regular, lecture hall and Mara's cafe on Cafe Row.
   - Goal: pass the first Python lab and meet Mara at the coffee counter.
   - Introduces: a class mini-game, plus the Habits system at the scripted tier.
   - Morality hook: be decent, dismissive, or pushy with service staff. This is a morality seed that is not a fight.
3. The bag on the railing, cafe steps.
   - Goal: answer a public humiliation in progress.
   - Introduces: melee and social confrontation, Chaos knockback, and the first faction standing.
   - Morality hook: stop the senior who has tied someone's bag (or hands) to a railing, walk past, or pile on.
4. The locked lab, systems classroom.
   - Goal: recover 'deleted' coursework on the teaching shell's fake filesystem.
   - Introduces: Shell and Systems, the virtual disk, and the first 'black-hat trick' that is really just a permitted lab tool.
   - Morality hook: peek at other students' fictional grades, or help the classmate whose project was wiped.
5. The wifi prank, lecture hall and a fictional server closet.
   - Goal: trace a spoofed HarborNet prank and say who it really belongs to.
   - Introduces: Networking puzzles and fictional packet traces.
   - Morality hook: expose the struggling scholarship kid who ran the script, or the faculty kid who put them up to it.
6. Midterm week, classrooms and the PC lab.
   - Goal: survive midterms; grades start gating tools, electives, and lab-access tiers.
   - Introduces: time pressure, a public practical or proof duel, assists, and the grade-scaling rules in anger.
   - Morality hook: a tutor ring offers an easy A. Take it, refuse, or break the ring.
7. The bake-sale ledger, student org office or the cafe back room.
   - Goal: close a messy club book and notice what does not add up.
   - Introduces: the accounting mini-game, work-study pay, and a favor.
   - Morality hook: the treasurer is skimming a disability-fund bake sale. Confront them, report them, or take a cut.
8. The one who ties people up, gym and a fictional house off the quad.
   - Goal: deal with a known abuser whose 'prank' is physically restraining people.
   - Introduces: Gym movement paying off in a set-piece, plus the good-bully fantasy at full volume.
   - Morality hook: fight them, film and report them, or become worse than they are.
9. Finals and the degree track, exam halls and the PC lab.
   - Goal: land a term GPA that keeps you enrolled, and bind the scripts you wrote to real in-game tools.
   - Introduces: the degree rule as a campaign flag, and the payoff that time on the PC was not a waste.
   - Morality hook: share study tools with a rival, hoard them, or sell them to the tutor ring.
10. Moving day, the laundromat building. Summer of the first year, when Jules leaves the dorm. This is also the first playable slice's opening scene; the vertical slice does not follow story order.
   - Goal: leave the dorm, get Jules's first apartment above the laundromat, and decide how the first evening in the new place goes.
   - The university is throwing out an ugly green couch stamped Property of Harbor Community College, free if he can get it upstairs. It jams on the landing. The jam is scripted, with physics only for the wobble. Mara sits on one end, and the upstairs neighbor brings out two sodas. Keep wrestling the couch, or sit and meet him.
   - Later: a year later a friend can crash on that couch after a breakup. If Jules withdraws, he can still come home and find his friend asleep under the old stamp.
11. The registrar incident, library after hours and a fictional network closet. This ends Act I.
   - Goal: stop a serious attack on fictional student records: a doxxing threat and a ransom of the sandbox registrar.
   - Introduces: using class skills plus the PC under pressure, and a first quiet look at the AI defender scoring sandboxed inputs.
   - Morality hook: leak embarrassing-but-harmless dirt on a scared kid, or go after the organizer who will actually hurt people.
12. Recruitment, a shabby office in the old engineering annex. Act II opens.
   - Goal: meet the made-up, low-grade campus cyber-response unit, a crew of disgruntled techies, alumni, and a tired adjunct.
   - Introduces: the unit as a faction, a home base, and the campaign's theme line.
   - Morality hook: they recruit you because of how you punched up, or despite how you did not.
13. First unit mission, the fictional campus backbone and the journalist's dorm floor.
   - Goal: stop a targeted harassment campaign against a student journalist. You will not catch every troll.
   - Introduces: the AI-defense loop as a live gameplay system: the defender flags likely next moves, and difficulty starts to track your habits.
   - Morality hook: choose the high-harm target, not the easy ones. You cannot stop them all, but you can get the ones who will really hurt people.

> You can't stop them all, but you can get the ones who will really hurt people.
>
> — Theme line, Act II

## The last-bus essay

The first essay worth protecting is a single question: should Harbor State cut the last bus? The dean says it runs empty. Mara says that is how the cafe closers get home. The last-bus stop sits on the same block as Mara's cafe and the laundromat, so the first slice can include the ride without leaving that block.

Jules can investigate more than one way: ride the bus himself, interview the driver, or use the Python elective to examine the ridership figures. At the hearing, a professor asks who his count left out. The scene should use the interview he actually did or the data gap he actually found, not a generic speech. He can argue to keep the route, change it, or replace it. The grade comes from how well the evidence supports the claim, and he gets a chance to revise.

> Hanging out was already part of the education.
>
> — Core principle, last-bus essay

A player who forgets the assignment and rides home with Mara because they like her can still hear the detail that changes the essay. That ride is a lingerable moment, not a cutscene with a skip prompt. Fall afternoons stay open so the ride is possible, and the fixed-clock rule means a long sitting with the draft does not cost lunch.

For a solo developer with little money, the writing side can draw on Ohio State's openly licensed lesson on the components of an argument, and the data side on Software Carpentry's Plotting and Programming in Python lesson on conditionals. Software Carpentry's instructional material is under Creative Commons Attribution 4.0; example programs are under the MIT license. Adaptation is allowed with attribution, a license link, and a note of changes, and without suggesting The Carpentries endorse the game. Their names and logos are trademarks and are not a partnership. Until any official arrangement exists, in-game exercises stay original or openly licensed with credit.

## The Real World and the Dive Worlds

Harbor State now sits inside a larger map with two layers, the way Code Lyoko, Sword Art Online, and Ready Player One split a real life from a game world. The Real World is the third-person life the rest of this document describes. The Dive Worlds are fictional arcade and VR worlds that Jules and the townspeople log into for fast first-person play. The Real World is laid out like Project Zomboid's county: one very large skyscraper city and several smaller towns spread along roads and a river. That is a map-shape idea only. Every name and shape below is original, and nothing here is built.

![Illustrated region map. Spirewater, a skyscraper city, sits at the upper right on the Alder River. The river runs southwest past the hamlet of Saltgrass Landing to Harbor End, a college town at the river mouth and harbor. Gantry Ridge, a rail and highway junction town, sits inland between them. Rail, highway, ferry, and county road links carry rough travel times in minutes.](../region_map.png)

*The region as a design layout: Spirewater, Harbor End by the Alder River, Gantry Ridge, and Saltgrass Landing. Not to scale, minutes are design targets, and nothing is built. Generated by tools/region_map.py.*

| Place | What it is | Why it matters in play |
| --- | --- | --- |
| Spirewater, the skyscraper big city | A dense city of towers on the Alder River. Crown Row holds the donors' and corporations' offices, Lantern Quarter holds the big Dive halls, and the Understack is where rougher crews meet. | The biggest Dive league and the first-year Spring trip. It is far enough that a night out has a deadline. |
| Harbor End, the college town | The existing town: Harbor State College on College Hill, Cafe Row with the laundromat, the cafe, and the arcade, the river mouth and harbor, and the Ferry Landing the greybox already marks as the ferry to the city. | Home. The whole first vertical slice and every routine in this document live here. |
| Gantry Ridge, a rail and highway town | A junction town with a strip of big-box stores and a Fairgrounds with a Dive arena. | The transfer point to the city and, in later years, the regional Dive finals. |
| Saltgrass Landing, a river hamlet | A few houses, a ferry dock, and a barn where a retired engineer keeps one quiet Dive rig. | A slow, low-pressure stop for lingering. Entirely optional. |

| Trip | By | Rough minutes | Notes |
| --- | --- | --- | --- |
| Harbor End to Gantry Ridge | Regional rail | 22 | New station near Old Mill Square. |
| Harbor End to Gantry Ridge | Route 9 highway or express bus | 20 |  |
| Gantry Ridge to Spirewater | Regional rail | 28 |  |
| Gantry Ridge to Spirewater | Route 9 highway or express bus | 25 |  |
| Harbor End to Spirewater | Express rail or highway | 45 | Rail runs through Gantry Ridge. |
| Harbor End to Spirewater | River ferry via Saltgrass Landing | 75 | 35 plus 40. Slowest, and the most lingerable. |
| Gantry Ridge to Saltgrass Landing | County road | 18 |  |
| Inside Harbor End | Harbor Transit loop | every 30 | Unchanged: 06:10 to 23:10, plus the last bus at 23:45 from Cafe Row. |

The city trip is built around the 23:45. The last express rail home leaves Spirewater at 22:55 and reaches Harbor End at 23:40. Harbor End is about half a kilometer across in the current greybox, so the run from the station to Cafe Row is two or three minutes on foot. Make it and Jules catches the last bus. Miss it and he waits for morning service. Every ferry, train, and Dive match spends fixed-clock time, so a long match in Lantern Quarter can cost him the train, and every Dive lobby shows a wrist clock with the last-train time. This gives the city a real clock without a timer on the screen.

Nobody follows Jules between towns. Every resident of all four places keeps a schedule from the same Smart Object and StateTree system as Harbor End. If Mara is on the same train, it is because her shift or her own plans put her there, and she can leave at the next stop. The city streams in only the district Jules enters, which is World Partition work after the slice.

## Dive mode: arcade and VR shooter

Dive mode is a fast first-person arcade shooter in the spirit of Call of Duty's multiplayer, played at arcade cabinets, where the match is a screen in the room, and in VR dives, where Jules is inside the match. The ruleset is the same in both. A cabinet is the short, framed version; a dive is the full-body one. Weapons are light and pulse weapons that tag avatars, and a tagged avatar de-res into drifting pixels. Nothing is gory and nothing is grim. A Dive always has a log-out button, and a de-res'd avatar just reloads at the lobby. Every Dive is a made-up world inside the same sandbox as the rest of the game. The mode shapes are common to arcade shooters, and the names, maps, and weapons are original.

- **Camera:** Third person in the Real World, first person in a Dive. Jules sits at the cabinet or headset and the camera moves in.
- **Format:** Cabinets run short rounds on small maps. VR dives run full matches on larger ones.
- **Squad:** Jules plus match-scoped squad bots, or townspeople who happen to be logged in on their own schedule. Nobody is called in and nobody follows him out.
- **Losing:** De-res and reload at the lobby. No death, no real harm, and no trapped players.
- **Skills:** Rig Mods compiled from Jules's own sandboxed scripts.

The camera switch works as a pawn swap with a blended camera. Jules's Real World pawn stays seated at the cabinet as a Smart Object user while the player possesses a Dive avatar pawn. The avatar's arms and weapon use Unreal's First Person Rendering, which draws first person primitives with their own custom field of view and a scale that shrinks them toward the camera so they do not clip into walls (Epic Games, First Person Rendering, 5.8 documentation). Leaving a Dive reverses the blend and puts the player back in third person at the seat. A separate Dive quality profile gets its own frame-time budget, because the build order puts graphics and performance first.

| Mode (original name) | Format | Rules | Common shape it echoes |
| --- | --- | --- | --- |
| Duo Duel | 2v2, short rounds | Both teams get the same loadout, a new one each round, and no respawns. The first cabinet mode. | A 2v2 small-map, no-respawn mode with identical loadouts (GameSpot lists Gunfight). |
| Pulse Match | Team score race | Tag opponents to score. First team to the limit wins. | Team Deathmatch. |
| Triple Node | Three capture points | Hold nodes to earn points for the team. | Domination, with three flags. |
| Relay Hold | One rotating zone | A single zone that moves in a numbered, set order. | Hardpoint. |
| Patch and Pull | Attack and defend, one life a round | Attackers carry a glitch spike to a fictional server rack and defenders purge it. A de-res'd avatar sits out the round. | Search and Destroy, with a spike in place of a bomb. |
| Token Run | Team, with respawns | A de-res'd avatar drops a pixel token. Collect enemy tokens to score and teammates' tokens to deny points. | Kill Confirmed, with tokens in place of dog tags. |
| Solo Sprint | Free-for-all of eight | Everyone for themselves, first to the score limit. | Free-For-All. |
| Raw Feed | A variant on any mode | Strips most of the HUD and lowers health. Friendly fire stays off. | The Hardcore variant, minus its friendly fire. |

The echoes are verified against GameSpot's list of Black Ops 6 launch modes (Doster, 16 Oct. 2024) only. The rules, numbers, and names on our side are design targets.

| Loadout slot | What it is | Where it comes from |
| --- | --- | --- |
| Primary and sidearm | Pulse rifles, dart carbines, and arc scatterguns, all light-based and all tag-and-de-res. | Cabinet tokens and Dive league tiers. Skins are cosmetic only, and sponsors never sell power. |
| Tactical | Echo Pulse, a short scan that outlines nearby avatars. | Unlocked and widened by the Networking course. |
| Gadget | Glitch grenade, which stuns and de-res on contact, or a deployable from the Code Workshop. | Shell and Systems, and machines you build in the Workshop. |
| Rig Mods, three slots | Passive perks such as a Ping Filter that highlights your squad's pings, or a stat panel that shows your hit rate per weapon. | Scripts you wrote in the Python elective, bound as mods. |
| Surge | A short overclock earned by a run of tags. No airstrikes and no area damage. | Earned in the match. |

Skills carry in as mods, not shortcuts. Python mods run in the CampusOS out-of-process sandbox and use only the same allowlist as everything else: math, statistics, collections, itertools, and csv. A mod can read your own match log. It cannot press buttons or aim for you. A script that aims is a cheat, and it is flagged and costs reputation. The Code Workshop's machines become deployable gadgets that ping, shield, or count.

Stakes link back to the Real World without ever turning dangerous. Dive league tiers feed the same lab-access boards as the academy drama, so a top squad can earn a night-lab pass, but Dive standing never changes a grade or an exam. Crews gain bragging rights and cosmetics. Time is the real cost: a match spends game minutes, and long dives leave Jules tired and hungry through the same needs system as the rest of the game, which is a nudge and not a punishment.

| Fit with | How Dive mode fits |
| --- | --- |
| Punching-up morality | Punching up is beating a donor-backed squad on a rigged bracket, or using a sandboxed log parser on the match results to show the rigging. Punching down is farming new players, spawn camping, and aim scripts, and it costs reputation like any other punching down. Every match is opt-in. Nobody is pulled into one. |
| Sims-style routines | Cabinets and headsets are Smart Objects that advertise fun. Townspeople queue and play on their own schedules, then log out when a need wins. The player is never the only reason a cabinet is busy. |
| The 23:45 last bus | Matches and trips spend the same fixed clock. A Spirewater night ends at the 22:55 train, and the lobby wrist clock keeps that deadline visible. |
| NPCs never follow Jules | Squad bots are match-scoped avatars that vanish when the match ends. Real townspeople appear in a lobby only when their own schedule puts them there. |

| Phase | Focus | Dive and region work |
| --- | --- | --- |
| Phase 1 | Graphics and performance | The first-person camera path, First Person Rendering FOV and scale, the de-res shader, the cabinet screen, and a Dive frame-time budget that is measured before any content grows. |
| Phase 2 | Interactions and gameplay | Cabinet and headset seats, the loadout screen, Duo Duel, Pulse Match, Triple Node, Rig Mods from allowlisted scripts, and travel between towns on the fixed clock. |
| Phase 3 | Story | The Dive chapters below, the league, and the Act II range. |

| Where | Dive and region |
| --- | --- |
| Fall: Find your footing | The first cabinet on Cafe Row, in the spot the greybox calls Pixel Arcade: short Duo Duels, and no trips beyond Harbor End. |
| Winter: Choose your people | A campus Dive Lab opens, the first VR dive happens, and squads form around the crews Jules chooses. |
| Spring: Put a skill to use | The first Spirewater trip and a Lantern Quarter qualifier, with the 22:55 train as the clock. The optional cyber mystery can hide a clue inside a Dive world. |
| Summer: Show what you learned | Unchanged. Moving Day stays beat 10, and the Dive league stays optional. |
| Act II | The unit trains on a sandboxed Dive range. It is still fiction on made-up systems. |

The thirteen beats are not renumbered. None of this is in the first vertical slice, which stays the one block of laundromat, cafe, and last-bus stop. What is unverified: Code Lyoko has no official source checked here, PZ's relative town positions were not checked, later Call of Duty mode lists were not checked, and every minute, mode name, and map name is an unbuilt design target.

## Class mini-games and grade scaling

Classes are the difficulty curve, not flavor text. Each one is a mini-game you can fail, retake within the mode rules, and convert into an open-world verb. The in-game degree is a campaign completion flag, not an accredited credential. Beside the serious labs, the campus can also host quirky reflex or rhythm mini-games and branching social banter, in the spirit of Magna Cum Laude's campus comedy, without making those the academic grade.

The Page uses a control to switch classes. All six entries are below.

### Intro to Python

- **Core loop:** In the classroom and later at any campus PC, you solve short, autograded problems in a teaching subset of Python 3: variables, control flow, functions, lists, and file I/O against a fake filesystem. A typical lab is a brief prompt, a code editor, a run button, and a hidden test set. Success is a green suite, not a cinematic hack.
- **How it is graded:** Correctness on hidden tests (most of the weight), style and time-to-submit as a smaller share, and a short in-person or take-home practical. A lab can be retried up to the mode limit. Copying another student's solution, if caught by the course's own checks, is a zero for that lab.
- **Open-world unlock:** Scripts you write can be saved to your fake home directory and bound as in-game tools: a log parser, a checklist, a campus-map filter, a shortcut on the in-game phone. The same elective can examine fictional ridership figures in the last-bus essay and show who a count left out. After the first lab, the Code Workshop mode on CampusOS lets you build those same scripts as machines in a room and read the Python they compile to. The habits transfer to real Python; the tools only work inside HarborNet.
- **How it scales:** Normal gives syntax hints and example snippets. New Game+ tightens the clock and hides hints behind office-hours tokens. Hardcore is docs and course notes only, with stricter hidden tests and fewer retries.

### Shell and Systems

- **Core loop:** A teaching shell over a virtual Unix-like filesystem. You navigate directories, search and edit fictional files, write small pipelines, and recover 'lost' course work. Commands are a curated set (for example `ls`, `cat`, `grep`, `chmod` as fiction). There is no real host shell and no path off the fake volume.
- **How it is graded:** Task completion, a short practical exam (recover a broken project on a fresh image), and a midterm of written plus hands-on items. Reckless commands that would wreck a classmate's fictional files can cost honesty points even if the task is marked done.
- **Open-world unlock:** Faster movement through in-game computers, a recoverable 'snapshot' of your own fake FS, and mission shortcuts that are really just scripts you already wrote in lab.
- **How it scales:** Higher modes shrink the allowed command set until you earn it back, shorten exam time, and add distractor files to the virtual disk.

### Networking

- **Core loop:** Packet-story puzzles on a fictional campus network, HarborNet. You inspect made-up headers, trace a route between fake hosts (for example registrar.harbor.campus), and reason about ports, trust, and misconfiguration. Every host, packet, and protocol name is invented. The lesson is how networks are structured, not how to attack a real one.
- **How it is graded:** Lab traces, a practical where you find why a fictional service is unreachable, and an exam that mixes diagrams with a sandbox scenario. Grading rewards a correct diagnosis and a defensive fix, not a flashy breach.
- **Open-world unlock:** A HarborNet map for missions, the ability to read fictional logs the AI defender later scores, and Act II tools that highlight high-harm targets on the sandbox net.
- **How it scales:** Normal labels the useful fields. New Game+ and Hardcore use noisier traces, shorter windows, and fewer labels, matching how the defender later raises live difficulty.

### Discrete Math and Proofs

- **Core loop:** Short proof and logic puzzles, plus optional high-stakes proof duels, in a teaching style inspired by Lean. Named challenges draw on axiom-free Lean 4 exercises from Issac Daniel Davis's Trits, Bits, and Bobs for Math Majors (signed8_range, negate_by_flip, grayTrit_not_injective, relu_monotone): fill a gap, pick a lemma, or show a small claim under time and an audience, not as a dry worksheet. The game may later link out to official Lean learning materials if a license or partnership is in place. Until then, every exercise is original and self-contained.
- **How it is graded:** A proof is right, partial, or incomplete. Partial credit is for a valid lemma even if the last step is missing. Timed quizzes and a written final sit beside take-home problem sets.
- **Open-world unlock:** Clearer mission briefing logic (preconditions, invariants), and a 'check my reasoning' assist on investigation boards. It is a thinking tool, not a combat buff. Optional proof duels can be staged later on the Code Workshop floor as machines that only run clean when a small claim holds, still original in-game work, not a Lean partnership.
- **How it scales:** Higher modes remove scaffolding, require a tighter proof, and cut time on quizzes.

### Accounting and Bookkeeping

- **Core loop:** Work-study and club-treasurer puzzles: categorize transactions, reconcile a ledger, and spot a mismatch in a fictional QuickBooks-style book. The UI teaches ordinary bookkeeping ideas. It must not use QuickBooks marks, data, or branding unless a real license exists later.
- **How it is graded:** A balanced, honest ledger passes. A cooked ledger that still 'balances' can pass a naive check and fail an audit, which is the pedagogical point. Midterm plus a practical close-the-books exam.
- **Open-world unlock:** Work-study pay and cafe or club discounts, a favor from a student org, and a way to notice financial abuse (a treasurer skimming a bake sale) as an open-world hook.
- **How it scales:** Higher modes add messier source documents, tighter close deadlines, and a harsher audit.

### Gym and Composition

- **Core loop:** Two non-CS tracks share this slot in the MVP plan. Gym is short movement and timing courses that teach the same third-person verbs you use in a brawl: footwork, a shove, a clean get-up. Composition is a writing and argument mini-game: outline, evidence, tone, and a chance to revise. The flagship essay is whether Harbor State should cut the last bus. You can take one track as a required elective; both can exist in a full build.
- **How it is graded:** Gym grades effort, form, and a practical. Composition grades how well evidence supports the claim, not word count, and a revision can raise the mark. Neither is a dump stat: they gate physical confidence and some social options.
- **Open-world unlock:** Gym improves melee timing and reduces getting tied up or knocked down by the Act I bully set-piece. Composition unlocks better petitions, journalism tips, a cleaner incident report, and the last-bus hearing.
- **How it scales:** Higher modes tighten timing windows, raise the writing rubric, and reduce assists (ghosted footwork, outline templates).

- **Class:** current.name
- **Core loop:** current.loop
- **How it is graded:** current.grade
- **Open-world unlock:** current.unlocks
- **How it scales:** current.scales

Hardcore is chosen at the start of a new game, not unlocked later. New Game+ is offered after a clear and raises the same bars. You can always play Normal first.

| Mode | Pass and time | Assists | Degree rule |
| --- | --- | --- | --- |
| Normal | 70% (C-) to pass a class. Midterms have a 60% floor with a light curve. Standard clock, 3 lab retries. | Hints, syntax assist, and optional slow-mo in movement puzzles. | Stay enrolled at 2.0 term GPA. In-game degree at 2.5 cumulative after required credits. Honors at 3.5. |
| New Game+ | 80% (B-) to pass, less curve. About 20% less time, 2 retries. | Hints cost office-hours tokens you earn, not an open tab. | Stay enrolled at 2.3. Degree at 3.0. Honors at 3.7. |
| Hardcore | 83% (B) to pass, no curve. Tight clock, 1 retry, then one makeup-exam slot. | No hints. In-game man pages and the notes you actually collected. | Stay enrolled at 2.5. Degree at 3.0 with no failed required course. Honors at 3.8. One academic probation, then you are out. |

Summer adds a second enrollment choice on top of these GPA rules. Staying enrolled keeps the main academic ending open. Withdrawing closes that route, but Jules's friends, skills, and work remain his.

## The in-game PC

The PC is a diegetic computer in the dorm, the lab, and a few union machines, rendered in Unreal as a seat prompt, a Control Rig sit or lean pose, and a Common UI (or in-world widget) screen. The tradition of using a computer inside the world, rather than a pause menu, is already there in Grand Theft Auto IV's internet cafes and in Grand Theft Auto V, where laptops and smartphones open a fictional web. Harbor State's machines are teaching tools, not a satire browser. What runs on the screen is not Unreal's editor Python, and it is not a real OS. It is a teaching environment with a fake filesystem and a fictional network, HarborNet, whose hosts never resolve on the public internet. One HarborNet tool should feel like a hacker inspector: the same sandboxed byte or signal wears more than one face. Davis's Trits, Bits, and Bobs for Math Majors opens by asking you to read 'one byte, every way the machine and this book can read it,' and later treats binary, balanced ternary, a color, or a tone as views that still route back to the same bytes. In Harbor State, flipping those views is how you spot a hidden anomaly in a fictional packet, not a lecture on number systems.

The recommended integration is an out-of-process CampusOS service that the game launches and talks to over a local named pipe or localhost socket. The interpreter lives in that process, ideally inside a WASM sandbox with no host filesystem and no real network, or in a tightly jailed teaching runtime. Unreal sends keystrokes and editor state, and receives terminal output plus structured events: lab passed, tool unlocked, defender alert, grade written. If the service crashes, the game stays up and can restart the jail. Do not embed CPython in the Unreal process. An in-process WASM runtime with no filesystem or network rights is an acceptable MVP fallback if a second process is too heavy, but the same isolation rules apply.

Player scripts are stored only in the fake volume and in the Unreal SaveGame snapshot of that volume. A script can be bound as a gameplay tool (a Gameplay Ability, a widget, a mission action) only after the course's own tests pass. That is the loop: time you spend learning real syntax becomes a shortcut in the world, and still cannot touch a real machine. The Code Workshop, in the next section, is a later CampusOS mode and a walkable lab floor for those same sandboxed scripts: the room is the runtime, and the side panel is real Python.

## The Code Workshop

Issac's Code Workshop is a diegetic programming mode on Jules's CampusOS PC, and later a walkable systems-lab floor under Harbor State's new four-year sign. The room is the runtime. Hooking machines in the world compiles to real, readable Python in a side panel, and editing that Python reshapes the room. The bet is that this two-way loop solves what he calls silent RAM: program state you cannot see until you print. This document does not claim that no other game or tool has combined a tactile factory with real code. It is Issac's design bet that Harbor State can join a factory you can walk with exportable, editable Python, inside the existing CampusOS sandbox.

| In the room | In the side panel |
| --- | --- |
| Dock a heavy module crate and run power cables. The cables light only when the import is legal. | An import of an allowlisted library. CampusOS currently allows math, statistics, collections, itertools, and csv only. |
| A mechanical counter or rotary dial. | An int (or other simple assignment) you can read without printing. |
| A glowing floor grid. Tiles light when a cell is accessed. | A list or tuple. Indexing is a visible step, not silent RAM. |
| A crafting machine with input hoppers for parameters and an output chute for the return. | A function definition. Hoppers are the parameter list; the chute is the return. |
| A rail-track switch that reads an item's tag and sends it left or right. | An if/else. The tag is the condition; both branches are tracks you can watch. |
| A carousel that spins items through a machine, one at a time. | A for loop. You can slow the tick and see each pass. |
| Tick-rate control: full speed or slow motion, so data packets can be watched as they travel. | Visualization only. Slow-mo does not change the Python the sandbox runs. |
| Bugs are physical jams and blown fuses. A TypeError jams the hopper and lights a warning that shows the mismatch. | The same exception the sandbox raises (TypeError and the rest of the jailed error set), written in the panel and acted out in the room. |

A crate can look like a NumPy-style grid processor, but numpy is not on the current allowlist. In this version of CampusOS a numpy import is a policy error. That crate should either compile to list-and-stdlib code (for example collections, itertools, and math) or sit in the bay with a dark cable and a clear 'not on this image' tag until an explicit future allowlist change. Do not pretend NumPy is already in the jail.

The Workshop mode unlocks on Jules's CampusOS PC after the first Intro to Python lab is a green suite. The walkable workshop floor, a campus systems lab with the shine of a new university and the scrap of jammed hoppers underneath, opens after the last-bus lab, when fictional ridership and csv are already in play. Workshop practicals can count as a Python lab or midterm practical. They use the same hidden tests and the same honesty rule: copying another student's floor is a zero for that lab. Normal labels the machines and offers slow-mo freely. New Game+ hides labels behind office-hours tokens and starts the tick faster. Hardcore is unlabeled machines, limited slow-mo, stricter hidden tests, and fewer retries, matching the existing Python scaling. Optional proof duels can use the same floor as a machine that only runs clean when a small claim holds (signed8_range, negate_by_flip, grayTrit_not_injective, relu_monotone). That is still original in-game work, not a Lean partnership.

Issac named a set of comparables and the gaps he wants to close. The facts below are from official pages. The gaps are his design bet, not a claim that nobody has ever done the combination.

| Comparable | Official fact | The gap this bet aims at |
| --- | --- | --- |
| Factorio (Wube Software) | The official content page describes a game about building and maintaining factories, with mining, logistics, assembling machines, and 'conveyor belts literally everywhere,' plus a circuit network the studio calls a way to really 'program' your factory, and a Turing-complete system. The official homepage notes that players can write mods in Lua. | Tactile routing in a closed factory sim. The belt layout is not compiled to readable classroom Python, even though the game has Lua modding. |
| shapez 2 (tobspr Games) | Official Steam copy calls it a 3D factory-building game about automating the extraction, production, and delivery of geometric shapes, with animated open buildings so you can 'see exactly what's going on or going wrong,' and a blueprint library to export factory designs. | Tactile routing you can see, still a closed shape-routing sim. Blueprints share factory layouts, not general-purpose Python. |
| TIS-100, SHENZHEN I/O (Zachtronics), and Human Resource Machine (Tomorrow Corporation) | Zachtronics official copy calls TIS-100 an open-ended programming game in which you rewrite corrupted code segments in assembly, with sandboxes including a visual console. SHENZHEN I/O's official line is 'BUILD CIRCUITS. WRITE CODE. RTFM': you build circuits from microcontrollers, memory, and logic gates, and write a compact assembly language, guided by included datasheets. Tomorrow Corporation's official page for Human Resource Machine says your boss gives you a job and you automate it by programming a little office worker, with an inbox, an outbox, and floor slots as memory. | Physical or tactile assembly, but in strict puzzle campaigns and in those games' own languages, not two-way Python in a Harbor State lab. |
| Unreal Blueprints, Blender Geometry Nodes, and TouchDesigner | Epic's Unreal Engine 5.8 documentation calls Blueprint Visual Scripting a visual programming language that uses a node-based interface, and says you create gameplay by connecting nodes of events, functions, and variables with wires. The Blender 5.3 Manual describes Geometry Nodes as a system for modifying the geometry of an object with node-based operations in the Geometry Node Editor. Derivative's official TouchDesigner page says the product is procedural, node-based, and real-time, and is considered a visual programming language. | Real, professional data flow, but as flat diagrams, not a room you walk whose layout is readable Python. |

What we leave: any license or crossover, a copy of those editors, a claim of a market first, and any crate that ships a real-world library the sandbox does not allow. The first vertical slice does not include this room. After the slice, the next prototype is one small workshop floor talking to CampusOS: two-way compiling for a handful of mappings (int, list, if, for, function, and one allowlisted import), tick-rate slow-mo, and a TypeError jam.

## Morality and reputation

There is no single good-evil bar. Standing is about who you target, who sees it, and whether you punch up or down. Profiling a bystander counts as punching down, and full profiles only work on punch-up targets. Issac's Trits, Bits, and Bobs for Math Majors puts the ethics in interface language, and this document uses that as a thematic spine, not as a shipped legal system. The book labels the line proposed and 'not an implementation claim': consent is a capability token, honesty an accurate return type, accountability a receipt. The spare-key rule is the token: no key, no entry. A cooked ledger or a false report fails honesty. The defender's audit log is the receipt. Punching up means taking on people with power who are hurting others. Punching down means targeting people with less power: first-years, isolated students, service staff, anyone already cornered.

| Faction | If you punch up | If you punch down |
| --- | --- | --- |
| Service staff and townies | Quiet help, discounts, later Act II tips. | Cold service, closed doors, withdrawals in Habits. |
| First-years and vulnerable students | Allies, witnesses, people who will vouch for you. | Fear, fewer witnesses, a worse name when you need one. |
| Prestige cliques | Respect from some, a feud with the rest, better set-pieces. | Invitation into the cruel version of the clique. |
| Faculty and TAs | The benefit of the doubt on close grades, office-hours access. | Watch lists, harder academic honesty checks. |
| Campus security and admin | They take your incident reports seriously. | You become the incident. |
| The curiosity club | They trust you with sandbox tools and warnings. | They either boot you or pull you toward the ugly jobs. |
| The Act II unit | Recruitment on better terms, more discretion. | They still may need your skills, and they will not pretend to like it. |

Public cruelty and private kindness do not cancel. Regulars and factions remember both. A player who is sweet at the counter and cruel on the quad will not get the informant payoff in Act II.

## Habits and Relationships

The loop is in the spirit of Grand Theft Auto IV's friend hangouts: you keep coming back to the same people at the same spots, and the relationship changes what they will do for you. Interviews about a playable Bully 2 prototype describe a related aim: individual townspeople who remembered what you had done to them. Harbor State is not that game, and as of 3 December 2026 this document could not verify an official sequel announcement. The other half is a Sims-like town that keeps living when Jules is not in the room, plus unhurried hangouts in the spirit of The Darkness couch scene: watching a show, sitting in a diner, riding the late bus with Mara, or staying in the apartment. The game never rushes those moments, and lingering is what makes later stakes land. The guardrail remains strict. NPCs keep their own daily routines, schedules, and personal boundaries. They never follow, stalk, or seek out Jules outside that routine. They can set a boundary or withdraw if he is cruel or pushy. The game should not even offer a 'follow them off shift' action.

Working example: Mara at the Cafe Row coffee counter, Tuesday through Saturday, including close. If Jules comes back during her shift, she may remember his order. She will not leave the counter to find him, will not walk him home, and will not appear at his dorm. If her own routine already includes the last bus after close, he can ride that same bus because he showed up, not because she came looking. If he leans over the counter, insults her, or keeps talking after she says she is busy, she can refuse service and stay withdrawn for a stretch of in-game time, still working her shift, just not for him.

A qualifying visit is one real interaction during that person's scheduled hours at their place: an order, a conversation, a short help-task, or time spent lingering with them without being rushed. You get at most one qualifying visit per shift, so the meter cannot be clicked through in a single morning. StateTree and Smart Objects own the whole day and night (arrive, work, commute, hang out, sleep). As in The Sims (Forbus and Wright, 2001), objects advertise which needs they meet and the NPC's current needs weight each one, but an NPC only picks between places already on its own schedule. Routines vary; they do not break. Mara eats on the cafe steps on warm nights and in the laundromat when it rains. Jules is never an advertiser, so no NPC walks to him. Adaptive behavior is allowed to change dialogue, offers, and refusals inside those windows. It is never allowed to change where the person is allowed to be, or to add a 'seek the player' goal. NPCs enter Jules's home only after he gives them a spare key, which is consent as a capability token: no key, no entry.

| Tier | Threshold | What they do | Payoff |
| --- | --- | --- | --- |
| Scripted | 0 to 2 qualifying visits. | Authored lines, a fixed schedule, almost no memory beyond 'I have seen you.' | You learn their hours and their place. |
| Familiar | 3 to 7 visits, and at least two different interaction types. | They remember a name, a usual order, and your tone. Lines are still authored, with variation. | A small discount, light rumors, a first favor. |
| Adaptive | 8 or more visits, rapport at or above a floor, and no active boundary break. | A small learned policy over a memory vector shapes greetings, topics, favors, and refusals. The routine does not move. | Better tips, mission hooks, and an Act II informant path, or a lasting withdrawal if you blow it. |

What they learn, when they learn anything, is narrow: tone (kind, teasing, curt, cruel), favors asked and repaid, kindness or cruelty in public versus at the counter, shared topics you return to, and whether you respected a boundary. Memory lives in the Unreal SaveGame as a compact per-NPC record: a rapport scalar, a small tone vector, topic tags, a favor ledger, a boundary state (open, caution, withdrawn), the last few interaction summaries, and an authored schedule id that the AI cannot edit. Each regular also keeps two or three pinned firsts (first meeting, first purchase) that never roll off, so a cashier can still remember move-in week three years later. Updates use a logged, replayable rule, the same kind of inspectable LMS step as the defender, with a checkpointed deterministic RNG so a relationship can be replayed. Cruelty or pushiness can freeze progress, drop a tier, or move the person to withdrawn while they stay at their post.

This system is how the morality ledger becomes local and human. Punching up in the quad and treating staff decently is how informants appear later. Punching down in front of a regular, or being pushy after a boundary, costs the very tips Act II wants to pay out. A 'good bully' who is ugly to Mara is not a good bully here. It is also how hanging out becomes part of the education: lunch after workshop, a diner booth you were not pushed out of, or a last-bus ride that was never marked as homework, can still change the essay, and can make a later fight or loss land harder because you actually sat still with that person.

## The AI-defense loop

The defender is a gameplay system and a small, inspectable model, in the same spirit as the linear skill vectors and logged LMS updates in Inkmarches. It can later grow toward weight-level agentic security work, but the shipped MVP stays simple, logged, and replayable. It never trains on a real network or a real exploit.

Attack sources are the player's own runs inside HarborNet, plus, later and only with opt-in, sanitized community submissions. Community input is optional, rate-limited, stripped of URLs, IPs, and payloads, human-reviewed, and stored as feature vectors, not as working attack code. It can be revoked. There are no real targets.

Feature extraction keeps abstracts only: command-family histograms, timing, which fictional service class was touched, success or fail, and an authored harm-proxy label. No raw shellcode, no real CVE, no copy-pasteable exploit.

$$
w ← w + (μ · e · x) / (ε + ‖x‖²) \quad (1)
$$

This is normalized LMS. The weight vector w is updated from a feature vector x. The model's prediction is ŷ = wᵀx. The error is e = y − ŷ, where y is the target label for that run. The step size μ is a positive constant strictly between 0 and 2. The term ε is a small positive constant that keeps the denominator off zero. The term ‖x‖² is the squared Euclidean norm of x. Plain LMS with a fixed step, w ← w + η(y − ŷ)x, converges in the mean only when 0 < η < 2/λmax, where λmax is the largest eigenvalue of the feature correlation matrix E[xxᵀ]; that bound moves whenever a feature is rescaled. The old η/n step shrinks the effective step toward zero, so learning all but stops late in a long save.

The first defender is a linear policy or a similarly small learned model, updated with the normalized LMS rule (1), a checkpointed deterministic RNG, and a full update log in the SaveGame so a run can be replayed. Evaluation is on a held-out attack set the player never sees. An update ships to live difficulty only if held-out recall on the high-harm class does not drop, and then only if it also clears a precision floor. Missing a high-harm attack is the costly error, and a precision-only gate can approve a model that misses more of them. Gating on F2 is an acceptable alternative to the two-step recall-then-precision check. Updates that fail the gate go to quarantine. Those held-out numbers, and the logged decisions behind them, are the accountability receipt: you can see what the defender claimed, on what sandboxed evidence, and whether recall on the high-harm class held.

In Unreal, the defender should live in the same CampusOS service as the interpreter, or in a sibling local process, so default training never has to leave the machine. A World Subsystem reads the last approved difficulty modifiers and applies them as Gameplay Tags or data assets: hotter traces, shorter windows, more decoys, and later missions that punish the patterns you actually repeat. In Spring, an optional campus cyber mystery can use this loop and gets harder for players who follow it. Everyone else still has a full academic and social story; the defender is not the only campaign. Safeguards sit around the whole loop: fictional systems only, no real exploits, content review, rate limits, no unsanitized phone-home, and a clear player-facing toggle for any optional community sharing.

## Expansion and monetization

This is a solo-developer plan with little upfront money, so the first ship should be a complete, honest game, not a partnership pitch. The first educational tie-ins should be open-licensed materials that can be adapted with credit, starting with Ohio State's argument lesson and Software Carpentry's Python lesson, as described in the last-bus essay. Planned later tie-ins with Khan Academy, Lean, LeetCode, and QuickBooks remain aspirational only. None of those partnerships exist. Outreach and a license would be required before any of those names, marks, or official exercises appear in a build. Until then, every exercise is original or used under a license that allows it, with attribution, and the game may point players, in plain language, at those organizations' own official free resources without implying a deal.

Monetization should stay light and later. Ship a paid or 'pay what you can' game when the slice is actually fun. Optional sponsors and cosmetics come after there is an audience. Sponsors must never sell a better grade, a shorter exam, or a morality wipe; academic integrity inside the fiction has to match the educational claim outside it. Epic's royalty terms above only start to matter if this specific product clears $1 million USD in lifetime gross revenue, which is a good problem and not an MVP blocker. A MegaGrant, if ever applied for, would be extra, not a plan.

## MVP scope and open questions

The first vertical slice is one small block of Harbor State, built in the current engine (the live slice is Godot 4.7, `godot_slice/`), playable end to end, not a trailer of systems. That block is the laundromat building with Jules's apartment, plus Mara's cafe and the last-bus stop. The vertical slice does not follow story order. It should prove moving day as the opening, one Python lab on Jules's PC that unlocks one tool, one punch-up on the cafe steps, the last-bus essay, and lingering with someone without being rushed.

- The laundromat building with Jules's apartment, plus Mara's cafe and the last-bus stop, as ordinary loaded levels. Streaming town chunks and day/night lighting presets wait until after the slice.
- Moving day as the opening scene, even though in the campaign it is the Summer beat when Jules leaves the dorm. Include the ugly green couch stamped Property of Harbor Community College, the jam on the landing, Mara, and the upstairs neighbor.
- Third-person movement with simple animation blending, IK for sitting and for the couch wobble, and physics knockback in one fight. Parkour and climbing wait until after the slice.
- A look-dev pass for toon or cel shading with a custom-material fallback, and a documented Lumen on versus off comparison. The humor in the slice should already have a sharp edge, not a sanitized one.
- The fixed-clock workshop rule, so a long sitting with an essay still leaves time for lunch with Mara. Unhurried lingerable hangouts (the jammed landing, a couch, or the late bus) that the game does not skip for the player. The player decides when a good evening is over.
- One Intro to Python lab on Jules's in-world PC that unlocks one tool, backed by the out-of-process (or in-process WASM) sandbox, a fake filesystem, and no real network.
- The last-bus essay: ride it, interview the driver, or examine fictional ridership in Python; a hearing that references the evidence actually found; a chance to revise.
- One punch-up: the bag-on-the-railing confrontation on the cafe steps, with a punch-up, walk-away, and pile-on resolution.
- Mara the coffee regular through the Familiar tier, including lunch after workshop and a last-bus ride that is already on her schedule. Adaptive can be stubbed. Townspeople in this block keep schedules and the no-stalking guardrail.
- Not in the slice: the region map and Dive mode. The first Dive prototype comes after the Code Workshop room and is one arcade-cabinet room with a first-person Duo Duel, the third-to-first-person camera switch, de-res, and a measured frame-time budget. Travel to Spirewater and the other modes come after that.
- After the slice, add parkour and climbing, streaming town chunks, day/night lighting presets, a tiny fictional HarborNet diagnosis puzzle, and a logged linear defender toy that scores scripted sandbox traces and writes a replayable log. Also add a future Code Workshop prototype room: one small systems-lab floor talking to CampusOS, two-way with a handful of mappings (int, list, if, for, function, one allowlisted import), tick-rate slow-mo, and a TypeError jam. No community submissions, no Act II, and no degree track in the first slice.

Open questions, now that the engine is decided:

- First platform: Windows PC only for the slice, with consoles later, or a hard PC-and-EGS plan from the start because of Launch Everywhere terms?
- Do we adopt the experimental 5.8 Toon Shader in look-dev, or commit the MVP to custom materials and post-process only?
- How large a teaching subset of Python and of the shell is enough to feel real without turning the jail into a general-purpose computer?
- After the slice, how large can the next enterable town block be for a solo build without turning shops and homes back into locked facades?
- How sharp should the Conker-like adult humor go while the look stays cartoon and the quiet hangouts still matter?
- Does Adaptive NPC behavior ship in a first full game, or stay a post-slice research goal?
- Is the Spirewater trip part of a first full game, or a post-launch expansion once Harbor End is solid?
- What is the Act II unit actually called, and how much of the private defender research should the fiction be allowed to echo?

## Sources

Reference games, manuals, and official pages cited for feel, pedagogy, or license terms. A formal Works Cited list for the systems research follows this section. None of these is a crossover, a license, or a partnership. The Project Zomboid takeaway is a dense, enterable, pre-outbreak town you can live in for years, paired with Sims-like day-and-night lives for residents, not a time-skip tool. Starbreeze's The Darkness (2007) lets Jackie Estacado sit with Jenny Romano and watch To Kill a Mockingbird; lingering is optional and unhurried. There is no Dog's Life sequel. Frontier's history page does not mention one; it calls Dog's Life Frontier's own new IP, released on PlayStation 2 on 29 October 2003 and published by Sony Computer Entertainment Europe. Grand Theft Auto IV's manual documents internet cafes; Grand Theft Auto V's manual documents laptops and smartphones for its fictional web. A Game Informer feature on a Bully 2 prototype describes developers wanting individual townspeople to remember what you had done to them; as of 3 December 2026 this document could not verify an official sequel announcement. Bellevue College's published history and Universal's Accepted are inspirations for tone and setting, not depictions of those places or stories. The academy drama section draws on official publisher and platform copy for magic and sci-fi schools, plus Issac Daniel Davis's Trits, Bits, and Bobs for Math Majors for proof duels, the many-views inspector, and the ethics-as-interfaces line, which the book labels proposed and not an implementation claim. The Sims 2 console Direct Control and Mass Effect hub living are touchstones for third-person movement and a lived-in campus, not licenses. The Code Workshop section cites official pages for Factorio, shapez 2, TIS-100, SHENZHEN I/O, Human Resource Machine, Unreal Engine 5.8 Blueprints, Blender Geometry Nodes, and TouchDesigner. Those are comparables for Issac's design bet, not licenses, and not a claim that no one has ever combined a tactile factory with real code. The region and Dive mode sections draw on GameSpot's list of Black Ops 6 launch modes, Yen Press's page for Sword Art Online: Aincrad, Penguin Random House's page for Ready Player One, PZwiki's Louisville page (community-maintained and dated to an older build), and Epic's First Person Rendering page for Unreal Engine 5.8. They are comparables for mode shapes and for a two-layer world, not licenses or partnerships. Code Lyoko was not verified from an official source. All minutes, mode names, and map names for the region are unbuilt design targets.

## Works Cited

MLA 9 style as closely as this Page kit allows. Titles of short works are in quotation marks; italics are not available in body text, so journal, newspaper, and book titles appear in roman type. Access date for web sources in the original research pass is 3 December 2026, Pacific Time. Sources added for the Code Workshop were accessed 4 December 2026, Pacific Time. Sources added for the region and Dive mode sections were also accessed 4 December 2026, Pacific Time.

- Andersen, Victor B. "The Sims 2 (Console)." victorb.net/the-sims-2-console/. Accessed 3 Dec. 2026.
- Apple TV. "A Returner's Magic Should Be Special." tv.apple.com/us/show/a-returners-magic-should-be-special/umc.cmc.79qpcjamwtu3uiyggqf8rf548. Accessed 3 Dec. 2026.
- Blender Foundation. "Introduction." Blender 5.3 Manual, Geometry Nodes, docs.blender.org/manual/en/latest/modeling/geometry_nodes/introduction.html. Accessed 4 Dec. 2026.
- Card, Orson Scott. "Ender's Game." Analog Science Fiction/Science Fact, Aug. 1977.
- Card, Orson Scott. Interview. Talk of the Nation, NPR, 24 Sept. 2009.
- Cline, Ernest. Ready Player One. Ballantine Books, 2012, www.penguinrandomhouse.com/books/209887/ready-player-one-by-ernest-cline/. Accessed 4 Dec. 2026.
- Cole, Sean. "Bully was chaotic from the day I started": Inside the making of Rockstar's 'GTA in boarding school.' GamesRadar+, 30 Dec. 2025, www.gamesradar.com/games/bully-was-chaotic-from-the-day-i-started-until-the-day-it-shipped-inside-the-making-of-rockstars-gta-in-boarding-school/. Originally published in Retro Gamer, no. 277. Accessed 3 Dec. 2026.
- Davis, Issac Daniel. Trits, Bits, and Bobs for Math Majors. Companion to the Architecture Edition.
- Derivative. "TouchDesigner." docs.derivative.ca/TouchDesigner. Accessed 4 Dec. 2026.
- Diver, Mike. "A Completely Spoilers-Filled Interview with the Makers of 'Life Is Strange.'" Vice, 22 Jan. 2016, www.vice.com/en/article/a-completely-spoilers-filled-interview-with-the-makers-of-life-is-strange/. Accessed 3 Dec. 2026.
- Doctorow, Cory. "About Little Brother." Craphound, 1 Apr. 2008, craphound.com/littlebrother/about/. Accessed 3 Dec. 2026.
- Doctorow, Cory. Little Brother. Tor, 2008.
- Doster, S. E. "All The Black Ops 6 Modes At Launch." GameSpot, 16 Oct. 2024, www.gamespot.com/gallery/call-of-duty-black-ops-6-modes/2900-5869/. Accessed 4 Dec. 2026.
- Dragert, Christopher. "Census: The Systemic Backbone Behind Play As Anyone in Watch Dogs: Legion." Game Developers Conference 2021, www.gdcvault.com/play/1027018/Census-The-Systemic-Backbone-Behind. Accessed 3 Dec. 2026.
- Duffy, Jill. "Interview - From Outsider To Elite: In Conversation With David Braben." Game Developer, 17 Oct. 2005, www.gamedeveloper.com/business/interview---from-i-outsider-i-to-i-elite-i-in-conversation-with-david-braben. Accessed 3 Dec. 2026.
- Epic Games. "First Person Rendering." Unreal Engine 5.8 Documentation, dev.epicgames.com/documentation/en-us/unreal-engine/first-person-rendering?application_version=5.8. Accessed 4 Dec. 2026.
- Epic Games. "Hardware and Software Specifications for Unreal Engine." Unreal Engine 5.8 Documentation, dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine?application_version=5.8. Accessed 3 Dec. 2026.
- Epic Games. "Introduction to Blueprints." Unreal Engine 5.8 Documentation, dev.epicgames.com/documentation/en-us/unreal-engine/introduction-to-blueprints-visual-scripting-in-unreal-engine?application_version=5.8. Accessed 4 Dec. 2026.
- Epic Games. "Linux Development Quickstart for Unreal Engine." Unreal Engine 5.8 Documentation, dev.epicgames.com/documentation/en-us/unreal-engine/linux-development-quickstart-for-unreal-engine?application_version=5.8. Accessed 3 Dec. 2026.
- Epic Games. "Smart Objects in Unreal Engine - Overview." Unreal Engine 5.8 Documentation, dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview?application_version=5.8. Accessed 3 Dec. 2026.
- Epic Games. "World Partition in Unreal Engine." Unreal Engine 5.8 Documentation, dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine?application_version=5.8. Accessed 3 Dec. 2026.
- Evans-Thirlwell, Edwin. "Watch Dogs 2 Feels Slick, Enjoyable, but Terribly Hollow." PC Gamer, 23 Sept. 2016, www.pcgamer.com/watch-dogs-2-feels-slick-enjoyable-but-terribly-hollow/. Accessed 3 Dec. 2026.
- Flak. "[Preview 2] Unreal Engine 5.9 Preview." Epic Developer Community Forums, 9 Nov. 2026, forums.unrealengine.com/t/preview-2-unreal-engine-5-9-preview/2852840. Accessed 3 Dec. 2026.
- Forbus, Kenneth D., and Will Wright. "Some Notes on Programming Objects in The Sims." 31 May 2001. Northwestern University Qualitative Reasoning Group, qrg.northwestern.edu/papers/Files/Programming_Objects_in_The_Sims.pdf. Accessed 3 Dec. 2026.
- Frontier Developments. "Games History." www.frontier.co.uk/games/history. Accessed 3 Dec. 2026.
- Fuji Television Network. "A Returner's Magic Should Be Special." www.fujitv.com/animation/areturnersmagic/. Accessed 3 Dec. 2026.
- Hermida, Alfred. "Dog's Life Pedigree Shines." BBC News, 14 Nov. 2003, news.bbc.co.uk/2/hi/technology/3264509.stm. Accessed 3 Dec. 2026.
- Hester, Blake. "The Version of Bully 2 You'll Never Get to Play." Game Informer, 7 Jan. 2022, www.gameinformer.com/2022/01/07/the-version-of-bully-2-youll-never-get-to-play. Accessed 3 Dec. 2026.
- IGN. "GDC 2007: Mass Effect - The First Hour." IGN, 8 Mar. 2007, www.ign.com/articles/2007/03/08/gdc-2007-mass-effect-the-first-hour. Accessed 3 Dec. 2026.
- The Indie Stone. "Happy New Year (and map stuff)." Project Zomboid, 31 Dec. 2012, projectzomboid.com/blog/news/2012/12/happynewyear/. Accessed 3 Dec. 2026.
- The Indie Stone. "Mondoid Reposts." Project Zomboid Forums, 2012, theindiestone.com/forums/topic/3-mondoid-reposts/. Accessed 3 Dec. 2026.
- Kawahara, Reki. Sword Art Online 1: Aincrad (light novel). Translated by Stephen Paul, Yen Press, 22 Apr. 2014, yenpress.com/titles/9780316560856-sword-art-online-1-aincrad-light-novel. Accessed 4 Dec. 2026.
- "Louisville." PZwiki, pzwiki.net/wiki/Louisville. Page last updated for an older game build (42.11.0). Accessed 4 Dec. 2026.
- McCulloch, Tyler. "Bully." Personal portfolio, jtylermc.ca/projects/bully.html. Accessed 3 Dec. 2026.
- "Mass Effect 2 Interview." VideoGamer, 18 Dec. 2009, www.videogamer.com/previews/20091218083000-mass-effect-2-interview/. Accessed 3 Dec. 2026.
- Novik, Naomi. A Deadly Education. Del Rey, 2020, www.penguinrandomhouse.com/books/609361/a-deadly-education-by-naomi-novik/. Accessed 3 Dec. 2026.
- Peckham, Matt. "Interrupting Characters, Ethical Choices, and Story Pacing in Mass Effect 2." PCWorld, 27 July 2009, www.pcworld.com/article/524494/mass_effect_2_interview_p2.html. Accessed 3 Dec. 2026.
- Perp Games. "Agefield High: Rock the School Console Release Dates Confirmed!" 10 Sep. 2026, perpgames.com/2026/09/10/agefield-high-rock-the-school-console-release-dates-confirmed/. Accessed 3 Dec. 2026.
- Refugium Games. Agefield High: Rock the School. Steam, 12 Aug. 2026, store.steampowered.com/app/3562580/Agefield_High_Rock_the_School/. Accessed 3 Dec. 2026.
- Robinson, Andy. "Review: Watch Dogs Legion is Ubisoft's Most Meaningful Sandbox." Video Games Chronicle, 28 Oct. 2020, www.videogameschronicle.com/review/watch-dogs-legion/. Accessed 3 Dec. 2026.
- Rockstar Games. Grand Theft Auto IV Instruction Manual (PlayStation 3). media-rockstargames-com.akamaized.net/rockstargames-newsite/img/manuals/en_uk/GTAIV_PS3_MANUAL_CRED18_ENG.pdf. Accessed 3 Dec. 2026.
- "Roundtable Interview: Mass Effect 2 Executive Producer Casey Hudson - Part 3." DigitalChumps, 25 Nov. 2009, digitalchumps.com/2009/11/25/roundtable-interview-mass-effect-2-executive-producer-casey-hudson-part-3/. Accessed 3 Dec. 2026.
- Sato, Tsutomu. The Irregular at Magic High School, Vol. 1 (light novel): Enrollment Arc, Part I. Yen Press, yenpress.com/titles/9781975300777-the-irregular-at-magic-high-school-vol-1-light-novel. Accessed 3 Dec. 2026.
- Sato, Tsutomu. The Irregular at Magic High School, Vol. 2 (light novel): Enrollment Arc, Part II. Yen Press, yenpress.com/titles/9781975300784-the-irregular-at-magic-high-school-vol-2-light-novel. Accessed 3 Dec. 2026.
- Simpson, Chris. "The Coding of the Living Dead." Project Zomboid, Oct. 2012, projectzomboid.com/blog/news/2012/10/the-coding-of-the-living-dead/. Accessed 3 Dec. 2026.
- Smith, Tom. "Leisure Suit Larry: Magna Cum Laude Designer Diary #1." GameSpot, 12 Jan. 2004, www.gamespot.com/articles/leisure-suit-larry-magna-cum-laude-designer-diary-1/1100-6086364/. Accessed 3 Dec. 2026.
- Stahl, Ben. "Conker's Bad Fur Day Hands-On." GameSpot, 25 Jan. 2001, www.gamespot.com/articles/conkers-bad-fur-day-hands-on/1100-2678136/. The 17 May 2006 byline on the page is a later site date. Accessed 3 Dec. 2026.
- Tappytoon. "A Returner's Magic Should Be Special." www.tappytoon.com/en/book/returners-magic-should-be-special. Accessed 3 Dec. 2026.
- Thorsen, Tor. "Sims 2 Coming to Consoles, Handhelds, and Mobiles." GameSpot, 5 May 2005, www.gamespot.com/articles/sims-2-coming-to-consoles-handhelds-and-mobiles/1100-6122490/. Accessed 3 Dec. 2026.
- tobspr Games. shapez 2 - Factory. Steam, store.steampowered.com/app/2162800/shapez_2__Factory/. Accessed 4 Dec. 2026.
- Tomorrow Corporation. "Human Resource Machine." tomorrowcorporation.com/humanresourcemachine. Accessed 4 Dec. 2026.
- Ubisoft. "Watch Dogs Legion: The Tools That Built London." Ubisoft News, news.ubisoft.com/en-us/article/4po3S9Pwp1YcgBmGPmQxAh/watch-dogs-legion-the-tools-that-built-london. Accessed 3 Dec. 2026.
- White, Lewis. "We Knew It Would Be Special": Why The Darkness Devs Squeezed Multiple Feature-Length Movies into a Single 8GB Game. FRVR, 12 Nov. 2026, frvr.com/blog/news/we-knew-it-would-be-special-why-the-darkness-devs-squeezed-multiple-feature-length-movies-into-a-single-8gb-game/. Accessed 3 Dec. 2026.
- Wube Software. "Content." Factorio, factorio.com/game/content. Accessed 4 Dec. 2026.
- Wube Software. Factorio. www.factorio.com/. Accessed 4 Dec. 2026.
- Zachtronics. "SHENZHEN I/O." www.zachtronics.com/shenzhen-io/. Accessed 4 Dec. 2026.
- Zachtronics. "TIS-100." www.zachtronics.com/tis-100/. Accessed 4 Dec. 2026.

## Changelog

Each entry names the backup of the document as it stood just before that change. Earlier revisions are kept as backups in the project's designs folder; their change lists were not logged on this Page.

1. Code Workshop pass, 4 Dec. 2026. Added The Code Workshop, the diegetic programming mode, with verified comparables, class and CampusOS allowlist fit, and a post-slice prototype room. Backup before the change: white-hat-black-tricks-design-doc.v4.md.
2. Region and Dive pass, 4 Dec. 2026. Added The Real World and the Dive Worlds (Spirewater, Harbor End, Gantry Ridge, Saltgrass Landing, the region map, transit minutes, and the last-train tie to the 23:45 bus) and Dive mode: arcade and VR shooter (original modes, loadouts, hack-skill carryover, stakes, camera switch, build-order phases, and chapter slots). Added a Pitch bullet, three Touchstones rows, an MVP bullet and an open question, a Sources update, and five Works Cited entries. Backup before the change: white-hat-black-tricks-design-doc.v5.md.
3. Peyton canon-fixes pass, 4 Dec. 2026. C02: MVP wording now names the live Godot 4.7 slice and uses engine-neutral terms for streaming, movement, and physics, without deciding the engine question (C01). C10: added the Chapter 1 cast line after the Pitch and pillars properties. C11 (design-doc half): Mara's counter and the beat-2 coffee stop move to Cafe Row. C23 was applied in the root README, not in this file. C05 was skipped (another worker handles godot_slice asset renames). Backup before the change: white-hat-black-tricks-design-doc.v6.md.
