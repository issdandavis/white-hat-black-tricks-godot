# World art, skate animation and real-topography trails: research for White Hat, Black Tricks

**Graphy 2, Wed Dec 9 2026 (PT).** Asked by Issac: Fable 2 and the new Fable, Bully 1 and the Bully 2 leaks, Tony Hawk's Pro Skater animation, Kingdom Come: Deliverance trails on real terrain, and Issaquah, WA as a blueprint for a smaller-town GTA map.
**Our target, unchanged:** realistic ("GTA 4 or better") with Fable-style fun, a grounded Jules, true scale, coral `#FF3D6B` / gold `#FFCC40` routes, no toon shading, no outlines, PG, Godot 4.7 Forward+, GTX 1660 Ti 6 GB, shared 55-bone rig.
**Builds on:** `REFERENCE_LOOKS.md` (Fable 2/3 and Bully art quotes, Dec 5), `ART_DIRECTION.md` §16 and `MOVEMENT_ANIMATION_RESEARCH_DEC5.md`. I do not repeat those quotes here. I only cite them.

**Tags.** **[V]** verified: the source is the developer, or the source quotes them by name. **[R]** reported: press reports based on unnamed former staff. Several outlets agree, but the publisher never confirmed it. **[U]** unverified: one-source, fan, leak or "alleged" material. **[O]** ours: Graphy 2's own observation, measurement or design number. Every number without a source tag is **[O]**.
Reference games are inspiration only. We copy no maps, art, names, code or text. No copyrighted images are saved in the repo, only links.

---

## 0. Summary in plain words

1. **Fable:** the new Fable's own rule is **"Fable is Fairytale, not Fantasy"**: small, personal stories about regular people that magic touches, told with grounded, awkward British humour. That is exactly our Harbor End + Aethermoor split. Lionhead's practical trick for the look was to **paint the finished lighting and sky over a grey blockout before building anything**. We should do the same for each district at three times of day.
2. **Bully:** Bullworth is **six small districts with one job each** (school, shops, old money on a hill, run-down tenements, industry, the odd one out). Each has its own clique. The cancelled Bully 2 was reportedly **summer**, **three times bigger but denser**, with **every building enterable**, **tree climbing** and **NPCs who remember your pranks**. Most of that is press reporting from unnamed ex-staff. Rockstar never confirmed it.
3. **THPS:** the feel came from **fast, readable trick shapes** that Tony Hawk tuned by eye ("this needs to flip faster"). The original's mocap was "mostly a marketing thing" and was only used as reference. The remake added **nuance in how a skater moves** instead of sharp arcade turns. Balance has two simple axes: rails are left/right, manuals are front/back. For us that means about 26 short clips on the existing rig, plus procedural layers: feet pinned to the board by IK, a springy pelvis on landings and lagging arms.
4. **Kingdom Come:** Warhorse **took real terrain data (bought, about 5 m and later about 1 m per pixel), then cut out the empty strips** to shrink 4×4 km to 3×3 km without changing scale. They warned that a slope that looks small in the editor is "a gigantic hill" on foot.
5. **Issaquah (measured from USGS data, §4.2):** the town sits on a **narrow valley floor at 20–35 m**, 1.5–3.4 km wide. Forested walls rise **70–140 m within the first kilometre** to Squak (619 m), Cougar (492 m in our box) and West Tiger (897 m). **78 % of developed land is within 250 m of forest**, and **92 % of the forest is within 1 km of development**. Real trails climb at a **median of 5.6 %** (90th percentile 18 %), and streams cut steeper ravines. So the woods really do press against the town.
6. **Pipeline:** USGS 3DEP (public domain) → QGIS/Python (clip, compress, carve trails and gullies) → Blender check → **Terrain3D 1.1 (MIT, supports Godot 4.5–4.8)** in Godot 4.7, with control maps painted by a script from slope, flow and land-cover rules, and Terrain3D's MultiMesh instancer for foliage. A 3×3 km playable terrain at 1 m spacing costs about **0.11 GB** of terrain data in VRAM, which is fine on 6 GB. Foliage and shadows are the real cost.

I already ran the first pipeline step: `research/issaquah_topo/` has the analysis script, a hillshade + land-cover map, valley profiles, stats and a Terrain3D-ready 16-bit heightmap test.

---

## 1. Fable 2 and the new Fable (Playground Games)

