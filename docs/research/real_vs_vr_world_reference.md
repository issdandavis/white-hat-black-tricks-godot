# Real world and VR: a reference for Harbor End and Sightline

**White Hat, Black Tricks** — research and design targets for splitting the game into a real-world college town and city, plus a Call of Duty–style arcade and VR shooter mode.

Accessed 4 December 2026 (America/Los_Angeles). This is a research and target note. It does not change the game, and it does not copy names, buildings, map shapes, or systems from *Sword Art Online*, *Gun Gale Online*, *Code Lyoko*, *Ready Player One*, or *Project Zomboid*.

Companion diagrams (original only): [vr_world_refs/diagrams.md](vr_world_refs/diagrams.md).

This note should be read next to the Harbor End map (`harbor_end_town_map.md`) and the look guide (`next_gen_look_reference.md`). The town, the coral and gold route colors, and the “grounded, stylized-realistic, and fun, not gloomy” look still stand. The shooter mode is a second layer, not a replacement for the campus RPG.

## How to read this

Three kinds of statement are marked as we go:

- **Verified.** A fact I opened and read in a source, cited in MLA style. Quotes are word-for-word.
- **Unverified.** A rumor, a fan-wiki claim, or a detail I could not confirm from a source I actually opened.
- **Our target.** What *White Hat, Black Tricks* should aim at. These names, layouts, and rules are ours. They are not official values or copied systems from the works below.

Issac’s request, in his own words, was to add a Call of Duty–style mode for arcade cabinets and for when characters go into VR, then split the game like *Code Lyoko*, *Sword Art Online*, and *Ready Player One*: the real world as a skyscraper city with a nestled college town by a river, “like in the map of *Project Zomboid* you have the big city and the other towns.” He named *Sword Art Online*’s Gun Gale Online as the right version of the shooter, and he wanted the real world to feel like the college and parkour side of those anime and manhwa.

The current design already forbids real exploit content. Every virtual “hack” in this proposal stays on made-up HarborNet or in-game systems. The game never includes working real-world attack code, never points at a real target, and never teaches a live attack.

## What we already have

I only *read* existing research notes. I did not edit engine files, run Godot, or change any design doc.

Harbor End is already a compact college town on the water: about 0.5 km east to west by 0.45 km north to south, with Cafe Row, Old Mill Square, College Hill / Harbor State, Larkspur Heights, Cedar Spur Yards, and Ferry Landing (`harbor_end_town_map.md`). Cafe Row already has **Pixel Arcade**. Ferry Landing already has **the ferry to the city**. College Hill already has a Rec Center and a Maker Lab. The look guide already asks for coral `#FF3D6B` and gold `#FFCC40` as route colors, readable streets, and parkour and skate lines that you can see at a glance (`next_gen_look_reference.md`).

That is a strong base. The missing pieces this note covers are: what the city across the water should be, how a Gun Gale Online–style shooter should feel when you sit down at the arcade or put on a VR rig, and how the two sides should talk to each other without swallowing the college game.

---

## 1. Gun Gale Online: a good model for a fast COD-style mode

*Gun Gale Online* (GGO) is the gun-focused virtual MMO inside Reki Kawahara’s *Sword Art Online*. It is the setting of the Phantom Bullet story (*Sword Art Online* volume 5) and of the spin-off *Sword Art Online Alternative: Gun Gale Online*, written by Keiichi Sigsawa. There is also a 2018 third-person shooter RPG, *Sword Art Online: Fatal Bullet*, set in that same fictional game.

### What the official sources actually say

**Verified.** Yen Press’s English edition of *Sword Art Online 5: Phantom Bullet* describes Kirito logging into Gun Gale Online “in order to investigate the Death Gun, an in-game item rumored to be responsible for real-world deaths.” After he transfers his old avatar, “he looks a bit more feminine than he’d anticipated.” With the sniper Sinon, “he enters the Bullet of Bullets tournament and tries to adapt his old skills to the new gun-based combat of Gun Gale Online” (Kawahara, *Phantom Bullet*, Yen Press).

Rebecca Silverman’s 2015 review of that novel, which I opened, adds useful texture. GGO is “an American-produced cross between an MMO and a first person shooter (FPS), where players fight each other in a post-apocalyptic world armed with a mix of fantasy and realistic guns.” A player calling himself Death Gun “seems to have found a way to circumvent the system”: if he shoots someone in the game, “they die in real life.” The government, “wary after the SAO incident,” asks Kirito to go undercover. Most of the book then follows Shino Asada, who plays as Sinon, a high-school student using the game to work through real trauma. Silverman calls the change to an FPS “a breath of fresh air in its non-fantasy setting” (Silverman).

**Verified.** The official English site for *Sword Art Online Alternative: Gun Gale Online* calls the spin-off “another SAO,” with original work by Keiichi Sigsawa and character design concepts by Kouhaku Kuroboshi. The story “takes place in a VRMMO (virtual reality massively multiplayer online game), a world covered in flying bullets and gunpowder smoke aptly named Gun Gale Online.” Karen Kohiruimaki is “a young college girl” who “has always felt insecure about her tall stature.” She joins the game “to become this other version, LLENN,” armed with her “beloved gun, P90,” and takes on “a battle royale challenge known as Squad Jam.” The same page says Squad Jam “is a survival match in which teams of up to six people fight for their lives,” and that many players enter “to fight for glory or revenge or seek a worthy opponent.” Season 2 (2024) follows team LPFM on “a small island that acts as the tournament’s battlefield,” with “a playing field that sinks into the ocean as time passes” and an “UNKNOWN” area in the middle of the map (*Sword Art Online Alternative Gun Gale Online 2 Official Website*).

