# Deep Dive 12 — Sly Cooper (Sly Cooper and the Thievius Raccoonus / Series)

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/SLY_HIGH_ON_LIFE_DEC9.md`

---

## 1. Making Of
- **Studio:** Sucker Punch Productions (Bellevue, WA); published by Sony Computer Entertainment (*Sly Cooper and the Thievius Raccoonus* PS2 2002, *Sly 2* 2004, *Sly 3* 2005).
- **Engine & art pipeline:** Custom PS2 C++ engine built by Sucker Punch featuring their signature **"Toon-Shader" / "Comic-Book Noir"** look directed by Art Director **Dev Madan**. At **GDC 2004** (*Visualizing Sly Cooper*), Madan explained that Sucker Punch combined European graphic-novel (*bande dessinée*) silhouettes, bold noir moonlit color palettes, and hand-painted textures with clean interactive signposting (glowing blue Thief-Sense sparkles on climbable pipes, hooks, and spire tips) ([GDC 2004 Talk — Dev Madan](https://www.youtube.com/watch?v=WyJNiJpFGoM); [Dev Madan Interview — GameCritics](https://web.archive.org/web/20230309125437/https://gamecritics.com/brad-gallaway/interview-dev-madan/); [Sly Cooper Behind the Scenes](https://www.youtube.com/watch?v=lBBwrmUlNyo)).

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *SLY COOPER Full Game Walkthrough 100% (No Commentary)* — https://www.youtube.com/watch?v=kzGOXYErsgA (**30.0 minutes**, 05:00–35:00, 20 sampled frames) — Contact sheet: `sheets/12_sly_cooper_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Camera & stealth readability:** Wide, playful third-person platforming camera plus binocular-view mission briefings (`08:37`, `10:08`, `14:41`) that scan the level layout before you sneak in — an awesome pattern for planning a campus heist/hack!
- **Color & noir lighting:** Look at `11:39`, `13:10`, `20:45`, `31:22`, `34:24`: deep teal/indigo shadows create an unmistakable sneaky night mood while **warm amber lanterns, lava pools, and spotlight cones** carve out exact danger zones and safe paths.
- **Silhouettes & animation:** Sly's cane, ears, tail, and crouched sneak walk read instantly even when he is 60 pixels tall (`13:10`, `17:43`, `29:51`). Every interactive prop (safes `20:45`, ropes `13:10`, switches) pops off the background via warm/cool value separation.
- **What works / what doesn't:** Works: instant stealth readability, playful heist atmosphere, binocular recon framing, punchy warm-vs-cool night lighting. Doesn't work for us: flat cel-shaded outlines are explicitly ruled out for *White Hat, Black Tricks* (realistic PBR, no toon shading or outlines).

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Sucker Punch wanted a stealth game that felt joyous and comical rather than slow and punishing like *Metal Gear Solid*. Their solution: **magnetic "Circle-button" Thief-Sense landing spots** marked by clear blue sparkles and exaggerated squash-and-stretch anticipation so players feel like a nimble cartoon master thief on the very first try ([GDC 2004 — Dev Madan](https://www.youtube.com/watch?v=WyJNiJpFGoM)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Noir warm-vs-cool stealth lighting (in realistic PBR, NO cel outlines):** When Jules sneaks around Harbor State College at night (server closets, admin wing, security patrols), light the campus with cool blue-teal moonlight + crisp warm amber security/desk lamps so sightlines and hiding spots read like a *Sly Cooper* heist inside realistic PBR.
- **Borrow — Binocular / Phone-Camera Recon Mode:** Before a CampusOS/physical social-engineering trick, let Jules scout a building or quad through a zoomable phone/Sightline view (`08:37`, `14:41`) with Mara chiming in via a clean portrait box.
- **Borrow — Expressive sneak/heist posture:** Give Jules a distinct, slightly goofy-confident crouched stealth walk and exaggerated double-take when a campus security guard turns around.
- **Do NOT borrow:** Zero cel-shading, zero ink outlines, zero flat cartoon shaders (per our standing style rules).
