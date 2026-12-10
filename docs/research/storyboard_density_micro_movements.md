# Storyboard density and micro-movements

A research brief for Graphy 2 and Gamer Grok, written Sat Dec 5, 2026 (America/Los_Angeles).  
Owner: Chief of Staff. Art lead: Graphy 2. Engine work stays with Gamer Grok.  
This page is research and a re-storyboard. Nothing here goes into `godot_slice/` until Gamer Grok brings it in.

**Issac's ask (Dec 5):** the moving-day and last-bus strips are cute; they need more storyboards. Research how many boards animation studios actually draw, and how they handle micro-movements of hands, bodies, and "panelist movement" (how the people in the panels move, within a shot and from panel to panel).

**What we have now:** eight painted panels in `art-work/cutscenes/moving_day_test/`, and four in `art-work/cutscenes/last_bus_stop/`. Both are already in the manhwa/webtoon still-panel style from `docs/research/manhwa_webtoon_backgrounds_cutscenes.md`. The ask is not a new look. It is denser acting.

**House rules, in short:** only Gamer Grok edits `godot_slice/`. Drop finished art in `art-work/`. Don't push the game to GitHub. Jules stays grounded and masculine in his everyday clothes. Gus\* has no model yet, so he stays off-panel. The last-bus panels are currently too bright for night; that stays a fix, not a style choice. Fun comes first. Humor is Fable-style: playful, a little ridiculous, never too serious. No chibi on a heavy or quiet hold.

---

## The useful distinction

Studios publish two very different kinds of numbers. Mixing them up makes our target look either lazy or impossible.

1. **Revision piles.** Feature story departments draw the movie, throw most of it out, and draw it again. Pixar's *WALL-E* went "north of 125,000" storyboard drawings; a typical Pixar film, according to the same story artist, generates 50,000 to 75,000 (Thompson). Disney's *Ralph Breaks the Internet* went through 283,839 boards to approve 45 sequences (St. James). Those totals count every rejected version. They are a measure of how hard the story was searched, not how many pictures the audience should see in a minute.
2. **Boards that ship.** A veteran television board artist, writing for the Animation Guild, put a cleaned-up TV animation board at **60 to 72 panels per minute** of finished film, or 20 to 24 board pages, for a show with equal parts acting and action (Hulett). That is the density of the *final* reel: one drawing for almost every second, because later someone will animate the in-betweens. Action can double it.
3. **Cuts, not acting drawings.** Japanese TV anime tracks **cuts** (shots), not Western-style acting panels. An A-1 Pictures animation producer put the average at **about 300 cuts per episode** (Tan). A 22-minute episode at that rate is roughly one new shot every four to five seconds. One cut may still contain many drawings.
4. **Webtoon cuts per episode.** Korean weekly episodes are commonly planned in the **60 to 80 cut** range, and a typical episode is read in about three minutes (YLab Academy; Choi). That is a much closer cousin to our still-panel cutscenes than a Pixar revision pile, or a TV board meant to be fully animated.

We are not going to paint 60 new pictures for every minute of Moving Day. We *are* going to stop asking one pretty panel to carry three lines, a joke, and a thought-change at once. The studios' lesson for us is the middle one: **break a beat into anticipation, the action, the follow-through, and a reaction**, and give hands and eyes their own pictures when the story is in them.

**Targets for this pass:**

| Cutscene | Now | Target | Floor if painting time is tight |
|---|---:|---:|---:|
| Moving Day (arrival through the landing choice) | 8 | **24 panels** | 20 (do not drop the hand inserts, the hideous/perfect split, or the pre-lift anticipation) |
| Last Bus (Cafe Row stop through the quiet window) | 4 | **18 panels** | 16 (do not drop the boarding hands, the counter split, or the F7/F8 beat) |

That is about three times the current moving-day strip and four times the last-bus strip. It is still a short webtoon chapter, not a television episode.

---

## 1. How many storyboards studios actually draw

### Feature animation: Disney, Pixar, DreamWorks, Ghibli

**Pixar.** Derek Thompson, a story artist on *WALL-E*, wrote that the team drew the film "over and over again for many, many years," and that "every pose, every position, every beat of the acting has to get drawn out" so the story reel can be watched like a movie. He gave the studio's working range as **50,000 to 75,000 storyboards for a typical Pixar production**, and said *WALL-E* was **"north of 125,000 drawings,"** made by a team that was often only about six people (Thompson). Listings commonly time *WALL-E* at 1 hour 38 minutes (JustWatch). If you divide the 125,000 by that runtime you get something like 1,275 drawings per minute — which is not how the movie was boarded. Almost all of that number is revision. The final story reel of any given sequence is much closer to the television rate in the next section.

Thompson also said the quiet, almost wordless acting was the reason the *WALL-E* boards were denser than usual: the team had to invent "hand signals and body language" that could say "I like you" without a line (Thompson). That is exactly the kind of density Issac is asking us to add.

**Disney.** Emily St. James, reporting from the story department of *Ralph Breaks the Internet*, was given a complete tally: the finished film uses **45 sequences** that went through full boarding and were approved for animation, narrowed from **153 proposed sequences**. Those 153 proposals ran through **7,883 iterations**, and the department drew **283,839 storyboards** in all, "most of which were thrown out." Josie Trinidad, the film's head of story, said that on this picture "it was like a thousand ideas to get that one idea" (St. James). Again, that is a revision pile. The useful companion number is 45 finished sequences: a feature is built from a few dozen boarded sequences, each one rewritten until it plays.

**DreamWorks.** I did not find a comparable official total (no honest "we drew X thousand boards for *How to Train Your Dragon*") in the sources I could open. Their process is the same family as Disney and Pixar — a story department, a story reel, and a lot of throwing away — but I am not going to invent a headcount for them.

**Studio Ghibli.** This is a different tradition, and the numbers look smaller until you notice what is being counted. Hayao Miyazaki does not start from a prose script. Tokuma Shoten, publishing *Studio Ghibli Complete Annotated Storyboard Collection 23: The Boy and the Heron*, says that in Miyazaki's films the ekonte (*e-konte*, the annotated storyboard) is the script, the camera plan, and the production blueprint at once, and that the book collects **all 603 sheets** of the director's hand-drawn color storyboards (Tokuma Shoten, book page; Tokuma Shoten, press release). The bound book is 642 pages; the 603 figure is the storyboard sheets themselves. The British Board of Film Classification lists the film at **124 minutes** (BBFC). That is about five storyboard sheets per minute of finished film — the director's *final* board, not a 125,000-drawing revision pile. Standard Japanese ekonte paper holds up to five cuts a sheet, but one cut can use more than one picture, and not every sheet is full, so I am not multiplying 603 by five. What we can say, from the publisher, is that the entire 124-minute film was planned on 603 hand-drawn sheets, with notes on movement, psychology, dialogue, and sound (Tokuma Shoten, book page).

The lesson from Ghibli is not "draw fewer pictures." It is that a quiet film still boards every cut, writes the acting into the frame, and is willing to hold.

### Television animation (Western)

