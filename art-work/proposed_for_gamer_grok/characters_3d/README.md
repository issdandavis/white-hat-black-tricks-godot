# 3D Jules, Mara and Theo*: handoff for Gamer Grok (Graphy 2, Fri Dec 4 2026, PT), now Jules v3 + Mara v1 + Theo* v1 (Peyton to review)

**Jules v3 (about 6:30 PM PT):** the face has its own **2K texture set** (albedo, normal with pores, roughness, and a
subsurface/redness map: nose, cheeks, ears, lips), the hair cards have a **strand texture plus a flow map** for anisotropic
shine, the mocap is tidied (**feet locked** on the ground during contact, so no foot slide), the skate push has a **board**
(`jules_skateboard.glb`), and there is a new **relaxed idle** with the hands at the sides (`jules_idle_relaxed`) next to the posey one.
Same node names, same bones, same 38 blend shapes, so `jules_face.gd` works unchanged. v2 is kept in `characters/3d/v2_before/`
and `characters/renders/v2_before/`. Before/after: `characters/renders/JULES_3D_BEFORE_AFTER_V3.png`.

**Mara v1 (new, section 7):** a cafe worker on Cafe Row, built on the same pipeline at the same quality bar: `characters/3d/mara.glb`,
same rig, same 38 blend-shape names (so `jules_face.gd` drives her too), and the same walk / run / idle clips. **Peyton reviewed
the look on Dec 4** (`docs/research/graphy2_mara_look_and_names.md`); the fixes below are in this build. A skate-push clip and
board file exist as an optional extra only — do not use them as her default. C17 (her personality) is still open; use the
relaxed idle and a near-neutral face until that is decided.


**Theo* v1 (new, section 8, about 8:15 PM PT):** the landing bard, same rig and the same 38 face shapes so `jules_face.gd` works as is,
with a long-hair card generator, a relaxed idle and a walk. **The look is a Graphy 2 proposal — PEYTON TO REVIEW.** Gold is his one accent (wrist cord and laces). No costume, no skate clip.

**v2 (about 5:40 PM PT):** real hair cards and brow strands, a re-sculpted face (thinner lips, cheekbones, jaw, brow ridge,
a little asymmetry, stronger pores), folds on the hoodie and jeans, new mid-top skate shoes, and **4 mocap clips in the glb**
(`jules_idle`, `jules_walk`, `jules_run`, `jules_skate_push`). The node names, bones and all 38 blend shapes are unchanged,
so `jules_face.gd` works as before. v1 is kept in `characters/3d/v1_before/` and `characters/renders/v1_before/`.

Issac: "Final Fantasy 7 vs 10. That's the difference." This is the FF10-style Jules: a real head with
eyes, lids, brows, lashes, lips, teeth, tongue and ears, five-finger hands, and a face that acts. Nothing here
is applied. `godot_slice/` is untouched.

## Files
| Path | What |
|---|---|
| `art-work/characters/3d/jules.glb` | **v3** model: mesh, 55-bone rig, 38 blend shapes, baked textures (now incl. the 2K face set) and **5** animation clips, all embedded (about 34 MB) |
| `art-work/characters/3d/jules_skateboard.glb` + `jules_skateboard.json` | v3: our own plain board (2.5 k tris, no graphics), placed for `jules_skate_push` (see section 4) |
| `art-work/characters/3d/mara.glb`, `mara_glb_info.json`, `mara_skateboard.glb/.json` | Mara v1 (section 7) |
| `art-work/characters/3d/theo.glb`, `theo_glb_info.json`, `theo_build.blend` | Theo* v1 (section 8, PEYTON TO REVIEW): about 40 MB, 63.4 k tris, 55 bones, 38 blend shapes, 4 clips (idle, idle_relaxed, walk, run) |
| `art-work/characters/3d/jules_build_v3.blend`, `mara_build.blend` | v3 / Mara source scenes (Blender 5.3). Jules v3 steps on top of v2: `gen_hair_textures_v3.py jules`, `s10_anim.py` (v3: foot lock + relaxed idle), `s14_skateboard.py`, `s15_face_texture.py` (run once), `s16_hair_mat_v3.py`, then `s4c_export_v3.py` + `s12_glb_alpha_fix.py` |
| `art-work/characters/3d/jules_glb_info.json` | The blend-shape names per mesh and the triangle counts |
| `art-work/characters/3d/textures/` | The same textures as loose PNGs (in case you want to re-import at other sizes) |
| `art-work/characters/3d/jules_build_v2.blend` | The v2 source scene (Blender 5.3). v1 steps (s2 build, s5 fixes), then v2: `s7_sculpt` + `s7b_lips_pass2` (face), `gen_hair_textures` + `s8_hair` (hair), `s9_clothes` (folds; run once only) + `s9b_shoes`, `s10_anim` (mocap), then `s4b_export_v2` + `s12_glb_alpha_fix` |
| `art-work/characters/renders/JULES_3D_BEFORE_AFTER.png`, `JULES_3D_BEFORE_AFTER_V3.png`, `closeup_face.png`, `jules_walk_cycle.mp4` / `.gif` | v1 vs v2, v2 vs v3 close-up sheet, and the (v2) walk loop |
| `art-work/characters/renders/JULES_3D_TURNAROUND.png`, `JULES_3D_EXPRESSIONS.png`, `hero_golden_hour.png` | Target look (offline Cycles renders) |
| `jules_face.gd` (this folder) | `JulesFace`: drives the expressions, blinks, lip flap and eye gaze across all face meshes |
| `ingame_check/` (this folder) | **v3:** `GODOT_V3_SHEET_JULES.png`, `GODOT_V3_SHEET_MARA.png`, `GODOT_V3_SHEET_THEO.png` (face, smirk, both idles, walk, run, skate push with the board, in Godot 4.7.2), `check_v3.gd` (run with `CHAR=jules`, `CHAR=mara` or `CHAR=theo`), single shots in `shots/`. v2: `GODOT_V2_SHEET.png` (face, smirk, idle, walk, run, skate push in Godot 4.7.2) and `check_v2.gd`. v1: `GODOT_INGAME_FACE.png`: the glb in **Godot 4.7.2 Forward+** (a scratch project at `/workspace/jules-godot-check`, not godot_slice), using the section 2 materials and `JulesFace` (expressions switch, blend shapes measured, eyes aim the right way). Also `check.gd`, the script that did it |

