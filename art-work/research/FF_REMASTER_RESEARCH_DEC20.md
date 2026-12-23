# How Square Enix remastered and remade Final Fantasy, and what we borrow for *White Hat, Black Tricks*

Graphy 2 · Graphics & Art Direction · Sun Dec 20, 2026 (PT)
For Issac's ask [pt108u]: "Research how they remastered final fantasy".
Research only. \`godot_slice\` was not edited, and nothing was committed or pushed.

**How to read it** (same key as \`REFERENCE_LOOKS.md\`):
- **[V]** = verified. I read the source, and the link is in Works Cited.
- **[U]** = not confirmed. Listed so nobody repeats it as fact.
- **[O]** = my own reading or design choice, not something a developer said.
- Quotes are word for word from the page I read (Japanese sources are my own translation, marked "tr.").
- No images from these games are in this doc or the repo. The reference games are for method only; we copy no art, names or designs.

---

## 1. Short summary (plain language)

**Remaster vs remake.** A *remaster* keeps the old game and polishes it: higher resolution, sharper textures, better lighting, sometimes new character models dropped into the same game. A *remake* rebuilds the game and its assets from scratch with modern tools, even when it keeps the story.

- **FFVII Remake (2020) and Rebirth (2024) are remakes.** Every character was sculpted again as a realistic 3D model. The team kept the original designs recognisable but redrew them with physically based materials (PBR), hair made of flat "cards", separate shaders for skin, eyes, hair and cloth, and a dedicated lighting team. The faces use motion capture, hand-made expressions and automatic lip-sync and eye movement. Rebirth then rebuilt Cloud completely and remade every character's eyes. [V]
- **FFX/X-2 HD Remaster (2013) is a remaster that also remodelled the main characters.** The producer said the work was "basically" texture upgrades, with all main-character models adjusted, and that the close-up event models were redrawn from the pre-rendered movie models. Fans have complained for years that the new faces look more plastic and less expressive. [V]
- **The Pixel Remasters of I–VI (2021–2023) are 2D remasters.** The original pixel artist, Kazuko Shibuya, redrew the sprites for modern LCD screens and gave characters a little more room so they can pose better. The music was rearranged under the composer, and the UI was modernised. [V]
- **FFVIII Remastered (2019)** rebuilt the character and enemy models but left the painted backgrounds blurry. **FFIX (2016 PC)** redrew the main characters' textures and kept the old models, and its backgrounds were upscaled and came out blurry. **FFXII The Zodiac Age (2017)** got HD textures, new lighting and PBR. **Crisis Core Reunion (2022)** rebuilt all the 3D models from scratch in Unreal Engine 4 but kept the story, so its producer called it "much more than a remaster" but not a complete remake. [V]

**What it means for us.** The big jumps came from *rebuilding* the characters properly: sculpted heads and hands, clean meshes checked by an automatic checker, separate materials for skin, eyes and hair, hair cards with better normals, joint-volume correction, and acting systems for eyes, blinks and lips. The biggest fan backlash came from a remaster that *changed* faces people remembered. For Jules and Mara the lesson is: rebuild the hands, face and hair with care, keep each character looking like themselves, and put effort where the camera gets close (cutscenes and close-ups).

---

## 2. Remaster vs remake: the line Square Enix itself drew

| | Remaster | Remake |
|---|---|---|
| Base | The original game and its data | New build, new assets |
| Typical work | Resolution, textures, lighting, UI, sometimes new models in the old game | New models, rigs, animation, lighting, engine |
| FF examples here | FFX/X-2 HD, Pixel Remaster I–VI, FFVIII Remastered, FFIX (2016), FFXII The Zodiac Age | FFVII Remake, FFVII Rebirth |
| In between | Crisis Core Reunion: same story and same game, but models "remade from scratch" and combat updated (Nomura, tr. by Nintendo Everything) [V] | |

Nomura on Crisis Core Reunion: "I think the product is more close to the definition of a remaster, as the story wasn't changed at all and it's always the same game. On the technical side, however, the graphics have been completely renewed, the models have been remade from scratch…" and "it's much more than a remaster, but at the same time is not a complete remake." [V] Nintendo Life, Aug 2022.

Our situation is closer to a *remake of our own block-outs*: the skatepark crowd NPCs were procedural stand-ins, so polishing them is not enough. They need to be rebuilt on the smooth hero body, the way FFVII Remake rebuilt FFVII's characters. [O]

---

## 3. Final Fantasy VII Remake (PS4, 2020) and Rebirth (PS5, 2024): the full rebuild

### 3.1 Engine and rendering (Remake)
- **Unreal Engine 4, heavily customised.** Earlier FF games used in-house engines. UE4 was chosen partly so partner studios could move over smoothly. Director Naoki Hamaguchi: "これまでFFシリーズは内製エンジンで開発されてきました…今回はUE4を採用しました" ("The FF series had been developed on in-house engines… this time we adopted UE4", tr.). [V] CGWORLD, Dec 21 2020 (part 1).
- **The rendering was rewritten.** Lead rendering programmer Shuichi Ikeda: lighting and post-processing were "全面的に書き直し、標準のUE4とはまったくちがうものになっています" ("completely rewritten, and are nothing like standard UE4", tr.). [V] same.
- **Five shading models only:** DEFAULT_LIT, PREINTEGRATED_SKIN, EYE, HAIR and CLOTH. The names were kept for compatibility, "計算はまったく異なっている" ("but the calculations are completely different", tr.). Master materials exist for standard surfaces, hair, eyes, skin and cloth, and artists mostly only assign textures. [V] same.
- **"真面目にフィジカルベースを貫く" ("seriously sticking to physically based rendering")** gave the team a shared starting point. Co-director Hamaguchi said anime-like Nomura character designs were reproduced well inside PBR. [V] same.
- **Development moved in-house in May 2017.** The team split was roughly programmers : planners : designers = 2 : 2 : 6. [V] same.

### 3.2 Character modelling (Remake)
- **Goal: "懐かしさを感じさせながら、新鮮に魅力的に" ("nostalgic, yet fresh and appealing", tr.).** Character modelling director Masaaki Kazeno: aim for graphics that remind original players of that time and satisfy new players as a current-generation title, and "原作の特徴的なデザインをPBRでリアルに再現" ("realistically reproduce the original's distinctive designs in PBR", tr.). [V] CGWORLD, Dec 21 2020 (part 1, p. 2).
- **References, not copies.** One reference was the idea of running the 2005 CG film *Advent Children* in real time, but the article says the film had no direct technical link. Lead character artist Dai Suzuki: they looked again at what the characters meant to fans through *Advent Children*, books and figures. [V] same.
- **They started with Cloud** to work out what the characters should be. For Cloud they focused on "大剣をふり回す力がありながらスマートでしなやかな筋肉" ("muscles strong enough to swing a huge sword, yet smart and supple", tr.), and used photos of ballet dancers as reference. [V] same.
- **Tools:** Maya 2017 (unified version), ZBrush sculpting, Substance Painter texturing, Simplygon 7 for LODs. **A checker ran before UE4 import** to catch errors in bone structure, topology and invalid attribute values. [V] same.
- **Cutscenes and gameplay use the same character assets.** Cutscenes draw only LOD0, the highest mesh. [V] same.
- **Head budget.** Cloud used 12 materials, and about half were on the head: eyes, eyelashes, eyebrows, lips, hair and so on. Occlusion was baked as its own texture so costumes could change. Some cloth used Marvelous Designer. [V] same.
- **Fine detail went into textures.** For big enemies, monster artist Hiroyuki Nakamura said details smaller than about a 5 cm bolt were painted into colour and height maps rather than sculpted, to save bake time. [V] same.

### 3.3 Hair (Remake)
- **Hair is cards, not strands.** Hair was first made as hair curves, then modelled as card polygons for the game. Alpha (transparency) and normal maps were baked from the curves onto the cards, and the curves were placed "立体的に" ("three-dimensionally"). [V] CGWORLD, Dec 21 2020 (part 1, p. 2).
- **Bent normals to hide the card look.** They voxelised the in-game head model and baked its normals onto the head's UVs. Applied to the hair, "板ポリ感が軽減" ("the flat-polygon look is reduced", tr.), and light wraps around the hair tips more naturally. [V] same.

### 3.4 Rigging, deformation and animation (Remake)
- **In-house rig tech:** the modular rigging system "CRAFT", the bone-physics system "Bonamik" for hair, skirts, jackets and ribbons, and "Body Driver". The bone structure was newly made for this game and is **shared by all humanoid characters**. [V] CGWORLD, Dec 22 2020 (part 2).
- **Secondary motion:** the team tried to keep Bonamik live instead of baking it, and blended in hand animation only where needed, for example sitting poses where cloth hits the ground or body. Aeris had the most sway setups (37 Bonamik groups for hair, skirt, jacket, ribbon and so on). [V] same.
- **Joint volume fix: "KineDriver".** Helper bones correct the thinning and pinching that happen when elbows or armpits bend, in real time. [V] same.
- **Control rig in UE4:** foot IK on slopes that also corrects torso tilt, bone angle limits, look-at, and aim targets, so one animation can fit many situations. [V] same.
- **Motion:** animation is split into cutscenes and everything else (battle, field, simple events, facial, secondary). Motion capture was the starting point. Realistic acting often keeps the capture, but high-action moves were adjusted until they were "ほぼ手付け" ("almost all hand-keyed", tr.). Each playable character had a movement theme, e.g. Cloud = boldness, Tifa = continuity, Barret = weight, Aeris = grace. [V] same.
- **Style rule for animation:** animation director Yoshiyuki Soma said the focus was not only realism but "デフォルメの良さ、原作の世界観の良さ" ("the appeal of the stylisation and of the original's world", tr.). [V] same.

### 3.5 Faces, eyes and lip-sync (Remake)
- **Facial capture** with Dynamixyz, then adjusted in Maya. Expressions were saved per emotion and recalled from a tool called "AnimMemo". A per-character **expression sheet** ("フェイシャルエクスプレッション") kept different artists from interpreting the same character differently. [V] CGWORLD, Dec 22 2020 (part 2).
- **Lip-sync** used the in-house "Happy Sad Face" system. Phoneme shapes were **bone animation, not blend shapes**, made by the facial animator. Volume and emotion adjust the result, with emotion detected by ST Emotion SDK. This ran in field and battle scenes in 4 languages; **cutscenes were hand-keyed** (Japanese and English). [V] same.
- **Eyes (CEDEC 2020 talk).** Eyes move in quick jumps (saccades) with limits on angle, and keep tiny movements (micro-saccades) even when fixed on something. Eyelids follow the eye movement. Blinks are periodic (random every 2–10 s) or reflex blinks when the target jumps, and blinks don't always close fully (random blend 0.5–1). [V] Real Sound, Sep 2020; IGN Japan, 2020.
- **Looking away.** Characters glance away at random over time, because staring at someone in conversation can look hostile. [V] IGN Japan, 2020.
- **Emotion per character.** "Happy Sad Face" has normal, laughing and angry mouth shapes. Emotion strength is tuned per character: Barret leans angry, children lean happy. [V] IGN Japan, 2020.
- **Procedural body animation** kept quality up while limiting clip count: inertial blending between moves, pose matching for clean stops, and walk corrections such as a lowered-hips guard walk from the normal walk. [V] IGN Japan, 2020; CEDEC 2020 session page.

### 3.6 Environments and lighting (Remake)
- **Environment goal:** "みんなの夢を壊さない、それだけでなく思い出をアップデートしよう" ("don't break everyone's dream, and go further and update the memories", tr.), environment director Takako Miyake. Backgrounds started from "原作の世界観が現実にあったならば" ("if the original world really existed", tr.). [V] CGWORLD, Dec 22 2020 (part 2).
- **Three passes:** 1st pass rough block-out for space and routes; 2nd pass final-quality assets and most textures; 3rd pass layout polish with lighting. [V] same.
- **Consistency checks:** Substance Painter was colour-matched to UE4. Debug views checked albedo for baked-in shading, world normals for flipped faces, PBR value ranges, and occlusion bake distances so scale reads consistently. [V] same.
- **"Flavour sheets"** set the mood of whole locations before modelling and lighting, so teams and partner studios shared one goal. [V] same.
- **A dedicated lighting team**, rare for Japanese studios at the time, made mostly of pre-rendered CG veterans. Lighting director Iichiro Yamaguchi tried real-world lighting first and found it didn't fit FFVII's world, so the team studied the original again. [V] CGWORLD, Dec 2020 (part 3).
- **Dramatic, not just realistic.** The opening station shot was relit with strong backlight for impact. In key shots, lights stronger than the real fire were used, and rim lights were pushed harder than reality. [V] same.
- **Cutscene lighting** goes in three steps (temporary lights, polish, final with post-processing and optimisation). Characters get about **three lights each**, adjusted to the surroundings. Key "master shots" were approved first. [V] same.

### 3.7 Rebirth (2024): the sequel's upgrade pass
- **Cloud was fully rebuilt**, and main characters got some detail upgrade, but "印象が変わってしまうことは徹底して回避" ("they thoroughly avoided changing the impression", tr.). [V] CGWORLD, Aug 14 2024 (part 2).
- **About twice the polygons for lead characters**, with the Remake mesh used as a guide and vertices snapped to it so the shape stayed identical, while facial movement got smoother. [V] same.
- **Eyes rebuilt.** The eye shader was rebuilt from its structure, using normal maps from a sculpted iris (iris ring and ciliary structures). It adds measured real-world values, light focusing from refraction, and shadowing inside the eye. **Every character's eyes were remade**, including characters carried over from Remake. [V] same.
- **Hair still uses cards** ("ストランドベースではなくヘアカード", "hair cards, not strand-based", tr.), rebuilt finer so it holds up in close-ups on 4K and HDR displays. [V] same.
- **Spend where it shows.** Barret's outfit was updated rather than his face or body. Suzuki: upgrading everything would be too heavy, so effort went to the most effective places. [V] same.
- **Engine:** Hamaguchi said Rebirth was deliberately built on **UE4** with custom work; effects moved to Niagara, and UE5.3's Animation Compression Library was merged in. The control rig moved to the engine's standard Control Rig. [V] CGWORLD, Aug 13 2024 (part 1); CGWORLD Rebirth part 3.
- **Lip-sync:** new machine-learning "Lip-Sync ML", trained on Remake lip-sync data, works from audio alone, and was "圧倒的に高く" ("overwhelmingly higher" quality, tr.) than Happy Sad Face. Simple "planner events" got closer to cutscene quality. [V] CGWORLD Rebirth part 3.
- **Expressive, slightly exaggerated faces.** Red XIII's emotions were exaggerated because realistic ones didn't read; facial director Akira Iwasawa said the priority was making players feel it was fun. [V] same.
- **Wind** is precomputed along terrain and drives hair, clothes and fur. [V] same.
- **Crowds:** "mob prefabs" use lightened models, instanced, with acting units made by the motion team. Remake's crowds were simple low-poly, low-joint models. [V] same.
- **Seamless cutscene in/out:** Hamaguchi checks the joins, where a character twitches or lighting changes. [V] CGWORLD, Aug 13 2024 (part 1).

### 3.8 Reception
- I did not read a sourced reception summary for Remake or Rebirth character models in this pass. [U]
- Polygon (Jun 11 2019) compared the E3 2019 designs with the PS1 originals and listed small design updates, e.g. Cloud's hair spikes reduced and his earring added, and changes to Tifa's gloves and Aeris's outfit. [V] Polygon.

---

## 4. Final Fantasy X / X-2 HD Remaster (PS3/Vita, Japan, end of 2013): a remaster that remodelled faces

### 4.1 What the team said (Dengeki Online interview, 2013, before release)
- Associate producer Hideki Imaizumi: "基本的にはテクスチャの調整でグレードを上げる手法をベースにしてます。メインキャラクターはそれにともなって、すべてモデルを調整しています。" ("Basically it's based on raising the grade by adjusting textures. Along with that, all the main character models have been adjusted.", tr.) Lighting and other parts were still unadjusted, and big changes could affect character motion. [V]
- Detail was added where HD close-ups show it: Tidus's necklace, clothing patterns, Yuna's kimono pattern. Less visible parts got only a minimal upgrade. [V]
- **Two model sets.** As in the original, battle used lighter "low-poly" models and events used heavier "high-poly" models for close-ups. The high-poly event models got special attention. [V]
- **The event models were redrawn from the movie models.** Imaizumi: "ハイポリのほうは、CG制作のビジュアルワークスから当時のプリレンダムービーで使っていたCGモデルを借りてきて、それをもとに描き直していますので、オリジナルとは全然違いますよ。" ("For the high-poly ones, we borrowed from Visual Works, the CG studio, the CG models used in the pre-rendered movies of the time, and redrew them based on those, so they're completely different from the original.", tr.) [V]
- Producer Yoshinori Kitase: Tetsuya Nomura fully supervised the character models, including monsters; backgrounds were supervised by original art director Yusuke Naora, aiming a step or two above plain HD. Pre-rendered movies were up-converted, not re-rendered. [V]

### 4.2 What the technical press saw
- Digital Foundry (2014): "higher quality textures, improved lighting and re-sculpted character models". Shanghai studio **Virtuos** did "the bulk of the optimisation work". Almost every wall and object got a new texture map. **Dynamic shadows** were added, bloom was stronger, skyboxes were redrawn, and environmental geometry got minor tweaks. [V]
- "Major character models get a revamp that toes the line more closely with their looks during FMVs." For Tidus and Yuna, polygon counts rose so "any obvious angles have been smoothed over". **NPCs were largely ignored, besides a texture tweak.** Some enemies kept the original geometry. [V]
- The later PC version kept the same core assets as the console remasters and added subtler ambient occlusion. [V] Digital Foundry, 2016.

### 4.3 Fan reaction
- GamesRadar+ (Dustin Bailey, Mar 2023): fans were "still mad about the damage this version did to the original game's faces", and the remaster makes characters look "more plastic-y". Fans have complained "pretty much from the remaster's launch". [V]
- The same article says **players speculate** the remaster uses the gameplay models even in cutscenes. That is fan speculation, and it sits awkwardly next to the 2013 interview, which says the high-poly event models were redrawn from the movie models. I could not confirm the cause. [U]
- Modders later made PC mods to restore the PS2 faces and animations (Reddit/ResetEra threads seen in search results only; not opened). [U]

### 4.4 Lesson [O]
Upgrading a face is not the same as keeping it. When a face changes, players read it as a loss, even if the polygon count went up. For Jules and Mara, every rebuild should be checked against the approved look (Issac's Gemini paint-over and earlier approved sheets), not only against "more detail".

---

## 5. Final Fantasy Pixel Remaster I–VI (mobile/PC from Jul 2021; PS4/Switch Apr 19 2023): 2D redraw

- **Redrawn by the original pixel artist.** Kazuko Shibuya, art director of the Pixel Remaster, drew the original sprites. The mora soundtrack interview notes she "全プレイヤーキャラクターを描き直した" ("redrew all the player characters", tr.). [V] mora interview, 2022.
- **Redrawn for LCD screens.** Shibuya: Famicom-era pixels were arranged for CRT monitors, "where colors blur, expand, and stretch vertically", not for LCDs "where each pixel shows up with vivid clarity". "In this remaster series, we've redone the art with the intention of displaying it on an LCD screen." [V] Siliconera interview.
- **More room to pose.** "We added more leeway above and to the left and right of the original 16×24 pixels across Final Fantasy I through VI, to give the characters' poses more freedom. This allows arms to be extended laterally, and for capes to sway or flutter." [V] Siliconera.
- **Unified but faithful.** For I–III she held back on detail and kept an SNES-like look; field and battle animations use FFV as a reference "so they can nod their heads and wave their hands". On style she said she can "naturally distinguish the fine details in my drawings by always being conscious of the original's spirit." [V] Siliconera; Square Enix Blog, Apr 28 2023.
- **No redesigns as such.** Shibuya: "There weren't any characters that were 'redesigned' as such." [V] Square Enix Blog.
- **Music.** All tracks were rearranged under composer Nobuo Uematsu's supervision. Music director Hidenori Miyanaga started by copying every track by ear, and kept all original notes as the skeleton. [V] mora, 2022.
- **UI and extras.** Gematsu's listing: "completely new graphics and audio", "Improved gameplay, including modernized UI, auto-battle options, and more!", plus bestiary, illustration gallery and music player. [V] Gematsu.
- **Reception.** Dexerto called the set possibly "the very best version" for fans of the classics, and praised the music, but noted some players prefer the 3D DS remakes of III and IV. [V] Dexerto review.
- **Lesson [O]:** the original artist redrew for the new display instead of scaling up old pixels, and added room for acting (nods, waves, fluttering capes). Small upgrades to acting read bigger than raw resolution.

---

## 6. FFVIII Remastered, FFIX, FFXII The Zodiac Age, Crisis Core Reunion

### 6.1 Final Fantasy VIII Remastered (Sep 3 2019)
- **Character models rebuilt.** Famitsu (Jun 11 2019): the character models were "一新" ("completely renewed", tr.), and the official site posted PS1 vs remaster model comparisons. Famitsu says the original character model artist 栢野智博 (reading of the name not confirmed) and others worked on the refinements. [V] Famitsu.
- Digital Foundry (2019): "all character and enemy models get an HD reworking", closer to the FMV versions, with details like clothing stitching and Squall's scar now visible. Native 1920×1080, still 4:3. [V]
- **Backgrounds left behind.** "all of the original backdrops and cut-scenes are still of a low quality, with only a smoothing filter added", so sharp 3D models sit against blurry backgrounds. Digital Foundry suggested machine-learning upscaling might have helped. [V]
- Famitsu also noted some characters changed in feel, e.g. Zell looking "少しかわいい寄り" ("a bit cuter", tr.). [V]
- **Lesson [O]:** upgrade characters and backgrounds together, or the mismatch shows.

### 6.2 Final Fantasy IX (PC port, 2016)
- Built by Square Enix and Silicon Studio Thailand. [V] PC Gamer, 2016.
- "the major characters have redrawn textures that, on the whole, look fantastic", with a slightly "vectorized look" that suits IX's exaggerated models; random NPC textures are low-res and blurry. PC Gamer frames this as short of "a full-on remake with higher-poly models". [V]
- Backgrounds "have been run through a filter to upscale them instead of being recreated, and the results are painful". FMVs were re-rendered from archived high-res files. [V]
- **Lesson [O]:** redrawing textures on old geometry helps, but it can't fix blocky shapes. Issac's "characters are blocks still" needs new geometry, not just textures.

### 6.3 Final Fantasy XII: The Zodiac Age (PS4, Jul 2017)
- Virtuos: "The graphical renovating process introduced high definition textures, post filters and lighting improvements via Physically Based Rendering". [V] Virtuos, Sep 10 2017.
- Digital Foundry (PC, 2018): 60 fps needed reworking because gameplay and animation were built for 30 fps; shadows and ambient occlusion were improved. [V]
- Whether character models were remodelled, as opposed to retextured: not confirmed. [U]

### 6.4 Crisis Core: Final Fantasy VII Reunion (Dec 2022)
- Nomura: models "remade from scratch", graphics "completely renewed", more scenes voiced, combat updated, story unchanged. [V] Nintendo Life, Aug 2022.
- **Unreal Engine 4**, chosen for multi-platform support. Developed with Tose. The PSP source code was modified to run on UE. [V] AUTOMATON interview, Apr 8 2023 (sponsored by CRI Middleware).
- **Lip-sync** with CRI LipSync, using pre-analysis so timing could be hand-adjusted; breathing and sighs were removed from analysis audio so they wouldn't trigger mouth shapes. [V] same.
- Steam user reviews "Very Positive" at the time of that interview. [V] same (secondary).
- An Epic developer interview exists but returned HTTP 403 to my fetch, so I did not use it. [U]

---

## 7. Borrow list for White Hat, Black Tricks (Godot 4.7.2 Forward+)

Where we are now, from the staged files I checked (read-only):
- \`jules.glb\` and \`mara.glb\` in \`studio/handoff/gamer-grok/jules_mara_mesh_upgrade/\` each have a 55-bone rig and **38 facial blend shapes**: 5 expressions (\`exp_smirk\`, \`exp_laugh\`, \`exp_shock\`, \`exp_deadpan\`, \`exp_worried\`), \`blink_L/R\`, 14 visemes, and brow, eye, jaw and mouth shapes. [V] (checked the glTF JSON)
- The latest hand close-up shows smoother knuckles and no floating slivers, but fingers are still smooth, tube-like and low-detail, with little knuckle, nail or joint shape, and the gesturing hands read stiff. The face close-up shows coloured irises now, but flat skin shading, heavy painted brows, and a jagged hair edge on Mara's bangs. [O] (my read of \`render_mesh_upgrade_hands_closeup.png\` and \`render_mesh_upgrade_faces_closeup.png\`)
- Godot 4.7.2 features confirmed on this box with the engine's class list: \`StandardMaterial3D\` has subsurface scattering with \`subsurf_scatter_skin_mode\` and transmittance, clearcoat, anisotropy, bent normals, rim and backlight; \`Environment\` has SSAO, SSIL, SDFGI, glow, volumetric fog and colour adjustment; skeleton modifiers include \`LookAtModifier3D\`, \`TwoBoneIK3D\`, \`SpringBoneSimulator3D\` and \`BoneTwistDisperser3D\`; meshes support blend shapes. [V]

Effort key: S = under half a day, M = 1–2 days, L = 3+ days. All effort numbers are my estimates. [O]

### Characters (Jules, Mara, crowd NPCs)

| # | Borrow (from) | What to do | Godot 4.7 note | Effort |
|---|---|---|---|---|
| 1 | **Rebuild, don't polish, the blocky bodies** (FFVII Remake rebuilt every character; FFIX showed texture redraws can't fix old geometry) | Move the skatepark crowd and town NPCs onto the smooth hero base body used for Jules/Mara, with outfit variants (flannel, hoodie, rain jacket, beanie) built as clothing meshes, not new bodies. | One shared 55-bone rig (the crowd system already expects the shared rig), so all 14 task/cutscene clips retarget by bone name. Keep LODs: hero mesh near camera, lighter LOD past ~15 m. | L |
| 2 | **Keep the character's identity while upgrading** (Rebirth snapped new meshes to the old shape; FFX fans rejected changed faces) | Before and after every pass, render the same portrait and compare it with Issac's approved target (the Gemini paint-over). Reject upgrades that change who the character is. | A fixed portrait scene: same camera, same lights, same frame, saved per pass in the handoff folder. | S |
| 3 | **Spend effort where the camera is close** (Rebirth upgraded Barret's outfit, not everything; FFX treated close-up models specially) | Give cutscene close-ups the best head, hands and hair. Keep gameplay-distance versions lighter. | Use the same asset with mesh LODs; cutscene camera sets pick the top LOD (as Remake used LOD0 in cutscenes). | M |
| 4 | **Automatic mesh checker before import** (Remake ran a checker for bone structure, topology and bad attributes) | Script a Blender/Godot check that flags loose islands, zero-area faces, unweighted vertices, more than 4 influences, non-normalised weights, flipped normals, and clothing weighted to finger bones (the exact bug found on Jules's hoodie). | Run it on every exported \`.glb\` before staging; print a pass/fail table into the handoff. | M |
| 5 | **Per-character movement and expression identity** (Remake gave each character a movement theme; emotion strength tuned per character) | Define Jules and Mara's acting themes (e.g. Jules = loose skater energy, Mara = quick, precise café gestures) and tune expression strength per character. | Store per-character multipliers for expression blend shapes in the animation player script. | S |

### Hands

| # | Borrow (from) | What to do | Godot 4.7 note | Effort |
|---|---|---|---|---|
| 6 | **Sculpt hands properly** (Remake/Rebirth sculpted in ZBrush and baked detail; small detail can be painted) | Rebuild hand topology with edge loops around each knuckle and joint, add nail geometry or nail texture, knuckle creases and palm lines. Fix finger taper so fingers aren't tubes. | Bake a hand normal map from the sculpt for close-ups; keep the game mesh light. | L |
| 7 | **Joint-volume correction** (Remake's KineDriver fixed elbow and armpit thinning in real time) | Add corrective blend shapes for fist, curled fingers, thumb bend and wrist bend, driven by joint angle, so knuckles keep volume when fingers curl. | Drive shape weights from bone rotations in a small script or \`BoneConstraint3D\`-style modifier each frame. | M |
| 8 | **Hand-keyed hero poses on top of mocap** (Remake used mocap as the base and hand-keyed action where needed) | For the three poses still open (Jules typing on the keys, Mara holding a phone palm-up, Jules's open palm-up gesture), hand-pose the finger bones on top of the retargeted clip. | Add finger-bone rotation tracks as an override layer in the \`AnimationLibrary\`; keep the CC0 body motion. | M |
| 9 | **Hands meet props** (Remake's control rig with IK and look-at let one clip fit many situations) | Make hands land on the laptop, phone, cup and skateboard instead of floating near them. | \`TwoBoneIK3D\` on arms with hand targets parented to the prop; blend IK influence in and out around the interaction. | M |
| 10 | **Skin on hands** (Remake used a preintegrated skin shading model) | Give hands the same skin settings as the face so they don't look like plastic. | \`StandardMaterial3D\`: \`subsurf_scatter_enabled\`, \`subsurf_scatter_skin_mode\`, low strength, transmittance for thin fingers against backlight. | S |

### Faces

| # | Borrow (from) | What to do | Godot 4.7 note | Effort |
|---|---|---|---|---|
| 11 | **Eyes rebuilt with sculpted iris detail** (Rebirth remade every eye; iris normal from a sculpt) | Improve iris texture and add an iris normal/height so the iris catches light; add a wet clearcoat on the cornea and a catchlight. | Eye material: \`clearcoat_enabled\`, low \`clearcoat_roughness\`; \`normal_enabled\` with iris normal; dark limbal ring. | M |
| 12 | **Living eyes** (Remake: saccades, micro-saccades, eyelids follow eyes, periodic and reflex blinks, looking away) | Add a small eye-life script: random saccades, tiny micro-saccades, blinks every 2–10 s that sometimes don't fully close, and occasional look-aways in conversation. | Eye bones or blend shapes for gaze; \`LookAtModifier3D\` on head/neck toward the speaker with angle limits; drive \`blink_L/R\` from a timer. | M |
| 13 | **Expression sheets per character** (Remake kept artists consistent with per-character expression sheets) | Make a sheet for Jules and for Mara showing the 5 expressions plus smirk, deadpan and laugh at the same angle, so every later pass matches. | Render from the fixed portrait scene with each \`exp_*\` shape at 1.0. | S |
| 14 | **Lip-sync from audio, with emotion** (Remake: phoneme shapes; Rebirth: ML lip-sync; Crisis Core: pre-analysed lip-sync with hand fixes) | Drive the 14 visemes from voice lines (ElevenLabs audio) using amplitude plus simple phoneme timing; layer emotion shapes on top. | Bake viseme curves per line into an \`Animation\` and play it on a second track blended over body acting. | M |
| 15 | **Slightly exaggerated, readable expressions** (Rebirth exaggerated Red XIII's emotions so they read as fun) | Push comedy expressions a bit past realism for the Fable-style humour, while keeping skin and lighting realistic. | Allow \`exp_*\` weights slightly above 1.0 only for comedy beats, after checking for tearing. | S |
| 16 | **Skin shading and colour zones** (Remake skin shading model; Issac's paint-over asked for warm subsurface skin) | Warm subsurface skin, shinier nose and forehead, redder nose, ears and knuckles, cooler jaw. | Skin material with \`subsurf_scatter_skin_mode\`; paint colour zones in the face texture. | M |

### Hair and cloth

| # | Borrow (from) | What to do | Godot 4.7 note | Effort |
|---|---|---|---|---|
| 17 | **Hair cards with baked alpha and normals** (Remake and Rebirth used cards, placed in 3D) | Rebuild Mara's bangs and hairline as more, thinner cards with clean alpha edges; keep Jules's short hair under the cap as cards. | Hair material: \`transparency = ALPHA_SCISSOR\` with \`alpha_antialiasing_mode\` on, \`anisotropy_enabled\` for strand shine, double-sided. | M |
| 18 | **Bent normals to hide the card look** (Remake baked voxelised head normals onto hair) | Bake a smooth "helmet" normal for the hair so light wraps around the whole hairstyle instead of showing each card. | Use \`bent_normal_enabled\`/\`bent_normal_texture\` or blend the helmet normal into the hair normal map in Blender before export. | M |
| 19 | **Secondary motion for hair and clothes** (Remake's Bonamik for hair, skirts, jackets, ribbons; Rebirth's terrain wind) | Add gentle sway to Mara's apron ties and hair, Jules's hoodie drawstrings and backpack straps. | \`SpringBoneSimulator3D\` on short bone chains; optional light wind from a shared wind value. | M |
| 20 | **Cloth that isn't shrink-wrapped** (Remake used Marvelous Designer for some costumes; Rebirth improved sweater shading) | Give hoodies, flannel and aprons real folds and seams, and keep cloth clear of the body in sitting poses. | Cloth material: high roughness, fabric normal; check sitting clips for clipping. | L |

### Environments and lighting

| # | Borrow (from) | What to do | Godot 4.7 note | Effort |
|---|---|---|---|---|
| 21 | **Upgrade characters and backgrounds together** (FFVIII and FFIX left blurry backgrounds next to sharp characters) | Keep Harbor End surfaces at the same sharpness as the characters; replace blurry or stretched textures rather than upscaling them. | Check texture sizes per metre; reuse CC0 PBR sets from Poly Haven/ambientCG already logged. | M |
| 22 | **Three-pass environment workflow** (Remake: block-out, final assets, lighting polish) | For each Harbor End spot, finish layout first, then assets, then lighting. | Keep a checklist per location in the handoff. | S |
| 23 | **Cutscene lighting per shot, ~3 lights per character** (Remake lighting team) | Light cutscenes shot by shot with a key, fill and rim per character, and push the rim a little for drama. | Cutscene scenes with \`SpotLight3D\`/\`OmniLight3D\` per shot; use \`light_temperature\` for warm practicals (matches the yellow-to-white night rule). | M |
| 24 | **Dramatic, not only realistic, lighting** (Remake relit the opening for impact and used stronger-than-real lights) | Keep the Fable warmth: golden key light, soft shade, warm windows, slightly exaggerated rims on faces in cutscenes. | Use the existing AgX grade LUT; add rim lights only in cutscene shots. | S |
| 25 | **Consistency debug views** (Remake checked albedo for baked shading, normals, PBR ranges, AO distances) | Before staging, check materials for baked-in lighting and wrong metal/roughness (the metallic-skin bug from the last pass). | Script a material report that lists metallic, roughness and normal strength for every character material. | S |
| 26 | **Shared goal sheets** (Remake "flavour sheets") | Keep one approved look sheet per location and per character so Graphy 2, Gamer Grok and Peyton judge against the same target. | Add a look-sheet image per location in \`art-work/\`. | S |
| 27 | **Seamless cutscene in and out** (Rebirth director checked joins for twitches and lighting jumps) | Match lighting and pose at the start and end of cutscenes to gameplay. | Blend camera and lights over a few frames at cutscene entry/exit. | S |
| 28 | **Crowd LOD** (Rebirth mob prefabs with lightened, instanced models) | Keep the 3-ring crowd system, but make the near ring use the rebuilt hero-quality bodies. | Near ring: full rig; far ring: existing MultiMesh far walkers. | M |

### Suggested order [O]
1. Hands: #6, #7, #8, #9 (Issac's latest complaint).
2. Faces and hair: #11, #12, #16, #17, #18.
3. Crowd rebuild: #1, #28.
4. Cutscene lighting and consistency checks: #2, #4, #23, #25.

---

## 8. Open questions
1. **FFX faces:** what exactly changed in the cutscene faces? The 2013 interview says the high-poly event models were redrawn from movie models, while fans speculate gameplay models replaced cutscene models. Unresolved. [U]
2. **FFXII The Zodiac Age:** were character models remodelled or only retextured? Not confirmed. [U]
3. **FFIX:** did the 2016 port change character geometry at all, or only textures? PC Gamer says textures were redrawn. [U]
4. **Reception** of FFVII Remake and Rebirth character models: not researched in this pass. [U]
5. **For Issac:** should crowd NPCs be rebuilt on the Jules/Mara hero body first, or should the named NPCs (Gus, Deke, Orie, Hollis, Tamsin) come first? Earlier he asked about both.
6. **For Issac:** how far toward realism should faces go versus the Fable-style cartoon-funny look? Rebirth's own answer was realistic models with slightly exaggerated expressions.

---

## Works Cited

"A Closer Look at Final Fantasy 7 Remake's Ultra-Realistic Characters." *Polygon*, 11 June 2019, www.polygon.com/e3/2019/6/11/18661938/final-fantasy-7-remake-e3-2019-character-design-comparison/.

Bailey, Dustin. "10 Years Later, Final Fantasy X Fans Are Still Lamenting the Damage Done by the HD Remaster." *GamesRadar+*, 13 Mar. 2023, www.gamesradar.com/10-years-later-final-fantasy-x-fans-are-still-lamenting-the-damage-done-by-the-hd-remaster/.

CGWORLD. "UE4の大規模カスタマイズが支えた\"懐かしくも新しい『FFVII』\"～『FINAL FANTASY VII REMAKE』（1）開発体制&キャラクター制作." *CGWORLD.jp*, 21 Dec. 2020, cgworld.jp/feature/202012-ffvll-01.html and cgworld.jp/feature/202012-ffvll-01-2.html.

---. "キャラクター性や世界観を損なわずリアルに表現～『FINAL FANTASY VII REMAKE』（2）アニメーション&エンバイロンメント." *CGWORLD.jp*, 22 Dec. 2020, cgworld.jp/feature/202012-ffvll-02.html.

---. "『FINAL FANTASY VII REMAKE』（3）VFX＆ライティング." *CGWORLD.jp*, Dec. 2020, cgworld.jp/feature/202012-ffvll-03.html.

---. "プラットフォームと描画設計の刷新で画面密度を向上した『FINAL FANTASY VII REBIRTH』（1）開発方針編." *CGWORLD.jp*, 13 Aug. 2024, cgworld.jp/article/202408-ff7reb-01.html.

---. "PS5の恩恵を得てより詳細に描かれる『FFVII』のキャラクターたち〜『FINAL FANTASY VII REBIRTH』（2）キャラクター制作編." *CGWORLD.jp*, 14 Aug. 2024, cgworld.jp/article/202408-ff7reb-02.html.

---. "『FINAL FANTASY VII REBIRTH』（3）モーション編." *CGWORLD.jp*, Aug. 2024, cgworld.jp/article/202408-ff7reb-03.html.

"CEDEC2020: 『FINAL FANTASY VII REMAKE』におけるキャラクターアニメーション技術." *CEDEC 2020*, Computer Entertainment Supplier's Association, cedec.cesa.or.jp/2020/session/detail/s5e58c8811bc98.html.

Dengeki Online. "『ファイナルファンタジーX/X-2 HD リマスター』インタビュー！ 世界一ピュアなキスシーンと世界一不器用な親子喧嘩が再び――." *Dengeki Online*, 2013, dengekionline.com/elem/000/000/619/619179/.

Digital Foundry. "Face-Off: Final Fantasy X/X-2 HD Remaster." *Digital Foundry*, 2014, www.digitalfoundry.net/articles/digitalfoundry-2014-final-fantasy-hd-remaster-face-off.

---. "Face-Off: Final Fantasy X/X-2 HD Remaster on PC." *Digital Foundry*, 2016, www.digitalfoundry.net/articles/digitalfoundry-2016-final-fantasy-x-hd-remaster-on-pc-face-off.

---. "Final Fantasy 8 Remastered: The Upgrades Are Sparse but the Game Still Shines." *Digital Foundry*, 2019, www.digitalfoundry.net/articles/digitalfoundry-2019-final-fantasy-8-remaster-analysis.

---. "Final Fantasy 12 on PC Delivers 60fps - but System Requirements Are High." *Digital Foundry*, 2018, www.digitalfoundry.net/articles/digitalfoundry-2018-final-fantasy-12-pc-analysis.

Famitsu. "『FF8』リマスター版キャラモデルをPS版と比較。Steam版の機能も判明." *Famitsu.com*, 11 June 2019, www.famitsu.com/news/201906/11177654.html.

"Final Fantasy (Pixel Remaster)." *Gematsu*, www.gematsu.com/games/final-fantasy-pixel-remaster. Accessed 20 Dec. 2026.

Game Anim. "Final Fantasy VII Remake - Animation Tech." *Game Anim*, 14 Nov. 2020, www.gameanim.com/2020/11/14/final-fantasy-vii-remake-animation-tech/.

Godot Engine. *Godot 4.7.2 class reference* (checked on this box with \`Godot_v4.7.2-stable_linux.x86_64 --headless\`): \`BaseMaterial3D\`, \`Environment\`, \`SkeletonModifier3D\`. docs.godotengine.org/en/stable/classes/.

Heaney, Duncan. "Talking FINAL FANTASY Pixel Remaster with the Legendary Kazuko Shibuya." *Square Enix Blog*, 28 Apr. 2023, square-enix-games.com/en_GB/news/final-fantasy-pixel-remaster-kazuko-shibuya.

"How'd They Do It? Crisis Core -Final Fantasy VII- Reunion's Small Video Sizes and Fantastic Lip Syncing [PR Interview]." *AUTOMATON WEST*, 8 Apr. 2023, automaton-media.com/en/interviews/20230408-18349/.

IGN. "HD Remaster Differences." *IGN Wiki: Final Fantasy X*, updated 12 May 2016, www.ign.com/wikis/final-fantasy-x/HD_Remaster_Differences. (Community wiki; used only as a secondary note.)

IGN Japan. "腰の位置から目のそらし方まで！「FF7R」のクラウドたちが人間になるまで." *IGN Japan*, 2020, jp.ign.com/final-fantasy-vii-remake/46501/feature/ff7r.

Lada, Jenni. "Interview: Discussing Final Fantasy Pixel Remaster Sprites and Designs." *Siliconera*, 2021, www.siliconera.com/interview-discussing-final-fantasy-pixel-remaster-sprites-and-designs/.


mora. "『ファイナルファンタジー ピクセルリマスター』サウンドトラック発売記念！植松伸夫氏、宮永英典氏インタビュー." *mora トピックス*, 2022, mora.jp/topics/interview/ff_pixelremaster/.

Nintendo Life. "Crisis Core: Final Fantasy VII Reunion Is Apparently Much More Than A Remaster, But Not A 'Complete Remake'." *Nintendo Life*, Aug. 2022, www.nintendolife.com/news/2022/08/crisis-core-final-fantasy-vii-reunion-is-apparently-much-more-than-a-remaster-but-not-a-complete-remake.

PC Gamer. "Final Fantasy IX Port Analysis." *PC Gamer*, 2016, www.pcgamer.com/final-fantasy-ix-port-analysis/.

Real Sound. "『FF7リメイク』各キャラの眼や口の動きを自動生成した技術とは？." *Real Sound テック*, Sept. 2020, realsound.jp/tech/2020/09/post-615829.html.

Virtuos. "Final Fantasy XII: The Zodiac Age." *Virtuos Games*, 10 Sept. 2017, www.virtuosgames.com/projects/final-fantasy-xii-the-zodiac-age/.

"Final Fantasy Pixel Remaster Review: Classic JRPG Collection Delivers Nostalgic Fun." *Dexerto*, www.dexerto.com/final-fantasy/final-fantasy-pixel-remaster-review-2118856/. Accessed 20 Dec. 2026.