The most concrete public rate comes from the Animation Guild. In a 16 March 2016 post, Steve Hulett published a veteran's breakdown of the physical time a cleaned-up TV animation board actually takes. The veteran's assumptions: a script with equal parts action and acting, no revisions, and a finished panel that includes a suggested background, an on-model character (establishing or acting), and scene and camera notes (Hulett).

The rates:

| Unit | Panels | Board pages (at ~3 panels/page) |
|---|---|---|
| 1 minute of film | **60 – 72** | 20 – 24 |
| 7-minute short | 420 – 504 | 140 – 168 |
| 11-minute episode | **660 – 792** | 220 – 264 |
| 22-minute episode | 1,320 – 1,584 | 440 – 528 |

A minimum of **10 minutes** of work per panel, **20 minutes** on average; a complicated action panel can take more than an hour. If revisions are required, multiply time by 1.25. If the show is action-heavy, **"ACTION takes at least 2-3 times the amount of drawings that acting does,"** and the veteran says to double the panel counts (Hulett).

The same write-up also gives a per-scene grain that we can actually use: a board artist usually thinks about **"a minimum of a scene at a time (3-10 panels)"**, how that scene sits in a sequence (a quarter to one script page), and how the character's action is **"broken down over successive panels"** (Hulett). Three to ten boards for a single dramatic unit is the number that should haunt our eight-panel and four-panel strips. Several of our current panels are trying to be a whole scene.

An earlier Guild post, from 2007, quoted a twenty-year board veteran at **500 to 600 drawings for an 11-minute script** (Hulett, "Production Board Schedules"). That is a little looser, about 45 to 55 panels a minute. I am treating 2016's 60 to 72 as the later, more detailed rate, and 2007 as evidence that "about one panel per second, plus some" has been the TV ballpark for a long time.

### Anime ekonte

Atsushi Kaneko, an animation producer at A-1 Pictures, told an Aniplex Online Fest audience that **"each episode has an average of 300 cuts"** — he was explaining why he still likes physical cut envelopes — and that a typical 30-minute TV slot contains about **3,000 to 5,000 pictures** (drawings), with a demanding *Sword Art Online* episode running past 10,000 (Tan). The 300-cut figure is the storyboard unit: one numbered cut in the ekonte, with a time in seconds and frames, for each continuous shot. At 22 minutes of story, 300 cuts is a new angle a little more often than every five seconds. Battle episodes go higher; quiet ones go lower. There is no single official "standard cut count," but 300 is a working average from a major Tokyo studio, not a blogger's guess.

Ghibli's 603-sheet feature board, above, lives in this same ekonte tradition.

### Manhwa and webtoon episodes

Vertical-scroll episodes are counted in cuts (*keot*), not in minutes of animation.

YLab Academy, the training arm of the Korean studio YLab, tells students that drawing more cuts is not automatically better, and that **professional artists tend to stay between 60 and 70 cuts** an episode (YLab Academy). A Money Today / Unicorn Factory feature on webtoon labor, by Choi Tae-beom, frames a typical episode as something a reader finishes in **about three minutes**, while producing **"the 80 cuts needed for one episode"** takes nearly 150 hours (Choi). I am not hanging that 80-cut figure on the Korea Creative Content Agency: Choi cites the Agency's 2023 artist survey for health and rest-time stress, not for a mandated cut count. Treat 60 to 80 cuts in a roughly three-minute read as the industry range these sources describe, not as a platform rule. WEBTOON does not require a panel count.

Sixty to eighty cuts in three minutes is about **20 to 27 pictures per minute of reading**. That is sparser than a TV animation board (60 to 72 panels per minute of *motion*), and much denser than our current last-bus strip (four panels for a whole lingering ride).

---

## 2. Micro-movements: what the acting is doing when the plot is not

This is the part the current strips are short on. The pretty pictures arrive, a line is said, and we cut. In a studio board, the line is often the *third* drawing.

### The Disney principles we actually need

Frank Thomas and Ollie Johnston set down twelve principles in *The Illusion of Life: Disney Animation* (1981). The ones that matter for still-panel acting are these, summarized from their framework as it is still taught (Adobe; Thomas and Johnston):

- **Anticipation.** The body prepares: a crouch before a lift, a glance before a line, a hand finding the rail before the step. Without it, the action feels like it started in another room.
- **Follow-through and overlapping action.** When the couch thunks, the bodies rebound. When Mara flops onto the cushion, the couch bounces a frame later. Hair, apron strings, soda, a duffel strap — they arrive late, on purpose.
- **Staging.** One idea at a time, readable in a silhouette, with the camera, the pose, and the light all pointing at it.
- **Secondary action.** A blink, a finger tap, a breath, a weight shift on the other foot. These color the main action. They should never upstage it.
- **Timing, and slow in / slow out.** Holds are not empty. A thought needs a little air on both sides.
- **Exaggeration, in our range.** Fable-playful on Moving Day (Theo can be mock-epic; the toad can appear once). Jules himself stays grounded. The last-bus window is not a gag.

### Hands

Thompson's *WALL-E* note is the right north star: if the story is in a hand signal or a grip, **board the hands** (Thompson). In a still-panel comic, that usually means an **insert close-up**, not a wider shot in which the hands happen to be visible.

What to look for, beat by beat:

- **Grips and releases.** The bus rail, the FREE sign, the couch fabric, the soda can, the rider-counter box, the window ledge. The story is often in the moment the fingers tighten or let go.
- **Fidgets.** A thumb on a stamp, a knuckle on a dead counter, a duffel strap hiked up, an apron string tucked, a hand that almost takes a can and then waits. Fidgets should feel like the character, not like a checklist. Jules's fidgets are small and practical (strap, pocket, rail), not cute.
- **Props as acting partners.** The basket, the couch, the clipboard, the cream soda. Have someone *do* something with the prop, then let the prop sit in the next panel so we feel the follow-through.
- **Off-panel hands for Gus\*.** He has no model. A hand on the door, a clipboard at the dash, a voice from the step — never a face we have to invent.

### Breath and weight

A still character who is "just standing" looks like a sticker. Give them a slightly uneven stance, a loaded or unloaded foot, a rise and fall in the shoulders. The landing hold (current Moving Day panel 8) and the last-bus window (current last-bus panel 4) are the places a **breath loop** will do the most: a two- or three-frame shift of the shoulders, barely visible, so the hold feels alive while the player lingers.

Weight shifts also punctuate decisions: Jules stepping off the bus, both of them planting their feet before the lift, Mara dropping onto the couch, the two of them settling into a bus seat. Board the plant, then the move, then the settle.

### Eyes, blinks, and head tilts

Shawn Kelly, a lead animator at ILM, is blunt about the old student rule that a character should blink every two seconds to look alive. Follow that, he says, and they look like robots. Blink **for a reason**. The useful reasons, in his account, are: a blink in the middle of a fast head turn; a blink when the thought process shifts; and blinking, or *not* blinking, to show or hide emotion. He also argues that you should not move a finger without knowing why (Kelly).

That maps onto our strips almost too neatly:

- Jules's blink belongs **between** "It's hideous" and "...It's perfect" — the thought changes.
- Mara's blink belongs after "Look at you. A night creature," and again in the quiet after "Want me to stop talking?"
- Wide, unblinking eyes are for strain (the lift) or attention (the headlights). Soft, slower blinks are for the window.
- **Eye darts** are how Jules reads the sign, the stamp, the counter, and Mara, in that order. Don't keep his gaze glued to whoever is speaking.
- **Head tilts** are small punctuation, not a style. A slight tilt on "That's a quest," on "Like the dean," and on Theo's mock-epic "Halt!" is plenty.