## 1. Import (Godot 4.7)
1. Copy `jules.glb` to `godot_slice/assets/characters/jules/jules.glb`. Godot imports it on the next editor or `--import` run, and writes the embedded textures out next to it as `jules_jules_*.png` (16 files). Tested: 25 meshes, 55 bones, and 38 blend shapes on the 5 face meshes come through.
2. In the Advanced Import Settings (or the `.import` file), set:
   - **Meshes → Ensure Tangents: on** (the normal maps need them).
   - **Meshes → Generate LODs: on** (the default). The body keeps its blend shapes through the LODs.
   - **Skins → Use Named Skins: on** (the default).
   - Animation: **Import: on**, FPS 30. Set **Loop Mode: Linear** on all four clips (the glb does not store looping). Keep **Trimming** off.
   - Textures: set the `*_normal` images to **Normal Map: Enable**. Keep VRAM compression on.
3. **Facing:** the model faces **+Z** (glTF and Godot "model front"). `PersonModel` faces −Z today, so put the glb under a `Node3D` rotated 180° on Y, or flip it in `player.gd`.
4. **Scale:** 1.80 m tall, with the feet at y = 0. It's already in metres, so no scale change is needed.

Node names after import: `Jules_Body`, `Jules_Brow_L`, `Jules_Brow_R`, `Jules_Lashes`, `Jules_Mouth` (teeth and tongue), `Jules_Eye_L/R`,
`Jules_Hair`, `Jules_Cap`, `Jules_CapBrim`, `Jules_CapButton`, `Jules_Hoodie`, `Jules_HoodRoll`, `Jules_TeeCollar`, `Jules_Drawstring_L/R`,
`Jules_Jeans`, `Jules_Shoes`, `Jules_Sole_L/R`, `Jules_Backpack`, `Jules_BackpackPocket`, `Jules_Strap_L/R`, `Jules_ZipPull_Coral`, under `Skeleton3D`.

**Bones** (MakeHuman "game_engine" rig, plus 2 eye bones): `Root, pelvis, spine_01..03, neck_01, head, eye.L, eye.R,
clavicle_l/r, upperarm_l/r, lowerarm_l/r, hand_l/r`, three bones for each finger (`thumb/index/middle/ring/pinky_01..03_l/r`),
`thigh_l/r, calf_l/r, foot_l/r, ball_l/r`. The rest pose is an **A-pose** (arms about 45° down).
These names match the UE4 mannequin style, so CC0 or retargeted mocap clips for that skeleton map almost one to one
(set up a `SkeletonProfileHumanoid` BoneMap in the import dialog).

## 2. Materials in Godot (override the imported ones; they come in as plain StandardMaterial3D)
**Skin (`Jules_Body`)**, StandardMaterial3D:
- albedo `jules_body_albedo.png`; normal `jules_body_normal.png` (strength 1.6 in v2); roughness texture `jules_body_rough.png` (channel: red). The bake puts roughness about 0.36–0.52, shinier on the T-zone.
- `subsurf_scatter_enabled = true`, `subsurf_scatter_skin_mode = true`, `subsurf_scatter_strength = 0.35` (0.25 for distant NPCs).
- `subsurf_scatter_transmittance_enabled = true`, transmittance colour `#C2483A`, depth 0.08, boost 0.1. This makes ears glow red against the sun (golden-hour shots).
- `specular = 0.35` (skin is about 0.028 F0, so lower than the 0.5 default); `metallic = 0`.
- Optional "rim" for a storybook touch: `rim_enabled = true`, rim 0.15, **tint 1.0** (v3.1: tint 0.5 mixes in white-blue and reads as a pink halo on the jaw; 1.0 uses the skin colour itself).
- **Skin goes pink/purple in the game (v3.1 fix, measured in the scratch Godot project with Forward+, your AgX + 17³ grade LUT + sky ambient).** In sun the skin hue is fine (about 21°, same as the albedo). The shift happens in **shade** (under the cap brim, backlit, golden hour): the blue ambient plus the LUT's blue-teal shadow toning push dark brown skin to red-purple (Mara 8°, lips go mauve) and darken it to about 30% brightness. Fix, on **every skin surface** (body and face, all three characters): `emission_enabled = true`, `emission_texture = <same albedo texture>`, `emission = Color(1.0, 0.86, 0.72)`, `emission_energy_multiplier = 0.06`. It is a tiny warm self-fill, so the skin keeps its own hue whatever the ambient colour is. Measured cheek hue in shade, before → after: Jules 16° → 22°, Mara 8° → 18°, Theo 16° → 22° (albedo is about 21°), brightness up about 45%, and sunlit skin barely changes. Do not go above about 0.10 or skin washes out grey. Picture: `SKIN_FIX_COMPARE.png` (left pair shade, right pair sun; current vs +fill). SSS skin mode and the SSS texture made no measurable colour change (and rim off/on made none); keep them for the ear glow.
- Project setting: `rendering/environment/subsurface_scattering/subsurface_scattering_quality = 1` (Low) for laptops, 2 on high.