Yen Press’s English volume 1 of the Alternative novels puts the same split in one paragraph: Karen is “a college student who stands at an imposing six feet.” Her “complex about her height makes it hard for her to make friends in the real world,” but GGO “changes everything.” She gets “her ideal ‘mini’ avatar and [is] clad in a pink battle suit,” and “this friendship is the key to her entry in the first-ever Squad Jam, a team-based battle royale that echoes the famous Bullet of Bullets tournament” (Sigsawa, Yen Press).

That last point is the useful one for us. Alternative GGO is not a death game. Karen has a real college life. She logs in, plays a loud tournament, and logs out. The avatar can be a chosen body, not a copy of the real one. The drama is skill, teamwork, pride, and friendship, not “if you die here, you die on the couch.”

**Verified, Fatal Bullet.** Bandai Namco’s official pages describe *Sword Art Online: Fatal Bullet* (Dimps, released 23 February 2018 in Europe’s listing) as the first *Sword Art Online* “TPSRPG”: a third-person shooter with RPG growth, set in “the versatile landscapes and environments of Gun Gale Online,” with “unique and realistic designs resembling something out of a sci-fi movie.” The story was “supervised by series creator, Reki Kawahara.” Official features include co-op against tough bosses and “4-on-4 battles,” avatar customization, and a “world of guns and steel.” A later pack, *Dissonance of the Nexus*, “takes place in the snowy plains of GGO after the events of the main game” (Bandai Namco Entertainment, EU and US official pages).

A 19 October 2017 Bandai Namco information release, quoted by *Gematsu*, is also useful for look and movement. The game’s main visual uses “the newly implemented space ship area of ‘Gun Gale Online.’” The “Ultimate Fiber Gun” (UFG) shoots “sturdy wires” for “three-dimensional maneuvering,” but the same text is careful: this is “a valuable weapon that should not have been implemented yet in the world of ‘Gun Gale Online.’” In other words, the zip-line gun is a *Fatal Bullet* addition, not a core GGO rule. The same release says LLENN “stands out with an entirely pink outfit, even down to her gun,” and that “her outfit has the benefit of acting as camouflage under the red sun of ‘Gun Gale Online’” (Romano).

So the official picture of the gun world is: a sci-fi, post-apocalyptic place with many kinds of terrain (ruins, wasteland, snow, a spaceship city), a red sun, colorful player loadouts, gun-and-steel combat, and big public tournaments. Players hop in and out. The avatar can disagree with the real body on purpose.

### Bullet Line, Bullet Circle, and the tournaments

**Partly unverified in the novels themselves.** I did not get to open the Yen Press translation pages for the aiming rules. Fan wikis and some articles describe a “Bullet Circle” (a shaking aim circle, affected by the player’s real heartbeat) and a “Bullet Line” (a visible predicted shot path that the target can dodge). Those details are widely repeated, and they would make an excellent, readable shooter hook, but I could not confirm the exact rules from a page of the book or from an official game manual in this pass. Treat the fine print as **unverified** until someone checks the novel.

What I *can* say from sources I opened:

- Official and publisher copy confirm a major solo tournament called **Bullet of Bullets**, which Kirito and Sinon enter (Kawahara, Yen Press; Silverman).
- Official copy confirms **Squad Jam** as a later team battle royale, teams of up to six, on large mixed-terrain maps, including later special rules such as a shrinking or sinking field (*Gun Gale Online 2 Official Website*; Sigsawa, Yen Press).
- *Fatal Bullet* is a real third-person shooter with four-on-four fights, parties of up to four, and sci-fi GGO landscapes (Bandai Namco; Romano). Wikipedia and other summaries also say *Fatal Bullet* includes a Bullet Line defensive assist; I did not open a primary page that states that, so that specific claim stays **unverified** here.

### Why this is a good fit for our COD-style mode

**Our target, not a copy.** GGO is a better model than a grim “death game” SAO, and a better model than a dry military sim, for five reasons that official and publisher sources actually support:

1. **It is a game the characters choose to play.** Karen is in college. Kirito has a real life and has to be asked to log in. The shooter is a mode, not a prison (Sigsawa, Yen Press; Silverman).
2. **The avatar can be a performance.** Height, style, and loadout are fantasy. That is fun in a college RPG, and it lets friends meet “in the cabinet” as different-looking fighters.
3. **Tournaments give a schedule.** Bullet of Bullets and Squad Jam are dates on a calendar, with teams, pride, and an audience. That slots next to midterms and campus festivals instead of replacing them.
4. **The world looks different on purpose.** Post-apocalyptic sci-fi, a red sun, ruined cities and wasteland, colorful kits. That contrast makes logging in feel like a real cut, the way *Code Lyoko* cuts from a hand-drawn school to a 3D world (see section 2).
5. **Readable gunplay is the hook.** Even if I could not confirm every aiming rule from the book, the *idea* of a visible shot path and a pulsing aim circle is a fair, game-like alternative to invisible military realism. It is closer to a sport than to a war crime, and it stays readable in third person, which is how Harbor End already plays.

What we should *not* take: “die in the game, die in real life.” That is the Death Gun and the first *Sword Art Online* incident, and it is too grim for this project’s “fun, not gloomy” rule. *Fatal Bullet*’s wire gun is also optional and marked by Bandai as not a normal GGO tool; if we want movement in the shooter, we should start with the same parkour and slides the real world already has, then add a simple traversal tool only if it earns its keep.