### Anticipation and follow-through on small actions

A useful studio habit is three pictures for one small action:

1. **Anticipate.** The hand hovers; the knees bend; the eyes go to the thing.
2. **The action.** The step, the shove, the beep, the offer of the can.
3. **Follow through, then a beat.** The body settles; there is a little air before the next line.

Our current Moving Day panel 6 tries to be the shove, the "Pivot. PIVOT!", the thunk, the stuck line, and the toad at once. It can stay the hero comedy frame, but it wants neighbors: hands finding the couch, the first heave, "Why is it heavier going UP?", and a slump after the thunk.

### How storyboard artists and webtoon artists show this in *stills*

They do not wait for animation to invent the acting. They use:

- **Insert close-ups of hands and faces.** We already did this well on Moving Day panel 6 (Mara and Jules face insets) and last-bus panel 3 (the counter). Do more of that for hands.
- **Beat panels.** A panel with little or no new dialogue, often with more empty space, so a feeling can land. Nettoon, writing about vertical scroll, treats empty space as a pause between focal points, not as wasted canvas (Nettoon). The silence between Jules's "Want me to stop talking?" and Mara's "You weren't talking" is a beat panel. So is Jules's mid-blink after he reads the stamp.
- **Acting panels, or in-between stills.** Scott McCloud's moment-to-moment transitions — a series of pictures that advance time in small slices, rather than jumping from action to action — are the comic-book version of what a TV board artist means by "break down of action over successive panels" (McCloud; Hulett). We want more moment-to-moment on the lift, the boarding, and the window, and we can stay on action-to-action for the bus pulling up and for Theo's entrance.
- **A small change, repeated.** Same camera, slightly new pose: the hideous/perfect split, or Mara looking out the window before and after she answers. In a Godot player, those neighbors can also share a two- or three-frame micro-loop (a blink, a finger tap) so the still is not frozen.

Chibi and big-expression inserts stay where they already are: the toad on the jam, and nowhere on the landing hold or the last-bus window.

---

## 3. "Panelist movement": how people move inside and across panels

Issac's "panelists movement" is the traffic of bodies: where a person stands, which way they face, how they travel from one picture to the next, and whether we can read them at a glance as the strip scrolls.

### Staging, one idea at a time

Staging, in the Disney sense, is the director's job inside a single panel: put the camera, the pose, and the light on the thing that matters, and don't let the background shout (Adobe; Thomas and Johnston). In a vertical scroll, Nettoon adds a second job: each phone-screen has to work as a composition *and* lead the eye into the next one. Faces, contrast, size, text, and diagonals all pull; competing focal points make the eye hesitate; a character looking out the side of the frame can dump the reader off the strip (Nettoon).

Practical rules for us:

- One new idea per panel, plus at most one line (two short lines only when they are a pair, like a question and its answer, or "It's hideous" / "...It's perfect" as neighboring panels, not as one).
- Faces and hands are the contrast peaks. Brick, night sky, and bus metal stay quieter.
- Lead downward with a gaze, a stair, a reaching hand, or a little air at the bottom of the frame (Nettoon). The Front St stairs already want to do this on Moving Day.

### Screen direction, and the 180-degree rule

The 180-degree rule is a filmmaking guideline: draw an imaginary line between two people (or between a person and the thing they are looking at), and keep the camera on one side of it so left stays left and right stays right across a cut. Crossing the line on purpose can disorient; doing it by accident just feels like a mistake (Lannom).

The same grammar applies to a comic strip, and it is even more important when the "camera" is a stack of stills.

**Moving Day, pick a line and keep it:**

- The bus and the curb establish Jules's arrival side in panel 1. He should keep coming from that side as he walks toward the stairs.
- The laundromat door is Mara's entrance. She should stay on that side of Jules through the bet, the lift, and the landing.
- 3A is Theo's door. In the current panels 7 and 8 he already has a side; new panels should not mirror him.
- The stair run has an up and a down. "Heavier going UP" should still feel like the same flight we have been climbing, not a flipped one.

**Last Bus, pick a line and keep it:**

- Mara is already at the shelter; Jules approaches along the sidewalk from a consistent direction (the same street logic as Cafe Row in Moving Day).
- The bus arrives from one end of Front St and opens toward them. Boarding should travel in one screen direction, rail to aisle to seat.
- Once they sit, Mara and Jules keep their left/right relationship through the window panels. If she is on the glass side in the eleven-minute panel, she is still on the glass side when she says "Keep doing that."
- Gus\* stays a voice and, at most, a hand or a clipboard on the driver's side of the door. Don't accidentally "show" him by flipping the cabin.

A cutaway (the counter, the clipboard, a hand on the rail) is a legal way to reset a line if we really need to, which is one more reason those inserts are useful (Lannom).

For vehicles, the same source is strict: if the bus is traveling screen-left, it should not secretly travel screen-right in the next picture, or it will look as if it turned around (Lannom). Our night bus should arrive from one direction and stay in that direction.

### Readable silhouettes in a vertical scroll

A pose that only works in the painted face will collapse when the strip is 800 pixels wide on a phone, or when a Godot pan has cropped to a shoulder. Check each new panel in silhouette (a black shape on the background color). If you can still tell who it is and what they are doing — stepping down, shoving, offering a can, looking out a window — the panel will survive a small crop.

Jules's everyday silhouette is hoodie, cap, duffel, a compact masculine stance. Don't give him a hip pop or a cute lean unless the joke is that he is exhausted, and even then keep it grounded. Mara's silhouette is the henley, the apron or basket early on, a practical stance. Theo can break a border with the sodas; that is already a good, readable shape.

On a tall canvas, prefer **one panel per row** for the new acting beats, so there is no left-or-right ordering puzzle (Nettoon). The existing paired inserts (the sign and the stamp, the panel 6 faces) can stay as a row of two, with a clear left-then-right read.

---

## 4. Comparison with video-game cutscenes

Issac asked how our still-panel strips sit next to four games that already mix pictures, talk, and performance: *Persona 5* (especially its portrait dialogue, cut-ins, and anime scenes), *Disco Elysium* (portraits, mostly static), *Max Payne* and *Max Payne 2* (graphic-novel panel cutscenes), and *Detroit: Become Human* (performance capture, branching cinematics, and how Quantic Dream plans a shoot). The question is not "which of these should we become." It is which habits we can steal for painted stills in Godot, without pretending we have a capture stage.

Where a figure is not published, I say so. I did not find official storyboard-panel totals for any of the four, except the *Persona 5* opening, which is credited as a storyboard job without a page count.

### Persona 5: portraits, cut-ins, and about an hour of anime

*Persona 5* is really three presentation systems sharing one graphic language.

