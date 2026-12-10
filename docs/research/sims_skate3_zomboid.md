# The Sims, Skate 3, and Project Zomboid: research for the first zone

**Research only.** This note does not change the game. It is a source-backed look at three games Issac named on 4 December 2026, after watching the first-zone tour and saying the color palette already felt right. The aim is to decide what is worth borrowing for the laundromat block in the Godot 4.7.2 slice at `godot_slice/`, without breaking rules already in the design doc.

Access date for all online sources: 4 December 2026. Citations use MLA 9. Design documents in `docs/designs/` were not edited.

## How this was researched

Claims below come from official manuals and press, developer talks and diaries, and contemporary interviews or reviews that were opened and read, not from search snippets alone. Community wikis are used only when they report a current game fact and the official page was also checked, or when the gap is flagged in “What could not be verified.”

This file goes deeper on these three games than the existing design doc. It does not replace that doc. The design doc already takes from The Sims 2 console’s direct control, from Project Zomboid’s enterable town and pre-outbreak map personality, and it already rejects Zomboid’s outbreak and time-skip-as-the-point. Those rules still stand:

- Townspeople never follow or seek Jules.
- Punch-up morality: Jules does not punch down.
- Tools and labs stay sandbox-only. No real exploit content.
- The tone stays fun, not gloomy.
- Issac already rejected Zomboid’s fast-forward. He wants its living town.

## What we already have on the block

The current slice is a short, colorful street: a coin laundry, a cafe, Jules’s apartment over the laundry (bedroom, bathroom, kitchenette, living room), a jammed landing with a couch, a bus stop whose last bus leaves at 23:45, and a handful of people on daily routines (Mara plus placeholder neighbors). Jules is already run in third person with a spring-arm camera, sits on furniture, talks through a short menu, and can save. Interiors exist but are still blocky. People already walk a schedule; they do not yet really *use* the furniture in the room they are standing in.

Borrow ideas are ranked later by fun-per-effort in Godot, mapped to this block.

---

## 1. The Sims

Especially *The Sims 2*, including the 2005 console editions’ direct-control third person, plus *The Sims* (2000), *The Sims 3*, and *The Sims 4* where they add something useful.

### Needs, motives, and object advertisements

In *The Sims*, everyday life is a set of decaying needs that objects offer to refill. Will Wright and Kenneth Forbus, writing in 2001 about the first game’s object system, put it plainly: every object behavior has “a set of advertisements that describe its properties in terms of what need(s) of a Sim it will satisfy,” and Sims who are not under direct player control “choose what to do by selecting, from all of the possible behaviors in all of the objects, the behavior that maximizes their current happiness” (Forbus and Wright 2). The objects do the advertising. The people score those ads.

Matt Brown, who was technical director and designer on *The Sims 2* and creative director on *The Sims 3*, later walked through the same idea at GDC. Motives such as hunger, bladder, and energy “are basically values from 0 to 100. They decay over time, and you can fill them back up by performing actions on those objects.” Interactions “advertise to the Sims telling them which motives will be satisfied and how by how much.” A toilet might offer use, flush, clean, or repair; a fridge might offer a snack or a cooked meal; a bed might offer a nap. The Sim scores those options by distance, personality, relationships, and current motives, then “choose[s] randomly from the best interactions, not choose the best one,” because the team wanted Sims to be “suboptimal” and “make mistakes.” Brown’s joke for the whole system is “Sims are really just hamsters with jobs” (Brown, “Emergent Storytelling,” 5:02–7:03).

The official *Sims 2 Double Deluxe* manual lists the eight needs the player actually sees: Hunger, Energy, Bladder, Hygiene, Comfort, Fun, Social, and Environment. If Energy, Bladder, or Hunger hit the bottom, the Sim goes into “Needs Failure”; extreme Hunger failure can kill them (*The Sims 2 Double Deluxe* 27–28). Comfort comes from furniture you can “kick back” on; Fun depends on personality; Social is chats and visits; Environment rewards a clean room with “nice objects” (27–28). A Free Will option lets household Sims “make autonomous decisions,” or turns that off so “you control every moment of their lives” (58).

A 2004 Maxis designer diary, written as a fly-on-the-wall meeting about a toilet, shows how seriously the *Sims 2* team treated each object. They asked why the object existed (the bladder motive), what the Sim did with it, who got shooed out of the room, and how the interaction should hook into “reactions, autonomous interaction choice, motive decay, and motive satisfaction from other objects” (LeTourneau et al.). Playful Sims were given extra uses of ordinary furniture (jumping on the couch) so personality showed up in everyday rooms, not only in special items.

**For our block:** do not replace Mara’s schedule with a free-roaming hunger meter. Schedules are the no-stalking guardrail. What is worth taking is the *advertisement* idea in a smaller form: while Mara is already on a cafe shift, the pastry case, the stools, and the coffee machine can advertise “wipe the counter,” “pour a cup,” “chat with a regular.” Jules can have a few light, readable needs (hungry, tired, social) that furniture on the block already knows how to answer. The objects invite. Nobody hunts the player.

### Autonomy, routines, and a neighborhood that keeps living

Brown grounds the AI in a loose reading of Maslow: people (and players) understand “first things first,” so a Sim who needs the toilet before they can focus on painting is easy to read (Brown 3:00–6:00). The team also designed Sims to be imperfect on purpose, so players want to help them.

