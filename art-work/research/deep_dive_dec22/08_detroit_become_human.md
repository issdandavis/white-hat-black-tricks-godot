# Deep Dive 08 — Detroit: Become Human (2018)

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/DETROIT_ZOMBOID_DEC5.md`
- `/workspace/college-hacker-game/art-work/research/REFERENCE_LOOKS.md`

---

## 1. Making Of
- **Studio:** Quantic Dream (Paris, France), directed by David Cage; published by Sony Interactive Entertainment (PS4 2018, PC 2019).
- **Engine:** Proprietary **Quantic Dream PBR Engine** (built from scratch for PS4 with clustered forward/deferred lighting, area lights, physically based skin/eye/hair shaders, and full-body + facial performance capture).
- **Art pipeline & lighting:** Technical Director Guillaume Caurant detailed at **GDC 2018** how Quantic Dream built physically based lighting with **analytic area lights, volumetric fog, pre-integrated skin subsurface scattering, and real-time screen-space reflections** — plus per-shot cinematic camera framing that gave artists tight control over focal length and bokeh ([GDC 2018 PDF](https://media.gdcvault.com/gdc2018/presentations/CAURANT_GUILLAUME_The_Lighting_Technology.pdf); [GDC 2018 Talk Video](https://youtube.com/watch?v=7dVv6XwkLbM); [Digital Foundry Tech Analysis](https://www.digitalfoundry.net/articles/digitalfoundry-2018-detroit-become-human-tech-analysis)).

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *DETROIT BECOME HUMAN Gameplay Walkthrough FULL GAME (No Commentary)* — https://www.youtube.com/watch?v=WapSy5vvh1k (**30.0 minutes**, 05:00–35:00, 20 sampled frames) — Contact sheet: `sheets/08_detroit_become_human_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Camera & framing:** Film-grade over-the-shoulder and close-up framing with shallow depth of field (`13:10`, `23:47`, `25:18`, `26:49`). Even mundane errands — walking through a rainy plaza (`17:43`), an autumn park (`19:14`), or picking up a magazine (`34:24`) — feel cinematic because of deliberate lens choices and crisp eye-line composition.
- **Faces & lighting:** Best-in-class realistic eye wetness, soft rim lighting separating dark hair from dark rooms (`13:10`, `26:49`), and subtle skin subsurface glow under overcast daylight (`16:12`, `23:47`).
- **Diegetic UI (standout for WHBT!):** Look at `05:36`, `07:06`, `14:41`, and `31:22` — **clean, world-anchored AR scan overlays** (thin white/cyan leader lines, crisp sans-serif labels, subtle wireframe reconstructions) floating right over real-world objects instead of opaque menu boxes!
- **What works / what doesn't:** Works: world-space AR UI, cinematic close-up lighting, tactile everyday prop close-ups (`32:53`, `34:24`). Doesn't work for us: restrictive corridor navigation and photoreal hyper-serious drama would clash with our open college sandbox and cartoon-funny tone.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Quantic Dream had to render movie-quality close-ups across thousands of branching scenes on base PS4 hardware. Their GDC 2018 talk explains how they avoided costly ray tracing by combining **baked irradiance volumes + analytic rectangular area lights + artist-placed dialogue rim lights** and strict physically based roughness calibration so wet streets (`17:43`) and human skin read believably at 30 fps ([GDC 2018](https://media.gdcvault.com/gdc2018/presentations/CAURANT_GUILLAUME_The_Lighting_Technology.pdf)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — World-space CampusOS / Hacker AR scan overlays:** When Jules toggles Sightline / CampusOS scanner mode, project thin white/cyan 3D-to-2D leader lines and crisp floating tags onto routers, cameras, Wi-Fi nodes, and student devices — directly inspired by `05:36` and `31:22`.
- **Borrow — Shallow DOF + rim-light dialogue framing:** Add a subtle `CameraAttributesPractical` DOF blur + soft rim light during close-up cutscenes so Jules and Mara pop cleanly off busy dorm/campus backgrounds.
- **Borrow — Tactile prop close-ups:** When inspecting flyers, notes, or hardware clues, swing the camera in close like `34:24` instead of popping up a generic gray modal window.
- **Do NOT borrow:** Don't lock the player into narrow scripted QTE corridors or chase photoreal facial pore scans; keep our cleaner Fable/Catalyst face aesthetic.
