# Deep Dive 22 — inZOI (KRAFTON / inZOI Studio, Early Access)

**Requested by:** Issac Davis, Dec 22, 2026 — "Research inZOI and Kaneva the way Graphy deep-dived the others, and tell me what to borrow."
**Format:** matches Graphy's deep dive in `/workspace/college-hacker-game/art-work/research/deep_dive_dec22/` (read only; not edited).
**Scope:** research only. No game files were changed, nothing committed or pushed.
**Inspiration only:** nothing below suggests copying inZOI's maps, art, names, UI text, code, or assets.

---

## 1. Making Of
- **Studio & publisher:** inZOI Studio, published by KRAFTON (South Korea). Producer and director: Hyungjun "Kjun" Kim. *(Verified — [Gematsu, Nov 7, 2024](https://www.gematsu.com/2024/11/inzoi-launches-in-early-access-on-march-28-2025); [CGMagazine interview, Jul 26, 2025](https://www.cgmagonline.com/interviews/inzoi-director-simulation-krafton/).)*
- **Engine:** Unreal Engine 5. *(Verified — Steam page overview quoted by Gematsu.)*
- **Release:** Early Access on PC via Steam, **March 28, 2025**; a full release was "planned across both console and PC". *(Verified — Gematsu.)* As of **Dec 22, 2026** it is **still in Early Access**: the Steam news hub lists a Dec 17, 2026 post offering DLCs "for free during Early Access", plus a v0.12.3 hotfix on Dec 16, 2026. *(Verified — [Steam news hub](https://store.steampowered.com/news/app/2456740).)*
- **Sales:** about 1M copies in roughly the first week of Early Access; CGMagazine reported average Steam players falling from about 9,400 in April 2025 to about 1,400 over a later 30-day window. *(Verified as reported by CGMagazine, Jul 2025; later figures not checked.)*
- **Hardware:** official minimum GPU is an RTX 2060 / RX 5600 XT with 6 GB VRAM; recommended RTX 3070 with 8 GB+. *(Verified — [PCGamesN system requirements, updated Jul 22, 2025](https://www.pcgamesn.com/inzoi/system-requirements).)* That is heavier than our GTX 1660 Ti 6 GB target, so we borrow ideas, not the rendering load.
- **Cities:** the footage shows **Bliss Bay** (a "City of BLISS BAY" bus at P2 `1:00:00`, and the in-game tablet map titled "Bliss Bay" at P3 `2:15:00`). *(Verified from footage.)*

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage as **sampled still frames**, not continuous playback. This box has no Steam/GPU, and YouTube blocked yt-dlp with its bot check, so the footage is three Internet Archive recordings of Twitch streams by PuttPuttBJ (April 2025, Early Access build). Frames were pulled every 120–150 s across each full stream and viewed as overview sheets, then 36 candidate frames were pulled at full 480p and viewed larger, and 20 were chosen for the contact sheet.

- **Videos examined:**
  1. *InZoi w/ PuttPuttBJ (Part 1)* — Internet Archive item [2025-04-07-23-12-42](https://archive.org/details/2025-04-07-23-12-42) — 104.2 min stream; 42 frames every 150 s. Almost all of it is the **character creator** and build-mode menus, so it was used only for context.
  2. *InZoi w/ PuttPuttBJ & Phishy (Part 2)* — Internet Archive item [2025-04-09-22-41-53](https://archive.org/details/2025-04-09-22-41-53) — 157.5 min stream; frames every 120 s across the whole stream. In-world gameplay runs about **0:44:00–1:42:00**.
  3. *InZoi w/ PuttPuttBJ & Phishy (Part 3)* — Internet Archive item [2025-04-10-22-28-28](https://archive.org/details/2025-04-10-22-28-28) — 161.6 min stream; frames every 120 s across the whole stream. Mostly build mode, menus and character creator until about 1:52:00; in-world gameplay about **1:54:00–2:41:00**.
- **Minutes of in-world gameplay covered:** about **58 min** (Part 2) + **47 min** (Part 3) ≈ **105 min** of stream time sampled, well over the 30-minute target. Because the method is still frames every 2–2.5 minutes (about 50 in-world frames), short events between samples may be missed.
- **Contact sheet (20 frames):** `sheets/22_inzoi_sheet.jpg` — 16 frames from Part 2 (0:45:00–1:36:00) and 4 from Part 3 (2:09:00–2:27:00).

### Timestamped observations
- **P2 `0:45:00` — cutaway buildings.** The camera is outside and above a street; the near building's roof and upper wall are gone so you can see a furnished room and the people inside. Cars and a few pedestrians on the sidewalk.
- **P2 `0:48:00` — lived-in interior seen through the cutaway:** dining table with people seated, TV, shelves, warm indoor light against bright daylight outside.
- **P2 `0:51:00`, `1:03:00` — driving view** behind the player's car on a palm-lined suburban street with other traffic, sidewalks, hedges, power lines.
- **P2 `1:00:00` — city bus** lettered "City of BLISS BAY", passing a residential street. Everyday transit makes the town feel scheduled and alive.
- **P2 `1:06:00` — boardwalk** with shops, colored awnings and railings along the water.
- **P2 `1:10:00` — beach at low sun:** long shadows, sun glare on wet sand, the car driving along the shore road. Time of day changes the mood strongly.
- **P2 `1:12:00`, `1:15:00` — pier and beach** with small groups of townsfolk.
- **P2 `1:16:00` — plaza with a context menu** on a townsman: "Personal Action", "Smart Zoi", "Interaction Action", "AI Motion", "Posture", with sub-lists such as "what the fucks going on", "Skibidi bop dance", "gangnam style" (the streamers' own picks). Fountains, balloons, keyboard and mic stands set up for performers.
- **P2 `1:18:00` — plaza gathering:** a small crowd stands in a loose ring, a few people dancing, **floating music notes** above them. Readable at a glance.
- **P2 `1:21:00` — buskers:** three street performers with mic stands, guitar and a small amp, a few listeners; music-note particles again.
- **P2 `1:27:00` — night plaza:** string lights, a lit food cart, purple-blue evening light, a "Pocket Market" notification card.
- **P2 `1:30:00` — in-game smartphone** overlay on the right side: clock 8:30 PM, weather, app grid, message bubbles from townsfolk ("Ask If They Have a Thing I Can Borrow", "Discuss the Difference Between…"). Speech bubbles float over the characters in the room.
- **P2 `1:33:00` — small apartment:** shelving, books, boxes, a desk; clutter makes it look lived in.
- **P2 `1:36:00` — evening interior,** character seated in an armchair, lamps on, dark windows.
- **P2 `1:42:00` — interior at 11:01 PM** (seen in the larger candidate frame, not on the sheet): sparkle particles around a character, a notification card bottom-right.
- **P3 `2:09:00` — dollhouse cutaway** of an apartment block: several rooms visible at once from above, each with its own furniture.
- **P3 `2:15:00` — tablet town map** titled "Bliss Bay" with many colored pins across the city grid and waterfront.
- **P3 `2:18:00` — two townsfolk talking on a park path** beside a bench, dappled tree shadows (larger frame shows a schedule card "Clavier Park in Progress… AM 11:00 – PM 02:00").
- **P3 `2:27:00` — character sheet panel:** name, traits, "Desired Life", "Meow Store", skills, preferences (food icons), urges, values. Lots of life-sim data in one panel.

### What works / what doesn't
- **Works:** the realistic PBR town reads as a real place, while the humor comes from people — buskers, dancers, odd emotes, speech bubbles. Roof cutaways keep interiors readable from the street-level camera. Day-to-night lighting and weather change the mood of the same streets.
- **Doesn't work for us:** the dense life-sim panels (character sheet, phone apps, needs) are heavy for a third-person RPG, and the rendering cost is above our target hardware.

## 3. Developer Behind the Scenes
- **Life sims are hard to build.** Kjun said the biggest lesson since Early Access was "understanding why games in this genre so rarely appear in the world. It's simply very, very difficult," citing the massive data to manage and the "humanistic perspective" the content needs. He added that, starting over, "it may have been more efficient to set up rule-based tools or mods early on." *(Verified quote — [CGMagazine, Jul 26, 2025](https://www.cgmagonline.com/interviews/inzoi-director-simulation-krafton/).)*
- **Realism vs. game logic.** With realistic graphics, the team had to decide "which scenes to portray with realism and which to treat more abstractly," and settled on letting "a certain level of 'game logic'" cover some parts of life. *(Verified quote — CGMagazine.)*
- **Smart Zoi (experimental AI).** An optional feature using a small language model from KRAFTON, run on-device; it adds "Inner Thoughts" text and an end-of-day analysis. VG247 calls it "highly experimental and resource-intensive," notes it can force graphics settings down a level, and reports prompts sometimes having little effect or being misread. *(Verified — [VG247, Apr 7, 2025](https://www.vg247.com/inzoi-smart-zoi).)*

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Roof/wall cutaway for interiors seen from outside (P2 `0:45:00`, `0:48:00`, P3 `2:09:00`).** When the camera looks down into a building or sits above a roofline, fade or hide roof and upper-wall meshes (a per-building `cutaway` group toggled by camera height/angle, or a dither fade in the material). Cheap, no extra lights, and it makes dorms and shops feel occupied. Keep it for the out-of-body fly camera and top-down views; don't cut away in normal third-person walking unless the camera clips.
- **Borrow — Street performers and readable "something's happening" cues (P2 `1:18:00`, `1:21:00`).** Put a busker or small dance circle in Harbor End plazas on a schedule, with a loose ring of listeners who wander on and off on their own routines, plus a few floating music-note particles. Nobody looks for or follows Jules; they perform for whoever is around.
- **Borrow — Everyday transit and street dressing (P2 `1:00:00`, `1:06:00`).** A town bus or shuttle with a Harbor End route name, boardwalk railings, awnings and benches. Visual dressing only; leave the existing traffic and movement systems as they are.
- **Borrow — Golden-hour and night mood on the same streets (P2 `1:10:00`, `1:27:00`).** Tune the existing day/night cycle for low-sun long shadows and warm string lights or food-cart glow at night, using a few emissive materials and cheap lights rather than many shadow casters.
- **Borrow — Small notification cards for town events (P2 `1:27:00`, P3 `2:18:00`).** A small bottom-right card like "Open Mic at the pier, 7–9 PM" that hints at where life is happening, without pulling Jules anywhere.
- **Do NOT borrow:**
  - Smart Zoi / language-model NPC brains: experimental, resource-heavy, and unpredictable; far too costly for a GTX 1660 Ti 6 GB.
  - The dense character-sheet, phone-app and needs panels; keep WHBT's HUD light.
  - inZOI's photoreal UE5 fidelity target; our look is realistic PBR with cartoon-funny characters, built for mid-range hardware.
  - Any copying of Bliss Bay's layout, buildings, UI text, names or assets.

## Gaps
- Frames only, no continuous playback or audio; events between 2-minute samples may be missed.
- Footage is from April 2025 Early Access streams; later updates (through v0.12.x in Dec 2026) may have changed features. Not re-checked in current builds.
- Part 1 is almost entirely character creation, so it adds little to the world observations.

## Works Cited
- "inZOI launches in Early Access on March 28, 2025." *Gematsu*, 7 Nov. 2024, www.gematsu.com/2024/11/inzoi-launches-in-early-access-on-march-28-2025.
- "inZOI." *Steam News Hub*, store.steampowered.com/news/app/2456740. Accessed 22 Dec. 2026.
- Gafton, Eduard. "inZOI Director Hopes To Evolve The Game 'Into A Simulation Where We Use AI For Characters'." *CGMagazine*, 26 July 2025, www.cgmagonline.com/interviews/inzoi-director-simulation-krafton/.
- Jones, Rebecca. "Smart Zoi: How to enable inZOI's advanced character AI (and whether you should)." *VG247*, 7 Apr. 2025, www.vg247.com/inzoi-smart-zoi.
- Walsh, Niall. "inZOI system requirements." *PCGamesN*, updated 22 July 2025, www.pcgamesn.com/inzoi/system-requirements.
- PuttPuttBJ. "InZoi w/ PuttPuttBJ (Part 1)." *Internet Archive*, uploaded Apr. 2025, archive.org/details/2025-04-07-23-12-42.
- PuttPuttBJ. "InZoi w/ PuttPuttBJ & Phishy (Part 2)." *Internet Archive*, uploaded Apr. 2025, archive.org/details/2025-04-09-22-41-53.
- PuttPuttBJ. "InZoi w/ PuttPuttBJ & Phishy (Part 3)." *Internet Archive*, uploaded Apr. 2025, archive.org/details/2025-04-10-22-28-28.