**Face (v3): the `Jules_Body` mesh now has 2 surfaces.** Surface 0 is the body skin (`Jules_Skin_GLB`, as above).
Surface 1 is the head (`Jules_Face_GLB`) with its own 2K set: `jules_face_albedo.png`, `jules_face_normal.png` (pores,
normal scale 1.5 in the glb), `jules_face_rough.png` (red channel), and `jules_face_sss.png` (white = more redness and scatter:
nose tip, cheeks, ears, lips). Override **both** surfaces (`set_surface_override_material(0, …)` and `(1, …)`), same skin
settings, plus on the face: `subsurf_scatter_strength = 0.5`, `subsurf_scatter_texture = jules_face_sss.png`. The head UVs were
repacked so the face gets about 2.3× more texels across and 1.26× up than in v2.

**Eyes (`Jules_Eye_L/R`)**:
- albedo `jules_eye_albedo.png` (equirect: pupil and iris at the front pole), roughness 0.08.
- `clearcoat_enabled = true` (clearcoat 1, roughness 0.02). This gives a wet look and a sharp catchlight from any light.
- `specular = 0.6`.
- In close-ups, add a tiny "eye light" (OmniLight3D, energy 0.3, range 0.6 m, near the camera, `light_cull_mask` = a "face" layer) so the catchlight always shows. That's a film trick the machinima references use.

**Brows (`Jules_Brow_L/R`)**: albedo `jules_brow_rgba.png`, cull disabled, roughness 0.7. Use `transparency = ALPHA_HASH` only with TAA or FSR 2 on. Without them, hash looks like noise (see `ingame_check/`), so use `ALPHA_SCISSOR` (threshold 0.35) plus `alpha_antialiasing_mode = ALPHA_TO_COVERAGE` instead.

**Lashes (`Jules_Lashes`)**: dark `#1A120E`, `ALPHA_HASH` with albedo alpha about 0.45, cull disabled.

**Mouth**: teeth and tongue albedo, roughness 0.35, specular 0.5. They sit inside the head, so SSAO darkens them, which is correct.

**Clothes**: the baked albedo and normal per item, with roughness 0.85 for the hoodie and jeans and 0.55 for the cap and backpack.
- Turn on `diffuse_mode = DIFFUSE_LAMBERT_WRAP` on the hoodie for a softer knit.
- The coral zip pull `#FF3D6B` uses emission 0.15 so it reads in shade. That's the one accent (ART_DIRECTION §5).

**Hair (`Jules_Hair`)**: albedo near black `#14110F`, roughness 0.85, specular 0.1. In v2 this shell is only the scalp colour under the cards.

**Hair cards (`Jules_HairCards`, v2)**: 841 small curly tufts (1.7 k tris) around and under the cap, sideburns and the nape. Comes in as alpha scissor (glTF MASK, cutoff 0.42), cull disabled. Keep it that way:
- `transparency = ALPHA_SCISSOR`, threshold 0.42, `alpha_antialiasing_mode = ALPHA_TO_COVERAGE` (smooth edges with MSAA 2x; without MSAA it still looks fine).
- roughness 0.75, specular 0.08, no rim. Darker is better than shinier; grey shine is what made hair read as plastic.
- Don't use alpha blend (sorting flicker) and don't use alpha hash without TAA or FSR 2.

**Hair cards v3:** same cards, new texture: `jules_hair_cards_rgba.png` (2048×1024, 4 variants of drawn strands, root at the
bottom), `jules_hair_cards_normal.png`, `jules_hair_cards_flow.png` (strand direction in RG). glTF can't carry anisotropy, so set it
in Godot: `anisotropy_enabled = true`, `anisotropy = 0.6`, `anisotropy_flowmap = jules_hair_cards_flow.png`. Keep alpha scissor 0.42,
roughness 0.7, specular low (0.1). `check_v3.gd` does exactly this.

**Brow strands (`Jules_BrowStrands_L/R`, v2)**: 150 strand cards per brow on top of the old painted brow cards (now at 55 % alpha as a soft base). Alpha scissor, threshold 0.22, cull disabled, roughness 0.7. They follow every face blend shape.

**Skin normal (v2):** the glb now asks for normal scale 2.0 on the skin. In the override material use `normal_scale = 1.6` (pores and forehead lines show in close-ups; push to 2.0 for cutscenes, 1.0 for gameplay distance).

## 3. Driving the face
Add `jules_face.gd` as a child node of the glb instance (or set `model_root`):
```gdscript
var face := JulesFace.new()
face.model_root = $Jules        # the glb instance
add_child(face)
face.set_expression("smirk")    # neutral, smirk, laugh, shock, deadpan, worried (eases in over ~0.2 s)
face.say(line_text)             # rough lip flap from text when a dialogue box opens
face.set_talk_level(peak)       # or, with voiced lines, an AudioEffectSpectrumAnalyzer peak 0..1 per frame
face.look_at_point(other.global_position + Vector3(0, 1.65, 0))
```
- It sets the same-named blend shape on every face mesh (body, both brows, lashes and mouth), so they stay glued together.
- It blinks every 2.5–6 s, half-closes the eyes on a laugh, and clamps the eyes to ±25° yaw and ±15° pitch.
- **Blend shape names** (all meshes with a face):
  - `exp_smirk` (left side only, on purpose), `exp_laugh`, `exp_shock`, `exp_deadpan`, `exp_worried`
  - `blink_L`, `blink_R`
  - visemes `viseme_PP FF TH DD kk CH SS nn RR aa E I O U` (Oculus names; silence = all zero)
  - animator units: `fx_brow_inner_up`, `fx_brow_down_L/R`, `fx_brow_up_L/R`, `fx_eye_wide_L/R`, `fx_squint_L/R`, `fx_jaw_open`, `fx_smile`, `fx_smile_L/R`, `fx_frown`, `fx_pucker`, `fx_press`, `fx_sneer`