---

## 2. How the source stories split real world and virtual world

### Code Lyoko

**Verified.** *Code Lyoko* is a French series created by Thomas Romain and Tania Palumbo, produced by MoonScoop, and first shown on France 3 on 3 September 2003 (it reached Cartoon Network in the United States on 19 April 2004). The show “centers around a group of teenagers who travel to the virtual world of Lyoko to battle against X.A.N.A., a hostile artificial intelligence which seeks to attack the real world.” Real-world scenes use “traditional animation with hand-painted backgrounds,” while Lyoko is “presented in 3D CGI animation” (*Code Lyoko*, Wikipedia).

Jeremy Belpois, an eighth-grader at Kadic Academy, finds a quantum supercomputer in an abandoned factory near the school, activates it, and discovers Lyoko and X.A.N.A. X.A.N.A. uses Towers on Lyoko “to gain access to the real world” and can “possess electronics, living beings, and other targets.” Jeremy virtualizes his friends Odd, Ulrich, and Yumi “through devices known as scanners.” They escort Aelita to a Tower; once she deactivates it, Jeremy can launch “Return to the Past,” which “sends the world back in time and undoes damage caused by X.A.N.A., though anyone scanned into the Supercomputer retains their memory of the events” (*Code Lyoko*, Wikipedia).

Emily Ashby’s Common Sense Media review, which I opened, describes the in-world feel of a dive: “Kids will like the battles in Lyoko — each plays out much like a video game. The monsters’ hits on the heroes deduct ‘life points’ from them, and once they’ve run out, they are ‘devirtualized’ back into the computer lab.” Jeremy can also “reverse time to maintain the secrecy of the foursome’s efforts on Earth, but in doing so, he strengthens X.A.N.A.’s powers.” The review stresses teamwork, and it notes that fight scenes are mostly limited to Lyoko, while the real world is still a boarding-school story about friends “muddle[-ing] through the process of growing up” (Ashby). One detail in that review is off: it places the “secret computer lab within their school.” The plot summary I opened places the supercomputer in the factory near Kadic, not inside the school building. Use the factory location.

**Lessons for us (our target):**

- **Entry and exit are physical and clear.** You walk to a known place (for them, the factory and the scanners; for us, the arcade, a campus VR pod, or a rig at home), you go in, and you come back to the same room.
- **The two worlds look different on purpose.** Hand-drawn school, 3D Lyoko. Our real streets should keep the Harbor End look. The shooter maps should snap to a different palette and sky so a dive is obvious in a single frame.
- **Stakes cross over, but school life keeps going.** X.A.N.A. actually attacks Earth; that is heavier than we need. The *structure* is the useful part: a crisis in the virtual world is often a way to protect or fix something in the real one, and then the characters go back to class.
- **Someone often stays behind.** Jeremy runs the lab while the others fight. A two-person “one dives, one watches the real room” beat is a natural hacker-story tool.
- **Pacing is an episode pulse, not a second campaign.** School, alarm, dive, return, leftover social fallout. The virtual fight is a burst inside a real day.

### Sword Art Online, including the real-world side

**Verified, several different splits.**

In Phantom Bullet, Kirito is not trapped. He is asked to log into GGO from his real life, and Shino’s high-school struggles sit beside her sniper life as Sinon (Silverman; Kawahara, Yen Press). Alternative GGO makes the same split even clearer: Karen’s college life is the frame, Squad Jam is the event (Sigsawa, Yen Press; official site).

*Sword Art Online the Movie: Ordinal Scale* (2017) changes the hardware. Theron Martin’s review, which I opened, says that in April 2026, “an alternative to the Amusphere called Augmented Reality (AR for short) is gaining traction.” Instead of a full dive, it “merely overlaps virtual images onto real life, hence allowing users to avoid the biggest danger of using the Amusphere: not being aware of their body’s surroundings.” That also makes it “ideal for things like exercise programs and sales promotions.” The flagship game, Ordinal Scale, puts boss events “around the city,” so the fight is in real streets with a virtual overlay. Kirito is “more reluctant, as he prefers the fully immersive experience.” The plot again lets a game hurt people in real life (SAO survivors start to lose memories), which we should not copy, but the *AR-in-the-city* idea is a clean mid-point between campus parkour and a full VR shooter (Martin, “Ordinal Scale”).

The Alicization novels start on the real-world side, then drop Kirito into a different virtual world he does not fully understand. Martin’s review of *Sword Art Online 9: Alicization Beginning* describes a real-world stretch “three months” after a previous affair, with Kazuto, Asuna, and Shino at “a certain familiar café,” talking about GGO leftover business, the next Bullet of Bullets, and “the new job Kirito has been working lately, testing a new immersive VR system that promises a radical departure from the Amusphere.” Then “calamity strikes,” and Kirito wakes in the Underworld “without any explanation,” unsure whether it is even a game (Martin, “Novel 9”). Yen Press’s later audio-page blurb for the same volume describes him awakening “in a vast, fantastical forest” and meeting a boy “who seems to know him,” whose “depth of his emotions seem no different than a human” (Kawahara, *Alicization Beginning*, Yen Press).

**Lessons for us (our target):**