*The Sims 2* still played one house at a time. *The Sims 3* opened the town. EA’s 2 June 2009 launch release has Executive Producer Ben Bell saying players can, “for the first time ever, … explore a seamless, open neighborhood and give [their] Sims real personality traits” (Electronic Arts, “EA’s Highly Anticipated Launch”). Brown later explained the cost of that change. A Sim’s own lot used to exist “in isolation”; outside it, life was “pretty much frozen.” A continuous world meant they “couldn’t simulate 100 or 200 Sims,” so they built **story progression**: off-screen Sims run “a really chunky simulation that progresses their lives as you play,” scoring possible life events (a job, a promotion, a child, a marriage) and picking the one that makes sense, so the grandparents you visit later are actually grandparents (Brown 37:00–42:10). A second system he calls **inverse autonomy** fills public places with the *right* people: “when a player visits a public space like a restaurant or a gym, other Sims just happen to be there,” scored for “narrative appropriateness,” so a friend who is a professional athlete might credibly be at the gym (42:10–43:00).

*The Sims 2* also added **Wants and Fears** as “a lightweight adaptive goal mechanism” rather than assigned quests. After something happens, a Sim can want a follow-up. How strongly they want it depends on mood, personality, skills, and relationships (Brown 25:00). That is a good pattern for Harbor State: after the couch choice or a lunch with Mara, offer a short, optional want, not a forced mission.

Brown also describes “yes, and” design (accept what the player just did, then add to it) and the “snowflake con”: many players remember “the first time their stove caught fire” as a unique personal story, even though it is a common outcome (9:00–14:00). Simlish stays vague so the game does not contradict the story the player is already telling (14:01).

**For our block:** we already have daytime schedules and a Day-1 Moving Day override for Mara. The next step is not a huge off-screen life sim. It is making the cafe and laundry feel “inverse autonomous”: the people you expect at 12:30 lunch or 23:44 at the bus stop are actually there, doing something that fits, and still not walking over to Jules unless he starts the conversation.

### Build/buy, interiors, and cutaway walls

*The Sims* is as much a dollhouse as a life sim. The official *Sims 2* manual documents four wall-and-roof display modes used while you live in and build a house:

- **Walls Down:** “Lowers all walls on the selected level, showing only short stub walls to indicate layout.”
- **Walls Cutaway:** “All walls, windows, and doors between you and the exterior walls of the house drop away.”
- **Walls Up:** “Displays all walls at all times.”
- **Roof On:** walls up, roof visible.

Players cycle these with the H and U keys (*The Sims 2 Double Deluxe* 18). Buy Mode sorts furniture by function (Comfort, Surfaces, Decorative, Plumbing, Appliances, and so on), which is the same idea as object advertisements: a chair is for comfort, a sink is for hygiene (official catalog language, 42–47 range).

Lucy Bradshaw and Tim LeTourneau, writing a 2004 neighborhood diary, say the *Sims 2* neighborhood had to feel “inviting” and “teeming with life”: boats, rainbows, birds, school buses, and cars, plus community lots (markets, boutiques, parks) because “a neighborhood gets a lot of its authentic feel from elements other than houses.” Nearby lots visit each other more; you can pick a house up and move it to make two Sims neighbors (Bradshaw and LeTourneau).

Andrew Willmott’s Maxis postmortem “Shipping Sims 2” is useful for art and UI, not for a formal lighting paper. He notes that art “produced original lighting design,” that two people tuned the lighting “via script,” and that the look used “artificial contrast boosters, [with] emphasis on gradients.” The UI was a tight loop between engineering, art, and design, including “Pie menus.” The team even tried to replace the plumbob, then “sexed it up” and put it back because it had become a marketing symbol (Willmott).

**For our block:** a full Build/Buy mode is not a first-zone job. A *cutaway or walls-down view when Jules is inside the apartment, the laundry, or the cafe* is the high-value take. The rooms are small; solid walls currently hide the life inside. Let the front wall drop or clip so you can read the space the way a Sims player reads a house, then put the walls back when you go outside. Furnish by function, not only by shape: the couch, the radio, the washers, and the cafe stools should look like they do a job.

### Camera and UI feel (PC and console)

The PC *Sims 2* camera is a dollhouse camera: zoom, rotate, edge-scroll, and right-drag to move, plus a button to center on a spot in the neighborhood (*The Sims 2 Double Deluxe* 7). That is not how Jules is already played.

The 2005 PlayStation 2, Xbox, and GameCube editions are the closer match. EA told the press the console versions would let players “take direct control of their sim without having to use their cursor” (Thorsen, quoting EA, 5 May 2005). Victor B. Andersen, who moved from the PC *Sims 2* team to the console team, later wrote that he “helped prototype a system which gave users direct joystick control of sims for navigation, with proximity and direction determining which objects the user could interact with” (Andersen). You walk the Sim, walk up to a thing, and press a button. That is already the verb of our slice (walk up, press E). Keep it. Do not add a point-and-click cursor as the default campus verb.

The official PC manual also documents in-game video capture and camera snapshots, so “record a little moment” is a Sims idea as well as a Skate idea (*The Sims 2 Double Deluxe* 12, 18).

UI feel, from the sources above: needs are readable at a glance; objects offer a short list of obvious actions; the picture of the neighborhood is warm, busy, and inviting; a simple marker (the plumbob) tells you who you are steering. Our HUD already has a clock, money, and a short hint line. A couple of clear need icons and a short, obvious action list on a washer or a fridge would be more “Sims” than a denser RPG menu.

### Art direction and a lived-in neighborhood

Willmott’s notes point to a lit, contrasty, gradient-rich interior look, with a huge amount of animation and sound (including thousands of ambient and voice samples) doing quiet work (Willmott). Bradshaw and LeTourneau wanted the neighborhood itself, not only the lots, to feel inhabited. Brown’s later systems (story progression, inverse autonomy) exist so the town still makes sense when you walk across it.