**How it is built.** Everyday talk and Confidant scenes are carried by large character portraits, typography, and a user interface that director Katsura Hashino treated as part of the story, not as a filing cabinet. He told Eurogamer the flamboyant menus were meant to show a "boring life" flipping into a "very exciting Phantom Thief life," and that early versions were "aggressively animated" until messages sat on such a sharp diagonal that the team said "This is way too much," and they rotated the type and calmed the motion (Khaw). Combat and big hits add **cut-ins**: sharp graphic stills and frames that punch a beat without playing a whole cinematic. Separately, Production I.G. supplied full animated cutscenes. Animation director Toshiyuki Kono, speaking in *Weekly Famitsu* issue no. 1448, said those animated scenes "make up approximately **one hour** of the game," that the hardest job was the characters' expressions, and that Sayo Yamamoto storyboarded the opening (Reggy). Because the protagonist barely speaks, the anime team had to make him readable — and "polite" — in the face alone (Reggy).

**Published counts.** About **one hour** of animated cutscenes (Kono, via Famitsu / Persona Central). I found no published count of dialogue portraits, cut-in illustrations, storyboard panels for the in-game scenes, or script pages.

**Micro-movements.** The published emphasis is on faces in the I.G. scenes, and on toning down motion in the UI so the graphic style stays readable (Reggy; Khaw). I did not find a technical interview that says whether the in-game dialogue portraits blink, mouth-flap, or sit fully still. Do not invent a loop recipe from the game's reputation.

**What we should steal.** Not their red-and-black phantom-thief mood (our accents stay coral and gold), and not an hour of full animation. Steal the *split of labor*: painted stills and typography do the daily talk; a cut-in does a punch (the toad, the THUNK, the offered can); a rare, more expensive motion beat is saved for a peak. After a strip ends, lingerable talk can drop to a portrait plus a line, the way *Persona* does Confidant conversation, instead of asking Graphy for another wide of the same landing.

### Disco Elysium: a game of portraits, and motion that knows when to stop

**How it is built.** Most of the game is a conversation in front of a painted isometric place, with a portrait of whoever is speaking. Art director Aleksander Rostov told GamesRadar that "this is a game of portraits": writers find the mannerisms, voice actors (later) play them, and artists and animators get "their face and gestures." Houses are "extended portraits" too (Lipscombe). The portraits themselves are not one bland headshot. "The truck driver portraits show as their driver's licence ID photos. Whereas the moribund alcoholics' images literally dissolve into sloppy brushwork" (Rostov, qtd. in Lipscombe). Some sequences needed "hefty storyboarding"; everyday movement was often filmed from natural body language, then balanced, in lead animator Eduardo Rubio's work, "between a caricature of strong key poses and the subtlety of minute shifts in psychological stance" (Lipscombe). No storyboard-page total was published.

**Published counts.** Lead writer Helen Hindpere, writing to IGN about *The Final Cut*, confirmed there are **"over a million words"** in the game, that the voiced script stayed "99% the same" as the text release, that narrator Lenval Brown voices around half of it, and that recording took about **14 months**. The 24 skills share that narrator's voice, on purpose, so they would not become "a band of harpies" (Purslow). I found no published portrait count.

**Micro-movements.** This is the most useful published advice in the set. Rostov argues that once the player's attention is on the text, "you're more likely to forgive if the character stops animating in tandem with the dialogue." It is "**better to use animation sparingly in order not to split the player's attention**." When a gesture does matter, "the text tries to counterbalance itself and not duplicate what you've just seen, but instead comments on it" (Lipscombe). The famous example in that piece is not a talking head at all: Harry sitting on the bed, head in his hands, a slight shake of the head, about three seconds, no line. Between speeches, small things do the work — a shuffle of feet, misting breath, a reclining chair (Lipscombe).

**What we should steal.** Still portraits that can change; environments that act like portraits (the landing, the night bus, the FREE sign); and **quiet bodies while a line is being read**. Our 2–3 frame blink and breath loops belong on silent holds and beat panels, not fidgeting under every subtitle. If Jules's hand slips on the couch, the next line can notice it, rather than the same panel trying to say the line and show the slip at once.

### Max Payne 1 and 2: graphic-novel pages instead of video

**How it is built.** *Max Payne* (2001) wanted video cutscenes and could not afford them. "There was no budget for that, so graphic novel panels were used as an alternative method of storytelling," says Kiia Kallio, who led the panels (Love). Sam Lake had pitched the form with heavily Photoshopped pictures of himself. Studio development director Markus Mäki later said the form had two virtues: "the nuances are there in the head of the reader," harder to reach then with in-game or prerendered cinematics, and the pages were easy to rearrange — a plot change might mean "a day or two instead of a week of doing cinematics" (Edge Staff). Early boards were photographs under watercolor paper on a light table, painted by hand, then scanned. That worked "when the script contained about **50 pages**." When "the graphic novel pages grew beyond **100** — with no end in sight," Kallio switched to a custom Photoshop watercolor filter so pages could be revised when levels changed (Love). Peter Hajba added foley to the stills. Friends, family, and people in the building posed for the panels; Lake became Max's face once photographs replaced hand-painted textures (Love; Edge Staff).

**Published counts.** Kallio: the script was about **50 pages** when hand-painting was still enough, and the graphic-novel pages passed **100** with more story still coming (Love). Lake, in a 2008 *Edge* interview later reprinted by GamesRadar, said "the screenplay of the first game was something like **150–160 pages** — for the sequel it ended up being **600**" (Edge Staff). Those two script figures can both be true: Kallio is describing an earlier draft, Lake the finished screenplays. Edward Love, after speaking with Kallio, writes that "**about 250 pages** appear in the final build" of the first game (Love). That 250 is the journalist's figure, not a sentence he puts in Kallio's mouth, so treat it as a reported total, not a signed studio statistic. I found **no published panel or page count for *Max Payne 2***. For the sequel, Hajba said the larger budget meant "real actors as models" and that "**animated cutscenes could be made with motion capture**" (Love). Lake skipped being the face model because the schedule was tighter and "there was much more story" (Edge Staff). I did not find an official published split of how much of *Max Payne 2* is still graphic-novel pages and how much is mocap animation.

**Micro-movements.** The first game mostly does not animate the cutscenes. The still does the acting; narration and foley do the time; the player supplies the in-betweens (Edge Staff). That is the same bet we are making with painted panels and a slow pan.

**What we should steal.** This is the closest cousin to our cutscenes: photo or 3D base, a paint-over, panels at chapter breaks *and* inside a scene, narration over a still, sound on a still, and enough pages that a thought can take more than one picture. Mäki's rewrite speed is a warning to keep our masters layered and reusable, which Graphy already does. We should not copy *Max Payne*'s grim noir tone. The method is the steal; the Fable humor stays ours.

### Detroit: Become Human: capture, branches, and planning — not a panel count

**How it is built.** This is the other end of the budget. David Cage wrote a branching script that, he told Geoff Keighley, can fork "sentence-by-sentence." "The script is about **2,000 pages**. It took a year to write and then a year to film." Once locked, "there's little room for change" (Good). *Wired*, in a February 2018 profile, printed a studio numbers box: **513 characters**, **2,000 script pages**, **35,000 camera shots**, **74,000 unique animations**, **5.1 million lines of code**, and "more than **250** motion capture actors" (Parker). Official Quantic Dream behind-the-scenes footage on the motion-capture shoot, released at launch, describes three kinds of shoot: **performance capture** (body, face, and voice together, in American English, "a hundred days of filming"), **body-only shoots** ("around 250 days"), split into action and "Mo-kit" exploration animation, with shooting lasting "more than a year maybe… one and two years" and "about **300** actors on set." The same film says "Today, Detroit has over **37,000** animations" (*Behind the Scenes*).