- Use the *log-in / log-out* SAO (GGO and Alternative), not the *trapped-with-death* SAO.
- Let the real world have cafés, class, jobs, and friends who may or may not dive with you.
- Avatars can mismatch real bodies, and that can be a character beat, not just a cosmetic menu.
- Ordinal Scale is a hint for later, not a first build: AR events on real Harbor End or Northshore streets, with the same coral route language, would be a great festival or club activity once the arcade shooter already works.
- Alicization’s “time in the virtual world runs differently” and “the virtual people might be people” are heavy ideas. We do not need them for a COD-style campus mode. If a later story wants a longer, stranger dive, that can be a special quest, not the everyday arcade loop.

### Ready Player One

**Verified.** Ernest Cline’s novel *Ready Player One* (Crown Publishing Group, 16 August 2011) is set in a worn-down 2040s. “To escape the decline their world is facing, people turn to the OASIS, a virtual universe accessible by players using visors and haptic technology such as gloves.” It began as an MMORPG “but has evolved into a virtual world used ubiquitously by humanity, with its currency being one of the most stable in the real world.” When its creator, James Halliday, dies, he leaves an Easter egg in the OASIS; the first person to find it inherits his fortune and “complete control of the OASIS itself.” A company, IOI, tries to win in order to “monetize it” (*Ready Player One*, Wikipedia).

The contrast is the point of that book: a poor, cramped real life, and a boundless virtual one where identity, school, work, and money all live. We should take the *structure*, not the misery. Harbor End is already designed to be fun and lived-in, not a trailer-park dystopia. The useful pieces are: a simple physical log-in (visor, gloves, a chair), a virtual world with its own money and status, friends who may only know your avatar, and real-world consequences when that status or currency matters.

**Pacing lesson, our target:** In all three works, the virtual world is addictive if the real world has nothing to offer. Our job is the opposite of *Ready Player One*’s default. The college town has to stay the main meal. The shooter is the ramen shop you duck into between classes, or the big Saturday tournament, not the place the game secretly wants you to live.

---

## 3. Project Zomboid’s map: a big city and the other towns

We already researched *Project Zomboid* for the first-zone block (`sims_skate3_zomboid.md`). This section only adds what Issac asked for now: how a big city and smaller towns share one map.

**Verified, official blog posts I opened in this pass.**

The Indie Stone did not make a random map. They made “Knox Country,” a designed slice of Kentucky, so each town would feel like a real place. In the 12 June 2013 post “Welcome to West Point,” the team says they “loosely based the in-game version of Muldraugh on the actual place,” on purpose. If every town were as stuffed as the old demo map, “there’d never be any good reason to leave.” In-game Muldraugh is “in the spirit of its real-world equivalent. Small, rural, lacking in major amenities… A good place to start but, ultimately, not the most exciting place on the planet.” By that date the in-game town was already “over eight times the size of the demo map.”

The same post is blunt about the larger geography. People who had “examined Google Maps in detail” would have seen why Muldraugh was chosen: “To the north, is an enormous city — the goal is that the world will eventually expand to include it (at least, in part).” Closer than that “ridiculously far” city, “situated on the banks of the river which marks the boundary between Kentucky and Indiana is West Point.” West Point is “significantly smaller than Muldraugh” but “much more stereotypically American” in its grid, “much more densely packed,” and “self-contained,” with “local amenities, a school, a church, a cemetery, farmland.” They planned to make it “a little more desirable” so it would “feel quite distinct from Muldraugh.” They also say that adding a second sizeable town would be “much more satisfying… than had we completed all the wilderness surrounding Muldraugh first” (The Indie Stone, “Welcome to West Point”).

That city arrived later. The official Build 41 stable release (December 2021) lists “New city to explore, the gargantuan Louisville, as well as many improvements across the entire map, including new buildings, decoration, and curved roads for easier driving” (The Indie Stone, “Build 41”).

Build 42.20, which the studio said would reach the public stable branch on 29 July 2026, doubled the map’s surface area and gave several towns a “glow up.” Art Director Ayrton Orio’s aim, in the official post, was “a heavily evolved Knox Country” with “new and reworked areas, that feel more lived-in, more natural, and more believable as places that existed long before everything went wrong.” The west of the map gained three towns: “Brandenburg, a new location on the banks of the Ohio river”; “Ekron, a small agricultural town full of Southern charm”; and “Irvington, in the South West of the map, with its famous race track.” The 42.20 revamp list is Riverside, West Point, Rosewood, Fallas Lake, Muldraugh, Ekron, and Dixie, with “an idiosyncratic style for each town,” unique buildings and houses, and consistent landscaping. The same post says the art team delivered “1,400 new unique buildings, and 20,000 new tiles,” and it includes official map images comparing Build 41 and Build 42 (The Indie Stone, “42.20: The Big Glow Up”).

**Verified in existing project research, not re-measured here.** Our earlier note already recorded that the studio wanted invented local brands and messy advertising so a town feels inhabited, and that Issac has already rejected Zomboid’s outbreak mood and its fast-forward clock (`sims_skate3_zomboid.md`). Those rules still stand.

**What I could not verify.** I did not find an official Indie Stone table of kilometer distances between Louisville, Muldraugh, West Point, Riverside, Rosewood, or March Ridge in the posts I opened. Community maps and wikis often treat one in-game tile as about one meter and then derive driving times from that, but I am not treating those numbers as official. March Ridge is a real town on the current Knox Country map in community documentation; I did not see it named in the official blog posts I opened in this pass, so I am not hanging any argument on it.

**The pacing model, in plain language:**