*The Sims 4* added concurrent behaviors (eat, watch TV, and chat at once). That is documented in a GDC talk by Peter Ingebretson and Max Rebuschatis, but it is a bigger AI job than this zone needs. Mentioned only so we do not pretend people must do one thing at a time forever.

Issac already likes the slice’s color palette. The Sims lesson is not “make it browner or more realistic.” It is “keep the inviting, slightly toy-like clarity, and put more *life* in the rooms.”

---

## 2. Skate 3 (EA Black Box, 2010)

Black Box announced *Skate 3* for North America on 11 May 2010 and worldwide on 14 May 2010, on Xbox 360 and PlayStation 3. Senior Producer Jason DeLong called it “the most connected, accessible and social skateboarding experience yet,” built around a team, a new city, and tools for parks, videos, and photos (Electronic Arts, “Team up and Throw Down”). EA’s game page still frames it as “Team Up. Throw Down,” with Skate.School, Port Carverton, Hall of Meat, and team challenges (Electronic Arts, “SKATE 3”).

### Flick-It controls

The control idea started in the first *Skate* (2007). A contemporary GameSpot hands-on describes it without using the later product name: the left stick “controls the body and direction of the skater,” the right stick “is used to control the skateboard, and thus the lion’s share of the tricks.” An ollie is “pushing down on the right stick and then quickly up”; a nollie is the reverse; the triggers are board grabs; face buttons push off (brianek). The whole trick language is a *physical flick*, not a button combo list like a Tony Hawk game.

EA later branded that scheme in official material. A 12 May 2008 EA announcement for *Skate It* on Wii and DS sold “the popular FlickIt controls” (Electronic Arts, “Gamers Skate Back into Action”). The current official *Skate 3* page still mentions a “Flickit trick analyzer” in Skate.School (Electronic Arts, “SKATE 3”). *Skate 3* kept the same stick language and added tricks such as darkslides and underflips, plus Coach Frank in Skate.School (Electronic Arts, “Team up and Throw Down”).

GameSpot’s review of *Skate 3* is honest about the cost: even with on-screen guidance for the right stick, “the controls—which also incorporate numerous button presses—lack the necessary precision” for some copy-cat challenges, which is why those S.K.A.T.E. challenges were dropped from single-player (Calvert). The lesson is not “copy Flick-It onto Jules.” The lesson is *motion should feel physical and readable*, and the game should teach the few moves that matter (we already have walk, run, sit, punch-up, board a bus).

### Camera

Issac’s brief called the *Skate 3* camera a “low fisheye-ish follow cam.” Here is what the sources I could actually read support, and what they do not.

IGN’s German review of the Xbox 360 version says *Skate 3* added **two camera perspectives**. The close-up view “erinnert stark an die Vorgänger”: you see tricks from very close range, but “verliert aber schnell die Übersicht.” The second position is farther back and “zeigt euch dadurch mehr von der Umgebung,” which makes it easier to pick out objects (Bleich). A 2010 preview likewise mentions “optional High and Low camera angles” (McGehee). I did not find an official Black Box or EA document that calls this camera a fisheye lens. “Fisheye-ish” is a fair player description of the low, close, slightly wide follow cam, but it is not a term I can pin on the developers from the pages I opened. Flagged below.

**For our block:** a second camera is cheap in Godot and would be felt immediately. Keep the current spring-arm as a higher “see the street” cam, and add a lower, closer follow cam for running the block, boarding the bus, and the couch wrestle, with an easy toggle. Do not force a distorted lens unless we test it and like it.

### Physics feel, spots, and lines

The first *Skate* sold itself as “purely physics based.” A grind is not a magnetized rail: you need the right approach angle and enough speed, and every rail height feels a little different (brianek). *Skate 3* did not “reinvent the wheels,” but it did add tricks and made challenges completable at two levels, “own” and “kill,” so a hard line is not a brick wall (Calvert).

Port Carverton was designed as a “skater’s paradise.” Official language is “unique districts, plazas, skateparks and endless lines” (Electronic Arts, “Team up and Throw Down”; Electronic Arts, “SKATE 3”). GameSpot’s February 2010 hands-on, quoting DeLong, says the city “draws inspiration from famous skate spots from all over the world then drops them into one great big hodgepodge of benches, ledges, and impossibly inviting urban architecture,” with cheeky real-world echoes (Second and Navy evoking San Francisco’s Third and Army; Aletown evoking Vancouver’s Yaletown). Unlike *Skate 2*’s hostile, clipped-off San Vanelona, Port Carverton “feels like it wants to reach out and give you a big ol’ hug”: no capped rails, no guards knocking you off a ledge, and “the sun never seems to stop shining.” Security guards even “go out of their way to point you toward cool spots” (McInnis). Calvert’s review lists a university campus, docks, memorial gardens, downtown, a residential neighborhood, and multiple skate parks in “the large and nicely detailed city.” I did not independently confirm a sometimes-repeated claim that the city is three separately loaded maps; official and review sources I read treat it as one inviting city with distinct districts.

**For our block:** design *lines*, not just rooms. The laundry ramp, the cafe steps, the landing, the railing, the crosswalk, and the bus stop should feel good to run as a path, the way a Skate spot is a path through architecture. The street should stay sunny and welcoming, which already matches Issac’s palette comment and DeLong’s “sun never seems to stop shining.”

### Hall of Meat, editors, and the social / team vibe

