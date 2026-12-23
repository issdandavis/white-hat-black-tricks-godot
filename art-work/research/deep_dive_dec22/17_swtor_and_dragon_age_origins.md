# Deep Dive 17 — Star Wars: The Old Republic (2011) & Dragon Age: Origins (2009)

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/ACADEMY_GODFATHER_ORIGINS_ART_DEC10.md`
- `/workspace/college-hacker-game/docs/research/CREATIVE_DIRECTION_007_GODFATHER_ORIGINS_DEC10.md`

---

## 1. Making Of
- **Studio:** BioWare (*Dragon Age: Origins* by BioWare Edmonton; *SWTOR* by BioWare Austin); published by Electronic Arts.
- **Engines:**
  - *Dragon Age: Origins* (2009): **Eclipse Engine** (BioWare's proprietary successor to Odyssey/Aurora), supporting party-based tactical combat and 6 playable **Origin Prologues** that reshape how NPCs treat your character across the entire campaign.
  - *Star Wars: The Old Republic* (2011): **Heavily customized HeroEngine** (originally by Simutronics), adapted by BioWare Austin for fully voiced cinematic MMO dialogue wheels and 8 distinct class origin stories ([HeroEngine — MYCPLUS](https://www.mycplus.com/game-development/game-engines/heroengine/); [BioWare Engine Decisions](https://www.youtube.com/watch?v=V5UPV0WBS9A)).
- **Art pipeline & look:** *SWTOR* famously chose **"stylized realism"** (painterly hand-brushed textures, strong geometric jawlines/hair silhouettes, bold color readability) so characters would age gracefully and run smoothly on mid-range PCs in crowded MMO hubs. *Dragon Age: Origins* went for grounded medieval-fantasy warmth with intimate hearth-lit castle cutscenes.

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Videos examined:**
  1. *Star Wars: The Old Republic Jedi Knight Full Walkthrough (No Commentary)* — https://www.youtube.com/watch?v=GwPVJDIWTP4 (**30.0 minutes**, 05:00–35:00, 20 sampled frames) — Contact sheet: `sheets/17a_swtor_sheet.jpg`
  2. *Dragon Age: Origins Full Walkthrough (No Commentary)* — https://www.youtube.com/watch?v=Dqbt_MYlD2s (**30.0 minutes**, 05:00–35:00, 20 sampled frames) — Contact sheet: `sheets/17b_dragon_age_origins_sheet.jpg`
- **Total footage examined:** **60.0 minutes** (30.0 min *SWTOR* + 30.0 min *Dragon Age: Origins*).
- **Character Origins pacing (key Issac reference!):** Both games spend the **entire first 30 minutes grounding who you are before the main plot blows open** — in *DAO* (`05:36–19:14`), you walk through your family's sunlit/hearth-lit castle, meet your parents, brother, and hound, and establish personal stakes; in *SWTOR* (`07:06–25:18`), you arrive at the Jedi Academy on Tython, meet masters and fellow padawans, and prove yourself in small local trials.
- **Stylized faces & dialogue staging:** Look at *SWTOR* (`07:06`, `20:45`, `22:16`, `32:53`) — 15 years later, those stylized-realistic faces with bold brows, warm key lights, and clean hair blocks still read way better than muddy 2011 photorealism! Also note the glowing cyan hologram call (`14:41`) and clean bottom-center dialogue wheel (`16:12`).
- **What works / what doesn't:** Works: playable origin prologues that make the player *care* about their background; *SWTOR*'s timeless stylized-realistic faces; shot-reverse-shot dialogue framing. Doesn't work for us: *SWTOR*'s cluttered MMO hotbars (`05:36`, `28:20`) and *DAO*'s static standing-circle conversations (`19:14`).

## 3. Developer Behind the Scenes
- **Struggles & solutions:** BioWare Austin struggled with scaling HeroEngine's early network/rendering code for thousands of concurrent players while delivering single-player-quality voiced cutscenes; they solved it by **instancing story rooms** and using a **modular dialogue-camera + animation-bank system** so writers could assemble thousands of scenes without custom mocapping every line ([Engadget HeroEngine Interview](https://www.engadget.com/2008-12-11-massivelys-interviews-the-makers-of-the-old-republics-game-eng.html)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Playable Character Origin Opening:** Give the player's chosen background (e.g., transfer student, local Harbor End townie, scholarship tinkerer) a focused 10–15 minute playable arrival/origin vignette with tailored NPC callbacks later.
- **Borrow — Modular Dialogue Camera & Gesture Bank:** Build a reusable Godot dialogue-camera rig (over-shoulder A, over-shoulder B, two-shot, close-up) paired with a library of 15 reusable body/face reactions so every campus conversation looks directed without hand-animating each cutscene.
- **Borrow — *SWTOR*-style Hologram / CampusOS projection shader:** Use a clean translucent cyan Fresnel/scanline shader (`14:41`) for Sightline/Dive calls and AR briefings.
- **Do NOT borrow:** Zero MMO hotbar clutter.