Those two animation totals do not match (**74,000** unique animations in the pre-release *Wired* box; **over 37,000** in the official launch BTS). I am not going to pick a winner. They may be counting different things, or the figure may have changed. Report both, and do not plan as if we knew a single official number.

**Storyboards and previs.** I found **no published storyboard-panel count** for *Detroit*. What is published is the planning language around branches, not a Disney-style board total. In August 2018 Cage posted two flowcharts of a Quantic scene and wrote that they show "what a nightmare our games are to write, script, shoot and test" (Cage, qtd. in Garcia). The official mocap film says a shoot is prepared by gathering to look at the sets, grouping the animations, and filming prop work together. The in-game flowchart the player sees at the end of a scene is the cousin of that prep: a map of branches, not a comic strip.

**Micro-movements.** Performance capture is the method: face, hands, body, and voice at once, then retargeted onto the character (*Behind the Scenes*). That is how blinks, eye darts, and weight shifts get into *Detroit*. It is also exactly what we are not going to do for these cutscenes. No figure I found tells us how many mocap days were spent on blinks or idle loops alone.

**What we should steal — and what we should not.** Steal the discipline: lock the board before expensive work; draw the branches (our landing choice, later the wrestle/sit fork) as a flowchart; let a scene end on a lingerable hold with no game-over hammer. Do **not** steal 100 days of performance capture, 35,000 camera shots, or a 2,000-page branching script as a production target for two painted strips. Our faces and hands have to do Detroit-like acting with *Max Payne* tools: stills, inserts, and a few honest loops.

### Ranked "steal this" list

For White Hat, Black Tricks' still-panel cutscenes and Gamer Grok's Godot panel player, in order of how much they should change the next pass:

1. **Still panels as the cutscene language (*Max Payne*).** A painted still, narration or a line, and foley can carry a beat. The player fills in the motion. Pages are cheaper to rewrite than a cinematic. This is already our method; the first game's reported bulk (pages past 100, Love's "about 250" in the build) is the argument for *more* boards, not for motion capture.
2. **Animate sparingly while the player is reading (*Disco Elysium*).** Micro-loops and pans live on silent holds and beat panels. During a line, keep the body quiet, and let the next line comment on a gesture instead of talking over it.
3. **Cut-ins for punches, portraits for talk (*Persona 5*).** A graphic insert does the THUNK, the toad, the can, the dead rider counter. A portrait plus typography can carry lingerable dialogue after the strip (the landing hangout, the rest of the bus ride) without a new wide of Cafe Row.
4. **Same crop, new face, or a changed portrait (*Disco Elysium*, *Max Payne*, *Persona 5*).** "It's hideous" / "...It's perfect" should be two stills, or one still and a short dissolve, not a new set. Portraits can change treatment when a person changes.
5. **Sound on a still (*Max Payne*).** Beep, door creak, THUNK, gulls, bus air. The panel player should be able to time SFX to a cut or a hold, as the current notes already want.
6. **Lock the board, then spend (*Detroit: Become Human*, and Mäki on *Max Payne*).** Flowchart the choice. Don't paint the wrestle and sit branches as full cutscenes until the lead-in strip is approved. *Detroit*'s "year to write, year to film, then little room for change" is a warning, not a schedule to copy.
7. **The place as an extended portrait (*Disco Elysium*).** Night must read as night. The clipboard, the FREE sign, the jammed couch, and the window glass are character acting. This supports the already-noted darker bus, not a new panel target.
8. **Do not steal *Detroit*'s capture pipeline.** Performance capture is how they get micro-movement; it is not how we will. Borrow the *attention* to faces and hands, executed as inserts and 2–3 frame loops.

## 5. What this means for our two cutscenes

### How the targets were chosen

A Guild "scene" is 3 to 10 panels (Hulett). Moving Day's lead-in, as written in `docs/writing/01_moving_day_couch.md` section A, is really a chain of scenes: arrival, the relic, the bet, the jam, Theo, the choice. Eight pictures asked one scene to do the work of six. Twenty-four panels is four scenes of about six pictures, or six scenes of about four — inside the Guild's per-scene range, and inside a short webtoon chapter. Last Bus, from `docs/writing/02_mara_cafe_counter.md` section F and the matching facts in `docs/writing/04_last_bus_essay.md` (B, C, and P2a), is a quieter Ghibli-like ride. It wants holds, not a cut every second. Eighteen panels lets every line from the stop through F8 have a body, and still leaves air.

**The game comparison does not change those targets.** *Max Payne*'s bulk and the Guild's 3–10 panels per scene still argue for 24 and 18, not for going back to 8 and 4. *Detroit*'s 2,000-page script and capture days are not a scale to chase. What the games *do* change is how those beats can be made: not every one of the 24 or 18 needs a new 2208-pixel wide of Cafe Row. Following *Persona 5* and *Max Payne*, the hand inserts, thought-change blinks, slipping fingers, counter close-ups, clipboard, and offered can can be **cut-ins or portraits** on an existing master. Following *Disco Elysium*, lingerable talk after the strip (the landing hangout, later bus lines) can drop to a portrait plus a line. Following Rostov, keep micro-loops off the subtitle whenever we can.

Dialogue below uses only existing lines from those files. I have not written new ones. Gus\* stays off-panel. Optional later (not in the core lists): F9 and the get-off lines; the 04 P2b notebook examine ("App says forty-one riders. Notebook says who.") if this ride is also the Gus interview.

### Moving Day — 24 panels

Reuse the eight painted masters where the camera is already right; split or neighbor them rather than starting over. Mood stays golden hour through the bet, late golden on the stairs, indoor evening from Theo onward, as in `art-work/cutscenes/moving_day_test/NOTES.md`.