Hall of Meat is official, not a side meme. EA: “Hall of Meat is back and gnarlier than ever,” with “all-new total body control bails” (Electronic Arts, “SKATE 3”). Calvert describes “hall of meat” challenges in which “you deliberately break bones.” A Game Informer diary (13 April 2010) says the mode was given more structured setups (a billboard, a dumpster) and also mentions meaner gags such as kicking a pedestrian; that last part is the wrong moral tone for Harbor State and should not be borrowed (Cork).

The **replay and photo tools** start in the first *Skate*: a work-in-progress replay could rewind 30 to 60 seconds and review the action from several cameras, then upload a clip (brianek). *Skate 3* made photos and short movies part of career progress: other players viewing and rating your content earns board sales; photos from challenges can become in-game magazine covers, fliers, or billboards (McInnis; Calvert). You can also place a photographer without opening the full editor (McInnis).

The **Skate.Park editor** is in EA’s own announcement: create “your own dream plaza or mega-ramp park from scratch or use the Object Dropper to alter the landscape of Port Carverton” (Electronic Arts, “Team up and Throw Down”). Producer Chris “Cuz” Parry told Co-Optimus it was still unfinished at a November community-day alpha and later became a huge part of the finished game (Love). Calvert calls the tools “surprisingly easy to work with” and notes you can drop objects into the city itself, then share parks the same way you share photos.

The **social / team** framing is the career of *Skate 3*. DeLong: the franchise always tried to capture “the feeling of just hanging out and sessioning with your friends” (Electronic Arts, “Team up and Throw Down”). Parry said the story beat was “you’ve become a legend, now start your own company,” and a company is really a team; co-op exists for players who did not pick the game up to be “super competitive” (Love). Photo challenges with friends, a team feed, and “own the spot” challenges are the soft social layer (McInnis; Calvert).

**For our block:** do not build a park editor this round. Do not build a Hall of Meat that hurts bystanders. Do borrow (1) a short replay or snapshot of a good run, a bus ride, or the couch wrestle, (2) physical comedy that is aimed at the situation (the stuck couch, a missed bus scramble), and (3) the feeling that the block is a place you *session* with regulars, not a mission list you unlock in a menu. Calvert’s criticism of *Skate 3* is relevant here: if every challenge is picked from the pause menu, you lose the reason to skate (or walk) between spots. Our lunch, last bus, and railing beat should stay things you *go to*.

### Color and art direction

I did not find a formal art-direction postmortem for *Skate 3*. What is on the record is the intended mood: a bright, welcoming “skater’s paradise” where “the sun never seems to stop shining” (McInnis, quoting DeLong). Official screenshots and key art are saturated, outdoor, and graphic-heavy (stickers, plaza paint, team logos) rather than grim (Electronic Arts, “SKATE 3”). That is aligned with the palette Issac already likes. Keep the block colorful. Use graphics the way Zomboid uses local brands: a cafe chalkboard, a laundry banner, a bus-stop ad, not a grey “realistic” pass.

---

## 3. Project Zomboid (The Indie Stone)

Issac’s touchstone is the *pre-outbreak* town: a place you can actually walk into, full of ordinary rooms, that feels like it existed before the story starts. The outbreak, the gloom, and the time-skip tools are out of scope. The design doc already says this. What follows is a tighter look at how the town is built, plus a verified status of human NPCs as of 4 December 2026.

### Town and world design

The Indie Stone chose a designed map over a random one so “Muldraugh (and the surrounding areas as we expand) needs to feel like a real place, not just a collection of buildings sprayed into a world” (The Indie Stone, “Happy New Year”). In that 31 December 2012 post, map/world-building voice “Mash” (Marina) argues that invented local brands (Spiffo’s, Pizza Whirled, Zippee Market, Citr-8) and messy advertising make a town feel inhabited: “running to a local Zippee Market, rather than a generic corner store, … add[s] flavour to the game without the player really noticing.”

Towns are not interchangeable loot boxes. In a 12 June 2013 post, the team says in-game Muldraugh is “in the spirit of its real-world equivalent. Small, rural, lacking in major amenities … A good place to start but, ultimately, not the most exciting place on the planet.” They did this on purpose: if every town felt like the dense demo map, there would be “never any good reason to leave.” West Point, on the river, is “significantly smaller” but “much more stereotypically American” in its grid, “much more densely packed,” and “self-contained,” with a school, a church, a cemetery, and farmland, and they planned to make it “a little more desirable” so it feels distinct (The Indie Stone, “Welcome to West Point”). In-game Muldraugh was already “over eight times the size of the demo map” in that post.

Louisville arrives as “the gargantuan Louisville” in the official Build 41 stable release, along with curved roads, more decoration, and “new buildings” across the map (The Indie Stone, “Project Zomboid - Build 41 - Released!”).

Build 42, which reached the public Stable branch as version 42.20 on 29 July 2026, is explicit about the same philosophy at a larger scale: “new and reworked areas that feel more lived-in, more natural, and more believable as places that existed long before everything went wrong.” Riverside, West Point, Rosewood, Fallas Lake, Muldraugh, Ekron, and Dixie got a “glowup” in which “all buildings and houses are now unique,” landscaping is consistent, and “each town has been given its own idiosyncratic style,” totaling “1,400 unique buildings, and 20,000 new tiles.” The same pass is planned next for remaining towns “and then to our city of Louisville.” New towns in the B42 expansion include Ekron, Irvington, and Brandenburg; the map’s surface area “has doubled,” and the edges pick up randomized wilderness (The Indie Stone, “Features Overview: Build 42.20”; The Indie Stone, “PROJECT ZOMBOID BUILD 42.20 RELEASED!”).