- Start in a smaller, complete town you can learn on foot.
- Give that town its own style, so it is not a mini-version of the city.
- Put other towns on the same continuous map, with real roads and countryside between them, so travel is a decision, not a loading-screen menu.
- Let the huge city be visible as a goal before you can fully play there.
- Make the river (or, for us, the harbor) a landmark that orients you.

Harbor End already matches the “smaller, complete, river-or-water town with a school.” The ferry already points at “the city.” We should use that, not invent a second college town from scratch.

---

## 4. Real-world college and parkour tropes (verified examples only)

This section names only works I could verify. I am not treating “every school anime has a rooftop festival” as a source. Where a trope is common, I say so and then give a concrete, checked example.

### Parkour and street movement, often with a school club

**Verified.** *Prince of Stride: Alternative* (Madhouse, January–March 2016) is built on a fictional sport called Stride: “teams of six run a relay race including parkour elements through a town.” In the story, five runners and one “relationer” (a teammate who calls the route) race through streets, fences, and other urban obstacles. The plot is a high-school club story: first-years try to restart an inactive Stride club and compete (*Prince of Stride*, Wikipedia). That is the cleanest verified “school club + parkour through town” example I found.

**Verified.** *Air Gear*, by Oh! great (manga 2002–2012; anime 2006), is about “Air Treks,” a fictional, motor-powered evolution of aggressive inline skating. It follows middle-schooler Itsuki “Ikki” Minami and the teams who compete in street and aerial battles, including a climb toward “Trophaeum Tower.” It is more extreme and more fighting-manga than *Prince of Stride*, but it is a verified school-age street-sports story about moving over a city with style (*Air Gear*, Wikipedia).

**Verified.** *SK8 the Infinity* (Bones, 2021) is a high-school skate story. Reki, “a high school sophomore,” takes transfer student Langa to “S,” “a secret, no-holds-barred competition after midnight,” racing “down a winding road carved out of an abandoned mine.” Reki also “works part-time as a mechanic at a local skate shop, where he also crafts custom skateboard decks” (*SK8 the Infinity*, Wikipedia). That is a clean, checked example of: school by day, street session at night, a part-time job that matches the hobby.

These three already match Harbor End better than a military shooter does. The town already wants readable skate and parkour lines. A college “Stride-like” club, a night session, and a part-time job at an arcade or skate shop are tropes we can use without copying those stories.

### College life, clubs, and shared housing

**Verified.** *Grand Blue Dreaming* (manga by Kenji Inoue and Kimitake Yoshioka, anime 2018– ) follows Iori Kitahara as he starts college on the Izu Peninsula, living “in a room above his uncle’s diving shop,” and getting pulled into the campus diving club — a club that is as much about friendship and chaos as it is about the sport (Wikipedia, *Grand Blue Dreaming*). It is a water-and-college story, which fits a harbor town.

**Verified.** *Golden Time*, by Yuyuko Takemiya (novels 2010–2014; anime 2013–2014), is a university romantic drama. Banri Tada is “a newly admitted male student at a private law school in Tokyo,” lost after the opening ceremony, who makes friends, crosses student clubs and social circles, and tries to build a new adult life (Wikipedia, *Golden Time*).

**Verified.** *Honey and Clover*, by Chica Umino (manga 2000–2006; anime 2005–2006), “depicts the lives and relationships of a group of art school students who live in the same apartment building” (Wikipedia, *Honey and Clover*). Shared housing, studio crunches, and slow friendships are the point.

**Verified.** *Blue Period*, by Tsubasa Yamaguchi (manga 2017– ; anime 2021), follows Yatora Yaguchi from a high-school art club toward the entrance exam for Tokyo University of the Arts, “the most prestigious public art university in Japan,” with a very low acceptance rate (Wikipedia, *Blue Period*). It is mostly the *run-up* to college, but it is a verified picture of art-club work, exams, and the fear of not getting in.

Alternative GGO belongs on this list too: Karen is specifically a college student whose real-world height anxiety and social life sit beside her VR fame (Sigsawa, Yen Press; official site).

### Street-action school stories in manga and manhwa

**Verified.** *Wind Breaker*, by Satoru Nii (manga 2021– ; CloverWorks anime 2024–2025), is a Japanese delinquent-school story, not the Korean cycling webtoon of the same name. Haruka Sakura enrolls at Furin High, “where it is rumored that strength is valued over academics,” and learns that the students, who call themselves Bofurin, are actually “protecting the town of Makochi from harm,” and that “the townspeople” appreciate them (Wikipedia, *Wind Breaker* manga). Street fights plus a school that is responsible for a shopping street is the useful beat: campus toughs who are known in town, not a faceless gang.

**Verified, with a caution.** There is also a Korean webtoon titled *Wind Breaker*, by Yongseok Jo, serialized on Naver Webtoon from 8 December 2013 to 11 July 2025, about street cycling crews and a “League of Streets.” Naver halted it in July 2025 after tracing and plagiarism allegations, and later offered refunds (Wikipedia, *Wind Breaker* manhwa). It is a real example of a street-sport youth story, but I would not use it as a visual or plot reference after that controversy.

**Verified.** *Weak Hero* is a South Korean series based on the 2018 Naver webtoon by Seopass and Kim Jin-seok (Razen). A top student, Yeon Si-eun, is “physically weak” but uses “quick decision-making” and “the objects in his surroundings” to survive classroom bullies, then later faces an “inter-school” gang after transferring schools (Wikipedia, *Weak Hero*). I am listing it only as a verified school-and-street-action manhwa, not as a tone to copy. Harbor End already has a “do not punch down” rule. The useful idea is smaller: a clever, under-powered student who reads a space well can still matter in a fight.