| # | Shot | Micro-movement | Line (existing) | Notes |
|---|---|---|---|---|
| 1 | Wide arrival, Front St (existing P1) | Tiny Jules, duffel, gulls; bus at rest | BUS DRIVER: "Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'" (`md_arr_01`) | Slow pan, fade in. Keep. |
| 2 | **New.** Low mid, Jules in the bus doorway | Anticipation: hand tightens on the rail; weight shifts onto the front foot | (silent, under the tail of the driver line) | Insert-friendly. Grounded stance, no cute pose. |
| 3 | Feet on the curb (existing P2) | Follow-through of the step; duffel strap in the hand | JULES: "Bye, dorm. Hello, apartment above a laundromat." (`md_arr_02`) | Keep. Slow zoom to the couch. |
| 4 | **New.** Insert, Jules's hand on the FREE sign | Fingertips under the lettering; a small head tilt down | (silent; he is already reading) | Hand insert. |
| 5 | Sign insert (existing P3 left) | Eyes on the words | JULES: "'Free if you can get it upstairs.' That's not a sign. That's a quest." (`md_arr_03`) | Keep as the left of the pair, or its own panel. |
| 6 | Stamp insert (existing P3 right) | Thumb on the inked stamp | JULES: "'Property of Harbor Community College.' It's older than the university. It's a relic." (`md_arr_04`) | Keep. Small gap after, as the current notes already want. |
| 7 | **New.** Tight on Jules, same sidewalk | Thought-change blink; eyes drop from the stamp to the couch; a breath | (silent beat) | No gag. This is the pause before the feeling. |
| 8 | Close-up, Jules (existing P4, first still) | Mouth set, hand still on the armrest | JULES: "It's hideous." (`md_arr_05`, first half) | Split the current P4. |
| 9 | Same lens, a few inches of follow-through (existing P4, second still) | The smirk lands; shoulders drop; a breath out | JULES: "...It's perfect." (`md_arr_05`, second half) | 0.3 s dissolve from 8, as the current notes say. No gag. |
| 10 | **New.** Laundromat doorway, first | Anticipation: Mara's hands on the basket rim; warm light; she is about to speak | (silent, or the first look) | Basket tag can already be readable. |
| 11 | Mara in the doorway (existing P5) | Weight in the door; basket against her hip; amused eyes | MARA: "You're the new kid above the laundromat? That couch is NOT making it up those stairs." (`md_arr_06`) | Keep. Pan from Jules's shoulder to her. Stay on the established 180. |
| 12 | **New.** Two-shot or hand-level | Jules's offer-hand, small and not theatrical | JULES: "Bet you a latte." (`md_arr_07`) |  |
| 13 | **New.** Mara sets the basket down | She frees a hand; a chin tilt; the basket follows through onto the step | MARA: "Oh, you're on. I'll even spot you. I've got forty minutes on the dryer." (`md_arr_08`) |  |
| 14 | **New.** Both of them at the couch, low | Anticipation of the lift: hands plant on the fabric, a shared breath, feet set | (silent) | Jules's stance stays practical and masculine. This is the missing "get ready." |
| 15 | **New.** The first heave, mid | Action: legs drive, necks strain, the couch rises an inch | (silent; a grunt is SFX, not a new line) |  |
| 16 | Stair shove with face insets (existing P6 wide + insets) | Mouths wide; hands shoving; Dutch tilt as now | MARA: "Pivot. PIVOT!" (`md_arr_09`) | Keep the insets. Toad not yet. |
| 17 | **New.** Insert, slipping hands or Jules's grimace | Fingers lose the fabric; follow-through of a failed push | JULES: "Why is it heavier going UP?" (`md_arr_10`) | Funny, not chibi. |
| 18 | **New.** Mid, Mara resetting her grip | She blows a strand of hair or replants her hands (secondary action); a dry head tilt | MARA: "Gravity's a tenured professor. It doesn't have to explain itself." (`md_arr_11`) |  |
| 19 | Thunk (existing P6 hit + toad) | Bodies rebound; the couch jams | JULES: "...It's stuck." (`md_arr_12`) | Hard cut, THUNK, toad. The one gag. |
| 20 | **New.** Same landing, after | Breath out; shoulders drop; Jules's head hangs a second | MARA: "It's not stuck. It lives here now." (`md_arr_13`) | No new chibi. Let the joke finish. |
| 21 | **New.** Mara claims one end | Weight drops onto the cushion; the couch bounces (follow-through); she settles | MARA: "Honestly? Great couch." (`md_arr_14`) |  |
| 22 | **New.** 3A door, a sliver of warm light | Anticipation: door moves; two cans enter before the face; door-creak SFX | (silent) | Theo is about to arrive from his established side. |
| 23 | Theo in the doorway (existing P7) | Cans held like trophies; mock-epic face; border break as now | THEO\*: "Halt! Who disturbs the landing?" (`md_arr_15`) | Keep. Then, in lettering stages or a neighbor still, `md_arr_16` and `md_arr_17`: "Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all." / "Theo. 3A. I come bearing ambrosia." *(holds out a soda)* "It's cream soda. The gods were flexible." If 16 and 17 want their own pictures, steal them from the floor before you steal hand inserts. A tight insert of the offered can is the first one to add. |
| 24 | Landing hold (existing P8) | Jules's hand hovers near the can; Mara has claimed her end; a slow breath loop | MARA: "Take the soda, new kid. You owe me a latte." (`md_arr_18`), then the choice prompt | Fade, lingerable, **no auto-advance**, no chibi. Choice buttons are real UI, not painted forever. |

**If you have to cut to the floor of 20:** merge 5–6 back into the current paired P3, merge 12–13 into one bet panel, and play `md_arr_16`–`17` as lettering stages on panel 23. Do not drop 2, 4, 7, 8–9, 14, 17, or 22.

### Last Bus — 18 panels

Reuse the Cafe Row night set and the four existing cameras, but **print the bus darker**. Graphy's own notes already name the problem: the yellow body is picking up cabin and shelter light, and the paint pass's gold route-accent is too cheerful for 23:31. Lower the cabin, keep the shelter tube as a cool key, let the sodium lamps be a warm fill, and keep shadows a violet-navy, never black. Gus\* stays off-panel.

Lines are from `docs/writing/02_mara_cafe_counter.md` §F and from `docs/writing/04_last_bus_essay.md` (eb_g1 in B; the ride itself is also 04 P2a).

