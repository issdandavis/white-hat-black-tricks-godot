# Deep Dive 06 — The Sims & Classic Sims Machinima

**Builds on existing project research:**
- `/workspace/college-hacker-game/docs/research/sims_skate3_zomboid.md`
- `/workspace/college-hacker-game/docs/research/floor_plans_and_home_building_reference.md`
- `/workspace/college-hacker-game/docs/research/AI_VILLAGE_NPC_LOGIC_DEC16.md`

---

## 1. Making Of
- **Studio:** Maxis (Walnut Creek / Redwood Shores, CA), created by Will Wright; published by Electronic Arts.
- **Engine & architecture:** Proprietary Maxis C++ simulation engine built around **Smart Objects (advertised affordances)** — instead of putting all AI logic inside the Sim, every piece of furniture (fridge, bed, easel, arcade machine) broadcasts what needs it satisfies (Hunger, Fun, Social, Hygiene) and carries the animations/interactions for using it ([Making Of: The Sims — Rock Paper Shotgun](https://www.rockpapershotgun.com/making-of-the-sims); [What The Hell Happened to The Sims](https://www.youtube.com/watch?v=1ih_6OMNGgQ)). *The Sims 2* (2004) moved to full 3D characters with expressive facial blendshapes and a built-in movie-capture camera, which ignited the golden era of **Sims 2 Machinima** on YouTube.
- **Art pipeline & look:** Clean, readable domestic architecture with automatic cutaway walls, slightly exaggerated puppet-like facial/body acting (so emotions read even from isometric distance), and Gibberish "Simlish" paired with floating icon thought bubbles so players project their own comedy and drama onto characters.
- **Sources:**
  - *Making Of: The Sims* (Rock Paper Shotgun, 2008) — https://www.rockpapershotgun.com/making-of-the-sims
  - *Emergent Storytelling Techniques in The Sims* (GDC / talk) — https://www.youtube.com/watch?v=YjuOSgPdtS0
  - *GDC 2005 Report: The Future of Content* (Will Wright) — https://www.gamedeveloper.com/design/gdc-2005-report-the-future-of-content

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage & classic machinima (no Steam/GPU on this box; not played directly).
- **Videos examined:**
  1. *The Sims 3 Long Gameplay (No Commentary)* — https://www.youtube.com/watch?v=tnWb60CAQE8 (**30.0 minutes**, 05:00–35:00, 20 sampled frames) — Contact sheet: `sheets/06a_the_sims_3_sheet.jpg`
  2. *Sims 2 - Creepy Hotel (Classic Sims 2 Machinima)* — https://www.youtube.com/watch?v=C-RpAQI6Hho (**6.9 minutes**, full short film, 20 sampled frames) — Contact sheet: `sheets/06b_sims2_machinima_sheet.jpg`
- **Total footage examined:** **36.9 minutes** (30.0 min *Sims 3* + 6.9 min *Sims 2 Machinima*).
- **Camera & room readability:** In *Sims 3*, cutaway walls (`05:36`, `26:49`, `29:51`, `34:24`) make entire apartments and dorm-style rooms readable at a glance — every object tells a story about who lives there. Night town view (`16:12`) shows glowing map tags across the neighborhood.
- **Faces, gestures & machinima magic:** Watch the *Sims 2 Machinima* frames (`01:10`, `02:54`, `03:15`, `04:17`): broad, theatrical hand gestures (cupping hands to shout at `02:54`, clasping hands in worry at `03:15`, wide-eyed jazz-hands shock at `04:17`) + clean subtitles carry whole comedy/drama scenes even with 2004 low-poly models! In *Sims 3*, floating thought/speech bubbles (`10:08`, `11:39`, `13:10`, `20:45`) communicate NPC gossip and intent without a single paragraph of text.
- **What works / what doesn't:** Works: smart-object daily routines, instant icon-bubble communication, expressive theatrical body language that makes comedy land effortlessly. Doesn't work for us: *Sims 3*'s dense bottom-bar UI (`05:36`) is too spreadsheet-heavy for an over-the-shoulder RPG.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Will Wright originally pitched *The Sims* as an architectural dollhouse (*Dollhouse* / *Home Tactics*); Maxis executives initially doubted anyone would play it. Putting the AI *inside the furniture* (smart objects) solved the combinatorial explosion of expansion packs — new props automatically taught Sims how to live with them without rewriting core NPC AI ([Rock Paper Shotgun](https://www.rockpapershotgun.com/making-of-the-sims)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Smart-Object NPC routines:** Give Harbor End props (coffee machine, library tables, dorm desks, skate ledges, vending machines) an `InteractableAffordance` metadata resource advertising need/activity tags so background students naturally study, grab coffee, or hang out without hand-scripting every NPC's day.
- **Borrow — Classic Sims Machinima gesture library:** Build 10–12 broad, readable upper-body comedic gestures (double-take, awkward wave, facepalm, excited point, shoulder shrug) triggered alongside our 38 facial blendshapes so dialogue scenes feel genuinely cartoon-funny inside realistic PBR rooms.
- **Borrow — Subtle floating icon bubbles for background chatter:** When two students gossip across the quad, pop a small clean icon bubble (coffee cup, laptop, exclamation) so the campus feels socially alive at a glance.
- **Do NOT borrow:** Don't clutter our third-person HUD with Sims-style 6-need micromanagement bars; keep daily routines light and fun.
