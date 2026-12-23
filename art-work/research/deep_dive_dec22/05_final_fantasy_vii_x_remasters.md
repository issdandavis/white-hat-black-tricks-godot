# Deep Dive 05 — Final Fantasy VII, Final Fantasy X & Final Fantasy Remasters

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/FF_REMASTER_RESEARCH_DEC20.md` (deep technical study already done on Dec 20 — cited & extended here with watched gameplay footage)
- `/workspace/college-hacker-game/art-work/research/REFERENCE_LOOKS.md`

---

## 1. Making Of
- **Studio:** Square Enix (originally Square Co. for *FFVII* 1997 and *FFX* 2001; Creative Studio I for *FFVII Remake* 2020; Virtuos co-developed *FFX/X-2 HD Remaster* 2013).
- **Engines & pipelines:**
  - *FFVII* (1997): Proprietary PS1 engine with pre-rendered 2D backgrounds + low-poly 3D characters.
  - *FFX* (2001): Proprietary PS2 real-time 3D engine (first *FF* with full 3D environments and voice acting, still using curated fixed/rail cameras for cinematic framing).
  - *FFVII Remake* (2020): **Heavily customized Unreal Engine 4** — custom character-lighting rigs (rim/key character-only lights so faces stay readable in dark Midgar alleys), anime-meets-PBR hair/eye shaders, and seamless cutscene-to-battle transitions.
- **Sources:**
  - *CGWorld Japan: FFVII Remake UE4 Customization & Character Pipeline* — https://cgworld.jp/feature/202012-ffvll-01.html
  - *Polygonote: Final Fantasy VII Remake Making-Of Summary* — https://polygonote.com/2020_1223_17695/
  - Existing internal synthesis: `FF_REMASTER_RESEARCH_DEC20.md`

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Videos examined:**
  1. *Final Fantasy 7 Remake - FULL GAME (No Commentary)* — https://www.youtube.com/watch?v=I4o7eSKLN40 (**30.0 minutes**, 15:00–45:00, 20 sampled frames) — Contact sheet: `sheets/05a_ff7_remake_sheet.jpg`
  2. *FINAL FANTASY X REMASTERED | 4K Full Game Walkthrough (No Commentary)* — https://www.youtube.com/watch?v=WmwdHzxo0M4 (**30.0 minutes**, 15:00–45:00, 20 sampled frames) — Contact sheet: `sheets/05b_ffx_hd_sheet.jpg`
- **Total footage examined:** **60.0 minutes** (30.0 min *FFVII Remake* + 30.0 min *FFX HD Remaster*).
- **Camera & framing:** *FFVII Remake* moves seamlessly between tight narrative walk-and-talk (`17:06`, `23:10`), wide theatrical reactor vistas (`29:14`), and kinetic combat framing (`24:41`, `33:47`, `41:22`). *FFX HD* uses deliberate fixed-angle camera cuts (`20:08`, `26:12`, `39:51`) that compose every hallway and bridge like a film storyboard.
- **Faces & remaster lesson:** Compare *FFVII Remake*'s character close-ups (`17:06`, `20:08`) with *FFX HD*'s Tidus (`21:39`, `27:43`, `32:16`): *FFVII Remake* nails stylized proportions + realistic PBR materials (clean skin, crisp iris detail, dedicated character rim light), while *FFX HD* is a cautionary tale where higher-poly smooth remaster meshes flattened the original PS2 micro-expressions into a stiffer, waxier look under flat light.
- **Lighting & UI:** *FFVII Remake* uses bold dual-temperature lighting — electric Mako cyan/green vs warm tungsten amber/orange (`27:43`, `29:14`, `36:49`) — paired with sharp translucent blue HUD bars tucked cleanly into the bottom-right. *FFX HD*'s Sphere Grid (`36:49`, `38:20`) turns progression into a readable spatial board.
- **What works / what doesn't:** Works: dedicated character lighting so faces pop in any scene, bold two-color lighting moods, spatial progression UI. Doesn't work: *FFVII Remake*'s particle/bloom overload in peak combat (`33:47`, `41:22`) washes out silhouettes, and *FFX HD*'s remastered faces show why polycount alone hurts if blendshape expression gets flattened.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Square Enix's biggest hurdle in *FFVII Remake* was making anime-proportioned characters look believable inside photoreal UE4 PBR lighting without turning into plastic dolls. Their solution: custom character-specific fill/rim lights attached to dialogue cameras, stylized facial normal editing so shadows fall cleanly across cheeks/noses, and multi-layered hair cards with anisotropic sheen ([CGWorld](https://cgworld.jp/feature/202012-ffvll-01.html)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Dialogue camera character-fill/rim light:** Whenever Jules or Mara enters a close-up conversation, enable a subtle soft fill + rim light rig parented to the dialogue camera (low intensity, no shadow map needed) so faces stay readable in shady alleys, dorm rooms, or twilight streets.
- **Borrow — Custom face normals + expressive blendshapes over raw polycount:** Heed the *FFX HD* lesson! Keep our 38 facial blendshapes crisp and exaggerated enough to read clearly, and smooth facial vertex normals so shadows don't create harsh polygonal creases.
- **Borrow — Dual-temperature lighting for Real World vs Dive:** Give Harbor End warm daylight/amber interiors, and give the Dive/Sightline VR world cool cyan/violet accents with sharp readable UI panels inspired by *FFVII Remake*'s clean translucent blue HUD.
- **Do NOT borrow:** Don't bury gameplay readability under *FFVII Remake*'s blinding combat bloom/sparks, and don't over-smooth facial rigs when upgrading textures.