### 1.1 What they did (new sources; Fable 2/3 art quotes are in REFERENCE_LOOKS §2)
1. **"Fable is Fairytale, not Fantasy."** Ralph Fulton (GM and game director) says they found this line in Lionhead's stored documents. In his words, fairytales "are intimate, they're small stories about regular people… very personal and whimsical… what happens when magic touches the lives of ordinary folks," with "a moral component". Fantasy, by contrast, is "grand… sweeping… serious. You can almost picture the color palette of fantasy." He says it "runs through our art style, it runs through our world building." [V] Xbox Wire, Jan 22 2026 (also quoted by Gematsu).
2. **Britishness is a separate tonal pillar.** Albion is "medieval England through a lens," with "a very British sensibility, a tone of voice." The humour models are *The Office*, *Peep Show* and *The IT Crowd*: "that really grounded, awkward style of humour." [V] Xbox Wire; IGN Nordic; GameSpot.
3. **A mockumentary "to camera" device runs through the whole game**, not just the trailers. It is a way to "neatly tell a joke or drop a little bit of character detail" that "would feel really clunky in a dialogue". [V] Fulton, Xbox Wire.
4. **The town has to work, not just look right.** There are 1,000+ NPCs "each with roles, personalities and routines". Every settlement needs "enough houses with enough beds" for everyone. In one town, NPCs "lived too far away from their jobs," so they turned back before arriving. Fulton: "you're just building a nice-looking town. But in Fable it also has to be a functional town." [V] Xbox Wire.
5. **Reputation comes from what people see you do.** Actions "witnessed by at least one other person" earn a reputation (the "Chicken Chaser" example). The town shows it as a word cloud, and each NPC judges it by their own worldview. [V] Xbox Wire.
6. **Engine and look.** The game uses ForzaTech, the Forza Horizon engine. Fulton says they had to build "great looking characters that can convey the performance of an actor," quests, cinematics, and "animation anywhere near the depth this game has done." Release is set for **Feb 23 2027** after slipping from autumn 2026. [V] GamesIndustry.biz, Nov 25 2026. (GameSpot's game hub lists Feb 18 2027, so the date conflicts between sources. I use GI.biz.)
7. **Digital Foundry on the Jan 2026 showing:** "very beautiful lighting. It looks very consistent throughout… including in indoor spaces." It was shown at 30 fps with little or no motion blur, and "the character rendering is quite good now." [V] DF (YouTube "Fable Rebooted – and Playground Games' Work Is Beautiful", Jan 28 2026). DF also says Playground is "not really talking about tech," so any ray-tracing guess is DF's speculation [U].
8. **Fable 2: lighting was painted before it was built.** At GDC 2009 ("The World of Fable II"), Lionhead described a "Magic (White) Box". Level designers blocked out levels with mock-up assets in the engine, and concept artists painted over them. Asset waste fell from **40 % on Fable to a few percent** (Ian Lovett). For lighting, they prepared paintings of the finished look, "including the state of the sky and how the light falls," before building, so they could avoid last-minute rebuilds. Day: sunlight. Night: lantern light and pale moonlight. [V] GAME Watch (Mar 30 2009) and 4Gamer (Mar 28 2009) GDC reports, in Japanese. **The English is my translation, not official.**
9. **Fable 2's art tools matched the game.** The modelling tool's shaders (Softimage XSI) were tuned to draw like the game engine. [V] 4Gamer (translated).
10. **Leaked concept art (Jan 2026):** about 30 images, said to come from an unnamed artist's portfolio. They reportedly show Bloodstone, a sewer, a swamp village and the same village after a flood. VGC says it is "impossible to tell… whether they are authentic." **[U]** I did not use them.

### 1.2 Not found
- No Playground palette values, PBR or texel rules, proportion numbers or foliage method. Only general descriptions exist. The Fable 2 "bloom/painterly" look is still unverified (see REFERENCE_LOOKS §2, "Not found").
- No Playground art-director interview about character proportions. The new Fable's caricature level can only be judged from trailers, which is my reading [O]. Faces and builds are varied and slightly heightened, but materials and light are fully realistic. That matches our §16.5 caricature budget.

### 1.3 Why it works for us [O]
- **Fairytale scale = college-town scale.** Small stakes, regular people, magic that touches ordinary life: that is Jules, a dorm, a bus and a Dive. Aethermoor/Lampwell should feel like a **fairytale wood, not an epic realm**: lamplight, a few characters, personal stakes. It should not have a "fantasy palette" of steel greys and epic vistas.
- **Realistic light with funny people** is the same split we already use: realism in materials and light, comedy in faces, timing and dialogue.
- **A town that works** reads as alive even with few NPCs. This links to punch #26 (wardrobe and trait line).

### 1.4 Borrows → Godot 4.7 notes
| # | Borrow | Godot 4.7 / art note | Effort |
|---|---|---|---|
| F1 | **Fairytale, not fantasy, as a check for Aethermoor.** Every Lampwell asset answers "whose small story is this?" Keep warm lamplight, intimate spaces, at most 3 key colours per room. No epic skyboxes. | Add to `ART_DIRECTION.md` §16.1 as a second test line. Lampwell kit (`art-work/dive/`) palette check. | small |
| F2 | **Paint the light before building (Magic Box).** For every district or trail zone: whitebox → Godot Forward+ screenshot at 09:30 / 13:00 / 19:30 → paint-over (sky, sun, colour of the shade) → only then model. | Graphy 2: paint-over sheets with Krita headless, as in the cutscene pipeline. Gamer Grok: a `whitebox_capture.gd` tool that saves 3 times of day. | small per zone |
| F3 | **Functional-town audit.** Every named NPC gets a home, a bed, a job and a walking time under one game hour. Fable's bug (NPCs too far from work) is a scale bug. | Gamer Grok: data check in `npc_roster.gd`. Graphy 2: home/job pins on the region map. Ties to §4.5 map scale. | small |
| F4 | **One "to-camera" aside per character.** Short deadpan look-to-lens lines in cutscene panels and the day-summary. *Needs Issac's yes* (it is a tone choice). | Cutscene camera rule: 50 mm, eye-level, 1–2 s hold. PG only. | small |
| F5 | **Indoor and outdoor light must match** (DF's praise). | SDFGI on High; VoxelGI baked per interior; Medium falls back to ambient + SSAO. Overlaps punch #22. | medium (Gamer Grok) |

---

## 2. Bully (2006) and the cancelled Bully 2

### 2.1 Bully 1: layout and district contrast (art quotes are in REFERENCE_LOOKS §1)
- **Six districts, each with one job and one clique.** Bullworth Academy (the school, the main setting); Bullworth Town (shops and town hall, Nerds, Greasers and Townies, the Bullies at the Motel); Old Bullworth Vale ("built on the side of a large hill," wealthy residents and Preppies, a beach on an inlet, the carnival); New Coventry ("run-down, urban-poor… tenement housing," Greasers); Blue Skies Industrial Park (factories, the poorest residents, Townies); Happy Volts Asylum, between the industrial park and the school. [V*] Bully Wiki (Fandom). *Community-written but consistent with the game. Not a developer source.*
- **Small and packed, opened in stages; classes run 9 to 2:30.** [V] IGN 2008, already in REFERENCE_LOOKS §1.6.
- **Contrast by income and height:** the rich sit on the hill, the poor sit in the flats by industry. That is how a small map reads as many places [O]. **Issaquah has the same split naturally** (§4.2): houses on the lower slopes of Cougar and Squak, commerce on the valley floor along Front St and Gilman, and the highway and older strip along I-90.

### 2.2 Bully 2: what is reported, what is not
| Claim | Status | Source |
|---|---|---|
| Rockstar New England (ex-Mad Doc) worked on a sequel for about 18 months and reached a "very small slice" of a playable game. Work stopped around 2010–2013 (sources differ on the year). | **[R]** | VGC via VG247 (Oct 2019); Game Informer via Eurogamer (Jan 2022), PlayStation LifeStyle |
| 6–8 hours playable; 50–70 staff at peak, later pulled onto Max Payne 3 and Red Dead Redemption | **[R]** | Game Informer via Eurogamer |
| **Map about 3× the original**, still smaller than GTA IV, denser in detail | **[R]** | Game Informer via Eurogamer, MP1st, ScreenRant |
| **Every building enterable** ("if you could see it, you could go into it"), including break-ins with glass breaking (the glass tech is said to have gone into Max Payne 3) | **[R]** | Game Informer via Eurogamer, TheGamer |
| **Tree climbing** and pranks from trees | **[R]** | same |
| **NPC memory**: "if you pulled a prank on your neighbor, they'd remember it". Parts of the system are said to have gone into RDR2's honour system | **[R]** | Game Informer via PlayStation LifeStyle, TheGamer |
| **Lawn grass you could watch grow and mow in lines** | **[R]** | Game Informer via TheGamer |
| Starts in summer at Jimmy's stepdad's house; Jimmy is the hero again | **[R]** | VGC sources via VG247; Game Informer |
| Leaked concept art and screenshots (the "Bully 2 Info" account, 2017): GI's sources say **some are real, not all** | **[R]** for "some are real" / **[U]** for any single image | ScreenRant summarising Game Informer |
| "Warmer vibe than the original" (a reading of the summer art) | **[U]**, a writer's opinion | ScreenRant |
| 16 missions, a summer camp, a slightly taller Jimmy, a plunger-arrow bow, "about six months after" the first game | **[U]**, one unnamed ex-developer to a YouTuber (SWEGTA) | Dexerto (Jan 2023) |
| Why it never happened: "bandwidth issues" (Dan Houser, on record, LA Comic Con 2025) | **[V]** | Dexerto |

**Not found:** no official Bully 2 art, palette or map. Rockstar has not confirmed any of the features above.

### 2.3 Borrows → Godot 4.7 notes
| # | Borrow | Godot 4.7 / art note | Effort |
|---|---|---|---|
| B1 | **4 districts, one job each, with contrast by height and income** (Issaquah-shaped): campus + Cafe Row core (warm), lakeside park + wetland boardwalk (cool, open), hillside houses (rich, tidy, cedar and stone), highway strip + old mill/rail yard (worn, sodium light). | A facade and material set per district: 2 trim colours + 1 accent, a wear level 0–3, a street-tree species. Use `WALL_TINT` rows per district. Ties to the F4 facade kit and punch #36 (warm core, cooler edges). | medium |
| B2 | **A summer chapter look** (Bully 2's reported summer start). | Summer swaps: higher sun, cooler shade, dry grass `#B9A86A`, leaves in full canopy, pool and lake props. Re-uses punch #37 (seasonal sets). | small |
| B3 | **"If you can see it, you can go into it"**, but cheaply: real interiors only for named places, parallax interior cards for the rest. | Already punch #32 and `interior_card.gdshader`. Add the rule "doors that look usable are usable" (gold use-marker, #27). | (existing) |
| B4 | **Mowable lawn and climbable trees as micro-fun.** | Lawn: a grass shader that reads a 512² RenderTexture mow mask painted by the mower's position (cheap). Trees: 1–2 climbable "hero trees" per park with gold markers. | small / medium |
| B5 | **Pranks remembered** (design, not art). The visual side: the NPC's face and posture remember (cold idle, crossed arms). | Uses existing face shapes and posture blends (`CORE_LOOP_VISUAL_NOTES.md`). | small |

---

## 3. Tony Hawk's Pro Skater: how the animation sells skating

### 3.1 What the sources say
1. **The original's mocap was not used in the game.** Scott Pease (Neversoft): "Motion capture was mostly a marketing thing… It was fantastic to look at it on the computer and use it for reference, but it was way too late for us to get that data into that game." [V] The Ringer oral history (Aug 30 2019).
2. **Tony Hawk tuned the shapes by eye:** "I would say this needs to flip faster, this needs to look more pointed like a melon grab. Little subtleties like that to reflect current skating." [V] same.
3. **The core moveset was four things:** "Once we nailed down the basics – ollie, grind, flip, and grab – everything else came naturally" (D'Amato, Neversoft). Early controls used fighting-game style inputs. They switched to holding a direction plus a button. [V] VG247 (Sep 3 2020).
4. **The manual was cut from THPS1 because of animation:** "we didn't have the animation for it or the time to massage it and make it good." [V] Scott Pease, Inverse (Sep 2024). Manuals arrived in THPS2. [V] Wikipedia, THPS2.
5. **Each THPS1 skater had 8 grabs, 8 grinds and 8 flips.** A "special" gauge fills as you trick. [V] Wikipedia, THPS (citing the manual). **THPS2:** one button switches regular/goofy, and nollie and fakie exist. [V] Wikipedia, THPS2.
6. **Balance has simple axes:** rails "adjust left and right"; manuals and lips "adjust up and down." [V] Polygon guide to THPS1+2 (describing its assist options).
7. **Reverts (THPS3)** link a vert landing into a manual so the combo keeps going. [V] Wikipedia, THPS3; Polygon.
8. **The remake changed the motion, not the rules:** "The animators spent [time] trying to capture the nuance of how a skater moves, as opposed to having these really sharp turns that were very arcady back in the day" (Jennifer O'Neal, Vicarious Visions). [V] Complex (Sep 4 2020). THPS 3+4 (Iron Galaxy, 2025) lists "smoother animations". [V] Wikipedia.
9. **How a modern skate game makes a trick (EA's skate.):** decide the trick → decide "how active vs passive" the input is (automatic, contextual or timed) → capture skaters in mocap → animators finish it → playtest. [V] EA, "The Board Room: Episode 04" (Aug 17 2023).
10. **A free Godot example of procedural skating (GRAIL, Godot Wild Jam 69):** feet are parented to the board and FABRIK leg IK runs hips→feet, "so when the board moves, the legs bend". A Verlet particle torso gives "anticipation and overshoot". A spring drives pelvis height for jump and land bob. Board tilt and twist and body lean are "knobs" set from physics and input. [V] Upakai devlog (May 2024). We take the idea only. No code is copied.

### 3.2 Not found
No public frame counts, timings, rig diagrams or AnimGraph details for any THPS game. Every timing below is **[O]**, a design starting point to tune in play.

### 3.3 What sells each part of the feel → our clip and procedural plan [O]
| Part | What sells it | Clip(s) | Procedural on top |
|---|---|---|---|
| **Stance** | Regular = left foot forward. Goofy = mirrored. Shoulders open about 30° to the direction of travel, head turned to look ahead. | All ride clips authored regular. Goofy = Godot mirror plus swapped foot sockets. *Jules's stance is a decision for Issac.* | `LookAtModifier3D` on the head toward the travel direction (weight 0.6) |
| **Push** | 1 push per 1.2–1.6 s at cruise. The back foot sweeps 0.5–0.6 m. The upper body drops about 4 cm on the push and rises on the glide. | `skate_push_l` (0.9 s), `skate_push_fast` (0.6 s) | OneShot over the ride state |
| **Carve / lean** | Lean = atan(v²/(r·g)), clamped to 25°. Knees bend on the inside. Arms counter. | `ride_idle`, `carve_l`, `carve_r`, `crouch_ride` | BlendSpace2D (lean × speed). Board roll follows lean × 0.6 |
| **Crouch-charge** | Pelvis drops 0.12–0.18 m while charging. Arms come in. Time held = pop height. | `ollie_charge` (hold loop) | Pelvis spring target lowered |
| **Ollie pop** | Tail snap in 3 frames at 30 fps. Front foot slides up the grip. Knees tuck at the apex. | `ollie_pop` (0.35 s), `air_hang` (loop), `air_prep_land` | The board follows the `prop_board` bone (see §3.4) |
| **Flip tricks** | Fast, clean board rotation (Tony: "flip faster"): one full flip in 0.25–0.30 s, feet open then catch. | `kickflip`, `heelflip`, `shuvit`, `varial` | Additive layer during the air state |
| **Grabs** | Pointed, held shape (Tony's "melon"): hit the pose by frame 6, hold, release by frame 6 before landing. | `grab_indy`, `grab_melon` | Additive; reuses `grip_r/l` finger poses |
| **Grind** | Constant small wobble. The balance value drives spine and arm sway. Sparks and grind sound sell the contact. | `grind_50_balance_l/c/r` (3 poses), `boardslide_l/c/r` | BlendSpace1D on balance (−1…1); `SpringBoneSimulator3D` on the hoodie strings |
| **Manual** | Nose or tail up 10–14°. Arms out. Balance drives the pitch. | `manual_l/c/r` (3 poses) | BlendSpace1D on balance |
| **Landing** | Absorb scaled by fall speed: knees bend 0.1–0.25 m, recover over 0.25–0.4 s. A perfect landing gets a tiny arm "settle". A sketchy one gets a windmill. | `land_soft`, `land_heavy`, `land_sketchy` | Pelvis spring (stiffness about 180, damping about 18) |
| **Bail** | Comedy, not pain (PG). Stumble-run if slow; tumble, ragdoll and get up if fast. The board shoots away as a RigidBody3D (3.4 kg, as now). | `bail_runout`, `bail_tumble_start`, `getup_front`, `getup_back` | `PhysicalBoneSimulator3D` partial ragdoll for 0.6–1.2 s, then blend to get-up |
| **Mount / dismount** | Board drop + step on; kick-flip-up catch; carry. | `board_drop_mount`, `dismount_kickup`, `carry` (exists) | — |

**Starter clip list (26 clips, about 30 s of animation in total):** `ride_idle`, `crouch_ride`, `carve_l`, `carve_r`, `skate_push_l`, `skate_push_fast`, `ollie_charge`, `ollie_pop`, `air_hang`, `air_prep_land`, `kickflip`, `heelflip`, `shuvit`, `grab_indy`, `grab_melon`, `grind_50_balance_l/c/r` (3), `manual_l/c/r` (3), `land_soft`, `land_heavy`, `bail_runout`, `getup_front`, `board_drop_mount`. Phase 2: `heelflip`→`varial`, `boardslide_l/c/r`, `land_sketchy`, `bail_tumble_start`, `getup_back`, `dismount_kickup`, switch (goofy) checks.
Sources: CMU mocap has some skating-like clips, but I have not checked which, so treat them as unknown. Most clips will be **hand-keyed in Blender** on our rig. Pose references are our own photos or video (licence-free), never game footage traced frame by frame.

### 3.4 Board attachment and rigging
- **Today:** `player.gd` keeps the board as a separate `Node3D` under the player. Jules rides the single `skate_push` clip, rotated by `SKATE_YAW = -1.21` rad, with procedural crouch and lean in `hero_model.gd skate_pose()`. Feet are not locked to the board, and there are no flips.
- **Proposal (decision for Issac): add one prop bone `prop_board` under `Root`.** The rig goes from 55 to 56 bones. Only skate clips key it, and other characters ignore it. In Blender the board mesh is weighted 100 % to `prop_board`, so tricks are authored with feet and board in one action. In Godot, a `BoneAttachment3D` on `prop_board` carries the board mesh while airborne or tricking. While rolling, the physics board drives the bone in reverse (set `override_pose`) so the wheels sit on the ground normal.
- **Alternative (keeps 55 bones):** a separate board AnimationPlayer with matching clip names, started on the same frame. That costs less rig work but risks the two drifting out of sync. I do not recommend it for flips.
- **Feet on the board:** two `TwoBoneIK3D` modifiers (thigh→calf→foot) target `FootSocket_L/R` markers on the board, with poles in front of the knees. Weight is 1.0 riding and grinding, 0.3 during flips (so the feet can open), and 0 when bailing. Add a ball-of-foot correction with a small `LookAtModifier3D` or a copy-rotation to the board deck.

### 3.5 AnimationTree (Godot 4.7) layout
```
AnimationTree (root: AnimationNodeStateMachine "Skate")
 ├─ Ride        BlendTree: BlendSpace2D(lean -1..1, speed 0..1){ride_idle, carve_l, carve_r, crouch_ride}
 │              + OneShot "push" (skate_push_l / _fast by speed) + Blend2 "charge" (ollie_charge, amount = charge)
 ├─ Pop         ollie_pop  (auto-advance → Air)
 ├─ Air         BlendSpace1D(t_to_land 1..0){air_hang, air_prep_land} + Add2 "trick" (OneShot per flip/grab)
 ├─ Grind       BlendSpace1D(balance){grind_l, grind_c, grind_r}
 ├─ Manual      BlendSpace1D(balance){manual_l, manual_c, manual_r}
 ├─ Land        Blend2(land_soft, land_heavy, amount = clamp(fall_speed/7,0,1)) (auto-advance → Ride)
 └─ Bail        bail_runout | ragdoll (PhysicalBoneSimulator3D) → getup_* (→ OnFoot machine)
Skeleton3D modifiers (after the mixer): TwoBoneIK3D ×2 (feet→board) → LookAtModifier3D (head) → SpringBoneSimulator3D (strings/hair)
Code: pelvis spring (GRAIL-style idea) adds a y-offset to the pelvis after IK; arm lag uses a damped spring on the clavicles.
```
- Transitions: Ride→Pop on release of jump; Air→Grind on a rail snap (within 0.35 m and 25°); Air→Land on ground contact; any→Bail when the landing angle is over 35° from the board or the board's up axis is over 60°.
- Keep the existing `hero_model.gd` API (`skate_pose(delta, crouch, lean, push)`) as the outer call so `player.gd` hardly changes. **Gamer Grok owns this code.** I only deliver clips, the rig bone and this spec.
- 1660 Ti cost: an AnimationTree plus 2 IK solvers for one character is a CPU cost and very small. The ragdoll only runs during a bail.

---

## 4. Kingdom Come: Deliverance trails on real terrain, and Issaquah as our blueprint

### 4.1 What Warhorse did
1. **Against the "potato landscape."** Fantasy RPG maps are compressed so "every ten metres you could find something". That forces "a lunar landscape" with hills "as high as possible" to hide the next location, and the result is "impossible to orientate within… and in most cases looks bad." Warhorse wanted a real landscape where "rivers still flow in the same streambeds, the paths still run more or less the same ways." [V] Warhorse dev blog "A Lesson in Cartography in Potato Land" (Jun 21 2012, signed "Dan"), via the Internet Archive.
2. **Pick the real place for its density of interesting points.** They searched castles and towns for a place with "as many interesting points on the smallest possible area." [V] same.
3. **Real heights, then careful compression.** They "bought satellite elevation 3D maps… about 5m per pixel," put "a historical map from the 18th century" on as texture, and ran around it. A 4×4 km map "seemed really enormously empty". They then "marked the areas that must remain untouched and began to cut off the strips in which there was nothing interesting. From a map of 4x4, I made a map of 3x3 where everything remained almost the same" **without changing scale**. [V] same. The 2014 Kickstarter video describes the same process: green strips (boring) are cut and pink areas of interest are kept, then a "satellite height map with the resolution of about one meter per pixel" is fitted to the game map. Numbered areas link to folders of location photos for "colors, atmosphere, vegetation." [V] Warhorse, "Video Update #1: Our World" (Jan 28 2014). *The two sources give different DEM resolutions (5 m vs about 1 m). They are probably different purchases two years apart.*
4. **Hard lessons about scale.** "Two places which appear to be only a short distance from one another on the map are actually not even visible and a trip on foot between them takes ten minutes." And: "an elevation that does not look drastic at all in the engine is in fact a gigantic hill!" Horse travel is about 25 km/h, so 2 km takes more than 5 minutes. [V] 2012 blog.
5. **Natural barriers make a small map feel big.** He praises Red Dead Redemption: places are far enough apart that "from one place you cannot see the others," and the map is "very cleverly divided by natural barriers (cliffs, a river)". He estimates RDR at "roughly 3x2km", which is his figure and unverified. [V] for the quote / [U] for the RDR size.
6. **The engine was chosen for forest.** "KCD's environment was supposed to be a dense forest with lots of grass, CryEngine 3 was the only way to go. It handled our test scenes with a much higher framerate." GI (SVOTI) gives "AO + sun bounce" and takes "between 1/4th and 1/3rd of the frame time" on the Pro/X consoles. A **GTX 1060** "should be perfect for 60fps on High." DoF is used only in cutscenes and cutscene-like dialogues. [V] GameSpace interview with Tomas Blaho and Jakub Holik (Mar 13 2018).
7. **KCD2** has two maps: the Bohemian Paradise area (Trosky) and Kutná Hora (Kuttenberg). [V] Wikipedia, KCD2. A fan project, KingdomCompare (which Warhorse praised), places in-game and real panoramas side by side. Its author notes the map "is not an exact copy," because distances were shrunk and historical maps were limited. [V] Zing.cz (Aug 27 2026), Dexerto (Aug 25 2026). A 2026 bachelor's thesis (TU Liberec) compares KCD2's ponds near Trosky to Czech national elevation data (ZABAGED, DMR 5G). Only the abstract was read. [V] abstract.

**Not found:** no Warhorse talk on *how* they shaped sunken lanes, gullies or undergrowth bands. The trail rules in §4.4 are **[O]**, drawn from our own Issaquah measurements plus the KCD principles above.

### 4.2 Issaquah, WA: what the real terrain says (our measurements)
Data: USGS 3DEP elevation (public domain), resampled to **10.1 m**, over an 18.3 × 18.0 km box (47.46–47.62 N, 122.16–121.92 W); USGS/MRLC **NLCD 2021** land cover (public domain); OpenStreetMap streams, roads and trails (ODbL). Script: `research/issaquah_topo/topo_analysis.py`. Outputs: `issaquah_topo_map.png`, `issaquah_profiles.png`, `issaquah_stats.json`.
**Checks against published heights:** our DEM's West Tiger high point is **896.5 m**, and DNR gives West Tiger Peak 1 as 2,948 ft (898.6 m). Squak comes out at **618.8 m**, and Wikipedia gives 2,028 ft (618 m). The data is trustworthy.

| Measure [O, computed] | Value | What it means for the map |
|---|---|---|
| Downtown (Front St N & Sunset Way) / Gilman Village / Lake Sammamish State Park beach / I-90 interchange | **32.6 / 21.2 / 11.4 / 25.1 m** | The whole town core sits within about 20 m of height: flat, walkable, skateable |
| Squak / West Tiger / Cougar high points | **619 / 897 / 492 m** | The mountains are 20–40× taller than the town's own relief |
| Valley floor width under 50 m (W–E through downtown / N–S along lon −122.035) | **1.5 km / 3.4 km** | The valley is a narrow, long corridor |
| Rise in the first km beyond the floor edge | **+104 / +106 m** (W–E), **+71 / +143 m** (N–S) | Walls climb fast. That is our "woods right behind the shops" |
| Land cover (share of land): developed / developed open space / forest / wetland / shrub+grass+pasture | **30.4 / 11.5 / 50.4 / 2.7 / 4.7 %** | Half is forest even in a box that includes suburbs |
| Median slope: developed vs forest | **3.9° vs 12.9°** | Towns take the flats, forest keeps the slopes |
| Median elevation: developed vs forest | **125 m vs 232 m** | Development also sits on plateaus (Sammamish, Issaquah Highlands) |
| Developed cells within 250 m of forest | **77.7 %** (median distance **114 m**) | Almost every street has trees in view |
| Forest cells within 1 km of development | **92.2 %** | Hardly any forest is "far away" |
| Slope classes (land): 0–5° / 5–15° / 15–30° / 30°+ | **38.5 / 36.3 / 20.9 / 4.2 %** | Cliffs are rare. Most wild ground is 5–30° |
| OSM trail grade (30 m windows, 587 km sampled): median / 90th pct / share over 10 % / over 20 % | **5.6 % / 18 % / 30 % / 7 %** | Real trails mostly contour; steep bits are short |
| Local roads / arterials, median (90th pct) | **3.3 % (11.6 %) / 2.2 % (8.3 %)** | Roads are flatter than trails |
| Streams, median (90th pct) | **4.4 % (24 %)** | Creeks go flat in the valley and steep in ravines |

**Published facts that help the design.** The town lies "in a valley," with Lake Sammamish to the north. Cougar and Squak "are home to sizable neighborhoods on their lower slopes," but most of the three mountains are public land; the town began as a coal-mining town, then shifted to lumber. Front Street carries 20,000 daily trips to I-90. Gilman Village is 27 historic buildings moved there in 1972. The salmon hatchery gets about 350,000 visitors a year. [V] Wikipedia, "Issaquah, Washington". Tiger Mountain trails are often gentle because they sit on 1920s logging-railroad grades. [V] Wikipedia, "Tiger Mountain". Issaquah Creek provides over 70 % of Lake Sammamish's inflow, and its basin is over 75 % forest and under 10 % urbanized. [V] Wikipedia, "Lake Sammamish", "Issaquah Creek". West Tiger has "forests of variable age," 100-year-old red-cedar stands, old-growth Douglas-fir higher up, sedge meadows and wetlands around Tradition Lake, and 41 miles of trails. [V] WA DNR.

### 4.3 The blueprint: a "smaller-town GTA" built the Issaquah way [O]
- **Structure:** one **valley spine** (rail, creek, main street and highway running side by side, as Front St, Issaquah Creek and I-90 do) → **a town core on the flat** (Harbor End's existing 0.5 km core sits here) → **a lake or river mouth at one end** with a beach park and wetland boardwalk (wetland comes to 2.7 % of land, so keep it small and special) → **hillside houses up to about 60 m above the floor**, where the rich live (Bully's Old Bullworth Vale) → **two or three forested ridges** with trail networks, ravines and one viewpoint each → **a plateau suburb** reached by a switchback road.
- **Civilization clusters at focal points:** the station + main street, the campus, the lake park and the highway strip. Between them the woods come within 100–150 m of the streets (our measured median is 114 m).
- **Compress the Warhorse way:** keep the valley floor and town at true horizontal scale and cut the empty forest bands. **Scale the mountains' height to 0.4–0.5×** (Squak becomes about 250–300 m above the floor), because of KCD's "gigantic hill" lesson and our 2.4 m/s walk. Then re-grade trails to the targets in §4.4.
- **Size options (decision for Issac):**
  - (A) **2×2 km**: about 14 min to walk across at 2.4 m/s. One ridge plus a lake edge.
  - (B) **3×3 km playable + 1 km low-detail backdrop ring**: about 21 min to walk, about 6 min on the board at about 8 m/s, buses for the rest. Two ridges, the creek valley and the lake. **This is my recommendation.**
  - (C) **4×4 km**, KCD1's first map size, which Warhorse found "enormously empty" before compressing.

### 4.4 Trail, gully, clearing and undergrowth rules (from our data + KCD) [O]
| Feature | Rule | Godot note |
|---|---|---|
| **Trail grade** | Median 5–6 %, cap 18 % over any 30 m (real p90). Over 18 % → switchback with a 6–8 m turn radius. Old "rail-grade" trails ≤ 4 % make long gentle runs (bike and board friendly). | Trails are Path3D splines. A tool flattens a 1.5–2.5 m strip into the heightmap and paints the `trail` texture. |
| **Sunken lane** (cart track, worn path) | Near town edges, on 5–12 % slopes: 1–2.5 m deep, 3–4 m wide, banks at 35–50°, roots and ferns on the banks, canopy closing overhead. | Spline carve with a bank profile. Bank decals plus a fern scatter band 0–2 m from the edge. |
| **Gullies and ravines** | Follow real flow lines (flow accumulation from the DEM). Steeper than trails (stream p90 24 %). 3–10 m deep near ridges. A footbridge where a trail crosses. | Compute flow in QGIS (r.watershed), carve along it, paint `mud/moss`, add a water ribbon mesh only where a creek is mapped. |
| **Clearings** | Every 300–500 m of trail: one opening 20–40 m across, with a **sightline to a landmark** (campus spire, water tower, lake). This is KCD's "see where you may once arrive." | Scatter exclusion mask. Place a bench or log as a gold use-marker. |
| **Forest edge** | Dense 10–15 m edge band (shrubs, young trees) next to streets and fields. A more open interior under big conifers. | Two scatter densities driven by distance to non-forest. Interior gets more ferns and fewer shrubs. |
| **Undergrowth by moisture** | Gully bottoms and north faces: ferns, moss, cedar. Ridges and south faces: drier, madrone-like broadleaf patches (DNR mentions a "dry-site vegetation mosaic dominated by Pacific madrone" on West Tiger). | Moisture = flow accumulation × (1 − south-facing). That picks the texture and the scatter set. |
| **Wetland** | Small, flat, at the lake or creek mouth: sedge meadow, standing water, a boardwalk. | A flat region in the heightmap, a water plane, reed cards, a boardwalk kit. |
| **Wayfinding** | Trail blazes and trailhead posts in route gold, inside the 2–6 % route budget. Coral only on things you ride or climb. | Decal plus a small mesh, per §16.2. |

### 4.5 The real-topography-to-Godot 4.7 pipeline (all free)
1. **Elevation:** USGS 3DEP via the National Map (TNM Download, or the 3DEPElevation ImageServer as in our script). There is 1 m lidar where it exists, and 1/3 arc-second (about 10 m) everywhere in the US. **Public domain.** OpenTopography is an alternative portal for 3DEP point clouds and DEMs (its other datasets have their own licences).
2. **Land cover and lines:** NLCD 2021 (public domain) for forest, developed and wetland masks. OpenStreetMap for roads, trails, streams and wetlands (**ODbL**: credit "© OpenStreetMap contributors". If we ship a *database* derived from OSM, it must stay under ODbL. Rendered terrain and art are "produced works" that only need the credit).
3. **QGIS (free, GPL):** reproject to UTM 10N, clip, fill sinks, hillshade, slope, aspect, flow accumulation (`r.watershed`), and export 32-bit GeoTIFF. Or use our Python script for the basics.
4. **Compress (KCD method):** in Python/QGIS, mark keep-zones (town, lake park, ridges with trails), delete empty N–S and E–W strips, feather the seams over 100–200 m, and scale heights above the valley floor by 0.4–0.5. Then **re-grade:** draw trails and roads as splines and flatten them to the §4.4 caps.
5. **Blender (free):** a displaced-plane blockout at 1:1 to check silhouettes and sightlines from the main street. Whitebox the town (punch #35), then paint over the light (F2).
6. **Godot 4.7 + Terrain3D 1.1.0** (MIT; release notes: "Supports Godot 4.5-4.8+"). Import a **32-bit EXR with real heights** (or r16 plus offset and scale, as in our test file). Terrain3D expects 1 px = 1 m with real heights. Use `vertex_spacing` for other ratios. Use region size 1024 for a 3 km world (3×3 = 9 regions; the limit is 32×32).
7. **Texturing:** Terrain3D cannot import control (splat) maps from outside tools; its docs say only heightmaps import. So we **paint the control map with a GDScript tool** using `Terrain3DData.set_control_base_id / set_control_overlay_id / set_control_blend`, from our masks: rock if slope > 35°, moss/fern floor in forest + high moisture, needle litter in forest, grass on open land under 10°, mud along streams, gravel on trail splines. 8 textures at 1K, BPTC compressed, with mipmaps.
8. **Foliage:** the Terrain3D instancer (MultiMesh in 32 m cells, culled by cell; LODs switch per cell; up to 10 LODs, 4 recommended; "Last Shadow LOD" and shadow impostors). **It has no collision** ("use this only for instances where collision is unnecessary like grass"). Tree trunks near trails get simple capsule colliders generated from the same scatter list.
9. **Light:** sun + sky with AgX. SDFGI on High only (KCD's voxel GI took 1/4–1/3 of the frame on consoles, so measure it). Medium uses ambient + SSAO + baked VoxelGI in interiors. Volumetric fog on High only. Use DoF only in dialogue and cutscenes (as KCD did).

### 4.6 VRAM and frame budget on a GTX 1660 Ti 6 GB [O, estimates from Terrain3D's documented formats]
- Terrain3D stores height as 32-bit float, control as 32-bit and colour as 32-bit RGBA, so **about 12 bytes per pixel** (colour can be compressed). At 1 m spacing: **3×3 km ≈ 9.4 Mpx ≈ 113 MB**, 2×2 km ≈ 50 MB, 4×4 km ≈ 201 MB. At 2 m spacing, divide by 4. Backdrop ring: a separate low-poly mesh with a baked texture, not Terrain3D regions.
- Ground textures: 8 albedo+height and 8 normal+roughness at 1K BPTC ≈ 22 MB (2K ≈ 85 MB).
- **Foliage is the real risk** (Terrain3D's performance page agrees). Targets:
  - Trees: LOD0 under 8k tris to 25 m, LOD1 3k to 60 m, LOD2 800 to 150 m, then a billboard to 400 m. Shadows only to LOD1.
  - Grass and ferns: clumps, not strands, culled at 40 m (Medium) or 70 m (High).
  - Under 1.5 M visible tris and under 2,500 draw calls on Medium.
- Whole-terrain budget on Medium: **under 0.6 GB VRAM** (terrain data + textures + foliage meshes and atlases). That leaves room inside Gamer Grok's measured 355 MB Medium town once it streams by zone.
- Must be timed on Issac's real 1660 Ti. Box (lavapipe) numbers are not a GPU budget.

### 4.7 What I already did
- `research/issaquah_topo/topo_analysis.py`: downloads 3DEP + NLCD + OSM (cached in `data/`), computes everything in §4.2, and draws the map and profiles.
- `issaquah_heightmap_10m.r16` + `.json`: a 1810×1780 16-bit heightmap with offset 8.7 m and scale 908.1 m for a **Terrain3D import test** (vertex_spacing 10 = real scale, or compress first). This is **reference data only, not a game map**. The final map will be compressed, re-graded and fictional. We copy no real names or buildings.

---

## 5. New punch-list items (#55–66) are in `ART_PUNCH_LIST.md`

## 6. Open decisions for Issac
1. **Map size:** (A) 2×2 km, **(B) 3×3 km + backdrop ring [recommended]**, (C) 4×4 km.
2. **Mountain height scale:** 0.4–0.5× real (recommended), or true height.
3. **Add a `prop_board` bone** (rig becomes 56 bones; only skate clips use it) **[recommended]**, or keep 55 bones with a synced board AnimationPlayer.
4. **Jules's stance:** regular or goofy (switch stays possible in tricks).
5. **"To-camera" mockumentary asides** (Fable device) in cutscenes and the day-summary: yes or no.
6. **Summer chapter look** (Bully 2's reported summer): yes, as a later chapter set?
7. **Mow-the-lawn and climbable hero trees** as micro-activities: yes or no.

---

## Works Cited (MLA; accessed 9 Dec. 2026 unless noted)
- "Alleged Fable Concept Art Has Leaked Ahead of This Week's Gameplay Reveal." *VGC*, 20 Jan. 2026, www.videogameschronicle.com/news/alleged-fable-concept-art-has-leaked-ahead-of-this-weeks-gameplay-reveal/.
- Blaho, Tomas, and Jakub Holik. "Kingdom Come: Deliverance – The Tech Behind Henry's Quest." Interview. *GameSpace*, 13 Mar. 2018, gamespace.com/featured/kingdom-come-deliverance-the-tech-behind-henrys-quest/.
- "The Board Room: Episode 04." *EA*, 17 Aug. 2023, www.ea.com/games/skate/skate/news/the-board-room-episode-04.
- "Bullworth." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Bullworth.
- Busby, James. "Rockstar Boss Explains Why They Never Made Bully 2." *Dexerto*, 29 Sept. 2025, www.dexerto.com/gaming/rockstar-boss-explains-why-they-never-made-bully-2-3258742/.
- Destefano, Mike. "Inside the Making of the Remastered 'Tony Hawk's Pro Skater 1 + 2'." *Complex*, 4 Sept. 2020, www.complex.com/sports/a/mike-destefano/inside-the-making-of-the-remastered-tony-hawk-pro-skater-1-2.
- Digital Foundry. "Fable Rebooted – and Playground Games' Work Is Beautiful." *YouTube*, 28 Jan. 2026, www.youtube.com/watch?v=8_9CmgsYgww.
- "Fable Is Pulling Inspiration from an Unlikely (and Extremely Popular) TV Show." *GameSpot*, 22 Jan. 2026, www.gamespot.com/articles/fable-is-pulling-inspiration-from-an-unlikely-and-extremely-popular-tv-show/1100-6537585/.
- "Fable Launches This Fall for PS5, Xbox Series, and PC." *Gematsu*, 22 Jan. 2026, www.gematsu.com/2026/01/fable-launches-this-fall-for-ps5-xbox-series-and-pc.
- Foster, George. "Bully 2 Reportedly Featured Individual Grass Blades and Expanded Tree Climbing." *TheGamer*, 31 Dec. 2021, www.thegamer.com/bully-2-gameplay-mechanics/.
- "GDC 2009現地レポート" [GDC 2009 on-site report]. *GAME Watch*, Impress, 30 Mar. 2009, game.watch.impress.co.jp/docs/news/080146.html.
- Hawk, Tony, Scott Pease, et al., in "Tricks, Kickflips, and Thumbsticks: An Oral History of the Making of 'Tony Hawk's Pro Skater'." *The Ringer*, 30 Aug. 2019, www.theringer.com/2019/08/30/video-games/oral-history-tony-hawk-pro-skater-soundtrack-les-claypool-neversoft-activision.
- Herrmann, David. "Fanoušek Kingdom Come mapuje Česko podle hry." *Zing*, 27 Aug. 2026, zing.cz/article/fanousek-kingdom-come-mapuje-cesko-podle-hry.
- Hicks, Jon. "'You'd Be Nuts to Take on All of That in the First Project, and Yet Here We Are'." *GamesIndustry.biz*, 25 Nov. 2026, www.gamesindustry.biz/youd-be-nuts-to-take-on-all-of-that-in-the-first-project-and-yet-here-we-are-how-playground-is-finally-making-good-on-an-all-new-fable.
- "'I've Never Seen It in Games Before' — Fable Will Use a Storytelling Technique Borrowed from The Office." *IGN Nordic*, 23 Jan. 2026, nordic.ign.com/fable-next-gen/103126/news/ive-never-seen-it-in-games-before-fable-will-use-a-storytelling-technique-borrowed-from-the-office.
- "Issaquah Alps." *Wikipedia*, en.wikipedia.org/wiki/Issaquah_Alps.
- "Issaquah Creek." *Wikipedia*, en.wikipedia.org/wiki/Issaquah_Creek.
- "Issaquah, Washington." *Wikipedia*, en.wikipedia.org/wiki/Issaquah,_Washington.
- Khan, Zarmena. "Cancelled Bully 2 Had 'Very Deep Systems' That Were Partly Used in Red Dead Redemption II, Says Former Dev." *PlayStation LifeStyle*, 31 Dec. 2021, www.playstationlifestyle.net/2021/12/31/cancelled-bully-2-systems.
- "Kingdom Come: Deliverance II." *Wikipedia*, en.wikipedia.org/wiki/Kingdom_Come:_Deliverance_II.
- "Kingdom Come: Deliverance." *Wikipedia*, en.wikipedia.org/wiki/Kingdom_Come:_Deliverance.
- "Lake Sammamish." *Wikipedia*, en.wikipedia.org/wiki/Lake_Sammamish.
- Lipscombe, Daniel. "Tony Hawk and Neversoft Tell the Story of Making Tony Hawk's Pro Skater." *VG247*, 3 Sept. 2020, www.vg247.com/the-making-of-tony-hawks-pro-skater.
- Mackay, Liam. "Compare Kingdom Come: Deliverance with Real-Life Locations Thanks to This Genius Website." *Dexerto*, 25 Aug. 2026, www.dexerto.com/gaming/compare-kingdom-come-deliverance-with-real-life-locations-thanks-to-this-genius-website-3402066/.
- Matsumoto, Ryuichi. "[GDC 2009#33] 広大で美しいアルビオン大陸を作り上げる，「Fable II」のマップデザインを紹介." *4Gamer.net*, 28 Mar. 2009, www.4gamer.net/games/033/G003365/20090328007/.
- MP1st Staff. "Cancelled Bully 2 Details Emerge; 3x Bigger Than Original Bully, 'Honor' System, & More." *MP1st*, 31 Dec. 2021, mp1st.com/news/cancelled-bully-2-details-emerge-3x-bigger-than-original-bully-honor-system-more.
- Multi-Resolution Land Characteristics Consortium. "NLCD 2021 Land Cover (CONUS)," WMS layer `NLCD_2021_Land_Cover_L48`. *MRLC / USGS*, www.mrlc.gov/geoserver/mrlc_display/wms. Public domain.
- O'Connor, James. "Bully 2 Was in Development at One Point, but Was Cancelled in 2013, Sources Claim." *VG247*, 7 Oct. 2019, www.vg247.com/bully-2-was-in-development.
- Onder, Cade. "Bully 2 Leaked Screenshots & Concept Art Are Legit." *Screen Rant*, 31 Dec. 2021, screenrant.com/bully-2-screenshots-concept-art-real/.
- "OpenStreetMap Copyright and License." *OpenStreetMap*, www.openstreetmap.org/copyright. Data © OpenStreetMap contributors, ODbL 1.0 (extract via Overpass API, maps.mail.ru mirror, 9 Dec. 2026).
- Pease, Scott. Interview. "25 Years Later, Tony Hawk's Pro Skater Director Reveals How Star Wars Broke the Game." *Inverse*, 29 Sept. 2024, www.inverse.com/gaming/tony-hawk-pro-skater-anniversary.
- "Performance Tips," "Heightmaps," "Introduction," "Foliage Instancing," "Control Map Format," and "Terrain3DData" API. *Terrain3D Documentation*, terrain3d.readthedocs.io.
- Petkovsek, Cory, et al. "Terrain3D v1.1.0." *GitHub*, TokisanGames, 30 Oct. 2026, github.com/TokisanGames/Terrain3D/releases. MIT License.
- Phillips, Tom. "Report Details Rockstar's Axed Plans for Bully 2." *Eurogamer*, 4 Jan. 2022, www.eurogamer.net/report-details-rockstars-axed-plans-for-bully-2.
- "Porovnání fyzickogeografické reality s digitálním modelem hry Kingdom Come: Deliverance 2." Bachelor's thesis abstract, *Technical University of Liberec DSpace*, 10 June 2026, dspace.tul.cz/items/0a35e265-29a3-466b-97dd-a02afd82bdf2.
- Ramos, Jeff. "Tony Hawk's Pro Skater 1 and 2 Beginner's Guide." *Polygon*, 4 Sept. 2020, www.polygon.com/guides/21419889/tony-hawks-pro-skater-1-2-beginners-guide-tips-tricks/.
- Reeves, Brianna. "Bully 2 Lead Dev Reveals Game Details Before Rockstar Canceled It." *Dexerto*, 30 Jan. 2023, www.dexerto.com/gaming/bully-2-lead-dev-reveals-game-details-2047611/.
- Riordan ("Upakai"). "How the Procedural Animation of the Skateboarder Works!" *itch.io*, May 2024, upakai.itch.io/grail/devlog/734501/how-the-procedural-animation-of-the-skateboarder-works.
- Skrebels, Joe. "Fable: Answering the Big Questions After That Long-Awaited Developer_Direct Deep-Dive." *Xbox Wire*, 22 Jan. 2026, news.xbox.com/en-us/2026/01/22/fable-interview-overview-details-developer-direct-2026/.
- "Tiger Mountain (Washington)." *Wikipedia*, en.wikipedia.org/wiki/Tiger_Mountain_(Washington).
- "Tony Hawk's Pro Skater (video game)," "Tony Hawk's Pro Skater 2," "Tony Hawk's Pro Skater 3," "Tony Hawk's Pro Skater 1 + 2," "Tony Hawk's Pro Skater 3 + 4." *Wikipedia*.
- U.S. Geological Survey. "3D Elevation Program (3DEP) Elevation," 3DEPElevation ImageServer. *The National Map*, elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer. Public domain (U.S. Government work); downloaded 9 Dec. 2026.
- Warby, Nathan. "Fable Devs Reveal They've Taken Key Feature Straight from The Office." *Dexerto*, 23 Jan. 2026, www.dexerto.com/gaming/fable-devs-reveal-theyve-taken-key-feature-straight-from-the-office-3308872/.
- Warhorse Studios ("Dan"; the blog does not give a surname). "A Lesson in Cartography in Potato Land." *Warhorse Studios Blog*, 21 June 2012, archived at web.archive.org/web/20160401094438/http://warhorsestudios.cz/index.php?page=blog&entry=blog_011.
- Warhorse Studios. "Kingdom Come: Deliverance – Video Update #1: Our World." *YouTube*, 28 Jan. 2014, www.youtube.com/watch?v=XAbHmE73p7o.
- Washington State Department of Natural Resources. "West Tiger Mountain Natural Resources Conservation Area." *WA DNR*, dnr.wa.gov/natural-areas/natural-resources-conservation-areas/west-tiger-mountain-natural-resources-conservation-area.