### What I am *not* claiming

I did not open a source in this pass that would let me treat “the cultural festival,” “the sports festival,” or “lunch on the school roof” as belonging to one official work. Those are common school-story settings in Japanese popular media, but I am not attaching them to a title I did not check. If we want a festival, we should write our own Harbor State festival and campus-rooftop hangout, then borrow only the *job* of those scenes: a date on the calendar, a public crowd, a place students already own.

---

## 5. A concrete proposal

All of the names, districts, and rules below are **our targets**. They are compatible with the current Harbor End map and with the Bully / *Mirror’s Edge* / *Skate* look. They do not copy anyone else’s map or game system.

### 5.1 World layout

Keep **Harbor End** as the nestled college town by the water. Do not rebuild it. It is already the “West Point / Riverside” of our map: small, complete, distinct, with a college, a downtown, houses, yards, and a waterfront.

Name the city across the water **Northshore**. That is an original name. It is not Louisville, not Seattle, and not a *Mirror’s Edge* city. The Harbor End map research already used the Seattle Eastside (a commuter college near a bigger city and water) only as loose real-world inspiration. Northshore is the later, larger place you see from the pier before you can fully play there.

A simple layout:

| Place | What it is | When it shows up |
| --- | --- | --- |
| **Harbor End** | The current town. College Hill, Cafe Row, the arcade, the last bus, skate lines. | Now. This stays the heart of the game. |
| **The harbor and the ferry** | The first “road” to the city. From Ferry Landing you can already see Northshore’s skyline. The Tide Clock still runs the day. | The skyline can appear as soon as the waterfront looks good. Riding the ferry into a playable district comes later. |
| **Northshore Waterfront** | Markets, piers, a transit hall, mid-rise blocks. The friendly edge of the city. | First city slice. Close in spirit to Harbor End, so the trip is exciting but not a total visual break. |
| **Northshore Downtown** | Glass and concrete towers, plazas, maintenance routes, skybridges. This is the parkour city. Coral and gold still mark the lines you can run or grind. | Second city slice. This is our “gargantuan city,” but only one or two districts at first, not a huge empty map. |
| **Northshore Tech Rim** | Offices, a civic network building (fictional, sandbox-only), maybe a second campus edge. Hacker-story doors live here. | Story-gated, after Downtown exists. |

Transit links, in build order:

1. The skyline, seen from the pier and from College Hill.
2. The existing Harbor ferry, as a real ride with a timetable, like the bus.
3. A city streetcar or metro stub inside the first Northshore district, once that district is walkable.
4. Optional later towns along the shore or upriver, only if Harbor End and Northshore already feel full. Zomboid’s lesson is that a second town should be *different*, not a copy, and that wilderness-first is less satisfying than a second real place.

Distances, as a target rather than a fake official number: Harbor End stays a one-to-three-minute skate. The ferry should feel like a short commute, long enough to watch the skyline grow, not long enough to become a chore. Downtown should be too big to learn in one afternoon, but the first waterfront slice should be readable in a single visit.

Look: the town keeps its warm, worn, coral-and-gold language. Downtown can go cleaner and more vertical, like a cousin of *Mirror’s Edge*, but it should stay fun and inhabited — shop light, posters, food stalls — not a cold white mega-city. The look guide already warned against that.

### 5.2 The arcade and VR shooter: Sightline

Call the in-universe game **Sightline**. Original name. It nods to readable shot paths and to the way *Mirror’s Edge* teaches you to see a route, without copying GGO’s trademarks.

**Entry points**

- **Pixel Arcade, Cafe Row.** Cabinets for short, third-person matches. This should be the first thing we ship. You sit down, you play five minutes, you stand up on Front St. Friends can watch the screen.
- **Harbor State Rec Center or Maker Lab VR pods.** Longer “Jam” sessions and story dives. Bookable, like a campus resource, so it has a social and timetable cost.
- **Apartment or dorm rig.** A late-night solo or party queue. The real clock still runs. If you chase one more match, you can miss the 23:45 bus.

**How it looks.** Snap the palette on entry. Real Harbor End is daylight brick, warm windows, coral rails, a blue sky. Sightline maps are sci-fi ruins and clean arenas under a different sky (a red or copper sun is a good GGO-inspired cue, not a copy of a specific place). Player kits can be loud: pink, coral, gold, white trim. Wear and decals are fine. Gloom is not. Think “fun wasteland tournament,” not “war crime.”

**How it plays.** Third-person, because that is already how Jules moves. Start with the same vaults, slides, and sprint the town uses, so the shooter feels like the same body in a different world. Aim for a readable, sport-like gunfight:

- A visible **shot path** when someone is nearly ready to fire (our version of the idea behind Bullet Line, not a copy of a rule I could not confirm in the book).
- A **pulsing aim ring** that shrinks when you are calm and planted, and blows up when you sprint or panic (our version of the idea behind Bullet Circle).
- Short time-to-kill, clear feedback, and no invisible sniper cheese in the first maps.

**Match types, first to later**

1. Team skirmish (quick arcade default).
2. Control points on a small ruin or warehouse map.
3. “Node rush”: one team defends a sandbox data node, the other hacks it with an in-game minigame. This is the hacker hook. It is fictional, always.
4. Ranked duels on a tiny range.
5. **Jam**: a team battle royale (two to six friends), dropped onto a bigger mixed map, with a shrinking field only after the basic modes are fun. Saturday event, not the everyday playlist.