| # | Shot | Micro-movement | Line (existing) | Notes |
|---|---|---|---|---|
| 1 | **New.** Empty Cafe Row stop, same bg camera, darker grade | Timetable (LAST BUS 23:45) may flutter on a 2–3 frame loop; no people yet | (silent) | Slow push, fade in. Night first, bus later. |
| 2 | **New.** Mid, Mara at the shelter after close | Weight on one hip; a breath; a blink; she looks down the street | (silent) | She is off shift, in her everyday clothes. No pose-for-the-camera. |
| 3 | **New.** Jules approaching along the sidewalk | Silhouette first; hands in hoodie pocket; a weight shift in the walk | (silent) | Keep his approach side consistent with Front St. |
| 4 | Mid-wide, shelter and street (existing LB1, darker) | Her head turns; a thought-change blink; a small smile. His hands stay in his pockets | MARA: "Look at you. A night creature." (02 §F, Familiar) | Keep the camera. Darker grade. |
| 5 | **New.** Both of them, looking off-panel | Anticipation: eyes catch a bloom of light; a slight lean forward; no blink | (silent) | Headlights, not the whole bus yet. |
| 6 | **New.** The bus arrives, door opening, **darker body** | Door folds; a hand (no face) may rest on the doorframe; cabin light spills but does not bleach the street | GUS\* *(off, from the door)*: "Harbor loop. Sit anywhere." (`eb_g1`) | Vehicle screen direction stays consistent from 5 to 6 to 8. |
| 7 | Curb, the two of them and the bus (existing LB2, darker) | She tips her head toward the door; he may hike the duffel or keep his hands pocketed | MARA: "Closers ride the last bus. Every night. Count us." (02 §F) / MARA: "Last bus. Gus doesn't wait, so don't make him." (02 §F, Scripted) | Two existing lines, two lettering stages on one picture is fine. Darker bus. |
| 8 | **New.** Insert, boarding | Jules's hand on the rail; weight up the step; Mara a step ahead | (silent) | Follow the same left/right as panel 7. |
| 9 | **New.** Aisle, they walk in | They settle past empty seats. Do **not** invent faces for the dish guy or the nurses; at most, quiet unidentifiable shapes in the back, or leave them off-panel | MARA: "Every night. Me, the dish guy, two nurses off the clinic shift." (F1) |  |
| 10 | Counter insert (existing LB3, tighter and darker) | They pass the box; it beeps; the numbers do not change | MARA: "See the rider counter by the door? Dead for weeks. Beeps, then nothing." (F2) | Time the beep SFX to the cut. Sets `heard_bus_detail`. |
| 11 | **New.** Jules, a glance at the box | Small head tilt, a squint; no joke in the face | JULES: "So it counts zero." (F2a) | Split out of current LB3. |
| 12 | **New.** Mara and the box | A one-sided smile; she flicks the counter with a knuckle, then lets go | MARA: "It counts zero *with confidence*. Like the dean." (F2b) | The one wry beat. Then we get quieter. |
| 13 | **New.** Clipboard insert, dash or door, Gus\* off-panel | A hand (no face) or just the prop; coffee ring; tally marks. No readable names | MARA: "Driver keeps a clipboard tally. Nobody ever asks for it." (F3) | If this ride is also the Gus interview, 04 P2b can replace or follow this later. Default ride stays on F3. |
| 14 | **New.** Mid, they have not quite sat, or have just sat | She looks at him, then away; a small weight shift into the seat | MARA: "So when the dean says 'empty'... he means 'not counted.'" (F4) | No gag, no chibi. A little heavier. Hold a breath. |
| 15 | **New.** Wider, more empty space | Shoulders settle; a slow blink; the town starts to move in the glass | MARA: "...You can just ride. I like the quiet part." (F5) | Beat-panel energy. |
| 16 | Through the window (existing LB4, darker glass, less cabin punch) | She looks out; lights slide by; his profile is still, not pressed against her | MARA: "This is my favorite part of the day. Nobody needs anything from me for eleven minutes." (F6) | Keep the camera; fix the overlap Graphy already flagged if you can. Very slow pan, as in the current notes. |
| 17 | **New.** Same seat, a little closer on Jules | He almost speaks; a hesitant hand; a thought forming | JULES: "Want me to stop talking?" (F7) |  |
| 18 | Same window, then a hold (existing LB4 can be re-used with a new pose) | Silent beat: she does not look at him at first; a blink; then a small smile, back to the glass | MARA: "You weren't talking." *(beat)* "Keep doing that." (F8) | Lingerable, **no auto-advance**, no gag, no music sting implied. A breath loop can live here. |

**If you have to cut to the floor of 16:** merge 2–3 into one approach picture, and play F7 and F8 as lettering stages around a silent hold on a single window still. Do not drop 5, 8, 11–12, or the darker grade.

Optional later, not in the 18: F9 ("Old video store..."); the get-off lines; 04 P2b's notebook ("App says forty-one riders. Notebook says who.") as a quiet examine with no joke on top, names unreadable.

---

## Graphy 2 checklist (reuse on every cutscene)

Copy this next to the painting list. If a panel fails two or more items, it wants a neighbor panel or an insert, not more rendering time.

**Hands and props**

- [ ] Is there a grip, a release, or a fidget that deserves its own insert?
- [ ] Is the prop doing something (basket, couch, rail, counter, can, clipboard), and does the next panel show the follow-through?
- [ ] Gus\* is off-panel: voice, hand, or clipboard only. No invented face.

**Body**

- [ ] Anticipation, action, and follow-through are not all asked of one picture.
- [ ] Weight is on one foot or the other, not equally on both, unless they have just planted for a lift.
- [ ] A breath is visible on holds (shoulders, chest, a small settle).
- [ ] Jules reads as grounded and masculine in his default hoodie and cap. No cute lean, no costume.

**Eyes and head**

- [ ] Blinks happen for a reason (head turn, thought-change, or emotion), not on a two-second timer.
- [ ] Eye darts have a target (sign, stamp, couch, Mara, headlights, counter, window).
- [ ] Head tilts are small punctuation, used sparingly.

**Panel grammar**

- [ ] One new idea per panel. Neighbor lines get neighbor pictures, or clearly staged lettering beats.
- [ ] Beat panels exist where a feeling needs air (hideous → perfect; stuck → "lives here now"; "stop talking" → "Keep doing that").
- [ ] Chibi or big-expression only on the one comedy beat (the toad). Never on the landing hold or the last-bus window.
- [ ] Screen direction and the 180-degree line match the previous panel, unless a cutaway insert has honestly reset it.
- [ ] The silhouette reads at 800 px wide: who it is, and what they are doing.
- [ ] The eye is led down the strip (gaze, stair, reaching hand, or a little air at the bottom).
- [ ] Night scenes are actually night. If the bus looks like late afternoon, darken the body and the cabin before painting more gold.

**Tone**

- [ ] Fable-playful on Moving Day; warm and a little wry on the counter; quiet on the window.
- [ ] A joke can come *before* a sincere beat, not on top of it.

---

## Engine notes for Gamer Grok (Godot panel player)

Adapt `art-work/cutscenes/moving_day_test/panel_player_example.gd`. Do not edit `godot_slice/` from this brief; Gamer Grok brings the player in.

The current player is already right about the big motions: show the 2208×1242 master in a 1920×1080 clip box, tween a slow pan and a gentle zoom with `TRANS_SINE` / `EASE_IN_OUT`, fade on place changes, hard-cut on jokes, and do not auto-advance a hold. The density pass needs three more habits.

