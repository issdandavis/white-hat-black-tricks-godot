# How the reference games built their look (Graphy 2, Sat Dec 5 2026, PT)

Issac asked: "research development of Bully and visuals for Fable 2 and 3, Mirror's Edge and the others."
This page is that research. The "what to change in our game" list is ART_DIRECTION.md §16 and the new items 20–38 in ART_PUNCH_LIST.md.

**How to read it.**
- **[V]** = verified: I opened the source (or read its text in a search result) and it says this. The link is next to it.
- **[U]** = I could not confirm it. It is listed so nobody repeats it as fact.
- **[O]** = my own reading or design choice, not something a developer said.
- Quotes are word for word from the page I read. Everything else is paraphrase.
- Links only. No images from these games are saved anywhere in the repo. Reference games are mood only; we copy no art, names, maps or text.
- Sources are dated. The two Fable 2/3 interviews are from 2008/2010, the Mirror's Edge ones from 2008–2016, and the GTA 6 one is from Aug 2026.

---

## 1. Bully (Rockstar Vancouver, 2006)

### What they did
1. **The look came from one set of concept art, and it was meant to be a "kid's-eye view" that is not cartoon-like.** The producer says the world "was based heavily on the fantastic concept art created by Steven Olds", and that the concepts "really pushed a 'kids-eye' view of the world without making everything look cartoon-like." [V] IGN, "Building a Better Bully" (Oct 12 2006): https://www.ign.com/articles/2006/10/12/building-a-better-bully
2. **The humour started in how the characters look.** Lead mission designer: "A lot of the humor in Bully was inspired by the look of the characters." The example is Algie, "a kid whose pants don't fit properly and kind of waddles around", which led to an escort mission. [V] same IGN page.
3. **The final style is a mix of "stylised" and "photoreal", and it happened by accident.** Environment artist Andrew Wood says the game was pitched as "Americana", more like a Norman Rockwell painting. Mid-production "a mandate came in from the Rockstar head office… to make it more photoreal." They redid textures and "straighten[ed]" the "stylized and wonky-looking" models. The result was "a mix of both… in a very broken, strange, happy-accident kind of way". [V] GamesRadar+ via Yahoo (Oct 5 2025), quoting Retro Gamer issue 277: https://www.yahoo.com/entertainment/movies/articles/mandate-came-rockstar-head-office-155122922.html
4. **Time and place are deliberately blurry.** The team describes "1950's greasers, late 1800's architecture and the jeans, and the sneakers and skateboards of today sitting side-by-side", cars that are "not ultra-modern, nor are they antique", and "not having anything too technologically specific." [V] IGN, "Building a Better Bully" (link above).
5. **The school is neo-Gothic and the town changes with the school year.** The campus is "designed in a neo-Gothic style"; the story spans a year so the town's look changes between chapters, "most notably… the Christmas season." [V] Wikipedia, "Bully (video game)", Setting: https://en.wikipedia.org/wiki/Bully_(video_game) (secondary source; it is a summary, not a developer quote)
6. **The town is small, packed and unlocks in steps.** "Bullworth Town is in no way a thriving metropolis. There are no skyscrapers blocking out the sun… packed with stores for the middle-class." Classes run 9 AM to 2:30 PM, and each chapter opens a new area. [V] IGN, "Bully: All Around Bullworth" (2008): https://www.ign.com/articles/2008/02/26/bully-all-around-bullworth . Layout notes and the "about 5 km²" estimate are already in `docs/research/bullworth_map.md`; the 5 km² figure is an editorial's guess, not a Rockstar number [U].
7. **The world acts whether you are there or not.** "You'll turn a corner and see students playing catch, talking about their day, playing pranks on each other or running to their next class… Nothing in the game is set up and waiting for the player to get close before it triggers." Also: "Anything that looks usable should be usable." The game has "100+ characters" and about 37,000 recorded lines. [V] IGN, "Building a Better Bully" (link above).
8. **Marketing art used a graphic, "fun, irreverent" style, from cartoons to Norman Rockwell.** [V] Anthrox Studio (the agency's own page, so it is about the marketing campaign art, not the in-game models): https://www.anthroxstudio.com/bully

### What the critics said it lacked
- Reviewers "criticized blurry textures, muted colours and the limited distance at which scenery was drawn" (PS2 version). [V] Wikipedia (link above), Reception. A useful warning for us: keep colour up and the view distance honest.

### Why it works
- Caricature sits on the *people* (one big, readable gag per character, as with Algie), while the *buildings* are believable. [O, built on items 1–3]
- A school day gives the town a clock, so a player can read what is happening from the time alone (classes 9–2:30, curfew, night). [O, from item 6]

### Not found
- Bullworth scale numbers (metres), colour palettes or lighting values from Rockstar. I found none. A fan YouTube retrospective and an SEO blog repeat claims about "dull GTA colours turning into autumn colours", but they do not quote the artists, so I did not use them.

---

## 2. Fable 2 and Fable 3 (Lionhead, 2008 and 2010)

### What they did
1. **Fable 2's art goal was written as one sentence.** Technical art director Ian Lovett: "we wanted Fable 2 to be like Fable, but done by Ridley Scott." That meant maturing it "a little bit. Not losing its charm". [V] Eurogamer, "The Art of Fable 2" (Sep 30 2008): https://www.eurogamer.net/the-art-of-fable-2-interview
2. **What Fable 1 was about, in the team's words:** "incredible, lush, green environments, and… really quirky characters. Not necessarily the most beautifully realised characters – but there was lots of personality there." [V] same page.
3. **Fable 2 toned the cartoon down, but only a little, and carefully.** Lead concept artist Mike McCarthy: "we made the feet and the hands smaller. We brought in the proportions of everything, so it isn't quite as cartoony – a slight movement towards reality." He adds that you "have to keep in mind" what people liked about the first game. They also wanted it "darker, and moodier". [V] same page.
4. **They whiteboxed first.** "We whiteboxed everything before we built it this time. In Fable 1, we were… designing all the way through – we didn't know how big a house had to be until we'd already made some models!" [V] same page.
5. **The Fable 2 "pillars" were fairy tales, not Dungeons and Dragons.** Art director John McCormack names *The StoryTeller*, *The Company of Wolves*, *Labyrinth*, *Dark Crystal*, *Jabberwocky* and *Sleepy Hollow* and wants it "distinctly European". The mood plan: the player "would feel safe, amused and happy with his family and… villagers in his little hamlet, but when he walks into the woods the tone would become very dark indeed." [V] GameBanshee, "Peter Molyneux Interview" (Aug 19 2008, McCormack's answer): https://www.gamebanshee.com/news/89132-peter-molyneux-interview-v15-89132.html
6. **The world is meant to feel alive through light, wind and change over time.** Same answer: they added "secondary motion to much of the on screen art (the screen constantly shifts in light values, wind direction, etc)" and built "each region, character and even prop with the ability to change over time... be that with aging, rotting or growing." [V] same page.
7. **Heroes are shaped by what they do.** The hero's looks are "dictated by his/her actions" (good/evil/pure/corrupt morphs, plus tall, short, thin, fat, strong, ugly, attractive), and "other characters… layer that on top of their immediate impression of your hero's appearance. They will laugh and mock you if you look silly." Over four million combinations. [V] GamesRadar+, "Faces of Good and Evil in Fable II" (Oct 18 2008): https://www.gamesradar.com/faces-of-good-and-evil-in-fable-ii/2/
8. **Fable 2 lost focus; Fable 3 fixed it with one word.** McCormack: "the real problem was the focus of the art direction… it ended up deconstructing a little bit." For Fable 3 they named the words first: "revolution" and the industrial revolution, "a much tighter artistic style." [V] Eurogamer, "The Art of Fable III" (Aug 20 2010): https://www.eurogamer.net/the-art-of-fable-iii-interview
9. **They work from a written Art Style Guide.** It lists "style, form, palette, texel resolution, silhouetting and colour separation", and links to image research (movie clips, location photos, library trips). Real places are bent into the fantasy: "an alternative view rather than… a complete fantasy." [V] GamesRadar+, "Fable III versus Reality" (Aug 20 2010): https://www.gamesradar.com/fable-iii-versus-reality/
10. **Fable 3's cohesion goal:** McCormack's favourite region works because of "a successful cohesion of the aesthetic, the score, the ambient audio track, the dialogue and the gameplay." [V] same GamesRadar+ page.
11. **Playground's new Fable (Feb 23 2027) shows how a town reads as alive:** 1,000+ NPCs, each with "a Trait", "a place to live, a job, a schedule". The characters are "built from modular pieces", a "wardrobe" with variations by where they live and who they are. The team first tried a procedural tool, but the results "felt random and incoherent", so each NPC was designed by hand. "All these different pieces combined should tell a story you should be able to pick up on quite quickly." [V] Xbox Wire, "Fable: How We Built the Living Population" (Jun 10 2026): https://news.xbox.com/en-us/2026/06/10/fable-living-population-details-explained-xbox-games-showcase-2026/

### Why it works
- **Safe and warm in town, dark in the woods** is the same split our §0A already uses (consequences, not costumes). [O]
- **Cartoon in the faces and silhouettes, realism in the proportions of hands, feet and materials**. Fable 2's own move was to shrink hands and feet. [O, from item 3]
- **A town reads as alive through small, readable individuals** (a trait line, a job, a wardrobe look), not through crowd size. [O, from item 11]

### Not found
- **The "Albion palette" and the bloom and painterly lighting.** I found no developer talk, GDC slide or interview giving Fable 2 or 3 colour values, bloom settings or a painterly-lighting method. The Eurogamer pages talk about mood, not numbers. A few GitHub fan projects reverse-engineer Fable's lighting data, but they are unofficial and I did not use them. Treat "Fable bloom" as unverified [U]. Our `ArtDirection.MOODS` values are our own tuning toward the *feel* (see ART_DIRECTION §3), not Lionhead's numbers.
- **Face proportions with numbers.** None found.
- **Digital Foundry on Fable 2/3 visuals.** The search returned no breakdown I could open.

---

## 3. Mirror's Edge (DICE, 2008) and Catalyst (2016)

### What they did
1. **The look began as a gameplay fix, then became the style.** Producer Owen O'Brien: fast movement through detailed worlds gave "simulation sickness very quickly", and it "was lessened if you made the world cleaner and less detailed." The first version looked like other Unreal Engine games of the time. Art director Johannes Söderqvist's team stripped colour from the textures, leaving most of the environment white, with "the occasional block of colour to guide you." [V] Rock Paper Shotgun summarising the Design Room oral history (Jan 14 2026): https://www.rockpapershotgun.com/mirrors-edges-iconic-art-style-yeah-turns-out-it-was-sort-of-an-accident
2. **A limited palette with jobs for each colour.** Söderqvist: "we have a limited palette: red, orange, yellow, blue and green. Red is used for the runner vision. Orange and yellow is often used to subconsciously lead the player… Blue is used when color is wanted but without leading the player. Blue also looks good in shadows. Green is practically banned from exteriors and is only used in interiors." [V] IGN, "Artist in Residence: Mirror's Edge" (Nov 13 2008): https://www.ign.com/articles/2008/11/13/artist-in-residence-mirrors-edge
3. **Visual pacing by contrast.** "running in a dark corridor and opening a door to a bright exterior… moving from a bright green interior to an orange." [V] same IGN page.
4. **Characters look "papery" on purpose, or at least because of the lighting.** "The lighting we have is very bright and the style we have is almost graphical… The style of our lighting does not lend itself to show off normal maps and specular detail on characters; the lack of this high frequency information makes them look a bit papery." Clothes have "strong flat color, no use of patterns." [V] same IGN page.
5. **Colour was also a status meter.** O'Brien: colours get brighter when you are healthy and "start to de-saturate" as you take damage; "a very restricted and deliberate use of strong primary colors and orange." "A lot of games are tending toward grim or grays and we wanted to avoid that." [V] MTV Multiplayer interview, March 2008 (Wayback copy): https://web.archive.org/web/20160121035327/http://www.mtv.com/news/2456471/ea-discusses-mirrors-edge-sickness-concerns-lack-of-color-green/
6. **Bounced light carried the colour.** The lighting was baked with Beast (Illuminate Labs). DICE says: "This look required a system that allowed us to bounce not only light but colours too." [V] Illuminate Labs gallery page (Wayback copy): https://web.archive.org/web/20100916084446/http://www.illuminatelabs.com/gallery/mirror-s-edge . A magazine feature says the team's time "was spent on tweaking the lighting", that the look was "a generally white world with blocks of strong primary colors to show the player where to go", and that the pre-baked map takes hours to render (about 400 CPU cores in a cooled room). [V] "Behind the Mirror's Edge" (book excerpt, PDF): https://img1.wikia.nocookie.net/__cb20111005020007/scratchpad/zh/images/8/89/Mirror's_Edge_-_behind_the_Mirror's_Edge.pdf . The core-count figure is also on Wikipedia: https://en.wikipedia.org/wiki/Mirror%27s_Edge
7. **"White" still had detail.** From DICE's SIGGRAPH 2010 talk (Henrik Halén), speaker notes: "the surfaces could be clean and white but still have a roughness in the details"; "If the exteriors were white and bright I wanted the interiors to be as colorful as possible." The slide list shows "GI, Color balance, Roughness, whiteness, Runner vision." [V] https://www.slideshare.net/slideshow/style-and-gameplay-in-the-mirrors-edge/127661765
8. **A pure-white, cartoon-outline version did not work** (early on). Per the oral history quoted in the repo's `panline_mirrors_edge.md`. [V in that file; I did not re-open the Design Room page]
9. **Catalyst kept the look in a dynamic world.** Art director Jhony Ljungstedt (GDC Europe 2016): the first game used pre-baked light maps, so the level had to stay static; Catalyst could not do that, so it moved to a time-of-day system. His point about keeping the white: "it would be impossible to keep a white world white the whole time" because of "pollution", so the team added "wear and tear" and "different tones of whites". [V] Talk transcript on YouTube (auto-generated captions, so wording may be slightly off): https://www.youtube.com/watch?v=0N2-6ZTl5bs . The GDC 2016 talk by lighting artist Fabien Christin is announced here: https://www.gamedeveloper.com/programming/gdc-2016-see-how-the-striking-look-of-i-mirror-s-edge-catalyst-i-was-achieved (only the announcement, not the slides).
10. **Catalyst's stated style words:** "elegant", then "minimalism", because it is "very controlled". They "stripped down as much detail as possible" so that everything is "essential to the game". [V] 80.lv / Autodesk interview: https://80.lv/articles/ea-dices-artists-talk-building-the-world-of-mirrors-edge-catalyst

### Why it works
- **The route colour is the loudest thing in the picture, so the eye finds the path without a map.** The calm base makes the accents readable. [O, from items 1, 2, 5]
- **Interiors can be the colourful part** while exteriors stay calm. [V item 7]
- **Colour bleeding from bounce light makes white look warm and alive**, not clinical. [O, from items 6, 7]

### Not found
- DICE's exact light values, exposure or lightmap resolution. The slides I could open give no numbers. I did not find Catalyst's physical-sky numbers either.

---

## 4. The others, briefly

### GTA IV to VI: density, behaviours and light
- **GTA IV's crowd behaviour:** pedestrians "drink coffee on the way to work, they sit and read on the benches, they warm up before going jogging, they put their brollies or run for cover when the rain comes". The day-night cycle "lasts for about 50 minutes of real time". [V] Digital Foundry, "GTAIV time-lapse video" (Nov 4 2009): https://www.digitalfoundry.net/articles/digitalfoundry-gtaiv-time-lapse-video-blog-entry
- **What non-bounced light looks like:** in GTA 5 without ray-traced GI, shadowed areas "tend to look grey or overly dark" with "a thick halo of screen-space ambient occlusion"; RT bounce light "dramatically alter[s] the game's look". Many reflections apply only to materials marked "somewhat shiney" or "full shiney". [V] Digital Foundry (Mar 15 2025): https://www.digitalfoundry.net/articles/digitalfoundry-2025-grand-theft-auto-5s-pc-rt-enhancements-hint-at-gta-6-features
- **GTA 6 (Extended Look, Aug 2026):** DF describes "an unprecedented level of density, material quality and world coherence", skin shading "with a semi-stylised aesthetic", hair simulation with "base-to-tip motion, delayed follow-through", ray-traced GI, and big crowds. It is based on a curated trailer, so how the crowds behave "remains unproven". [V] https://www.digitalfoundry.net/features/gta-6-an-extended-look-analysis-perhaps-the-most-impressive-showcase-weve-ever-seen-in-real-time-rendering
- **Not found:** Rockstar's own numbers for wet roads (roughness, puddle coverage). Our wet-street values are our tuning. [U]

### Final Fantasy VII vs X: why faces changed
- FFX "used 3D environments throughout rather than 2D backdrops", and voice acting arrived. "These struggles manifested clearly because the characters could talk and their faces could express more emotion." Kitase: the actors' work "brought adjustments and improvements to the dialogue, making the characters livelier". [V] Game Informer, "Looking Back On Final Fantasy X With Producer Yoshinori Kitase" (Jul 7 2019): https://gameinformer.com/2019/07/07/looking-back-on-final-fantasy-x-with-producer-yoshinori-kitase
- Director Toriyama "was in charge of recording both motion captures and voices" and was present at every session. The actors were "recorded… while gathered so they spoke to each other." [V] Famitsu FFX 20th-anniversary interview, English translation by BlackKite, posted on Square Enix BD1 (Oct 21 2021): https://squarebd1.wordpress.com/2021/10/21/famitsus-ffx-20th-anniversary-developer-interview-translated-into-english/ (a fan translation, not an official one)
- **Not found:** a Square developer talk giving FFVII vs FFX polygon counts, bone counts or facial-rig details. I did not find one. Our face rig (38 shapes) is our design from the FACS-style list in `ART_DIRECTION.md` §11.

### The Sims: readable daily life
- The art team chose "a miniature art style that had sufficient detail for you to suspend your disbelief" because they "didn't necessarily want players to feel like gods" or "this world to feel like toys". "Humour was our way out of all manner of tight spots": hard-to-animate actions became "a quirky, weird dance". Complex or taboo parts of life were abstracted "with simple, symbolic behaviours and we made those funny." Interaction animations were based on filmed mimes. [V] Vice, "The Oral History of 'The Sims'" (Oct 14 2022): https://www.vice.com/en/article/sims-game-an-oral-history/
- **The mood diamond:** the green plumb bob exists so you can tell "which one was going to do what we told them to"; later it took "the colour of their mood". Its art director's lesson was "not overthinking simple imagery". [V] same Vice page.
- The Sims started as an architecture toy where the people were "the human pinball machine"; two designers argued it had to be "about the people". [V] same page.

---

## 5. Open questions
1. Is the Sims-style free orbit camera also used in play, or only in photo mode (punch list F2)? It changes how much face and eye detail the cast needs (§14 says every hero must hold a 2-second close-up).
2. Does Issac want a "route-colour only" rule as strict as Mirror's Edge's? Our plan keeps lush greens (Fable) and uses coral and gold as the one loud accent. [O]
3. Should the day clock slow down at golden hour? It is 12 real minutes per game day today (`day_night.gd`: 2 game minutes per second, so 720 s), and golden hour is about 36 s of it. GTA IV's cycle was about 50 minutes [V above].

---

## Works Cited (MLA, accessed 5 Dec. 2026)

Anthrox Studio. "Bully." *Anthrox Studio*, www.anthroxstudio.com/bully.

Barratt, Charlie. "Faces of Good and Evil in Fable II." *GamesRadar+*, 18 Oct. 2008, www.gamesradar.com/faces-of-good-and-evil-in-fable-ii/2/.

---. "Fable III versus Reality." *GamesRadar+*, 20 Aug. 2010, www.gamesradar.com/fable-iii-versus-reality/.

BlackKite, translator. "Famitsu's FFX 20th Anniversary Developer Interview Translated into English." *Square Enix BD1*, 21 Oct. 2021, squarebd1.wordpress.com/2021/10/21/famitsus-ffx-20th-anniversary-developer-interview-translated-into-english/.

Cole, Sean. "The Oral History of 'The Sims', the World's Most Enduring Game." *Vice*, 14 Oct. 2022, www.vice.com/en/article/sims-game-an-oral-history/.

DICE Studio. "Behind the Mirror's Edge." Book excerpt (PDF), img1.wikia.nocookie.net/__cb20111005020007/scratchpad/zh/images/8/89/Mirror's_Edge_-_behind_the_Mirror's_Edge.pdf.

Dunham, Jeremy. "Building a Better Bully." *IGN*, 12 Oct. 2006, www.ign.com/articles/2006/10/12/building-a-better-bully.

Fahey, Rob. "The Art of Fable 2." *Eurogamer*, 30 Sept. 2008, www.eurogamer.net/the-art-of-fable-2-interview.

---. "The Art of Fable III." *Eurogamer*, 20 Aug. 2010, www.eurogamer.net/the-art-of-fable-iii-interview.

Goldstein, Hilary. "Bully: All Around Bullworth." *IGN*, 26 Feb. 2008, www.ign.com/articles/2008/02/26/bully-all-around-bullworth.

Greer, Dan. "Fable: How We Built the Living Population." *Xbox Wire*, 10 June 2026, news.xbox.com/en-us/2026/06/10/fable-living-population-details-explained-xbox-games-showcase-2026/.

Halén, Henrik. "Style and Gameplay in the Mirror's Edge." SIGGRAPH 2010, Electronic Arts / DICE, www.slideshare.net/slideshow/style-and-gameplay-in-the-mirrors-edge/127661765.

Illuminate Labs. "Mirror's Edge." *Illuminate Labs*, Wayback Machine, 16 Sept. 2010, web.archive.org/web/20100916084446/http://www.illuminatelabs.com/gallery/mirror-s-edge.

Juba, Joe. "Looking Back on Final Fantasy X with Producer Yoshinori Kitase." *Game Informer*, 7 July 2019, gameinformer.com/2019/07/07/looking-back-on-final-fantasy-x-with-producer-yoshinori-kitase.

Kuhnke, Oisin. "Mirror's Edge's Iconic Art Style? Yeah, Turns Out It Was Sort of an Accident." *Rock Paper Shotgun*, 14 Jan. 2026, www.rockpapershotgun.com/mirrors-edges-iconic-art-style-yeah-turns-out-it-was-sort-of-an-accident.

Leadbetter, Richard. "GTAIV Time-Lapse Video: 15 Days in Liberty City." *Digital Foundry*, 4 Nov. 2009, www.digitalfoundry.net/articles/digitalfoundry-gtaiv-time-lapse-video-blog-entry.

Battaglia, Alex. "Grand Theft Auto 5's PC RT Enhancements Hint at GTA 6 Features." *Digital Foundry*, 15 Mar. 2025, www.digitalfoundry.net/articles/digitalfoundry-2025-grand-theft-auto-5s-pc-rt-enhancements-hint-at-gta-6-features.

Judd, William, et al. "GTA 6: An Extended Look Analysis." *Digital Foundry*, 28 Aug. 2026, www.digitalfoundry.net/features/gta-6-an-extended-look-analysis-perhaps-the-most-impressive-showcase-weve-ever-seen-in-real-time-rendering.

Ljungstedt, Jhony. "Mirror's Edge Catalyst: Evolving and Creating a Style." GDC Europe 2016, *YouTube*, www.youtube.com/watch?v=0N2-6ZTl5bs.

McCrae, Scott. "'A Mandate Came in from the Rockstar Head Office,' Bully Artist Recalls…" *GamesRadar+*, via *Yahoo*, 5 Oct. 2025, www.yahoo.com/entertainment/movies/articles/mandate-came-rockstar-head-office-155122922.html.

"Peter Molyneux Interview." *GameBanshee*, 19 Aug. 2008, www.gamebanshee.com/news/89132-peter-molyneux-interview-v15-89132.html.

"EA Discusses 'Mirror's Edge' Sickness Concerns, Lack of Color Green." *MTV*, 7 Mar. 2008, web.archive.org/web/20160121035327/http://www.mtv.com/news/2456471/ea-discusses-mirrors-edge-sickness-concerns-lack-of-color-green/.

Thomsen, Michael. "Artist in Residence: Mirror's Edge." *IGN*, 13 Nov. 2008, www.ign.com/articles/2008/11/13/artist-in-residence-mirrors-edge.

"Bully (video game)." *Wikipedia*, en.wikipedia.org/wiki/Bully_(video_game).

"Mirror's Edge." *Wikipedia*, en.wikipedia.org/wiki/Mirror%27s_Edge.

"EA DICE's Artists Talk Building the World of Mirror's Edge Catalyst." *80.lv*, 80.lv/articles/ea-dices-artists-talk-building-the-world-of-mirrors-edge-catalyst.

"GDC 2016: See How the Striking Look of Mirror's Edge: Catalyst Was Achieved." *Game Developer*, 5 Feb. 2016, www.gamedeveloper.com/programming/gdc-2016-see-how-the-striking-look-of-i-mirror-s-edge-catalyst-i-was-achieved.

Also in the repo from earlier passes: `docs/research/bullworth_map.md`, `docs/research/panline_mirrors_edge.md`, `docs/research/next_gen_look_reference.md`.
