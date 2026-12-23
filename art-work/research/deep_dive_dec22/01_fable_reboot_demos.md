# Deep Dive 01 — New Fable (Fable 4) & Gameplay Demos

**Builds on existing project research:**
- `/workspace/college-hacker-game/docs/research/YOUTUBE_REF_QJ5RZUUHEKO_DEC17.md`
- `/workspace/college-hacker-game/docs/research/YOUTUBE_REF_EUMGRBDTOLC_DEC17.md`
- `/workspace/college-hacker-game/art-work/research/REFERENCE_LOOKS.md`

---

## 1. Making Of
- **Studio:** Playground Games (Leamington Spa, UK; RPG team founded specifically for *Fable*), published by Xbox Game Studios.
- **Engine:** **ForzaTech** (built by Turn 10 and Playground Games for *Forza Motorsport* / *Forza Horizon*, heavily extended for third-person character traversal, melee/magic combat, dialogue, and dense NPC villages). Game Director Ralph Fulton explained in a 2026 *GamesIndustry.biz* interview why they stayed on ForzaTech: *"We know how to ship games in ForzaTech, and that's important. Knowing what your path to finish looks like is a really important thing in game dev."* ([GamesIndustry.biz](https://www.gamesindustry.biz/youd-be-nuts-to-take-on-all-of-that-in-the-first-project-and-yet-here-we-are-how-playground-is-finally-making-good-on-an-all-new-fable)).
- **Art pipeline & look:** Pairs ForzaTech's physically based daylight, photogrammetry-grade foliage/stone, and atmospheric scattering (honed on British countryside in *Forza Horizon 4*) with a distinctly British fairy-tale caricature in character silhouettes, costumes, and dry-comedy framing. Materials stay realistically PBR (mossy cobblestone, hand-hewn timber, wool, leather), while facial proportions and acting carry storybook warmth rather than grimdark hyper-realism.
- **Scale & dialogue:** Reported in the 2026 Ralph Fulton interview as featuring roughly 150,000 voice lines and reactive town reputation systems ([GamesIndustry.biz](https://www.gamesindustry.biz/youd-be-nuts-to-take-on-all-of-that-in-the-first-project-and-yet-here-we-are-how-playground-is-finally-making-good-on-an-all-new-fable)); exact final retail line count and launch specs remain **unverified** until retail release.
- **Release status (rechecked Dec 22, 2026):** The new *Fable* is **not out yet**. It was delayed from fall 2026 to February 2027 ([Gematsu, May 29, 2026](https://www.gematsu.com/2026/05/fable-delayed-to-february-2027)) and is dated **February 23, 2027** for PS5, Xbox Series and PC ([Gematsu, Jun 7, 2026](https://www.gematsu.com/2026/06/fable-launches-february-23-2027); still listed for Feb 23, 2027 by [Pure Xbox, Dec 11, 2026](https://www.purexbox.com/news/2026/12/four-xbox-published-games-have-been-announced-to-date-for-2027)). The footage examined here is therefore pre-release demo/preview gameplay.

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Videos examined:**
  1. *FABLE New Gameplay Demo 4K* — https://www.youtube.com/watch?v=QJ5RzuUHeko (**30.0 minutes** examined, 00:00–30:00, 20 sampled frames) — Contact sheet: `sheets/01_fable_reboot_demos_sheet.jpg`
  2. *Fable - 18 Minutes Of Questing Gameplay* — https://www.youtube.com/watch?v=eUMgrbdTOLc (**18.1 minutes** examined, full 18m10s video, 20 sampled frames) — Contact sheet: `sheets/01b_fable_questing_18m_sheet.jpg`
- **Total footage examined:** **48.1 minutes**.
- **Camera & movement:** Over-the-shoulder third-person camera sits low enough to frame vertical town landmarks (cathedral spire at `00:36`, timber gables at `11:12`) while keeping the hero grounded in the street. Horseback riding (`18:47`; `00:21` in 18m demo) pulls back gently so road-edge fences and canopy overhangs feel fast without losing readability.
- **Faces & expressions:** Close-ups (`03:37`, `09:41`, `12:43`, `21:49`; `05:50`, `09:30`, `12:15` in 18m demo) hit a sweet spot: realistic PBR skin/eyes with clean planes, warm rim/candle light, and expressive eyebrow/mouth acting that reads immediately at mid-distance.
- **Lighting & atmosphere:** Strong warm key-sun contrast with cool sky fill in shadows and dappled tree-canopy shadows across cobblestones (`00:36`, `11:12`, `20:18`; `10:25` in 18m demo). Interiors drop into warm hearth/candle amber (`05:08`, `06:39`, `12:15`).
- **UI & town life:** Minimalist circular compass/minimap bottom-left; zero cluttered quest-log walls. Standout UI moment: floating diegetic-style NPC reputation cards (`24:51`, `26:22`, `29:24`) showing *"Jack the Beggar — BECAUSE YOU HAVE A REPUTATION: Fearsome / Kind"* and *"Megan the Merchant — Shrewd"* with 5-pip relationship dots right beside the NPC.
- **What works / what doesn't:** Works brilliantly: readable town sightlines, warm foliage-meets-stone contrast, instant reputation feedback, physical comedy in combat (`15:45`). Watch out for: some dark interior shots (`04:01`, `06:45` in 18m demo) crush into near-black without a clear fill light.

## 3. Developer Behind the Scenes
- **Core challenge & solution:** Adapting a racing engine (ForzaTech) to a character-driven open-world RPG meant building an entire character animation, combat, dialogue, and AI town-life stack from scratch inside a rendering engine optimized for high-speed streaming and British landscapes. Playground Games leaned into ForzaTech's existing streaming/weather/foliage strengths rather than restarting on an unfamiliar engine ([GamesIndustry.biz](https://www.gamesindustry.biz/youd-be-nuts-to-take-on-all-of-that-in-the-first-project-and-yet-here-we-are-how-playground-is-finally-making-good-on-an-all-new-fable)).
- **Art-direction philosophy:** Keeping *Fable*'s irreverent, grounded British wit alive inside modern photoreal PBR by letting proportion, costume layering, and comedic NPC reactions carry the humor instead of flat cartoon shaders.

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Warm daylight + dappled foliage shadows over realistic PBR stone/wood:** In Godot 4.7.2 Forward+ with AgX tonemapping, pair a slightly warm `DirectionalLight3D` key with cool `ProceduralSkyMaterial` ambient fill and real tree-canopy shadow leaves on Harbor End's main walkways. Cheap on GTX 1660 Ti 6 GB and immediately delivers that inviting PNW storybook-real feel.
- **Borrow — Floating NPC Reputation Cards:** Directly adapt the `24:51`/`26:22`/`29:24` compact NPC card for *White Hat, Black Tricks*'s punching-up reputation: when Jules targets or talks to a student/faculty/townie, show a clean 2D `Control` card anchored near the NPC with their name, 1-word reputation tag (*"Punching Up"*, *"Snitch"*, *"Local Legend"*), and a 5-pip trust meter.
- **Borrow — Interior amber warmth vs exterior crisp daylight:** Use localized warm `OmniLight3D` fills + subtle `WorldEnvironment` transition zones when entering the frat basement, library, or coffee shop so interiors never crush to flat black.
- **Do NOT borrow:** Don't chase ForzaTech's photogrammetry texture density or 150k-line voice scope; keep our 6 GB VRAM budget lean with shared trim sheets, smart roughness variation, and expressive 38-blendshape facial acting.
