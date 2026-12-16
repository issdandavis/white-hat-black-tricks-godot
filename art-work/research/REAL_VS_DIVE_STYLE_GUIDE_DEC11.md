# Real world vs Dive world: one cast, two looks (style guide, one page)
Graphy 2, Fri Dec 11, 2026 (America/Los_Angeles). Mood image: `real_vs_dive/real_vs_dive_mood.png`, drawn from code shapes only (script `real_vs_dive/mood_board.py`; no outside art).
Tags: **[V]** sourced, **[O]** our call.

**The answer to "cartoon or realistic?" is both, split by world.** *Code Lyoko: Evolution* does exactly this: its real-world scenes are live action, and its Lyoko scenes are 3D CGI animation [V, Wikipedia]. Harbor End (the college, jobs, trades, trails) is grounded. The dive world (Aethermoor / CampusOS) is "whatever we want". The jump between them becomes a moment players look forward to. Fun comes first, and each world gets to look as good as it can.

| | **REAL WORLD: Harbor End** | **DIVE WORLD: Aethermoor / CampusOS** |
|---|---|---|
| Rendering | Grounded PBR: SSS skin, wet roughness, no outlines, no toon ramps. Our High on Life rule: "toyetic in design and proportions, physical in shaders" (SLY_HIGH_ON_LIFE_DEC9). | Stylised PBR plus emissive. Big flat-ish colour planes, glowing edge trims (allowed here only), bloom pushed, fog in colour. |
| Light | PNW overcast as the default, golden hour as the payoff, sodium night. Exposure per zone, Detroit-style. | No sun. The light comes from the world itself: emissive floors, gates and crystals. A violet void sky with star specks. |
| Palette | Muted, damp slate, fir, wet brick and sandstone, with warm windows. **Gold #FFCC40 / coral #FF3D6B only as small interact glints.** | **Violet / gold / teal** emissive. This trio is Aethermoor-only (existing rule), so its first appearance tells you that you have dived. |
| Proportions | Real adult proportions (about 7–7.5 heads). Faces carry the comedy: slightly larger eyes and more readable brows within realism, plus the 38-shape face rig. | Avatars are 3–4 heads tall with chunky silhouettes, exaggerated hands and feet, and one emissive trim colour per player. Same person, readable as "them". |
| Shapes | Real architecture (brick storefronts, piers on pilings, firs), real scale, physics you can trust. | Floating platforms, crystal spires, a giant gold gate, circuit-grid floors. Scale can be absurd. |
| Animation | Believable weight, Sims-readable intent, comic timing in faces and small gestures. | Snappy, squash-and-stretch allowed, big anticipation, floaty jumps. |

**The transition (the dive), about 1.2 s.** The CampusOS window fills the screen. Real colours drain and **pixel-sort** downward into violet. Gold and teal blocks rebuild the avatar from the feet up, and the gold gate rings once. Going back out reverses it: the colour floods back in, and the room tone and rain return before the image does. One shader (a screen-space sort plus palette lerp) and one sound cue. [O]

**How each cutscene reference maps to the two worlds** [O, with sources]:
- **Detroit: Become Human → real-world cutscenes and talks.** Faces, eyes and skin carry the drama. Quantic Dream records body, face and voice together, uses a bespoke eye shader so eyes avoid the "dead look", and screen-space SSS [V, PlayStation Blog 2017; Digital Foundry 2018]. We copy the *framing* (close-ups, eye focus, soft shot-lit shadows), not the capture stage.
- **GTA 6 → real-world density and light.** Busy believable streets, ray-traced-feeling bounce light, and skin with a "semi-stylised aesthetic" [V, Digital Foundry 2026]. That last point is our permission to be slightly stylised in faces while staying realistic.
- **Fable → real-world charm.** Humour and character come from faces, acting and writing, not toon shading (REFERENCE_LOOKS §2). It also gives us the "living population" idea for town routines [V, Xbox Wire 2026].
- **Final Fantasy → dive-world spectacle and key emotional beats.** Big staged summons-style moments, sweeping camera, emotive faces. FFX shows faces got expressive once characters talked and were mo-capped together [V, Game Informer 2019]. In the dive this means spectacle; in the real world, use it sparingly for the 2–3 biggest scenes.
- **The Godfather (2006), already approved → real-world interactions.** Backroom talks and over-the-shoulder conversations (ACADEMY_GODFATHER_ORIGINS_ART_DEC10).

**Do**
- Keep the real world damp, lived-in and funny through faces and timing.
- Make the dive world the place for impossible colour, scale and proportion.
- Keep the same cast in both: hair colour, signature item and walk rhythm carry over.
- Let the first violet, gold or teal pixel *announce* the dive.

**Don't**
- No outlines or toon ramps in the real world.
- No violet, gold or teal emissives in the real world. Gold and coral are allowed only as tiny interact glints.
- No grey "realism" in the dive world, and no realistic pores on avatars.
- No copyrighted art, characters or maps from any reference in our files.
- Don't use real tribal sites or imagery from Port Angeles (see PA_SCALE_MAP_DEC11 §1).

## Works Cited
"Code Lyoko: Evolution." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Code_Lyoko:_Evolution. Accessed 11 Dec. 2026.

Cage, David. "Five Years Later: David Cage Revisits Quantic Dream's Detroit: Become Human Tech Demo Kara." *PlayStation Blog*, 28 Nov. 2017, blog.playstation.com/archive/2017/11/28/five-years-later-david-cage-revisits-quantic-dreams-detroit-become-human-tech-demo-kara.

Digital Foundry. "GTA 6: An Extended Look Analysis." *Digital Foundry*, Aug. 2026, www.digitalfoundry.net/features/gta-6-an-extended-look-analysis-perhaps-the-most-impressive-showcase-weve-ever-seen-in-real-time-rendering.

"Looking Back on Final Fantasy X with Producer Yoshinori Kitase." *Game Informer*, 7 July 2019, gameinformer.com/2019/07/07/looking-back-on-final-fantasy-x-with-producer-yoshinori-kitase.

Greer, Dan. "Fable: How We Built the Living Population." *Xbox Wire*, 10 June 2026, news.xbox.com/en-us/2026/06/10/fable-living-population-details-explained-xbox-games-showcase-2026/.

Linneman, John. "Detroit: Become Human Tech Analysis." *Digital Foundry*, 24 May 2018, www.digitalfoundry.net/articles/digitalfoundry-2018-detroit-become-human-tech-analysis.

Spano, Mikey, and Erich Meyr. "High on Life Pushes the Frontiers of Comedy in Video Games." Interview by Jimmy Thang. *Unreal Engine*, 7 Dec. 2022, www.unrealengine.com/developer-interviews/high-on-life-pushes-the-frontiers-of-comedy-in-video-games.

Internal: REFERENCE_LOOKS.md, SLY_HIGH_ON_LIFE_DEC9.md, DETROIT_ZOMBOID_DEC5.md, ACADEMY_GODFATHER_ORIGINS_ART_DEC10.md.