Chris “Lemmy” Simpson’s 2012 “The Coding of the Living Dead” post explains the technical reason the world feels continuous: map streaming, “a lack of any loading screens when walking around the map,” so you are never made aware of being in “the top left corner” of a chunk. Off-screen life was already a problem they were designing for: only a tiny fraction of a future map would be in memory, so they sketched a “meta-game” of virtual survivor groups moving between buildings according to statistics (Simpson). That is the ancestor of the off-screen townspeople idea already in our design doc. We want the *continuity and the meta layer*, not the survivor-horde fiction.

### Enterable buildings, containers, and lived-in interiors

A Zomboid building is not a facade. Official B41 release notes highlight “loot in the containers you would expect from real life – and not in a jumble,” placeable 3D item models, working washing machines and driers, 3D store mannequins, and “randomized environmental storytelling elements” (death scenes, prayer meetings, a wedding, a crashed car). Clothing and inventories are situational: “cop zeds in [the] police station, … Chef zeds in restaurant kitchens” (The Indie Stone, “Build 41”). Build 42 goes further: “The states of interior doors and lights are now randomized,” and “some houses you find may already be looted and trashed by others.” Items can be placed “at any position within a tile via a 3D placement system.” New lore shows up as “readable flyers and newspapers, book titles, vehicle liveries, TV and radio stations, annotated maps, random world stories, and hundreds of new decorative items” (The Indie Stone, “Features Overview: Build 42.20”).

**For our block:** every room Jules can enter should reward poking around, in a *fun*, pre-outbreak way. The washer has a forgotten sock and a flyer. The cafe pastry case has today’s specials. Jules’s desk has a course packet and a sticky note. Theo’s landing has a package that does not belong to Jules. Doors and lamps can be in slightly different states. Nothing here is a gun closet or a panic room.

### Day and night, power and water, lighting and art

Build 42’s lighting overhaul is the best official description of how the game wants interiors to feel. Light “bounce[s] off walls and leak[s] through windows, doors and other spaces more realistically,” with “a complete lighting pass that has been made to reflect 1990’s era-bulbs, with streetlights and exterior lighting especially looking better than ever before. Nights are darker, blacker, and more beautiful now” (The Indie Stone, “Features Overview: Build 42.20”). Build 41 had already shipped a “Sims-style cutaway vision system” and a full soundscape overhaul (The Indie Stone, “Build 41”). That cutaway is the same readability idea as *The Sims 2* walls-cutaway, applied to an isometric survival game.

Day and night, and the eventual shutoff of power and water, are core to the fantasy of “this town used to work.” The community wiki, which at the time of access labelled the current stable version as 42.22.2, still describes electricity and water as working at the start of a game and then shutting off on a sandbox timer. The Water page says taps stop “between 0–30 in-game days,” adjustable in sandbox settings, and that the emergency radio warns for the electrical grid but not for water (PZwiki, “Water”; PZwiki, “Electricity”). **Caveat:** the Electricity article on the same site still says it was “last updated for an older version (41.78.19)” and may be inaccurate. I did not find an official Indie Stone table of *Build 42* default shutoff windows. Treat the 0–30 day figures as wiki-reported, not as a confirmed B42 default.

**For our block:** we already have a clock and a day/night cycle. We do *not* want a grim power-grid collapse. We do want night to mean something visually: warm interior bulbs, light leaking out of the laundry and the cafe onto the sidewalk, a darker street, a neon buzz, the last-bus sign still lit. That is Zomboid’s lighting lesson with Skate’s sunny mood still intact.

### The pre-outbreak feel

B42’s own headline for the map work is the sentence to keep: places that feel “more lived-in, more natural, and more believable as places that existed long before everything went wrong” (The Indie Stone, “Features Overview: Build 42.20”). Brands, unique buildings, flyers, liveries, and rooms that look used are how they get there. Our equivalent is the design doc’s storefront history (the stop still called the community college; “get off where the old video store used to be”) plus ordinary mess: a cork board, a newspaper box, a radio left on, a couch stuck on a landing.

### Human NPCs: verified status as of 4 December 2026

This was checked against official Indie Stone posts, not guesswork.

- In “2022 and Beyond” (12 January 2022), the studio said human NPCs had “long been the most requested feature that is still outstanding.” They put a dedicated team on NPC work, but “NPCs will still, technically, be build 43.” Build 42 was planned as a concurrent “balancing and content patch while NPC team’s work is underway.” They already had a large pile of NPC systems (jobs, personality, procedural story events, combat, group behavior, driving) that were “not 100% complete” and needed to be moved into the current game “in stages” over “perhaps 2 or 3 builds.” They explicitly did not promise a date, and said they would not ship the feature “uncooked” (The Indie Stone, “2022 and Beyond”).
- “The Zuckerverse” (March 2022) narrowed the first NPC build: not a separate story mode, but “a wide, but perhaps shallower, NPC release” in the sandbox, aiming for a way for NPCs to join your group, help with crafting, cooking, building, and hauling, plus combat support and NPC threats. This was still “largely in the planning phase,” with the caveat that goals might be reined in (The Indie Stone, “The Zuckerverse”).
- The studio’s “Upcoming Features: B42” page, still public on 4 December 2026, continues to list “NPCs in B43 and beyond” as a goal of the Build 42 work, not as a feature of Build 42 itself (The Indie Stone, “Upcoming Features: B42”).
- Build 42.20 shipped to the public Stable branch on 29 July 2026 with animals and animal husbandry, map work, lighting, and crafting. The official features overview and the release post do not list human survivor NPCs. The “Going Forward” section of the release post describes hotfixes, mapping/animation tools for modders, and “a Build 42 Support Update” through “the rest of 2026,” plus “future major builds,” with no announcement that Build 43 had started its public release (The Indie Stone, “PROJECT ZOMBOID BUILD 42.20 RELEASED!”; “Features Overview: Build 42.20”).
- Later official news on the same blog, as read on 4 December 2026, is still in the Build 42 support line: 42.21 Stable (28 September 2026), “Moving on Up: 42.22 Pre-Release” (27 October 2026) which states that the default Stable branch was then 42.21, and “42.23.0 Pre-Release” (30 November 2026). None of those headlines is a Build 43 or human-NPC release (The Indie Stone, “News”).
- On the official forums, QA poster MadDan announced “42.22.2 STABLE Released” on 9 November 2026, with ladders, crowbar forced entry, and a long fix list, still under the Build 42 updates, with no human NPC feature (MadDan). PZwiki’s Water and Electricity pages, accessed the same day, also identify “the current stable version” as 42.22.2. I could not load `projectzomboid.com/version_announce/` (Cloudflare challenge), so I am not treating that URL as confirmed. As of 4 December 2026, the public news index still listed 42.23.0 as a pre-release.

