# Manhwa and webtoon backgrounds and cutscenes

A research brief for Graphy 2, written Sat Dec 5, 2026 (America/Los_Angeles).  
Owner: Chief of Staff. Art lead: Graphy 2. Engine work stays with Gamer Grok.  
This page is research and a proposed style test. Nothing here goes into `godot_slice/` until Gamer Grok brings it in.

**Issac's ask (Dec 5):** help Graphy make graphics, and look into manhwa and webtoons for backgrounds and cutscenes.

**House rules, in short:** only Gamer Grok edits `godot_slice/`. Drop finished art in `art-work/`. Don't push the game to GitHub. Stills from real webtoons are **reference only** — never copy them into the game, never trace a published panel, and never ship a photo or 3D stock asset you don't have a clear right to use. Product photos from Buy Bot stay reference only, same as today.

---

## How this fits our look

Our look is already set in `art-work/ART_DIRECTION.md`: storybook realism. Real sizes, real light, and real materials, but warmer and a little exaggerated. Fun comes first. Humor is Fable-style: playful, a little ridiculous, never too serious. We draw on Greek gods, knights, adventure, and sci-fi. We skip edgy dark-arts styling. Jules stays grounded and masculine in his everyday clothes; costumes are for special events only.

The palette stays ours: coral `#FF3D6B` on things you can ride or climb, gold `#FFCC40` on ledge ends and hero trim (`docs/research/next_gen_look_reference.md`). Heavy story beats change the lighting, not the outfits (`docs/research/darkness_tone_guide.md`). A joke can come *before* a serious beat, never on top of it.

Manhwa and webtoons are useful here because they are already full-color, already built for a screen, and already good at two things we need: rich places that can be reused, and story beats told as a sequence of stills with a clear rhythm (Laurent; Multic). We are not turning Harbor End into a phone comic. We are borrowing methods, then applying them in Godot 4.7 with our own town, our own characters, and our own tone.

---

## 1. How webtoon artists build backgrounds

Professional Korean webtoon pipelines often treat backgrounds as their own job, after the characters are drawn. On *Omniscient Reader's Viewpoint*, the Sleepy-C team described a pre-production pass that gathers characters, **3D models**, materials and designs, then a later background pass, with lighting directed to match the episode (Pena). That is close to what we can do: Graphy already builds rooms and people in 3D, then lights them.

### Paint over a 3D base (the main method)

This is the standard modern method. The artist blocks a room or street in 3D, picks a camera, renders a still, then paints over it so it matches the comic (O_kids, "5 Ways"; O_kids, "Webtoon #10").

Common tool chains, from simpler to heavier:

1. **One app.** Drop a 3D background into Clip Studio Paint, pick an angle, extract lines, then grade the color (O_kids, "5 Ways").
2. **A modeler plus a paint app.** Build or dress the set in a 3D program, export the view, then paint. A Japanese background artist writing for Tate Lab notes that in current webtoons, especially Korean ones, many backgrounds are built in SketchUp, in part because line, shadow, and texture can be exported separately and the "too-3D" look is easier to knock back (Tate Lab).
3. **A full render, then paint.** The same writer and O_kids both describe a path that renders the model with a proper lighting tool, then composites in a paint program so the artist is not inventing every shadow by hand (O_kids, "Webtoon #10"; Tate Lab).

**What we should use.** We already model and render in **Blender** and in a **Godot 4.7.2 scratch project** (not `godot_slice/`). That is the right path. SketchUp is widely used in the industry, but the unpaid SketchUp Free plan is the wrong default for a game we may ship: treat it as a reference for *how* studios work, not as our tool, unless Issac later buys a license that clearly allows this use. Blender is free to use for any purpose, and work you make with it is yours (Blender Foundation, "FAQ"; Blender Foundation, "License").

The finish that makes a 3D still look like a comic, not a screenshot:

- Extract or draw a **line pass** so edges read like ink, then set line weight to match our characters (Clip Studio can "Convert to Lines and Tones"; Blender and Godot can output a similar edge or clay pass that you ink over) (O_kids, "5 Ways").
- Export **color, shadow, and line as separate layers** when you can, so you can recolor shadows without rerendering the whole set (Tate Lab).
- **Grade the color** with Multiply, Overlay, and Add layers so the still matches the people in front of it. This is the step artists say matters most; a raw 3D render usually looks stiff until it is graded (O_kids, "5 Ways").
- Add a few **hand-painted extras** the model didn't have (clouds, a poster, steam from a cup). O_kids does this even when the 3D lighting is already close (O_kids, "5 Ways").

Don't drop an unpainted stock set behind Jules and Mara. A common complaint about weak webtoon backgrounds is that the 3D still looks like a catalog, and the people look drawn on top (see the caution in "Webtoon Backgrounds: Right and Wrong," which argues the 3D has to be brought into the same style as the figures). Our rule is the same as Nettoon's: use 3D as a **base, not a finish**, and keep line weight, detail, and color consistent so the world feels like one piece (Nettoon, "Using Reference").