**Loadouts.** A small, readable set: close, mid, long, plus a melee option. Color-coded rarity is fine. Optical-looking sci-fi guns and chunkier “real” guns can both exist, as long as we invent our own names and shapes. Do not ship a wire gun in v1; *Fatal Bullet* itself marked that kind of tool as an exception. If traversal needs a boost later, a short dash or a parkour pickup is enough.

**What carries back to the real world.** This is the *Code Lyoko* / Alternative GGO / *Ready Player One* joint, kept light:

- Credits and cosmetics for the arcade and for Jules’s real closet (a jacket stripe, a pin, a board graphic).
- Club standing and a wall of names at Pixel Arcade.
- Rival and friend flags: people you meet in Sightline should be people you can bump into on campus or in Northshore.
- Story intel that only ever applies to HarborNet and other made-up systems.
- Time cost. The town clock does not pause for a “full dive” unless a designed story beat says so. Missed class, missed work, and a missed last bus are the real stakes.
- No permadeath. No “your real body is in danger if you lose.” A lost Jam is pride, credits, and maybe a story tease, not a hospital scene.

**Hacker theme, kept sandbox-only.** Sightline is a popular campus game that also happens to be a good cover for the campaign. A “node” on a map can stand in for a fictional system. A tournament sponsor can be a fictional campus or city network. A story dive can be “we have to get into this match instance to see who is cheating the bracket,” not a real intrusion. If one friend stays at the pod while another dives, that is our Jeremy-and-the-scanners beat.

### 5.3 Core loops

**Real-world loop (the main game).** Wake up in Harbor End. Go to class, a club, a shift, or a skate line. Talk to people who have their own days. Maybe take the ferry when the city is open. Be back, or not, for the last bus. Festivals, rooftop hangs, and part-time jobs should be dates and places on this loop, not menus that pause the town.

**Sightline loop (the mode).** Feel the itch or get invited. Walk to a cabinet, a pod, or your rig. Play a short match or a Jam. Collect a reward and a social hook. Step back into the same street, same time of day, a little richer or a little late.

**The joint loop.** A campus club or a story beat sends you into Sightline. What you do there changes a person, a ranking, or a sandbox plot flag, which then changes tomorrow in the real town. Then the town sends you back. If the shooter ever starts to feel more important than class, clubs, and the street, we have slipped into *Ready Player One*’s trap and need to add more real-world reasons to stay logged out.

### 5.4 Top 10 build order, ranked by fun per effort

Higher on the list is more fun for the work involved. This is a production list, not a promise that all ten exist in the current slice.

1. **Make Pixel Arcade actually playable.** One cabinet, one small map, one short team skirmish. The location already exists on Cafe Row. This is the fastest way to feel the split.
2. **Snap the look on entry and exit.** A short sit-down, a different sky and palette, then back to Front St. The cut is half the fantasy.
3. **Add the readable gun language.** A visible shot path and a pulsing aim ring. This is what makes the mode “GGO-like” instead of a generic COD clone, and it stays fair in third person.
4. **Show Northshore from the pier.** A skyline across the water, lit at night, visible from Ferry Landing and maybe from College Hill. Almost no new walkable space, huge sense of a bigger world.
5. **Let rewards walk back into town.** Arcade credits, a name board, one jacket or board cosmetic, a rival who appears on the street the next day.
6. **Put VR pods on campus.** Rec Center or Maker Lab, with a bookable longer Jam. Same shooter, bigger social hook, a reason to cross College Hill.
7. **Add a node-rush mode.** One fictional “hack the node” objective, sandbox only. This ties the shooter to the hacker story without building a new city.
8. **Make the ferry a real commute and open the Northshore waterfront slice.** One arrival hall, one market street, one plaza. Zomboid’s lesson: a second place should feel distinct, not like Harbor End with taller boxes.
9. **Open a downtown parkour district.** Towers, plazas, coral and gold lines, day and night. This is the *Mirror’s Edge* half of the real world, and it should arrive only when the waterfront already has things to do.
10. **Hold a Saturday Jam season.** Team battle royale, a changing map rule (a shrinking field is fine once basics work), posters in town, a weekend crowd at the arcade. This is our Squad Jam: a date, not a default playlist.

---

## What could not be verified

- The exact Bullet Line and Bullet Circle rules, heartbeat hooks, and related numbers, from a page of the Yen Press novels or from an official *Fatal Bullet* manual. I did not open those pages in this pass.
- Whether *Fatal Bullet*’s defensive “Bullet Line” assist is officially identical to the novels’ system. Secondary summaries say it is present; I did not confirm it on a primary page.
- Official Indie Stone kilometer distances, road names as a complete gazetteer, or a first-party write-up of March Ridge in the blog posts I opened.
- Any official announcement that our game, or Gamer Grok’s current Godot build, already contains a shooter mode. This note proposes one.
- Specific “rooftop lunch” or “campus festival” scenes attached to a title I did not check. Those remain general school-story habits, not cited examples.
- The Crunchyroll feature “Logging Into the Fascinating Post-Apocalyptic Setting of Gun Gale Online” (2 May 2018). Search results pointed to it, but the page did not return usable text when I opened it, so I did not rely on it.
- The official US *Sword Art Online* Phantom Bullet intro page, which also failed to return usable text in this pass. I used Yen Press and the *Anime News Network* review instead.
- Page-level citations from the novels themselves (I used publisher pages and reviews, not the books).
- *Ready Player One*’s “Ludus” school planet and sector travel times. Those details appear in some guides; I did not confirm them from a page of Cline’s novel in this pass, so they are not used above.
- Any claim of official news about later *Code Lyoko* sequels beyond what encyclopedic pages already note. I did not build the proposal on that.