- **AnimationPlayer:** in cutscenes you can also key blend shapes directly. The track path is `Jules_Body:blend_shapes/exp_smirk`. Key the same name on the brows, lashes and mouth, or call `face.set_shape()` from a method track.
- **Story beats** (Peyton's darkness guide, ART_DIRECTION §0A): heavy beats use `worried` or `deadpan` plus the heavy-beat light. Jokes use `smirk`, `shock` or `laugh`. The outfit never changes for mood.
- **Mapping to ARKit capture later:** `fx_jaw_open` → jawOpen, `blink_L` → eyeBlinkLeft, `fx_smile_L` → mouthSmileLeft, `fx_brow_inner_up` → browInnerUp, `fx_pucker` → mouthPucker, `fx_sneer` → noseSneer, and so on.

## 4. Body animation (v3: 5 clips in the glb, feet locked)
Retargeted from the **CMU Graphics Lab Motion Capture Database** (cgspeed BVH conversion; "no restrictions on use", logged in LICENSES.md) onto the 55-bone rig by `src/char3d/s10_anim.py`. 30 fps, in place (root motion removed), facing +Z in Godot, feet on y = 0.

| Clip | Length | Source | Notes |
|---|---|---|---|
| `jules_idle` | 4.0 s (120 f) | CMU 137_28 "waiting", 19–23 s | Hands on hips, weight shifts. A bit posey: fine for the hub |
| `jules_idle_relaxed` | 5.0 s (150 f) | CMU 40_10 "wait for bus", 1–6 s | **v3, new.** Hands at the sides, small weight shift, glances down the road. Use this as the default standing idle |
| `jules_walk` | 1.37 s (41 f), one full stride | CMU 82_11 | Loops. One cycle covers about 1.13 m in the source, so the clip matches about **0.85 m/s** (a slow stroll; set `speed_scale` = actual speed / 0.85, and keep it under about 1.6) |
| `jules_run` | 0.8 s (24 f) | CMU 09_01 | Loops. About 2.9 m per cycle, so **3.8 m/s** at speed scale 1 |
| `jules_skate_push` | 1.4 s (42 f) | CMU 134_10 (skateboard set), 0.75–2.15 s | One push. **v3:** the right (board) foot is locked on the deck, the left foot pushes on the ground. Add `jules_skateboard.glb` as a **sibling** of the Jules glb under the same parent node with an identity transform: it is already placed and turned to the travel direction (`travel_dir_world` in the json, Blender coords), deck top at 0.112 m. Move the parent node, not the board. The board doesn't roll or tilt; it's static under the foot |

- Play them with the imported `AnimationPlayer` (`$Jules/AnimationPlayer.play("jules_walk")`), or an `AnimationTree` with a BlendSpace1D idle → walk → run by speed. 0.2 s cross-fades hide the loop seams.
- Fingers are not keyed (they stay in the rest curl). The face is not keyed, so `JulesFace` still owns the blend shapes while clips play.
- **v3 foot lock:** during each ground contact the foot is pinned (two-bone leg IK, the knee stays in its own bend plane, the foot keeps its rotation). In the walk the planted foot now moves at exactly the treadmill speed with constant height, so with root motion matched to 0.85 m/s it won't slide. Idles: feet fully pinned.
- Checked in Godot 4.7.2 (scratch project): all 5 clips import, play and move the bones, and the board lines up (`ingame_check/check_v3.gd`).
- The rest pose is still the A-pose; the clips carry the real arm poses.

## 5. Budgets
| | Jules (hero) | Mid-distance NPC | Far NPC |
|---|---|---|---|
| Triangles | **61.1 k** as imported in v2 (body 15.9 k, hoodie 10.7 k, shoes 9.3 k + soles 2.0 k, jeans 5.3 k, cap 3.9 k, eyes 3.7 k, backpack 1.7 k, hair cards 1.7 k, brow strands 0.6 k). **LOD advice:** LOD1 drop the shoe subdivision (shoes to about 2.4 k) and the brow strands (keep the painted brows); LOD2 drop the hair cards and the mouth interior, freeze blend shapes; Godot's auto mesh LOD does the rest. v1 was **52.9 k** (measured in Godot: body 15.9 k, hoodie 10.7 k, jeans 5.3 k, shoes and soles 5.4 k, cap 4.9 k, eyes 3.7 k, backpack and straps 3.9 k, the rest small). Godot's auto LODs cut it a lot past about 10 m. A cleanup could get it to about 35 k (the brim and cap button are over-dense) | 12–15 k (auto LOD 1) | ≤ 4 k, or keep today's `PersonModel` past 40 m |
| Blend shapes | 38 on the 5 face meshes, about 4.6 MB of morph data | same, but only update within 15 m | none (freeze the face) |
| Textures | body 2K (albedo, normal, roughness), clothes and hair 1K (albedo, normal), eye 1K×512, brows 1K×256, mouth 512 → about 40 MB in VRAM compressed with mips | the same textures shared, mip-limited | — |
| Bones | 55 | 55 | — |
| Cost | Skinning plus blend shapes on the GPU in 4.7; about 0.2 ms on an Iris Xe class laptop for Jules (estimate, not measured) | ≤ 8 on screen | MultiMesh or impostors |

Rule of thumb: full-face NPCs only within about 15 m and at most 6–8 on screen. Freeze blend shapes on anyone past that
(stop calling `JulesFace`'s `_process`: `face.set_process(false)`).

## 6. Honest gap to FF10 or GTA V (v3)
What v3 fixed: a real face texture set with a redness/SSS map, strand detail in the hair texture with flow-map shine, foot slide, a board, an arms-down idle.
Still short:
- **Sculpt:** still a scripted sculpt on a parametric base. Up close it reads "good indie".
- **Face texture:** generated from our procedural skin, not painted or scanned. The 2K set gives more pixels and real redness zones, but there are no freckles, moles or scars. The gain is limited by the MakeHuman head UV shape (≈2.3× across, 1.26× up).
- **Hair:** strand texture and anisotropy help, but it's still procedural cards. At gameplay distance in Godot the strand detail mostly blends away; it shows in close-ups.
- **Brows in Godot** stay faint without TAA (alpha scissor eats the thin strands). With TAA or FSR 2 on, switch the brows to `ALPHA_HASH`.
- **Animation:** feet are fixed, but it's otherwise raw mocap: no finger keys, no hand-cleanup, the board is static (no roll, no tilt, no kick-flip), and there is no transition clip on/off the board.
- Clothes still don't change folds with pose (baked folds).

### v2 gap list (kept for history)
What v2 fixed: hair cards instead of a painted shell, strand brows, a leaner and less generic face, folds, real skate-shoe shape, mocap.
Still short:
- **Sculpt:** the face is better but still a scripted sculpt on a parametric base, not an artist's sculpt. Up close it reads "good indie", not Square Enix.
- **Hair:** procedural cards, one tuft texture, no per-strand shading (no anisotropic highlight). GTA V-level hair needs hand-placed cards and a painted atlas.
- **Skin:** the body shares one 2K atlas, so the face gets few pixels; pores are soft even with the stronger bake. A separate 2K face texture is the next win.
- **Clothes:** folds are baked into normals plus a few mm of real displacement, not cloth-simulated. They don't change with pose.
- **Animation:** raw CMU mocap retargeted by script, with no cleanup pass: small foot slide, fingers unkeyed, the idle is hands-on-hips, and the skate push has no board and some foot slide from the in-place fix.
- No facial capture; expressions are hand-built blend shapes.

### v1 gap list (kept for history)
See ART_DIRECTION §11. In short: it has the *parts* of an FF10 face (real eyes, lids, brows, teeth, acting). It doesn't yet have:
- a skilled sculpt (the face is a parametric base; the lips read too full and the cheekbones are generic)
- hair cards (the hair is a painted shell; this is the weakest part in close-ups)
- mocap or facial capture
- clothing with real folds and topology (the hoodie and jeans are shrink-wrapped shells; the shoes are simple)
- hand-painted skin

The rig is in an A-pose with no animation clips.

## 7. Mara v1 (new): a cafe worker on Cafe Row
**Design status: reviewed by Peyton, Dec 4.** The chapters and the tone guide do not describe her look. I designed a grounded cafe-worker
outfit from ART_DIRECTION §0/§0A (one accent, dark beats change the light not the outfit) and the colours in Gamer Grok's `npc_roster.gd`
entry, then applied Peyton's fixes (hair colour and fringe, quieter jeans, no skateboard in her default, relaxed idle and a near-neutral
resting face until C17 is decided). The game's Mara is her own person — she is not given the book Mara's traits, and her job title is
not locked, so art notes call her a cafe worker, not the owner.
- about 1.66 m, mid-20s, light-medium warm skin, hazel-green eyes, arched brows (not raised further)
- long dark-brown hair pulled back into a messy bun, with muted cherry only at the tips; a muted magenta hair tie is her one accent
- rust henley (3 buttons), sleeves pushed up to mid-forearm; dark olive canvas bib apron with a front pocket, neck strap and a back bow
- dark indigo slim jeans; mauve-grey canvas low-tops with off-white soles

**Files:** `characters/3d/mara.glb` (67.7 k tris after the look pass, 55 bones, 38 blend shapes, walk/run/both idles plus an optional skate clip, about 40 MB), `mara_glb_info.json`,
`mara_skateboard.glb/.json` (optional extra, not her default), `mara_build.blend`; renders in `characters/renders/mara/` (`MARA_3D_TURNAROUND.png`,
`MARA_3D_EXPRESSIONS.png`, `hero_golden_hour.png`, `closeup_face.png`); Godot check `ingame_check/GODOT_V3_SHEET_MARA.png`.

**Using her in Godot:** everything in sections 1–4 applies with `Mara_` / `mara_` in place of `Jules_` / `jules_`:
- node names `Mara_Body` (2 surfaces: skin + face, same as Jules v3), `Mara_Brow_L/R`, `Mara_BrowStrands_L/R`, `Mara_Lashes`, `Mara_Mouth`,
  `Mara_Eye_L/R`, `Mara_Hair` (scalp base), `Mara_HairCards` (709 strips flowing into the bun plus fine hairline hairs, 11.0 k tris), `Mara_HairBun`, `Mara_HairTie`,
  `Mara_Top`, `Mara_Button_1..3`, `Mara_Pants`, `Mara_Apron`, `Mara_ApronPocket`, `Mara_ApronTies`, `Mara_ApronStrap_L/R`,
  `Mara_ApronBow_L/R`, `Mara_ApronTail_L/R`, `Mara_Shoes`, `Mara_Sole_L/R`
- `jules_face.gd` works as is: it finds the face meshes by blend-shape name, not by node name (tested in Godot).
- hair: `mara_hair_cards_flow.png` for the anisotropy flowmap; specular low (0.035 in Blender): her wide strips catch grazing light and go grey if shinier.
- face: `mara_face_sss.png` on surface 1, as for Jules.
- **Do not attach the board or play `mara_skate_push` as her default.** Nothing in the story says she skates (Ski and Jules do). The clip and `mara_skateboard.glb` stay in the art folder as an optional extra (deck top 0.094 m) if someone later decides she skates. Default clips: `mara_idle_relaxed` (use this as the standing idle until C17 is decided), `mara_idle` (hands on hips — optional), `mara_walk`, `mara_run`.
- Height 1.66 m, eyes at about 1.55 m (for camera framing and `look_at_point`).

**Mara-specific gaps:** the apron is skinned (pelvis plus a little of each thigh), not simulated, so on the run and the skate push it
stretches instead of swinging; her face is a softer variant of the same scripted sculpt (her lips still read a bit full and her face
a bit generic); the hair reads as dark brown with cherry only where the light hits; her clips are the same CMU takes as Jules (no
gender-specific mocap, so her walk is his walk scaled down). She has no cafe props yet (cup, cloth, tray).

**Pipeline (re-run order, all in `src/char3d/`):** `gen_textures_mara.py`, `gen_hair_textures_v3.py mara` + `hair_edge_fade.py textures/mara_hair_cards_rgba.png` → `s2m_build_mara.py` →
`runfor.py` with `s5b_shoes`, `s5d_soles`, `s9b_shoes` (low-top heights) → `s7m_sculpt_mara.py` → `s7c_skin_rough_generic.py` →
`runfor.py s7b_lips_pass2.py Mara` → `s7d_mara_lip_colour.py` → `runfor.py s9_clothes.py Mara` (Top/Pants) → `s8m_hair_mara.py` →
`s16_hair_mat_v3.py` → `s7e_mara_colour_tweak.py` → `s10_anim.py` → `s14_skateboard.py` → `s15_face_texture.py` →
`s2m_fix_apron_weights.py` → `s2m_fix_shoulder.py` → `s4c_export_v3.py` (on a copy in `characters/3d/`) → `s12_glb_alpha_fix.py mara.glb`.

## 8. Theo* v1 (new): the landing bard — PEYTON TO REVIEW

**Design status: Graphy 2 proposal, PEYTON TO REVIEW.** Not signed off. The roster and the early chapters describe him as tall, with long dark hair, a tee and shorts, coral shoes, gold as the one accent, mock-epic. I designed a grounded, PG everyday look: no costume by default (an optional cardboard-and-gold laurel can be an event item later). Gold is the one accent — a braided wrist cord and the shoe laces. Nothing else is gold.

- about 1.84 m, early 20s, medium-warm brown skin, dark brown eyes, a firmer jaw and brow
- shoulder-length black hair (game-ready card hair)
- sage-green crew-neck tee (a size too big), khaki shorts to just above the knee, faded-coral canvas low-tops with off-white soles
- braided gold wrist cord on the left wrist; gold laces

**Files:** `characters/3d/theo.glb` (about 40 MB, 63,360 tris, 55 bones, 38 blend shapes, four clips, no skate), `theo_glb_info.json`, `theo_build.blend`; textures in `characters/3d/textures/theo_*.png`; renders in `characters/renders/theo/` (`THEO_3D_TURNAROUND.png` marked PEYTON TO REVIEW, `THEO_3D_EXPRESSIONS.png`, `hero_golden_hour.png`); Godot check `ingame_check/GODOT_V3_SHEET_THEO.png` and shots in `ingame_check/shots/v3_theo_*.png`.

**Using him in Godot:** everything in sections 1–4 applies with `Theo_` / `theo_` in place of `Jules_` / `jules_`:
- node names: `Theo_Body` (2 surfaces: skin + face, same as Jules v3), `Theo_Brow_L/R`, `Theo_BrowStrands_L/R`, `Theo_Lashes`, `Theo_Mouth`, `Theo_Eye_L/R`, `Theo_Hair` (scalp base), `Theo_HairCards` (481 strips, 12.9 k tris), `Theo_Top`, `Theo_Pants`, `Theo_Shoes`, `Theo_Sole_L/R`, `Theo_Laces_*` (rungs, bows, tails), `Theo_WristCord`, `Theo_WristCord2`, `Theo_WristKnot`
- `jules_face.gd` works as is: it finds the face meshes by blend-shape name, not by node name (38 shapes on Body, brows, brow strands, hair cards, lashes and mouth).
- hair: `theo_hair_cards_flow.png` for the anisotropy flow map; roughness 0.80, specular 0.03 (his black cards go plastic if shinier).
- face: `theo_face_sss.png` on surface 1, as for Jules.
- Default clips, 30 fps: `theo_idle` (frames 1–120), `theo_idle_relaxed` (1–150 — use this as the standing idle), `theo_walk` (1–41), `theo_run` (1–24). There is no skate clip and no board.
- Height 1.84 m, eyes at about 1.72 m (for camera framing and `look_at_point`).
- **Mouth shadow:** the `Theo_Mouth` mesh can cast blotches onto the face in Godot, especially on a smirk. `ingame_check/check_v3.gd` already does `mouth.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF` for any `*_Mouth` mesh. Please apply the same one-line fix in the slice. If any dark spots remain, try the same on `Theo_HairCards` and tell me — the cause is not fully closed.

**Long-hair card generator:** `src/char3d/s8t_hair_theo.py`. The `PARAMS` block at the top is the knob set (root spacing 11.2 mm, 9 face-framing strands per side, back tip height −0.175 to −0.075 m from the neck base, volume, width, K=15 points per card, step 12.5 mm, centre part). Each card is a drape path with BVH push-out from the body + tee + scalp, then a skin-weight ramp `head → neck_01 → spine_03` and a shape-key falloff (plus a tiny epsilon so empty keys do not collapse to a sparse accessor). Reuse it for later long-haired characters by changing `PARAMS` and the colour style in `gen_hair_textures_v3.py`.

**Pipeline (re-run order):** `src/char3d/build_theo.sh`. It runs textures (`gen_textures_theo.py`, `gen_hair_textures_v3.py theo` + `hair_edge_fade.py`) → `s2t_build_theo.py` → shoes/soles (`runfor.py` on `s5b_shoes`, `s5d_soles`, `s9b_shoes` with low-top collar heights) → `s7t_sculpt_theo.py` → `s7c_skin_rough_theo.py` → `s9t_folds_theo.py` → `s9t_laces_theo.py` → `s8t_hair_theo.py` → `s16_hair_mat_v3.py` → `s10_anim.py` (idle, idle_relaxed, walk, run) → `s15_face_texture.py` → export on a throwaway copy of the blend (`s4c_export_v3.py`) → `s12_glb_alpha_fix.py`. Offline renders: `src/char3d/render_theo.sh`.

**Theo-specific gaps:**
- The look is a Graphy 2 proposal, waiting on Peyton.
- The face is still in the Jules/Mara MakeHuman-base family; he reads as a cousin, not a different person.
- In Godot the skin reads lighter and pinker than the Blender render, same as Mara.
- The tee hem is tucked just under the shorts waist so it does not show through the crotch opening; the shorts waist was lifted all the way around so the two meet in the A-pose (front and back). In the Godot walk and run the hem can look a little jagged, and a bit of the sage tee can poke through the khaki at the hip.
- The hair is clean game-ready card hair with a glossy-black look. The crown can still read a bit like a cap or a knit in some lights.
- The clips are the same CMU takes as Jules and Mara, retargeted (no character-specific mocap).
- The glb is about 40 MB.
- Nothing was copied into `godot_slice`.


## 9. Dec 5 fixes (Graphy 2)
- **`theo.glb` eyes and brows now carry their textures** (Theo_Eye idx 8, Theo_Brows, Theo_BrowStrands bound; 42.8 MB). Cause: the last export ran from a blend copy outside `characters/3d/`, where the `//textures/...` paths broke and Blender wrote 4×4 white placeholders. `jules.glb` and `mara.glb` were never affected (textures bound, rechecked in Godot Forward+). The export script now makes the paths absolute and aborts if any image is missing. **You can drop the `_ext_tex` stopgap in `hero_model.gd`.**
- **Pink/purple skin:** see §2, "Skin goes pink/purple in the game". One material change on every skin surface (warm 0.06 self-fill, rim tint 1.0).
- **Theo's face** was pushed within the caricature budget (ART_DIRECTION §16.5): longer lower face (+7 mm chin), cheeks narrowed 5 %, a longer slightly aquiline nose (tip +2.8 mm down) as his one readable feature, a deeper-set brow (+2 mm). Hands and feet unchanged. Same rig, same 38 shapes (rechecked, smirk and the other expressions play). Re-import `theo.glb`.
- **Note on my earlier Godot checks:** the scratch project had silently fallen back to the Compatibility renderer under `xvfb-run`. All checks since this batch use `--rendering-driver vulkan --rendering-method forward_plus` (llvmpipe). If you run `check_v3.gd` yourself, pass the same flags or SSS/SSAO are not active.
- **Smirk blotches:** under Forward+ with the fixed glb I could not reproduce the black blotches on the smirk (Theo, Jules or Mara). I have not proven the cause; the `_Mouth` shadow-off line stays in `check_v3.gd`.

## 9b. Dec 5, second batch: town-shot fixes (Graphy 2)
- **Moiré / diagonal stripes on the cap and hoodie is not the textures.** I measured the cloth normal maps (very weak, std 0.015) and switched off normals, SSAO and SSIL one at a time: nothing changed. The pattern lives only in shadowed areas, disappears with shadows off or `light_angular_distance = 0`, and gets worse at `SOFT_VERY_LOW`. It is the soft-shadow dither of the sun. Evidence: `SHADOW_PATTERN_TEST.png` (none / no angular / normal bias / blur / combined). **Engine side (Gamer Grok):** `sun.light_angular_distance = 0.0` on the character-facing sun (or ≤ 0.1), `sun.shadow_normal_bias` about 2.0, and `RenderingServer.directional_soft_shadow_filter_set_quality(SHADOW_QUALITY_SOFT_HIGH)` (or higher). If you need the soft sun penumbra, keep it low and rely on HIGH quality.
- **Lash rings at distance:** the lash mesh was a 40–50 % opaque dark sheet that read as a ring around each eye. It is now alpha 0.22 in all three glbs (done in `s12_glb_alpha_fix.py`, so any re-export keeps it). Close-ups still show a soft liner.
- **Pale brows (Theo, Mara):** two causes. The soft base card was only 55 % opaque (now 0.85, in `s12`). And the thin painted strokes averaged out in the mip chain. New `src/char3d/brow_fill.py` adds a soft dark body under the strokes (run it after `gen_textures_<name>.py`); Theo's alpha boost is 2.4, Mara's 1.6. Jules's brows are unchanged apart from the 0.85 base. Re-import `theo.glb`, `mara.glb`, `jules.glb`.
- **Mara's ragged fringe:** the front pieces now start 14 mm up inside the hair, are 14–40 mm long, tapered to a point, and the scalp strips at the hairline taper to 22 % (they ended in blunt teeth). The loose triangles on the forehead are gone. `mara.glb` re-exported (backup of the old blend: `characters/3d/backups/mara_build_backup_before_fringe_dec5.blend`). Not perfect: the hairline is still card-hair, not strand-hair.
- **Caps stack no longer reads as a burger:** no dark sweat bands, calmer mixed colours (navy on top, then slate, sage, grey, mustard at the bottom), more yaw spread and a slight tilt per cap. It now reads as a heap of caps. `props/hobby/work_caps_stack.glb`.

## 10. Event outfits for Jules (#19, new) — `characters/3d/costumes/`
Three costume-only outfits for special events: **Zeus on a budget** (bedsheet toga with a diagonal drape, curtain-tie belt, laurel wreath, cotton-ball beard, cardboard bolt with gold foil), **foam knight** (foam cuirass with duct-tape bands and a coral tabard stripe, pauldrons, coral cape, bucket helm with an eye slit and a flip-up face plate, pink plume, foam sword, cardboard shield) and **sci-fi suit** (navy suit with white shoulder pads, belt, collar ring, boot cuffs and glove cuffs, a helmet with a flipped-up blue visor, glowing coral and gold seams). PG, no skin shown beyond arms and face. Preview: `characters/renders/JULES_EVENT_OUTFITS_3D.png` (Godot 4.7.2 Forward+; idle-relaxed, walk and a face close-up per outfit).
- **Files:** `jules_zeus.glb` (1.2 MB, 31 k tris), `jules_knight.glb` (1.7 MB, 18 k), `jules_scifi.glb` (0.8 MB, 23 k), each with a `.json` next to it, plus `jules_costume.gd`.
- **How it works:** each glb carries the same 55-bone armature as `jules.glb` plus the costume meshes skinned to it (no body, no animations). `JulesCostume.apply(jules_root, "res://costumes/jules_knight.glb")` hides the default clothes listed in the json (`hide_on_jules`: hoodie, hood roll, drawstrings, backpack, straps, cap, and for the knight and sci-fi suit also his hair; sci-fi also hides the jeans because it brings its own pants) and moves the costume meshes onto Jules's `Skeleton3D`. `JulesCostume.clear(jules_root)` puts everything back. Tested in Godot with idle, idle_relaxed and walk: the pieces follow the body, no tearing.
- **Knight visor:** `JulesCostume.set_visor_up(jules_root, true)` hides `Knight_Visor`, so his face shows under the bucket (good for dialogue). With the visor down only his eyes show through the slit.
- **Zeus and the knight keep his jeans and sneakers** (as in the 2D sheet); the sci-fi suit swaps them for navy pants and adds boot cuffs.
- **Glow:** the seams and the badge are emissive (coral `#FF3D6B`, gold `#FFC933`, strength 3.5 / 2.5). They look right with glow on; without it they are thin pink and yellow lines.
- **The visor** (`SciFi_VisorUp`) uses alpha blend; if it shows sorting problems, set `transparency` to alpha-hash.
- **Rebuild:** `src/char3d/s17_textures.py` → copy `jules_build_v3.blend` to `characters/3d/outfits_tmp.blend` → `blender -b outfits_tmp.blend --python src/char3d/s17_outfits.py -- zeus|knight|scifi` (no args = all three). Library: `s17_lib.py`. All shapes are procedural and all textures are generated; no third-party assets.
- **Honest gaps:** (1) **Jules's body mesh has no upper arms or torso** (they were cut away under the hoodie), so every outfit has to carry sleeves that reach past the elbow; that is why Zeus and the knight wear a slate or grey ¾-sleeve tee. Bare arms to the shoulder would need a body rebuild. (2) Fingers do not curl around the bolt or the sword; they are rigid-parented to the hand and look held in the idle poses, but a clenched fist would need a grip pose. (3) No raised-arm "Zeus pose" clip yet; he holds the bolt at his side. (4) The cape, toga hem and plume are rigid-skinned with no cloth sim; the cape can clip his legs in a run. (5) Cotton-ball beard is static on the head bone, so it does not follow a wide-open jaw. (6) Knight and Zeus fabric edges look a little ragged in the shadow (the sun soft-shadow issue above, not the meshes). (7) Mara and Theo have no outfits; the costumes fit Jules only. (8) Shield and sword are part of the costume; if you want them as separate pickups, say so and I will split them.

## 11. Movement and animation clips (Dec 5, 2026, ~12:05 PM PT)

New clips are baked into all three glbs. The meshes are unchanged:
- Jules: 61,066 tris, 24 clips.
- Mara: 67,770 tris, 22 clips.
- Theo: 63,360 tris, 21 clips.

The clips:
- **Loops:** walk_brisk, jog, sprint.
- **Root motion on the Root bone:** walk_start, walk_stop, run_stop, turn_l90, turn_r90, pivot_180, vault.
- **In place:** jump (no pelvis rise), fidget_yawn, laugh, talk_explain, talk_angry.
- **Fists:** grip_r and grip_l.
- **Jules only:** zeus_raise and zeus_hold.

The full spec, measured clip speeds and engine proposal are in `../movement_animation/MOVEMENT_ANIMATION_PROPOSAL.md`, with `clip_speeds.json` beside it. **Every one-shot needs `loop_mode = LOOP_NONE`.** `hero_model.gd` currently forces LOOP_LINEAR on everything except skate_push.

Pipeline: `src/char3d/s19_anim_extra.py` (+ `s19_pose_clips.py`), then `src/char3d/_move/export_all.sh`. Back up first; the old blends and glbs are in `characters/3d/backups/before_moveanim_dec5/`.