### Photo-bash, and the ethics

Photo-bash means combining photographs (or pieces of them) into a new background, then painting until it holds together. O_kids lists it as a real method, and is blunt about the catch: you have to own the photo or have a clear right to use it, or you risk a copyright strike. You also have to match the horizon to the characters, often blur the photo so it doesn't look more real than the people, and grade it into the same colors (O_kids, "5 Ways").

Nettoon, a general craft guide, is a good ethics checklist (this is not legal advice):

- A photograph is usually protected. Tracing someone else's photo closely and publishing it can be a legal and ethical problem.
- Safer sources: photos you took, images with a clear license that allows this use, or photos you only study and do not copy.
- Combine several sources, change the angle and details, and put your own style on the result, so the picture does not mirror any one photo.
- Don't copy another comic's panel, pose, or distinctive design. Learn the approach, then make your own (Nettoon, "Using Reference").

**Our rule.** Photo-bash only from (a) photos we took, (b) CC0 or other clearly free photos (Poly Haven is already in our city textures; all of their assets are CC0 and may be used commercially without credit, though credit is kind) (Poly Haven), or (c) Issac's room-reference photos, which stay **private reference** and must never be published. Buy Bot product photos stay reference only. Webtoon stills stay reference only. If a background still looks like a real listing, a real campus, or a published comic, it is not finished.

### Line-art filters on 3D

Clip Studio can turn a 3D layer into lines and tones, or run an artistic filter that thins the lines (O_kids, "5 Ways"; O_kids, "Webtoon #12"). The point is not the brand of filter. The point is: get a clean edge pass, then adjust thickness so a window frame and a face don't fight each other. In Blender, a similar result comes from a grease-pencil line pass or a simple "clay plus edges" render that you ink in Krita. In Godot, a thin outline or a captured still that you ink over does the same job. Use it on **cutscene stills and painted backgrounds**, not as a heavy ink outline on the live 3D town (our in-game look is storybook light on real materials, not a full cel-shaded comic).

### Flat color plus gradient lighting, glow, and bloom

Many webtoon scenes, especially talky or funny ones, don't use a fully painted street. They use a simple color field, a soft gradient, and a little glow to set the mood, and they keep the detail for the faces (O_kids, "5 Ways," on simple and textured backgrounds). Laurent notes that full color is the default in manhwa, so a shift in palette can mean memory, numbness, or a change of feeling without a caption.

Rachel Smythe, on *Lore Olympus*, chose bright color on purpose because the series would take years, and she still gets "a tiny little rush of serotonin" when a panel of Persephone is colored and "she glows" (Kaplan). That is a useful lesson for us: pick lighting we enjoy living with. Our golden-hour "Fable look," warm window glow `#FFA45A`, and last-bus night already do this. Glow and bloom should feel like honey light and neon, never a grimdark haze.

### Reuse one background, change the light

This is the big time-saver. O_kids points out the best thing about a 3D set: you don't rebuild the street for every panel. You change the light in the 3D file and render again (O_kids, "5 Ways"). We already have time-of-day moods in `ART_DIRECTION.md` (dawn, morning, day, golden hour, sunset, blue hour, last-bus night) plus a quieter "heavy-beat" mood. One Cafe Row set, one landing, one basement, and one bus stop can cover a whole chapter if the camera and the light do the acting.

Seoul's late-2026 gift of free SketchUp city sets on ACON (cafes, convenience stores, night views) is a reminder that everyday indoor and outdoor places are treated as reusable kits, with night and neon as a second lighting pass. Those Seoul landmark files need a credit to Seoul City and the Seoul Business Agency, and they are Seoul, not Harbor End, so we should not drop them into the game. The *idea* — one kit, several times of day — is what to take (Haps Staff).

---

## 2. Vertical-scroll pacing, and how it becomes a game cutscene

In a printed comic, the page turn is the pause. In a webtoon, the **gap between panels** is the pause (Multic; ComicInk; Nettoon, "Storytelling"). Readers only see a slice of a tall page at a time, so the artist controls rhythm with:

- **Panel size.** A wide establishing shot slows you down. A stack of tight close-ups speeds you up.
- **The gap.** No gap feels instant. A short gap is normal time. A tall empty gap is a held breath, a joke's pause, or a change of place (Multic).
- **The reveal.** End one panel on a question, leave space, and put the answer where it lands in the middle of the screen (Multic; ComicInk). Comedy often parks the punchline *below* the setup so you can't skip ahead (Nettoon, "Storytelling").
- **One idea per stop.** A phone shows about one or two panels at a time. Each stop should be one beat: a face, a line, a reveal (ComicInk).
- **Variable rhythm.** Action starts at a medium pace, speeds up, then cools down. Impact still gets a larger panel and a short pause. Dialogue that matters gets a reaction panel; skipping it feels rushed (Multic).

### How to translate that into our cutscenes

We are not asking the player to scroll a phone. We *are* asking them to feel a rhythm. These are the good translations:

| Webtoon tool | Game version that stays simple |
|---|---|
| A tall gap before a reveal | A short hold, or a slow fade, before the next still. Let the player click or wait. Don't auto-rush the landing couch. |
| A wide establishing panel | A still of the block, with a slow pan or zoom. |
| A stack of close-ups | A few tight shots of faces, cut on the line, not all on screen at once. |
| Punchline parked below the setup | Show the setup, a small pause, then the gag (Theo's "ambrosia," the couch "living here now"). |
| Reaction panel | Hold on Mara or Jules after a line. Our faces already have expressions to act with. |
| A full-width splash | One large still, letterboxed if we want, no extra UI. |
| Backgrounds that simplify as talk starts | First shot of a scene is the full room; later talk shots go softer or plainer behind the faces (Multic). |

Four cutscene shapes, from cheapest to fanciest:

1. **Still-panel cutscene.** A sequence of painted or rendered stills, one after another, like a short comic. Best first bet.
2. **Slow pan and zoom on a still.** The "Ken Burns" move: the camera creeps across a wide painting. Cheap, and it feels alive.
3. **Parallax layers.** A near layer (awning, bus, people), a mid layer (shopfronts), a far layer (hills, sky) move at different speeds. We already have mountain layers in `art-work/backdrops/`.
4. **Comic panels on the screen.** Two or three frames share the screen, or a new panel slides in over the last one. This is the *Ultimate Spider-Man* trick (see below). Use it for moving day and for the Hearing's testimonies, not for every chat.

Playable scenes (the jammed couch, lingering on the landing, the last bus) should **leave this presentation and return to the live 3D world** so the player can stay as long as they want. The design doc already says the game does not rush those evenings.

---

## 3. Signature effects we can use (and where to hold back)

- **Speed lines.** O_kids uses motion blur and diagonal speed lines when a character is in a hurry (O_kids, "5 Ways"). Multic notes that downward lines go with a scroll, and diagonal lines pull the eye. In our game, keep them for short bursts: wrestling the couch, a skate or run, a startled gull. Playful, not grim. A soft overlay on a still or a SubViewport is enough.
- **Screen tones and dots.** Hi-Fi Rush (and *Spider-Man: Into the Spider-Verse*) use oversized halftone dots and duotone-style lines so a 3D world reads like a printed comic (Purchese). A *light* dot or paper texture on cutscene stills can help. Don't pour it over the live town, and don't use it to make Harbor End look dirty or noir.
- **Chibi / SD comedy panels.** Super-deformed, big-head reaction shots are a classic comedy beat: setup, a small pause, then a large reaction (Multic, "Comedy Rhythm"). This fits Issac's Fable tone perfectly — a little ridiculous, then back to normal. Use them for the couch, cafe banter, and Theo's epic recitations. **Never** on a heavy beat (the Hearing's quiet moments, a Witnessed scene, a greyed name). The world stays playful; the dark moment lives in ordinary things, plainly framed.
- **Dramatic close-ups.** Hold the face. *True Beauty* even uses a run of close-ups and then a full-body reveal as a timed joke (Laurent). We already want faces that act. Cutscene close-ups should use the same Jules, Mara, and Theo models, grounded clothes, and a soft background.
- **Color-coded emotional lighting.** Manhwa often shifts the whole palette to show a feeling (Laurent). *Lore Olympus* leans on bright color and glow (Kaplan). We should map feelings to **our existing moods**, not a new rainbow: golden hour for welcome and wonder; warm cafe light for talk; last-bus blue and window glow for late quiet; the heavy-beat mood (coral and gold still present, but dimmer, warm navy-brown shadows, never black or purple) for the Hearing's serious turns.

---

## 4. Reference titles: what to steal (ideas only, never art)

Stills from these series are reference. Do not copy panels, characters, logos, or layouts into the game.

**Solo Leveling (art: Jang Sung-rak / DUBU, REDICE Studio).** Known for scale, creature silhouettes, and dungeon spectacle more than for everyday faces (Laurent; OtakuKart on DUBU's influence). Steal: a rare, large "wow" still when a space should feel huge (the Hearing chamber, a night view down Front St), plus strong silhouettes. Do not steal: power-fantasy gloom, or making Jules look like a raid boss. Everyday Harbor End should stay friendly.

**Omniscient Reader's Viewpoint (art: Sleepy-C team).** A studio pipeline that boards the episode, gathers 3D and other materials up front, then splits character, background, and lighting work. The team also talked about showing big events at the scale of the Korean peninsula and about drawing characters' inner life; one interviewer even joked they learned the Seoul subway from the comic (Pena). Steal: pre-plan each cutscene as a board; build a 3D set first; let ordinary transit (our Harbor Transit bus, the last-bus stop) feel specific and real. A "system" or constellation overlay, if we ever need one for a hack or a lab, should stay bright and clever, not sinister.

**Lookism (Taejun Pak) and Viral Hit.** Long-running dramas built around school, streets, and fights in everyday Korean city spaces (WEBTOON, *Lookism*; Park's other street-fight work includes *Viral Hit*). Steal: treat Cafe Row, the campus walk, and a gym or alley as stages that already have a life, not as empty sets. People, signs, and shops stay in the shot. We have Weak Hero (below) for the actual fight craft; use these two as "campus and city as a real place" references, not as a look to duplicate.

**Weak Hero (art: SEOPASS / RAZEN).** Grounded high-school fights with no magic. Impact is sold with geometry and a heavier line on the hit, not with energy blasts (Laurent). Steal: for any punch-up on the cafe steps or in a side yard, keep the space ordinary and readable, and let the hit panel be a little bolder than the setup. No aura, no dark-arts flourishes.

**True Beauty (art: Yaongyi).** Soft color, careful faces, and scroll timing that can turn a reveal into a joke (Laurent). Steal: gentle color on hangout scenes; a close-up, a pause, then a full shot for a gag. Keep makeup and "public vs private" identity themes as a craft lesson, not as a costume change for Jules.

**Tower of God (SIU).** Early chapters are sparse; later ones are praised for dense, invented architecture and floors that make scale and culture visible (Laurent). Steal: let a big interior (the Hearing, a later campus hall) feel designed and specific. Don't wait to "get good later" on the first block — our first playable places should already have enough background density to sit with.

**Eleceed (art: Zhena).** The contrast with Solo Leveling is useful: here the distinctiveness is kinetic faces and comedy timing, including a cat, humans, and quick expression changes (Laurent). Steal: reactive faces and a short chibi or "big expression" beat for Fable humor. Keep the animal gags on our own terms (gulls, not their cat).

**Lore Olympus (Rachel Smythe).** A Greek-myth retelling in bright, glowing color, which matches what Issac likes. Smythe has said she loves pink and bright color, designs of characters and places are the fun part, and she chose a look she would still enjoy years later (Kaplan). Steal: joyful color; gods and myths used with affection and a wink, the way our Zeus mural and knight-with-a-traffic-cone already work. Skip copying her character designs, and skip any dark-romance gloom that would fight our "no edgy styling" rule.

---

## 5. Games that already do comic or webtoon-style cutscenes

**Persona 5.** The art direction, led by Shigenori Soejima, runs from the people all the way through the menus, with a bold adult palette of reds and blacks that still reads as *Persona* (Plunkett). Steal: confident graphic frames, sharp cuts, and UI that feels designed. Do not steal their red-and-black "phantom thief" mood; our accents are coral and gold, and hacking should look bright, not sinister.

**Hi-Fi Rush.** A 3D game with oversized comic dots and lines laid over the world, in the same family as *Into the Spider-Verse* (Purchese). Steal: a light halftone or line overlay on cutscene stills and maybe on a photo-mode filter. Not a full-time filter on gameplay.

**Sable.** Flat color, then light, fog, and outlines added so a simple world stays readable in 3D. Fog was "really, really key" for mid-to-far depth and for the day-night cycle; outlines fade as things get farther away so objects don't pop in (Kerr, quoting Gregorios Kythreotis). Steal: for painted town backdrops and mountain layers, use light, a soft far haze, and gentle edges to keep depth. This supports our storybook town without turning it into a printed comic every second.

**Borderlands.** The comic-inspired 3D look was a late, deliberate shift from realism, after the team felt a realistic pass sat too close to other shooters; 2D "illustrated" sketches were pushed into 3D and then felt right (Sepiol, reporting a Game Informer conversation with Randy Pitchford and Adam May). Steal: the courage to let a stylized still be the cutscene, and to ink a 3D render until it matches our drawings. We want Fable-warm, not Borderlands grit or graffiti.

**Ultimate Spider-Man (2005, Treyarch).** The clearest cutscene reference. Chris Remo wrote that the cutscenes "are designed to look like actual comic book pages in motion," mixing animation and stills, with characters inside frames or breaking out of them, and with panel layouts that keep shifting. Heavy black outlines and careful color did more than flat cel-shading to get the comic look. The comic's writer and artist, Brian Michael Bendis and Mark Bagley, worked with the team on story and art (Remo). Steal: moving-day and Hearing sequences as a short run of panels; one character can break a frame for a joke (Theo stepping in with sodas). Then give control back.

---

## 6. How to build this in Godot 4.7, simply

Gamer Grok does the engine wiring in `godot_slice/`. Graphy can prove the look in the existing scratch project (`art-work/proposed_for_gamer_grok/characters_3d/ingame_check/` and `/workspace/jules-godot-check`), then drop stills and notes in `art-work/`. Use Forward+ (Vulkan), the same way the character sheets were checked.

### A cheap "3D scene to a stylized still" pipeline (Graphy can do this now)

1. Dress the shot in the scratch project: Jules, Mara, Theo, cafe props, a simple Front St or landing block. Use the real models and the skin-fill recipe already in the characters README.
2. Light it with one of our moods (start with golden hour for moving day).
3. Point a Camera3D and take a still. Official Godot 4.7 docs show how to grab a viewport image after the frame has drawn, with `await RenderingServer.frame_post_draw`, then `get_viewport().get_texture().get_image()` (Godot, "Using Viewports"). For a cutscene still you only need to render **once**. A SubViewport can use update mode `Once`, then stay still (Godot, "SubViewport").
4. Open the still in **Krita** (or any free paint program). Add or tidy lines, grade color (Multiply / Overlay / a soft Add glow), paint a few extras, and save a layered file plus a flat PNG.
5. To change time of day, don't repaint the set. Change the lights and grade, render again, and paint a lighter pass.

Optional, still cheap: a second camera a few meters to the side gives a stereo-ish pair for a subtle parallax when you pan.

### Still panels with pans and zooms

- **Tween** is the simple tool when you know you want to ease a camera or a picture from A to B in code. The official 4.7 docs say Tweens are better than AnimationPlayer when the end value isn't fixed in advance (for example, a zoom that depends on the shot), and they can be used in a fire-and-forget way (Godot, "Tween").
- **AnimationPlayer** is better for a authored sequence you want to tweak on a timeline: panel 1 holds, pans, cuts, panel 2 fades in (Godot, "AnimationPlayer").
- A practical pattern: a full-screen TextureRect (or a Sprite2D) shows the still. Tween its position and scale for the pan/zoom, or Tween the Camera2D. A short fade or a hard cut both work; use a hard cut for jokes, a slightly slower fade for place changes.

### Parallax layers

Godot 4.7 recommends **Parallax2D** over the older ParallaxBackground nodes. Each layer gets a `scroll_scale` below 1 so it moves slower than the camera and feels farther away (Godot, "2D Parallax"). Our mountain backdrops are already split into far, mid, and near. For a Cafe Row establishing still, add a near layer (signs, an awning, a gull) and a mid layer (shopfronts, the bus).

### Comic panels with SubViewport

A SubViewport is a little screen you can draw into, then show as a texture on a panel, a sprite, or a 3D mesh (Godot, "Using Viewports"; Godot, "SubViewport"). That gives you:

- A 3D shot (or a painted still) inside a comic frame, with a white or cream border.
- Two or three frames on screen at once, like *Ultimate Spider-Man*.
- A chibi or close-up in a small frame over a wide background, without rerendering the town.

Set the SubViewport to update **Once** for painted stills, or **When Visible** if a 3D shot inside the frame should keep moving.

### Outlines and toon shading

We do **not** need a heavy anime shader on the live game. If a cutscene still needs a clearer edge, add it in the paint pass, or use a very thin outline only on that still. Sable's lesson is that outlines help depth when they fade with distance (Kerr). If Gamer Grok later wants a gameplay outline, that is a separate, optional engine task. Don't make Harbor End look like a sticker book.

---

## 7. Free, legal tools and assets only

| Tool or source | Why it's on the list | Watch-outs |
|---|---|---|
| **Blender** | We already use it. Free to use for any purpose; the things you create are yours (Blender Foundation). | Fine for commercial game work. |
| **Godot 4.7.2 scratch project** | Same engine as the game; Graphy already renders character sheets here. | Do not edit `godot_slice/`. |
| **Krita** (or another free paint program) | Paint-overs, line tidy, color grade, chibi panels. | Keep layered sources in `art-work/`. |
| **Poly Haven** (CC0) | HDRIs, textures, models; already used for asphalt, brick, stucco, and metal (Poly Haven; `art-work/city/README.md`). | Don't ship their example *renders* from the website; use the assets. Credit is optional and welcome. Log anything new in `art-work/LICENSES.md`. |
| **Our own models and photos** | Jules, Mara, Theo, cafe and dorm props, town textures, Issac's private room photos as reference. | Room photos: never publish. Buy Bot photos: reference only. |
| **Kenney and other clearly CC0 packs** | Already allowed under the team's license rule, if logged. | Confirm the license each time. |

Stay off as a default: unpaid SketchUp Free (confirm any paid plan's terms before use); ACON or Clip Studio store packs unless the license clearly allows a commercial game and we log it; Seoul's free landmark kits (wrong city, and they require a credit plus no resale); any webtoon or manhwa still; any stock photo without a clear license.

---

## 8. Try this first (ranked)

Effort: **S** is under about two hours, **M** is about half a day, **L** is a day or more. These are for Graphy 2 in `art-work/`, unless noted as a later Gamer Grok hookup.

| # | Technique | Effort | Where it applies | Why it is high on the list |
|---|---|---|---|---|
| 1 | **Render a 3D shot, then paint over it** in the scratch project (line tidy, color grade, a few hand extras). | M | Harbor End block, Jules's basement, Mara's cafe, last-bus stop, moving-day stills, the Hearing chamber | This is the core webtoon method, and Graphy already has the 3D people and props. |
| 2 | **Reuse one set, relight it** for dawn, day, golden hour, last-bus night, and the heavy-beat mood. | S | Harbor End streets, cafe windows, the basement, the bus stop, the Hearing | Biggest quality jump per hour. Matches our existing mood list. |
| 3 | **Still-panel cutscene with a slow pan or zoom** (Tween or AnimationPlayer). | S | Moving-day arrival (first), Mara at the cafe, the Hearing's entrance, later story beats | Cheapest way to get a "cutscene." Gamer Grok hooks it up; Graphy makes the stills. |
| 4 | **Chibi / big-expression comedy insert**, one or two shots, then back to the normal model. | S | Moving-day couch, cafe banter, Theo on the landing. Not the Hearing's quiet beats, not any Witnessed scene | Fits the Fable tone immediately. |
| 5 | **Emotional lighting from the existing moods**, not new palettes. Golden and warm for welcome; last-bus blue for late quiet; dimmed coral/gold for heavy beats. | S | Last-bus essay, the Hearing, a quiet moment in the basement, moving-day evening if they sit | Already specified in the art bible; cutscenes should obey it. |
| 6 | **Parallax establishing shot** (near signs, mid shopfronts, far mountains and sky). | M | Harbor End block, last-bus stop looking down Front St, arrival off the bus | We already have mountain layers. One good wide still sells the town. |
| 7 | **Atmospheric glow and soft gradients** on windows, neon, and sunset skies, painted or graded on the still. | S | Cafe night, last-bus stop, golden-hour moving day, basement practical lamps | This is the storybook feel. Keep bloom warm, never murky. |
| 8 | **Comic frames on screen** (SubViewport or a bordered TextureRect; one character may break a frame for a joke). | M | Moving-day (Theo's entrance), the Hearing (one testimony per frame), later fights | The *Ultimate Spider-Man* trick, used sparingly. |
| 9 | **Speed-line or light halftone overlay** on a cutscene still, not on the live town. | S | Couch wrestling, a later skate or chase, a startled joke. Skip heavy beats | Cheap energy. Stay playful. |
| 10 | **Grounded "hit" framing** for fights: ordinary space, heavier contrast on the impact still, no auras. | M | Cafe-steps punch-up, later side-yard scraps | From Weak Hero. Fits a college town. |
| 11 | **A reusable background kit**: one Cafe Row street, one laundromat stair and landing, one basement, one bus stop, one Hearing room, each with a short camera list. | L | All first-playable scenes, and later visits at other times of day | The studio habit (Sleepy-C; O_kids). Pays off after the first test. |
| 12 | **Photo-bash only from CC0 or our own photos**, painted until the source is gone. | M | Extra street dressing, basement mess, distant campus trees | Useful, but only after the 3D-paint method is in place, and only with a clean license. |

**Start here:** items 1–4 and a first pass of 6, as the style test below. Items 8 and 11 come right after, once the test looks right.

---

## 9. Proposed first cutscene: Moving-day arrival

This is design-doc beat 10 and the first playable opening: Jules leaves the dorm in summer, arrives at the laundromat building, and finds the ugly green couch. It jams on the landing. Mara is there (the draft has her doing laundry on her night off; that reason is still waiting on Issac). Theo\*, the upstairs neighbor, brings sodas. The player then chooses to keep wrestling the couch or sit and meet him. The game does not rush the sit.

**Place note:** this opening is **Cafe Row, the laundromat building, the landing.** Jules's long-term Arrival-chapter home is the basement under the frat house (C05). Don't mix the coal chute or the frat basement into this cutscene. Lines and beats below follow `docs/writing/01_moving_day_couch.md` and the design doc. A few exact build lines may still be swapped later; the pictures should work either way.

Tone: golden-hour welcome, then a silly quest. No chibi on top of a serious beat, because this scene doesn't need one. Jules wears his default grounded look, not an event costume.

### Eight-panel storyboard (text)

**Panel 1 — The block, like a deep breath.**  
Wide establishing still of Front St / Cafe Row, late-day golden hour. Honey light, long shadows, warm shop windows just starting to think about evening. Coral rails and a gold ledge end catch the sun. Down the street, the last-bus stop is visible but quiet. A Harbor Transit bus has pulled in. Slow pan from the water or the far shops toward the laundromat awning. No dialogue yet, or only the driver's call: "Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'"  
*Technique:* parallax establishing shot, mood lighting, slow pan.

**Panel 2 — Feet on the curb.**  
Closer. Jules steps off the bus in his everyday clothes, bag in hand. We see the hideous green couch on the sidewalk before we see his face, with a handmade FREE sign. A little gold evening haze.  
Jules, after a beat: "Bye, dorm. Hello, apartment above a laundromat."  
*Technique:* still with a short zoom toward the couch.

**Panel 3 — The quest sign.**  
Close on the sign and the stamp, not on his face yet. The sign says the couch is free if he can get it upstairs (a "Harbor State surplus" joke can sit on the sign). The stamp on the upholstery says *Property of Harbor Community College*.  
Jules: "'Free if you can get it upstairs.' That's not a sign. That's a quest." Then, seeing the stamp: "'Property of Harbor Community College.' It's older than the university. It's a relic."  
*Technique:* two tight inserts if needed; a small gap (a hold) before the next face shot.

**Panel 4 — "It's hideous. ...It's perfect."**  
First good close-up of Jules's face, grounded, a little smirk, golden-hour key light, soft background. He loves this ugly couch and we should too. Hold long enough to read the face.  
*Technique:* dramatic close-up, no gag overlay.

**Panel 5 — Mara in the doorway.**  
Cut wider: the laundromat door, Mara with a laundry basket, rust henley and olive apron, cherry only at the hair tips, no skateboard. She is amused, not mean.  
Mara: "You're the new kid above the laundromat? That couch is NOT making it up those stairs."  
Jules, off or on: "Bet you a latte."  
Mara: "Oh, you're on." (Night-off dryer time, if we keep that line.)  
*Technique:* full mid shot, cafe/laundry warm light behind her. Optional tiny speed lines later, not yet.

**Panel 6 — Pivot, and the jam.**  
A short burst: two or three quick images that can be cut as one panel with insets, or as a fast trio. They wrestle the couch up the narrow stairs. Mara: "Pivot. PIVOT!" Jules: "Why is it heavier going UP?" Then the couch wedges on the landing like it was born there. Jules: "...It's stuck." Mara: "It's not stuck. It lives here now."  
Here is the one **chibi / big-expression** beat: a small insert of the couch as a smug toad, or of Jules and Mara flattened against the walls, then immediately back to the real models. Keep it friendly and brief.  
*Technique:* quicker rhythm, playful speed lines, one comedy insert, then a hold on the jammed couch.

**Panel 7 — Ambrosia.**  
A new panel can slide in, or Theo can break the frame. The upstairs door creaks. Theo\* appears with two cream sodas held up like trophies, gold only as a small accent (wrist cord, laces), grounded clothes, mock-epic face.  
Theo: "Halt! Who disturbs the landing?" Then: "Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all." Then, offering a soda: "Theo. 3A. I come bearing ambrosia. It's cream soda. The gods were flexible."  
Mara: "Take the soda, new kid. You owe me a latte."  
*Technique:* comic-frame entrance, Fable-myth joke, no costume-god look.

**Panel 8 — The sword in the stone, and a choice.**  
Wide still of the landing. The green couch is wedged like a sword in a stone. Mara has claimed one end. Theo holds out the soda. Warm practical light, not a sunset anymore — this is the indoor evening now. Hold. This still should feel lingerable; the cutscene ends here and the player is in the live scene.  
Prompt, in spirit: "The couch is wedged on the landing like a sword in a stone. Mara has claimed one end. Theo is holding out a soda."  
Choices: Keep wrestling the couch. Sit and meet him. (Optional later: ask Theo to grab the other end.)  
*Technique:* full-width hold, no auto-advance, no chibi on the hold itself.

If this sequence feels long in a first test, Graphy can prove the look with **panels 1, 6, and 8** (place, jam, choice). The others can follow in the same style.

---

## 10. Style test for Graphy 2 (next piece)

Please do this in `art-work/`, using the pipeline you already have (Blender and/or the Godot 4.7.2 scratch project, then a paint-over). Do not edit `godot_slice/`.

1. **One Harbor End background still** of the Cafe Row / Front St block, in our storybook look. Preferred: golden hour, matching Panel 1. A last-bus night variant of the same camera (item 2 in the list above) would be a welcome extra, not required for the test.
2. **A 3-panel moving-day test** of Panels 1, 6, and 8: the wide arrival, the jammed-couch comedy beat (one small chibi or big-expression insert is welcome), and the landing choice hold with Mara and Theo. Use the real 3D Jules, Mara, and Theo, default clothes, and the ugly green couch. Letter or caption the key lines in plain type so the rhythm is clear; final lettering can wait.
3. Save a short note next to the images (camera, time of day, what was rendered vs painted). Log any outside texture or tool in `art-work/LICENSES.md`.
4. Update only your row on `docs/TEAM_BOARD.md` when the test is in.

Suggested folder: `art-work/cutscenes/moving_day_test/` plus `art-work/backdrops/` (or a sibling folder) for the Harbor End still.

---

## Works Cited

Blender Foundation. "FAQ." *blender.org*, https://www.blender.org/support/faq/. Accessed 5 Dec. 2026.

Blender Foundation. "License." *blender.org*, https://www.blender.org/about/license/. Accessed 5 Dec. 2026.

"5 Ways to Make Webtoon Background." By O_kids. *CLIP STUDIO TIPS*, CELSYS, https://tips.clip-studio.com/en-us/articles/16947. Accessed 5 Dec. 2026.

"3D 모델로 웹툰 배경 만드는 방법 'Webtoon #10.'" By O_kids. *CLIP STUDIO TIPS*, CELSYS, https://tips.clip-studio.com/ko-kr/articles/11224. Accessed 5 Dec. 2026.

"클립 스튜디오 페인트로 웹툰 제작 완벽 가이드 'Webtoon #12.'" By O_kids. *CLIP STUDIO TIPS*, CELSYS, https://tips.clip-studio.com/ko-kr/articles/11566. Accessed 5 Dec. 2026.

Godot Engine. "2D Parallax." *Godot Engine 4.7 documentation*, https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html. Accessed 5 Dec. 2026.

Godot Engine. "AnimationPlayer." *Godot Engine 4.7 documentation*, https://docs.godotengine.org/en/stable/classes/class_animationplayer.html. Accessed 5 Dec. 2026.

Godot Engine. "SubViewport." *Godot Engine 4.7 documentation*, https://docs.godotengine.org/en/stable/classes/class_subviewport.html. Accessed 5 Dec. 2026.

Godot Engine. "Tween." *Godot Engine 4.7 documentation*, https://docs.godotengine.org/en/stable/classes/class_tween.html. Accessed 5 Dec. 2026.

Godot Engine. "Using Viewports." *Godot Engine 4.7 documentation*, https://docs.godotengine.org/en/stable/tutorials/rendering/viewports.html. Accessed 5 Dec. 2026.

Haps Staff. "Seoul Releases 13 Free 3D Backgrounds of City Landmarks for Webtoon Creators." *Haps Magazine Korea*, 23 Nov. 2026, https://www.hapskorea.com/seoul-releases-13-free-3d-backgrounds-of-city-landmarks-for-webtoon-creators/. Accessed 5 Dec. 2026.

"How to Make a Webtoon: Vertical Scroll Format, Panel Pacing and Tools." *ComicInk*, https://www.comicink.ai/blog/how-to-make-a-webtoon. Accessed 5 Dec. 2026.

Kaplan, Avery. "INTERVIEW: Rachel Smythe on the Eisner-Winning LORE OLYMPUS." *Comics Beat*, 18 Aug. 2022, https://www.comicsbeat.com/interview-rachel-smythe-lore-olympus/. Accessed 5 Dec. 2026.

Kerr, Chris. "How Shedworks Refined the Art of *Sable* in Pursuit of Readability." *Game Developer*, 25 Mar. 2022, https://www.gamedeveloper.com/marketing/how-shedworks-refined-the-art-of-sable-in-pursuit-of-readability. Accessed 5 Dec. 2026.

Laurent, Sophie. "Best Manhwa Art Style: 8 Picks Sorted by Visual Type." *Chapter Brief*, 27 June 2026, updated 6 Oct. 2026, https://www.chapterbrief.net/blog/best-manhwa-art-style. Accessed 5 Dec. 2026.

*Lookism*. By Taejun Pak. *WEBTOON*, https://www.webtoons.com/en/drama/lookism/list?title_no=1049. Accessed 5 Dec. 2026.

Nettoon. "The Art of Webtoon Storytelling: A Deep Dive." *Nettoon*, 31 Oct. 2026, https://nettoon.one/craft/the-art-of-webtoon-storytelling-a-deep-dive/. Accessed 5 Dec. 2026.

Nettoon. "Using Reference Photos and 3D Models Responsibly." *Nettoon*, 31 Oct. 2026, https://nettoon.one/tools-workflow/using-reference-photos-and-3d-models-responsibly/. Accessed 5 Dec. 2026.

Pena, Marion. "INTERVIEW: Sleepy-C Team on WEBTOON Production Process and *Omniscient Reader's Viewpoint*." *Comics Beat*, 29 Nov. 2023, https://www.comicsbeat.com/interview-sleepy-c-team-on-webtoon-production-process-and-omniscient-readers-viewpoint/. Accessed 5 Dec. 2026.

Plunkett, Luke. "The Art of *Persona 5*." *Kotaku*, 5 Apr. 2017, https://kotaku.com/the-art-of-persona-5-1794021260. Accessed 5 Dec. 2026.

Poly Haven. "Asset License." *Poly Haven*, https://polyhaven.com/license. Accessed 5 Dec. 2026.

Purchese, Robert. "What's in a Look: The Comic Appeal of Hi-Fi Rush." *Eurogamer*, 31 Jan. 2023, https://www.eurogamer.net/whats-in-a-look-the-comic-appeal-of-hi-fi-rush. Accessed 5 Dec. 2026.

Remo, Chris. "Ultimate Spider-Man Preview." *Shacknews*, 1 Sept. 2005, https://www.shacknews.com/article/38501/ultimate-spider-man-preview. Accessed 5 Dec. 2026.

Sepiol, Sam. "Borderlands Devs Reveal How the Iconic Art Style Was Created." *Insider Gaming*, 2 Sept. 2025, https://insider-gaming.com/borderlands-devs-reveal-how-the-iconic-art-style-was-created/. Accessed 5 Dec. 2026.

Tate Lab. "背景制作を革命する！Webtoon最強の3Dソフトは『SketchUp』だった！" *Tate Lab / Sorajima*, https://tatelab.sorajima.jp/textbook/vru3C77b. Accessed 5 Dec. 2026.

"Webtoon Scrolling Rhythm: Pacing Your Vertical Story." *Multic*, 21 Jan. 2025, https://www.multic.com/guides/webtoon-scrolling-rhythm/. Accessed 5 Dec. 2026.