**Conclusion, stated carefully:** as of 4 December 2026, human NPCs are still a Build 43-and-beyond project. They are not in the Build 42 stable game. The studio has not, in the official posts I read, published a Build 43 release date or a final first-build feature list. Animals in Build 42 are not a substitute for townspeople. For Harbor State, that means we should keep looking at Zomboid’s *town and interiors*, not wait on Zomboid to teach us how human schedules work in a shipped build. Our own schedule-and-spot system is already the living-town piece Issac asked for.

---

## 4. What to borrow, ranked by fun-per-effort

Mapped to the current Godot 4.7.2 laundromat block. Effort is “how much work in this slice,” not “how famous the feature is.” Fun is “Issac can feel it in a short walkthrough.” All of these respect no-stalking, punch-up, sandbox-only, and “fun, not gloomy.”

### 1. Make every room look used (high fun, low effort)

**From:** Zomboid’s unique buildings, brands, and “loot in the containers you would expect”; *The Sims* idea that objects have a job; the Zippee Market lesson.

**On our block:** more specific props and paper, not more empty boxes. A named special on the cafe chalkboard. Flyers on the laundry cork board (including the last bus at 23:45). A slightly messy kitchenette. A radio that is actually on. A package on the 3A landing. Storefront history you can see, not only hear in a line. This is the cheapest way to make the tour Issac already liked feel *lived in*.

### 2. A low close camera and a higher “see the street” camera (high fun, low effort)

**From:** *Skate 3*’s close-up versus farther cameras (Bleich; McGehee). Not a claimed official fisheye.

**On our block:** keep the current spring-arm as the higher cam. Add a lower, closer follow for running the ramp, sitting on the landing, and riding the bus. Toggle on a bumpers or a key. Test FOV carefully; do not add a warped lens unless it still looks good and readable.

### 3. People use the furniture in the room they are already in (high fun, medium effort)

**From:** Sims object advertisements (Forbus and Wright; Brown), plus inverse autonomy (Brown).

**On our block:** while an NPC is at a scheduled spot, nearby objects advertise small actions (wipe the counter, sit on a stool, fold a shirt, wait at the stop, drink a coffee). Score those ads by time of day and personality, and pick among the good ones so people look imperfect, not robotic. **Hard rule:** advertisements must never include “go to Jules.” The schedule still owns *where* they are. Ads only change *what they do there*. This is the single best “the town is alive” upgrade that still passes the no-stalking tests.

### 4. Open the obvious containers (high fun, medium effort)

**From:** Zomboid’s “loot in the containers you would expect.”

**On our block:** the fridge, desk drawers, washers, the vending machine, the pastry case, a mailbox, a newspaper box. Contents are flavor and the occasional useful mundane item (quarters, a flyer, leftovers, a note), never apocalypse loot. Randomized door and light states, in a small way, make a second visit feel real.

### 5. Design the block as a line, not only as rooms (high fun, medium effort)

**From:** Port Carverton’s “endless lines” and spots built from stairs, ledges, and inviting architecture (Electronic Arts; McInnis). Calvert’s warning not to let the pause menu replace walking there.

**On our block:** treat the path from apartment to landing to sidewalk to cafe door to bus stop as a line that feels good to run. Slightly tune stairs, the ramp, the railing, curb cuts, and camera so the everyday walk is fun. Keep story beats *in the world* (go to the railing, catch the 23:45), not only in a menu.

### 6. Cutaway walls when you are indoors (high fun, medium effort)

**From:** official *Sims 2* Walls Cutaway / Walls Down (*The Sims 2 Double Deluxe* 18) and Zomboid’s “Sims-style cutaway vision system” (Build 41 release).

**On our block:** when the camera is inside the apartment, the laundry, or the cafe, drop or clip the street-facing wall so you can see Jules and whoever is in the room. Put the wall back outside. Godot can do this with camera-relative hiding, a clip plane, or swapping wall meshes. This makes the interiors Issac just watched much easier to read, especially in a 44-second tour.

### 7. Night lighting that leaks into the street (medium-high fun, medium effort)

**From:** Zomboid B42’s window-leaking light and 1990s bulbs (Features Overview 42.20); *Sims 2* art-driven contrast and gradients (Willmott); Skate’s “sun never seems to stop shining” for the daytime side (McInnis).

**On our block:** keep the bright day palette Issac liked. At night, make interior lamps feel warm and slightly too strong, let them spill onto the sidewalk through laundry and cafe windows, and keep the last-bus sign and a bit of neon readable. No power shutoff, no pitch-black survival night.