**1. Lettering stages on a still.** Several new "panels" are the same camera with a new pose or just a new line (Moving Day 8–9, 23's ambrosia lines, Last Bus 7, 17–18). Support more than one line beat per texture: hold, swap the subtitle, optionally cross-dissolve to a neighbor still at the same crop. Prefer in-engine text over lettered PNGs, as the current notes already say, for VO and localisation.

**2. Two- or three-frame micro-loops.** This is the cheap way to get breath and fidgets without a full animated cutscene. *Disco Elysium*'s art director is worth obeying here: once the player's attention is on the text, spare animation is better than a body competing with the line (Lipscombe). Put the loops on silent holds and beat panels (Moving Day 7, 21, 24; Last Bus 1, 2, 15, 18). During a spoken line, prefer a still, then a new still or a cut-in, rather than a twitch under the subtitle. Layer a tiny `AnimationPlayer` or a three-frame `Sprite2D` over the still, or swap three painted versions of the same crop:

- a blink (down, closed, up — timed to a thought-change, not to a clock);
- a finger tap or a duffel-strap settle;
- a breath: shoulders up one frame, down two;
- a timetable flutter or a gull, already invited in the Moving Day notes.

Two or three frames is enough. Loop them slowly, with a pause between cycles, so they don't read as a twitch. Never put a loop on a heavy beat that should feel still for its own sake; a single blink, once, is better there than a cycle.

**3. Inserts and air.** Keep the 0.15 s overshoot pop for face and toad insets. Give beat panels a little extra hold (0.4 to 0.8 s of silence before the next line) and a slightly slower zoom, closer to the current panel 8 "slow breath" than to the panel 6 punch-in. Last Bus 16–18 should remain lingerable, like the build's ride: `[E]` gets off, the game never ends it for you.

Lighting in the player: last-bus textures should already be darker when they arrive. Don't try to fix a too-bright bus with only a multiply overlay if Graphy can reprint the masters.

---

## Works Cited

Adobe. "12 Principles of Animation." *Adobe Creative Cloud*, https://www.adobe.com/creativecloud/animation/discover/principles-of-animation.html. Accessed 5 Dec. 2026.

British Board of Film Classification. "The Boy and the Heron." *BBFC*, https://www.bbfc.co.uk/release/the-boy-and-the-heron-q29sbgvjdglvbjpwwc0xmde3mtkz. Accessed 5 Dec. 2026.

Choi, Tae-beom. "'살인적 노동강도' 웹툰작가 돕는 'AI 금손'...작업시간 70% 단축." *Unicorn Factory / Money Today*, 30 Jan. 2024, https://www.unicornfactory.co.kr/article/2024012718440982854. Accessed 5 Dec. 2026.

Edge Staff. "Max Payne Turns 20: Remedy Entertainment Looks Back on the Making of Its Iconic Action Game." *GamesRadar+*, 23 July 2021, first published in *Edge*, no. 195, 2008, https://www.gamesradar.com/making-of-max-payne-20th-anniversary/. Accessed 5 Dec. 2026.

Garcia, Janet. "Here's the Horrific Level of Detail That Went Into Detroit: Become Human's Story." *PlayStation LifeStyle*, 29 Aug. 2018, https://www.playstationlifestyle.net/2018/08/29/detroit-become-human-story-took-careful-complicated-planning. Accessed 5 Dec. 2026.

Good, Owen S. "Detroit: Become Human's Script Is 2,000 Pages Long." *Polygon*, 14 June 2017, https://www.polygon.com/e3/2017/6/14/15803834/detroit-become-humans-e3-2017-script-david-cage/. Accessed 5 Dec. 2026.

Hulett, Steve. "Production Board Schedules." *TAG Blog*, The Animation Guild, 25 June 2007, http://animationguildblog.blogspot.com/2007/06/production-board-schedules.html. Accessed 5 Dec. 2026.

Hulett, Steve. "Storyboard Deadlines … Storyboard Timelines." *The Animation Guild*, 16 Mar. 2016, https://animationguild.org/storyboard-deadlines-storyboard-timelines/. Accessed 5 Dec. 2026.

JustWatch. "WALL·E." *JustWatch*, https://www.justwatch.com/uk/movie/wall-e. Accessed 5 Dec. 2026.

Kelly, Shawn. "Blink for a Reason: Acting Advice from ILM Lead Animator Shawn Kelly." *Animation Mentor*, 23 July 2019, https://www.animationmentor.com/blog/blink-for-a-reason-acting-advice-from-ilm-lead-animator-shawn-kelly/. Accessed 5 Dec. 2026.

Khaw, Cassandra. "Let's Talk about Persona 5's Menus." *Eurogamer*, 19 Apr. 2017, https://www.eurogamer.net/lets-talk-about-persona-5s-menus. Accessed 5 Dec. 2026.

Lannom, S. C. "What is the 180 Degree Rule in Film & How to Break It." *StudioBinder*, 5 Mar. 2025, https://www.studiobinder.com/blog/what-is-the-180-degree-rule-film/. Accessed 5 Dec. 2026.

Lipscombe, Daniel. "Disco Elysium Comes to Life Once the Talking Stops: ZA/UM Details Its Approach to Creating a Truly Expressive RPG." *GamesRadar+*, 22 Nov. 2019, https://www.gamesradar.com/disco-elysium-comes-to-life-once-the-talking-stops-zaum-details-its-approach-to-creating-a-truly-expressive-rpg/. Accessed 5 Dec. 2026.

Love, Edward. "20 Years On, Max Payne Is as Stylish as Ever." *Eurogamer*, 1 Aug. 2021, https://www.eurogamer.net/20-years-on-max-payne-is-as-stylish-as-ever. Accessed 5 Dec. 2026.

McCloud, Scott. *Understanding Comics: The Invisible Art*. Kitchen Sink Press, 1993.

Nettoon. "Reading Direction and Eye Flow on a Tall Canvas." *Nettoon*, 31 Oct. 2026, https://nettoon.one/layout/reading-direction-and-eye-flow-on-a-tall-canvas/. Accessed 5 Dec. 2026.

Parker, Laura. "David Cage, a Videogame Developer Who Finds Power in Pathos." *Wired*, 16 Feb. 2018, https://www.wired.com/story/david-cage-detroit-become-human/. Accessed 5 Dec. 2026.

Purslow, Matt. "Disco Elysium: Bringing a Million Words to Life for The Final Cut." *IGN*, 9 Feb. 2021, https://www.ign.com/articles/disco-elysium-the-final-cut-voice-acting-console-release. Accessed 5 Dec. 2026.

Quantic Dream. "Behind the Scenes - Detroit: Become Human (Motion capture)." *YouTube*, 28 May 2018, https://www.youtube.com/watch?v=8136CxSh5Ps. Accessed 5 Dec. 2026.

Reggy. "Persona 5's Animated Cutscenes Make Up 1 Hour, Other Anime Details." *Persona Central*, 1 Sept. 2016, https://personacentral.com/persona-5-animated-cutscenes-total-1-hour-anime-details/. Report of an interview with Toshiyuki Kono in *Weekly Famitsu*, no. 1448. Accessed 5 Dec. 2026.

St. James, Emily. "Ralph Breaks the Internet: How Storyboards Helped Make the Movie Great." *Vox*, 20 Nov. 2018, https://www.vox.com/culture/2018/11/20/18099001/animated-films-storyboards-script-story-ralph-breaks-the-internet. Accessed 5 Dec. 2026.

Tan, Melvyn. "5 Things We Learned About Anime Production From The A-1 Pictures Special Talk Show." *Anime Trending*, 7 July 2020, https://anitrendz.net/news/2020/07/07/5-things-we-learned-about-anime-production-from-the-a-1-pictures-special-talk-show/. Accessed 5 Dec. 2026.

Thomas, Frank, and Ollie Johnston. *Disney Animation: The Illusion of Life*. Abbeville Press, 1981.

Thompson, Derek. "Exclusive: The Storyboards of WALL-E." *Rotten Tomatoes*, 17 June 2015, https://editorial.rottentomatoes.com/article/exclusive-the-storyboards-of-walle/. Accessed 5 Dec. 2026.

Tokuma Shoten. "君たちはどう生きるか." *tokuma.jp*, https://www.tokuma.jp/book/b635316.html. Accessed 5 Dec. 2026.

Tokuma Shoten. "宮﨑駿監督10年ぶりの最新長編アニメーション「君たちはどう生きるか」。手描き絵コンテやイメージボードが書籍で読ける！" *PR Times*, 13 Oct. 2023, https://prtimes.jp/main/html/rd/p/000000602.000016935.html. Accessed 5 Dec. 2026.

YLab Academy. "웹툰 작업량, 얼마나 해야하나요?" *Facebook*, 9 May 2026, https://www.facebook.com/reel/4002441999891308/. Accessed 5 Dec. 2026.
