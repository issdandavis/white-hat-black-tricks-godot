# Deep Dive 20 — Fallout 4 (2015) — Intro Bathroom Mirror Scene & Art Direction

**Builds on existing project research:**
- Previously only noted as Issac's long-term VR mirror goal (Dec 16); this file is our first full deep dive.

---

## 1. Making Of
- **Studio:** Bethesda Game Studios (Rockville, MD), directed by Todd Howard; published by Bethesda Softworks (2015).
- **Engine:** **Creation Engine** (upgraded from *Skyrim* with physically based shading, volumetric god-rays, dynamic weather, real-time facial sculpting morph targets, and diegetic Pip-Boy/CRT terminal interfaces) ([The Graphics Technology of Fallout 4 — Bethesda](https://archive.ph/2023.03.07-192214/https://bethesda.net/en/article/2Y37xeRPeUW0EgkgaKW8oA/the-graphics-technology-of-fallout-4); [Bethesda Artists ZPlay Breakdown](https://www.youtube.com/watch?v=60z1coe7FPg)).
- **The Intro Bathroom Mirror Scene (key Issac reference!):** Debuted at E3 2015 ([E3 2015 Reveal](https://www.youtube.com/watch?v=i7QK_yEgsV0)), *Fallout 4* opens right in front of a warm suburban bathroom mirror where the couple trades banter while the player sculpts their face **directly on the reflected 3D mesh** (clicking/dragging nose, brow, jaw, cheeks in real time with no floating slider wall) and seamlessly switches between Nate and Nora simply by turning the camera in the mirror.

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *Fallout 4 Gameplay Walkthrough Part 1 (No Commentary)* — https://www.youtube.com/watch?v=cGkXiQmaonY (**30.0 minutes**, 02:00–32:00, 20 sampled frames; covers pre-war Sanctuary home, Vault-Tec registration, Vault 111 cryo escape, CRT terminal, Pip-Boy pickup, and wasteland reveal) — Contact sheet: `sheets/20_fallout_4_mirror_sheet.jpg`
- **Total footage examined:** **30.0 minutes** (plus verified E3 2015 mirror-scene reveal sources).
- **Warm retro-domestic contrast:** Look at `04:06`, `05:37`, `08:39`, and `10:10`: before the bombs fall, *Fallout 4*'s world is bright, warm, saturated mid-century Americana (pastel turquoise TVs, red armchairs, golden autumn trees) — making the sudden cold cyan cryo-vault shift (`13:12`, `14:43`, `22:18`) hit hard emotionally.
- **Diegetic screens & hardware (huge bonus for WHBT!):** Look at `07:08` (S.P.E.C.I.A.L. stats framed as a physical Vault-Tec clipboard form), `17:45` & `19:16` (chunky curved CRT green-phosphor terminal with playable mini-game), and `23:49` (Pip-Boy raised right up to the camera with real fingers turning the dial!).
- **What works / what doesn't:** Works: mirror-based diegetic character identity, tactile physical computer/wrist UI, bold pre-war vs vault lighting contrast. Doesn't work as well: Creation Engine's stiff dialogue animations and occasional flat skin speculars (`08:39`, `28:22`).

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Bethesda's artists wanted character creation to feel grounded in the world rather than a sterile void menu. Technically, the bathroom mirror works by rendering the live sculpted character cleanly in a framed bathroom rig (or planar reflection / duplicated mirror-space rig) with warm vanity lighting so every nose/jaw morph reads immediately ([E3 2015 Reveal](https://www.youtube.com/watch?v=i7QK_yEgsV0); [Bethesda Graphics Tech](https://archive.ph/2023.03.07-192214/https://bethesda.net/en/article/2Y37xeRPeUW0EgkgaKW8oA/the-graphics-technology-of-fallout-4)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Dorm/Bathroom Mirror Scene (and long-term VR mirror):** In Godot 4.7.2 Forward+, build a real-time **SubViewport planar mirror** in Jules's frat-basement/dorm bathroom (rendered only when the player is within 3 meters and facing the mirror, at 512–1024 px, keeping GTX 1660 Ti 6 GB frame times smooth). Use it for outfit/hair checks, expression testing, and eventually our VR mirror milestone.
- **Borrow — Tactile CampusOS CRT/laptop framing:** Frame CampusOS hacking sessions with a physical monitor bezel, subtle screen curvature, and hand/keyboard presence (`17:45`, `23:49`) so the sandboxed PC feels like a real machine on Jules's desk.
- **Do NOT borrow:** Don't copy Creation Engine's stiff standing-stare dialogue poses or post-apocalyptic gloom.