### 8. A short replay or snapshot of a good moment (medium fun, medium effort later)

**From:** *Skate* replay and photo tools (brianek; McInnis; Calvert) and *Sims 2* video capture (*The Sims 2 Double Deluxe* 18).

**On our block:** after the couch wrestle, a last-bus ride, or a clean run down the ramp, offer “save a clip” or a snapshot. This can wait until the rooms and cameras are better. Do not build a full park editor or a content-sharing network for the slice.

### Worth doing later, not first

- **Light needs for Jules only** (hungry, tired, social), shown as a few icons, satisfied by the fridge, the bed, the cafe, and hanging out. Keep them gentle. Do not let them become a second game, and do not put them on NPCs in place of schedules (*Sims 2* manual; Brown).
- **Optional “wants” after a beat** (Brown’s Wants and Fears): after lunch, Mara might want help closing; after the couch choice, Theo might want a thanks. Never a required quest log.
- **Physical comedy in the Hall of Meat spirit, only when it punches up or is self-inflicted:** the couch wrestle, a missed jump up the stairs, a scramble for the bus. No hurting bystanders.
- **Off-screen “chunky” simulation** for people who are not on this block (Brown’s story progression; Simpson’s meta-game). Only when there is more than one zone.

### Do not borrow

- Zomboid’s outbreak, loot-scarcity fear, or gloomy lighting as the default mood.
- Zomboid’s fast-forward / time-skip as the way you play the simulation (Issac already rejected this). Fixed-clock workshops can still pause or snap the clock as the design doc already specifies.
- Sims autonomy that lets NPCs leave their schedule to seek Jules, or a full motive solver as the only AI.
- Point-and-click Classic Control as the default way to move Jules.
- *Skate 2*’s hostile, fenced-off city, or Hall of Meat violence against pedestrians.
- A pause-menu challenge list that replaces walking the block.
- Human NPC features Zomboid has not shipped; do not design toward an unpublished Build 43.

---

## 5. What could not be verified

- **“Fisheye” as an official *Skate 3* camera term.** Reviews describe a low, close follow camera and a newer, farther one. I did not find EA or Black Box calling it a fisheye. Treat “fisheye-ish” as a look to test, not as a documented spec.
- **Build 42 default power and water shutoff windows.** Wiki pages still mention a 0–30 day (and, in older electricity writing, 14–30 day) range, but the Electricity article is marked as stale relative to 42.22.2. No official B42 default table was found.
- **The exact current live Steam build at the minute of writing.** Official forums: 42.22.2 Stable on 9 November 2026. Official news index on 4 December 2026 still listed 42.23.0 as a pre-release (30 November). `projectzomboid.com/version_announce/` could not be read (Cloudflare challenge). Human-NPC status does not depend on that missing page: no official post I read announces a Build 43 ship.
- **Whether Port Carverton is one seamless map or several load districts.** Official copy and the GameSpot review talk about one city with distinct districts. A common secondary claim that it is three separately loaded areas was not confirmed in the official or review pages I opened.
- **A formal *Skate 3* art-direction postmortem, and a usable transcript of Jason DeLong’s Winter Showcase interview.** Mood and palette claims therefore rest on the GameSpot hands-on (DeLong on sunshine and a welcoming city), official press, and official art, not on a lighting talk.
- **The GDC Vault video file itself.** Brown’s talk is listed on GDC Vault as a GDC 2018 Design session. I worked from the transcript hosted at the Game Industry Library, which titles the same talk “2020.” I treat the Vault listing (2018) as the event date and the Library page as the transcript I actually read.

---

## Works Cited

Andersen, Victor B. “The Sims 2 (Console).” *victorb.net*, 24 Oct. 2005, victorb.net/the-sims-2-console/. Accessed 4 Dec. 2026.

Bleich, Olaf. “Skate 3 (Xbox 360) / Test.” *IGN Germany*, 12 May 2010, updated 7 June 2014, de.ign.com/skate-3/71936/review/skate-3-xbox-360-test. Accessed 4 Dec. 2026.

brianek. “Skate Updated Hands On.” *GameSpot*, 4 May 2007, www.gamespot.com/articles/skate-updated-hands-on/1100-6170186/. Accessed 4 Dec. 2026. The published byline is the GameSpot handle “brianek”; I did not verify a legal name, so the handle is used here.

Bradshaw, Lucy, and Tim LeTourneau. “The Sims 2 Designer Diary #5.” *GameSpot*, 28 July 2004, www.gamespot.com/articles/the-sims-2-designer-diary-5/1100-6084981/. Accessed 4 Dec. 2026.

Brown, Matt. “Emergent Storytelling Techniques in ‘The Sims.’” Game Developers Conference, 2018, www.gdcvault.com/play/1025112/Emergent-Storytelling-Techniques-in-The. Transcript, *Game Industry Library*, gameindustrylibrary.com/documents/emergent-storytelling-techniques-in-the-sims. Accessed 4 Dec. 2026.

Calvert, Justin. “Skate 3 Review.” *GameSpot*, 11 May 2010, www.gamespot.com/reviews/skate-3-review/1900-6261859/. Accessed 4 Dec. 2026.

Cork, Jeff. “Skate 3 Developer Diary All About The Meat.” *Game Informer*, 13 Apr. 2010, gameinformer.com/b/news/archive/2010/04/13/skate-3-developer-diary-all-about-the-meat. Accessed 4 Dec. 2026.

Electronic Arts. “EA’s Highly Anticipated Launch of The Sims 3 is Here!” *EA News*, 2 June 2009, news.ea.com/press-releases/press-releases-details/2009/EAs-Highly-Anticipated-Launch-of-The-Sims-3-is-Here/default.aspx. Accessed 4 Dec. 2026.