---

## Works Cited

*Air Gear*. Wikipedia, en.wikipedia.org/wiki/Air_Gear. Accessed 4 Dec. 2026.

Ashby, Emily. “Code Lyoko.” *Common Sense Media*, 26 July 2006, www.commonsensemedia.org/tv-reviews/code-lyoko. Accessed 4 Dec. 2026.

Bandai Namco Entertainment. “SWORD ART ONLINE: FATAL BULLET.” Official European site, en.bandainamcoent.eu/sword-art-online/sword-art-online-fatal-bullet. Accessed 4 Dec. 2026.

---. “Sword Art Online: Fatal Bullet.” Official US site, www.bandainamcoent.com/games/sword-art-online-fatal-bullet. Accessed 4 Dec. 2026.

*Blue Period (manga)*. Wikipedia, en.wikipedia.org/wiki/Blue_Period_(manga). Accessed 4 Dec. 2026.

*Code Lyoko*. Wikipedia, en.wikipedia.org/wiki/Code_Lyoko. Accessed 4 Dec. 2026.

*Golden Time (novel series)*. Wikipedia, en.wikipedia.org/wiki/Golden_Time_(novel_series). Accessed 4 Dec. 2026.

*Grand Blue Dreaming*. Wikipedia, en.wikipedia.org/wiki/Grand_Blue_Dreaming. Accessed 4 Dec. 2026.

*Honey and Clover*. Wikipedia, en.wikipedia.org/wiki/Honey_and_Clover. Accessed 4 Dec. 2026.

The Indie Stone. “42.20: The Big Glow Up.” *Project Zomboid*, July 2026, projectzomboid.com/blog/news/2026/07/42-20-the-big-glow-up/. Accessed 4 Dec. 2026.

---. “Project Zomboid - Build 41 - Released!” *Project Zomboid*, Dec. 2021, projectzomboid.com/blog/news/2021/12/project-zomboid-build-41-released/. Accessed 4 Dec. 2026.

---. “Welcome to West Point.” *Project Zomboid*, 12 June 2013, projectzomboid.com/blog/news/2013/06/welcome-to-west-point/. Accessed 4 Dec. 2026.

Kawahara, Reki. *Sword Art Online 5: Phantom Bullet*. Official product page, Yen Press, yenpress.com/titles/9780316560900-sword-art-online-5-phantom-bullet-light-novel. Accessed 4 Dec. 2026.

---. *Sword Art Online 9: Alicization Beginning*. Official product page, Yen Press, yenpress.com/titles/9781975371272-sword-art-online-9. Accessed 4 Dec. 2026.

Martin, Theron. “Sword Art Online Novel 9 - Review.” *Anime News Network*, 8 Jan. 2017, www.animenewsnetwork.com/review/sword-art-online/novel-9/.110534. Accessed 4 Dec. 2026.

---. “Sword Art Online the Movie: Ordinal Scale - Review.” *Anime News Network*, 10 Mar. 2017, www.animenewsnetwork.com/review/sword-art-online-the-movie/ordinal-scale/.113249. Accessed 4 Dec. 2026.

*Prince of Stride*. Wikipedia, en.wikipedia.org/wiki/Prince_of_Stride:_Alternative. Accessed 4 Dec. 2026.

*Ready Player One*. Wikipedia, en.wikipedia.org/wiki/Ready_Player_One. Accessed 4 Dec. 2026.

Romano, Sal. “Sword Art Online: Fatal Bullet details Ultimate Fiber Gun, enemy players, and Yuuki, Strea, Llen, and Pitohui.” *Gematsu*, 19 Oct. 2017, www.gematsu.com/2017/10/sword-art-online-fatal-bullet-details-ultimate-fiber-gun-enemy-players-yuuki-strea-llen-pitohui. Accessed 4 Dec. 2026.

Sigsawa, Keiichi. *Sword Art Online Alternative Gun Gale Online, Vol. 1 (light novel): Squad Jam*. Official product page, Yen Press, yenpress.com/titles/9781975327521-sword-art-online-alternative-gun-gale-online-vol-1-light-novel. Accessed 4 Dec. 2026.

Silverman, Rebecca. “Sword Art Online Novel 5 - Review.” *Anime News Network*, 14 Oct. 2015, www.animenewsnetwork.com/review/sword-art-online/novel-5/.93231. Accessed 4 Dec. 2026.

*SK8 the Infinity*. Wikipedia, en.wikipedia.org/wiki/SK8_the_Infinity. Accessed 4 Dec. 2026.

*Sword Art Online Alternative Gun Gale Online 2 Official Website*. gungale-onlineusa.com. Accessed 4 Dec. 2026.

*Weak Hero*. Wikipedia, en.wikipedia.org/wiki/Weak_Hero. Accessed 4 Dec. 2026.

*Wind Breaker (manga)*. Wikipedia, en.wikipedia.org/wiki/Wind_Breaker_(manga). Accessed 4 Dec. 2026.

*Wind Breaker (manhwa)*. Wikipedia, en.wikipedia.org/wiki/Wind_Breaker_(manhwa). Accessed 4 Dec. 2026.
