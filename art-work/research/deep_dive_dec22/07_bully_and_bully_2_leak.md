# Deep Dive 07 — Bully (2006 / Scholarship Edition) & Leaked Bully 2 Prototype

**Builds on existing project research:**
- `/workspace/college-hacker-game/docs/research/bullworth_map.md`
- `/workspace/college-hacker-game/docs/research/SKATEPARK_MECHANICS_BULLY_THPS_DEC12.md`
- `/workspace/refs/bully/VIDEO_BREAKDOWN.md`

---

## 1. Making Of
- **Studio:** Rockstar Vancouver (originally Barking Dog Studios), published by Rockstar Games (*Bully* PS2 2006; *Scholarship Edition* Xbox 360/PC 2008 by Mad Doc Software / Rockstar New England). *Bully 2* was prototyped at Rockstar New England around 2008–2009 and cancelled as staff shifted to *Max Payne 3*, *Red Dead Redemption*, and *GTA V*. Rechecked Dec 22, 2026: still cancelled, with no announcement of a revival; coverage from June 2026 still describes it as cancelled and cites Dan Houser's September 2025 "bandwidth" explanation ([GTA Zone, Jun 22, 2026](https://gta-zone.com/news/why-bully-2-was-cancelled/)).
- **Engine:** *Bully* (PS2) ran on **RenderWare** (the same engine as *GTA III/San Andreas*), heavily adapted for tight indoor/outdoor school-schedule streaming, melee grappling, and NPC clique AI. *Scholarship Edition* moved to **Gamebryo** for Xbox 360/PC. *Bully 2*'s cancelled prototype reportedly ran on an early version of Rockstar's **RAGE** engine with deeper NPC memory/reputation and enterable interiors (reported by former devs in IGN / interviews; exact build state remains **unverified** as no official release exists).
- **Sources:**
  - *Building a Better Bully* (IGN, 2006) — https://www.ign.com/articles/2006/10/12/building-a-better-bully
  - *Former Rockstar Developers Share Details on the Development of the Cancelled Bully 2* (IGN, 2022) — https://www.ign.com/articles/former-rockstar-developers-share-details-on-the-development-of-the-cancelled-bully-2
  - *Rockstar Co-Founder Reveals Why Bully 2 Was Never Made* (TheGamer) — https://www.thegamer.com/bully-rockstar-games-bully-2-development-timeline-resources/

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly). For *Bully 2*, no finished game or 30-minute playable build exists publicly; coverage relies on developer interviews and press reports.
- **Video examined:**
  1. *BULLY REMASTERED | PC Gameplay [4K UHD]* — https://www.youtube.com/watch?v=S0ZxW7LOVsg (local `/workspace/refs/bully/ref_S0ZxW7LOVsg.mp4`, **30.0 minutes** examined from 00:00–30:00 of the 46m video, 20 sampled frames) — Contact sheet: `sheets/07_bully_sheet.jpg`
- **Total footage examined:** **30.0 minutes** (*Bully*); **0 minutes** playable footage for cancelled *Bully 2* (sourced via dev reports).
- **Camera & movement:** Tight, punchy third-person camera framed for hallways, stairwells, and compact quads (`11:12`, `14:14`, `23:20`). Running, sprinting, climbing trees (`27:53`), and interacting with lockers/soda machines (`08:10`) feel immediate because every corridor is scaled to foot/skateboard speed, not highway cars.
- **Faces & clique readability:** Look at the instant visual comedy of the cast (`03:37` Principal Crabblesnitch, `09:41` Gary, `29:24` Algie in the library): slightly caricatured faces + unmistakable **color-coded clique uniforms** (green sweater-vests, blue Bullworth vests, varsity jackets) let you read social faction from 30 meters away.
- **Lighting & campus feel:** Golden autumn sunlight over ivy-covered red brick and wrought-iron gates (`00:36`, `02:06`, `26:22`), shifting to warm amber fluorescent school hallways (`11:12`, `15:45`) and cozy library wood (`29:24`).
- **UI & schedule:** Iconic top-left **analog school clock** (`15:45`, `26:22`) + top-right circular radar showing nearby clique dots and class bells, with simple bottom-left weapon/item slot (`18:47`).
- **What works / what doesn't:** Works: compact, dense campus-to-town scale; unmistakable faction silhouettes; school-clock pacing; irreverent PG-13 teen comedy. Doesn't work as well: frequent black loading cards entering classes (`21:49`) and dated flat hallway lighting.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Rockstar Vancouver had to make a *tiny* map feel as alive as *GTA*. Their solution: **every single student on campus is a named, persistent NPC** (roughly 60–70 distinct students instead of anonymous clones) with a daily class schedule and faction loyalty. Former *Bully 2* developers told IGN they had a playable slice (roughly 6–8 hours of gameplay, small-town summer setting, enterable houses, glass-breaking and grass-growing tech) before Rockstar pulled the team onto larger tentpole titles ([IGN](https://www.ign.com/articles/former-rockstar-developers-share-details-on-the-development-of-the-cancelled-bully-2)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Small named cast over generic clones:** Make Harbor State College's core 40–60 campus NPCs named individuals with distinct silhouette/palette cues (tech club hoodies, frat letterman jackets, art-dept layers, campus security) so bumping into them across town builds real familiarity.
- **Borrow — Compact foot/skate-first campus-to-town scale:** Keep the walk from Jules's frat basement to the quad, library, and downtown Harbor End short, scenic, and packed with interactive props (vending machines, flyers, benches, skate rails).
- **Borrow — Clear time-of-day clock HUD:** A clean, minimal campus clock (top-left or phone header) ties daily routines, classes, and dusk lighting shifts together.
- **Do NOT borrow:** Don't copy *Bully*'s black-screen interior load cuts or its dated low-contrast hallway lighting; keep transitions seamless where possible.
