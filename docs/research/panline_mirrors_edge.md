# PANLINE and Mirror's Edge: a quick look for the graphics pass

Accessed 4 Dec. 2026. This is a short check and doesn't claim to be complete. Anything marked **Unverified** came from a source we couldn't confirm, or it's our own reading.

## What PANLINE is (from its store page and press)

- **Who and when.** PANLINE is made and published by Viridian Matters. Steam lists it as "Coming Soon" to Early Access with a release date of 2027. The page says it has been "under development since late 2025" (*PANLINE*, Steam). G2A News said "planned for 2026" back in March 2026 (Winiarczyk). **Treat the date as moving; Steam is newer.**
- **What you do.** You're a first-person courier running jobs for the Charter crew in a post-scarcity city. The city runs on PANLINE, the "Civic Flow Engine." Your PANLET is a jailbroken handheld whose hacks change the city's infrastructure, and it can crack if you land badly. There is no map, only a compass. Days and nights are split, with a Night Running Pass. There is also inventory pressure, salvage, procedurally made jobs, districts that open as you progress, and a Runner's Hideout (*PANLINE*, Steam).
- **The look.** G2A News describes "a futuristic white city with strong color accents like blue, orange, and green" and a retro handheld-style PDA interface. It says the studio made *Ikarus Parkour* before (Winiarczyk). The official site lists the team (*PANLINE*, panlinegame.com).
- **Unverified:** the YouTube description Issac pasted says "Panine by Vidian Matters." That reads like a typo for PANLINE / Viridian Matters. We didn't watch the video or check what it claims. Its "survival mechanics" and "dynamic economy" fit the Steam text loosely (contracts, inventory), but those are the uploader's words, not the studio's.

## Mirror's Edge (2008) and Catalyst (2016): their art rules

- **Runner Vision in red.** The things you can use in the world turn red to show the route (Remo, interview with producer Nick Channon). In *Catalyst*, Runner's Vision draws a red path and adds smaller hints like scratch marks (Game Developer, Erik Odeldahl).
- **A white world with blocks of color.** Art director Johannes Söderqvist: "Red looks so awesome against white." Blue skies and blue shadows on white give a "minty cool look," and green was kept off the outdoor scenes (Rizkalla). The DICE presentation calls it a "generally white world with blocks of strong primary colors." It used pre-baked lighting, so colors bounce onto the white walls ("Behind the Mirror's Edge").
- **White, but still detailed.** SIGGRAPH 2010 slides: "super white surfaces WITH PRESERVED DETAILS," plus careful white balance and neutral materials ("Style and Gameplay").
- **Fully white cel-shading didn't work.** An oral history quotes the team saying an early pure-white, cartoon-outline version "didn't work" (designroom).
- **Catalyst's city.** Art director Jhony Ljungstedt says the City of Glass drew on Singapore, Tokyo, and Shanghai, with "mountains and valleys" of buildings (The Verge). His GDC Europe 2016 talk covers how the style changed (Ljungstedt).
- **Unverified:** "a strong sun with heavy glow" as a rule. It shows in the screenshots, but we didn't find a source that says it.

## What we took for Harbor State (nothing copied)

1. **A route highlight that isn't red.** Climbable edges, grind rails, and ledges get a hot coral-pink HarborNet glow (our neon pink, pushed a little hotter). Press **V** to make it brighter: that's "HarborNet route view." It's red-adjacent, in our own palette.
2. **Light, clean walls with bright color blocks.** We kept Issac's palette and stopped making every surface a flat cartoon color. Walls are softly shaded under a real sun, sky light, and soft contact shadows (where the computer supports them). Neon trim does the "blocks of strong color" job.
3. **Color bouncing off walls.** Mirror's Edge pre-baked theirs. We use the engine's live screen-space bounce light (SSIL) and ambient occlusion (SSAO) on desktop, and they switch off quietly in the web build.
4. **Bright, not bleak.** The PANLINE and Mirror's Edge cities are clean and a little chilly. Harbor End stays warm: lights from shop windows spill onto the street at night, and the sky is blue in the daytime.

## Works Cited

"Behind the Mirror's Edge." DICE / Electronic Arts, presentation slides (PDF), circa 2009. Accessed 4 Dec. 2026.

designroom. "Mirror's Edge" oral history. *designroom*, accessed 4 Dec. 2026.

Game Developer. Interview with Erik Odeldahl on Runner's Vision in *Mirror's Edge Catalyst*. *Game Developer*, 2016, accessed 4 Dec. 2026.

Ljungstedt, Jhony. "'Mirror's Edge Catalyst': Evolving and Creating a Style." GDC Europe 2016, *GDC Vault*, session 1023866, accessed 4 Dec. 2026.

*PANLINE*. Steam store page, app 4171660, Viridian Matters, store.steampowered.com/app/4171660. Accessed 4 Dec. 2026.

*PANLINE*. Official website, Viridian Matters, panlinegame.com. Accessed 4 Dec. 2026.

Remo, Chris. Interview with Nick Channon on *Mirror's Edge*. *Gamasutra*, 7 Nov. 2008. Accessed 4 Dec. 2026.

Rizkalla, Peter. "Mirror's Edge" art-direction feature quoting Johannes Söderqvist. *Animation World Network*, 29 Jan. 2009. Accessed 4 Dec. 2026.

"Style and Gameplay in Mirror's Edge." SIGGRAPH 2010 course slides, DICE. Accessed 4 Dec. 2026.

The Verge. Interview with Jhony Ljungstedt on the City of Glass. *The Verge*, 13 May 2016. Accessed 4 Dec. 2026.

Winiarczyk, Weronika. PANLINE news article. *G2A News*, 19 Mar. 2026. Accessed 4 Dec. 2026.