---. “Gamers Skate Back into Action.” *Games Press*, 12 May 2008, www.gamespress.com/GAMERS-SKATE-BACK-INTO-ACTION. Accessed 4 Dec. 2026.

---. “SKATE 3.” *EA Official Site*, www.ea.com/games/skate/skate-3. Accessed 4 Dec. 2026.

---. “Team up and Throw Down in SKATE 3 on May 11th.” *EA News*, 17 Mar. 2010, news.ea.com/press-releases/press-releases-details/2010/Team-up-and-Throw-Down-in-SKATE-3-on-May-11th/default.aspx. Accessed 4 Dec. 2026.

---. *The Sims 2 Double Deluxe*. Game manual, 2008.

Forbus, Kenneth D., and Will Wright. “Some Notes on Programming Objects in The Sims.” 31 May 2001. Northwestern University Qualitative Reasoning Group, qrg.northwestern.edu/papers/Files/Programming_Objects_in_The_Sims.pdf. Accessed 4 Dec. 2026.

The Indie Stone. “2022 and Beyond.” *Project Zomboid*, 12 Jan. 2022, projectzomboid.com/blog/news/2022/01/2022-and-beyond/. Accessed 4 Dec. 2026.

---. “Features Overview: Build 42.20.” *Project Zomboid*, 2026, projectzomboid.com/blog/features-overview-build-42-20/. Accessed 4 Dec. 2026.

---. “Happy New Year (and map stuff).” *Project Zomboid*, 31 Dec. 2012, projectzomboid.com/blog/news/2012/12/happynewyear/. Accessed 4 Dec. 2026.

---. “Moving on Up: 42.22 Pre-Release.” *Project Zomboid*, 27 Oct. 2026, projectzomboid.com/blog/news/2026/10/moving-on-up-42-22-pre-release/. Accessed 4 Dec. 2026.

---. “News.” *Project Zomboid*, projectzomboid.com/blog/news/. Accessed 4 Dec. 2026.

---. “PROJECT ZOMBOID BUILD 42.20 RELEASED!” *Project Zomboid*, 29 July 2026, projectzomboid.com/blog/news/2026/07/project-zomboid-build-42-20-released/. Accessed 4 Dec. 2026.

---. “Project Zomboid - Build 41 - Released!” *Project Zomboid*, Dec. 2021, projectzomboid.com/blog/news/2021/12/project-zomboid-build-41-released/. Accessed 4 Dec. 2026.

---. “The Zuckerverse.” *Project Zomboid*, Mar. 2022, projectzomboid.com/blog/news/2022/03/the-zuckerverse/. Accessed 4 Dec. 2026.

---. “Upcoming Features: B42.” *Project Zomboid*, projectzomboid.com/blog/upcoming-features-b42/. Accessed 4 Dec. 2026.

---. “Welcome to West Point.” *Project Zomboid*, 12 June 2013, projectzomboid.com/blog/news/2013/06/welcome-to-west-point/. Accessed 4 Dec. 2026.

Ingebretson, Peter, and Max Rebuschatis. “Concurrent Interactions in The Sims 4.” *GDC Vault*, www.gdcvault.com/play/1021210/Concurrent-Interactions-in-The-Sims. Accessed 4 Dec. 2026.

LeTourneau, Tim, et al. “The Sims 2 Designer Diary #4.” *GameSpot*, 6 Jan. 2004, www.gamespot.com/articles/the-sims-2-designer-diary-4/1100-6077237/. Accessed 4 Dec. 2026.

Love, Jason. “Skate 3 Community Day: Interview with Producer Chris Parry.” *Co-Optimus*, 7 May 2010, www.co-optimus.com/Interview/468/skate-3-community-day-interview-with-producer-chris-parry.html. Accessed 4 Dec. 2026.

MadDan. “42.22.2 STABLE Released.” *The Indie Stone Forums*, 9 Nov. 2026, theindiestone.com/forums/topic/103067-42222-stable-released/. Accessed 4 Dec. 2026.

McGehee, Steven. “Skate 3.” *Digital Chumps*, 17 May 2010, digitalchumps.com/2010/05/17/skate-3/. Accessed 4 Dec. 2026.

McInnis, Shaun. “Skate 3 Updated Hands-On.” *GameSpot*, 12 Feb. 2010, www.gamespot.com/articles/skate-3-updated-hands-on/1100-6250799/. Accessed 4 Dec. 2026.

PZwiki contributors. “Electricity.” *PZwiki*, pzwiki.net/wiki/Electricity. Accessed 4 Dec. 2026. Article flagged on the page as last updated for 41.78.19.

---. “Water.” *PZwiki*, pzwiki.net/wiki/Water. Accessed 4 Dec. 2026.

Simpson, Chris. “The Coding of the Living Dead.” *Project Zomboid*, Oct. 2012, projectzomboid.com/blog/news/2012/10/the-coding-of-the-living-dead/. Accessed 4 Dec. 2026.

Thorsen, Tor. “Sims 2 Coming to Consoles, Handhelds, and Mobiles.” *GameSpot*, 5 May 2005, www.gamespot.com/articles/sims-2-coming-to-consoles-handhelds-and-mobiles/1100-6122490/. Accessed 4 Dec. 2026.

Willmott, Andrew. “Shipping Sims 2.” *Game Tech* / Maxis talk slides, game-tech.com/Talks/Willmott.pdf. Full text also consulted at archive.org/stream/shipping-sims-2-full/GT-Sims2-Web_djvu.txt. Accessed 4 Dec. 2026.
