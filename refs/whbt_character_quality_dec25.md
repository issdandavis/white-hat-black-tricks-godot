# WHBT Jules/Mara character quality: findings (Fri Dec 25, 2026, ~5:30 PM PT, UTC-8)

Read-only pass. Godot was not run; nothing in the repo was changed.
Tags: [SEEN] = checked by looking at images. [FILE] = read or measured from files. [INFERRED] = conclusion not directly tested.

## Read this first
- The two baseline renders are NOT Godot. They are Blender 5.3 Cycles (AgX, 48 samples), from art-work/cover_art_dec25/scripts/baseline.py [FILE]. No Godot setting affects them.
- Their source, models/{jules,mara}_src_v11fix.glb, is the hand-sculpt work-in-progress export (same md5 as jules-mara-hands-sculpt/godot_v11/assets_v11fix/), not the game's GLBs [FILE]. It has no roughness maps (flat 0.56 face / 0.60 body) and face normal strength 0.28. The game GLBs have roughness maps and normal strength 1.5/2.0 [FILE].
- A Dec 16 "Pass 5" face/hair rework already exists and was never applied to godot_slice [FILE]: studio/handoff/gamer-grok/skin_mesh_movement_fix/pass5_jules_mara/ (no jagged cards, painted brows and hairline, hero_skin.gd, hero_eye.gdshader, hero_hair_p5.gdshader). graphics_prep/note.md says passes 1-5 are all unapplied, and not to apply 4 or 5 until Issac picks. Its renders look cleaner but still well short of photoreal [SEEN].
- Verdict: mostly assets (model, textures, hair, costume). Render settings are a small part.
- The photoreal reference is reachable only as a cover render built on much better assets. The current assets in real-time Godot will not reach it [INFERRED].

## Graphy's description, checked [SEEN]
Confirmed: chip-like hair cards and faceted bun on Mara, smooth plastic skin, weak eyes, Jules's cap reads as a pith helmet (flat wide pale brim sticking out both sides, floating button, smooth dome with no panels).
Also visible: very high bare forehead and no fringe on Mara; angular "frowning" brows on both; jagged zigzag edge on cap and scalp shell (side diagnostics); wrong clothes (grey hoodie; orange top + apron, versus denim and leather jackets); Mara's eyes green, reference brown; magenta hair tie; Jules's skin and hair differ from the reference (model is built with short coily hair, s2_build.py / s8_hair.py). Confirm with Issac which look is canon before changing it.
"Jagged hair cards" applies mainly to Mara head-on; on Jules the jaggedness is mostly the shell/cap edge.

## Model quality (largest cause)
- Head is a stock MakeHuman hm08 base with light target tweaks (art-work/src/char3d/s2_build.py); face surface is 8,088 tris with no subdivision or sculpted detail [FILE]. Generic likeness, faceted silhouette [SEEN].
- Hair shell, cap crown (and clothes) are cut from the body surface and pushed out (s2_build.py shell()), hence zigzag edges and no real cap structure [FILE+SEEN].
- Cap brim: half-width 0.102 m against a 0.083 m crown, a flat semicircle with no UVs; button placed above the crown and floats [FILE+SEEN].
- Fix: for the cover, make a hero version: sculpt the head toward the reference (multires or subdiv level 2, bake normals for the game copy); model a real 6-panel cap with a curved bill no wider than the crown, seated button, UVs; model the jackets and hoodie. Keep the 55-bone rig and shape keys on the game copy.

## Hair
- Cards are single flat quads (Jules 1,682 tris, Mara 12,662 tris) in rows, which cannot bend; they read as shingles [FILE+SEEN]. Alpha cutoff 0.42 leaves about 32% (Jules) / 51% (Mara) of card texture area solid [FILE].
- No fringe, temple strands or flyaways; bun is a lumpy low-poly blob [SEEN].
- Fix, cover: Blender hair curves (guides + children) with Principled Hair BSDF: fringe, loose bun, wisps, stubble.
- Fix, game: layered multi-segment cards (4-8 segments) following curved guides over a painted scalp, strand-clump atlas with root-to-tip alpha; or start from Pass 5. In hero_model.gd, try TRANSPARENCY_ALPHA_HASH (Godot docs: suited to realistic hair) with TAA, or alpha antialiasing with MSAA 2x+. Existing anisotropy 0.6 + flow map is reasonable [FILE].

## Materials and skin
- Face albedo is uniform mottled noise: no pores, freckles, stubble, lip lines, under-eye variation or brows [SEEN]. Std. dev. about 6-9 of 255 [FILE].
- Face normal map is essentially flat (std. dev. 2.8 of 255), so the pore/wrinkle bump in mats.py skin() did not survive the bake in any useful amount [FILE; bake cause INFERRED].
- Game roughness is nearly uniform, 0.49-0.55 across the face [FILE].
- Cover renders have NO subsurface scattering: imported materials show Subsurface Weight 0.0 (work/inspect_*.txt) [FILE]. Blender's glTF export list has no subsurface extension, so mats.py's SSS is lost on export.
- Fix, cover: after import, rebuild skin in Blender: SSS random walk (weight 1, scale about 0.005), 4K albedo, tiling pore normal + baked wrinkle normal, roughness map (T-zone glossier, cheeks/jaw rougher), stubble and freckles.
- issac_cover_rig_dec25.py defines make_skin_mat / make_hair_mat / make_cornea_mat and calls them but never assigns them to any object, so running it changes no character material [FILE]. Assign to Face/Skin slots and keep the albedo texture (it currently sets a flat base colour).
- Cap brim and button render pale because material "Jules_Cap" carries glTF sheen 0.6, which Blender imports as a light grazing sheen; the crown (Jules_Cap_GLB, no sheen) stays navy [FILE+SEEN; link INFERRED]. Set sheen weight 0 or tint it dark. The Godot renders show a navy brim.
- Fix, game (godot_slice/scripts/hero_model.gd _materials): A/B without the skin emission self-fill (0.06, albedo as emission) and rim 0.15, both flatten form; normal_scale is forced to 1.0, overriding the GLB's 1.5/2.0 (matters once a real normal map exists). SSS 0.35 body / 0.5 face with mask is already on at High.
- Project SSS settings are at defaults (quality 1, scale 0.05, depth_scale 0.01) [FILE: not set in project.godot]; tune subsurface_scattering_scale and quality 2 for close-ups; consider transmittance/backlight for ears.

## Eyes
- Plain UV-sphere eyeballs with a code-painted iris (gen_textures.py, mats.make_eye_texture) [FILE]; separate cornea meshes are not in either exported GLB (no "Cornea" node) [FILE].
- Lashes alpha is 0.22, nearly invisible [FILE+SEEN]. Heavy flat lids, no wet line or tear duct, no socket shading on the eyeball, saturated orange/green iris [SEEN].
- Fix: layered eye (recessed iris + bulged cornea with IOR 1.376), limbal ring, off-white sclera with lid shadow, tear-line strip, opaque lash cards or curves, brown iris per reference. Pass 5's hero_eye.gdshader already has a lid_shadow uniform. In game keep clearcoat/low roughness and add a catchlight source or ReflectionProbe (sky radiance is only 64, day_night.gd) [FILE].

## Lighting
- Baseline: 3 area lights on a flat blue-grey world, no background, no depth of field [FILE+SEEN]. Reference: warm side key, cool rim, night harbor bokeh, shallow focus [SEEN].
- Fix, cover: night HDRI or harbor backplate; large warm key at about 45 degrees, weak cool fill, strong cool/sodium rim; 85 mm at f/2.0-2.8; aim lights with constraints rather than hand-typed rotations; two-shot framing, 3:4.
- Game: only sun/moon, street lamps and interior lights; no character-only lights [FILE]. Existing night close-ups crush eye sockets and put hard blotchy shadows on the face [SEEN]. Add a small dialogue/photo-mode key+fill+rim on a character-only light layer, larger light size for soft shadows, DOF via CameraAttributesPractical (photo_mode.gd already creates one).

## Render settings (Godot; affects the game only)
Already on: Forward+, AgX (exposure 1.05, white 8, contrast 1.15), SSAO, SSIL, SDFGI (3 cascades), SSR, volumetric fog, glow, 4096 shadows, TAA at High, FSR at 100%, mipmapped compressed textures with normal-map flag, generated LODs [FILE: day_night.gd, project.godot, .import].
- day_night.gd set_quality() sets MSAA disabled at every tier, overriding project.godot msaa_3d=1. Re-enable 2x/4x at High or in photo/dialogue mode, needed for alpha-to-coverage.
- Saturation 1.12 plus the grade LUT on top of AgX likely pushes skin orange [INFERRED]; A/B in close-ups.
- Anisotropic filtering is at the default 4x; raising it is minor.
- SDFGI does little for moving characters' form compared with character lights [INFERRED].
- On a llvmpipe/lavapipe box, day_night.gd turns off SDFGI, SSIL, SSR and volumetric fog, so box screenshots do not match Issac's GPU [FILE].

## Priority
Cover image (closest to the reference):
1. Hero head likeness + resolution.
2. Strand hair (Mara fringe/bun, Jules hair and stubble).
3. Skin: real textures + SSS (reassign materials after import).
4. Wardrobe and proper cap.
5. Eyes, lashes, brows.
6. Night-harbor lighting, backplate, DOF.
Quick wins, under the current models: restore SSS, fix brim sheen, add rim/night lighting and backplate. These will improve mood but not likeness.

In-game:
1. Issac picks a face pass; Pass 5 is the ready candidate to build on.
2. New hair cards/scalp.
3. Skin normal + roughness + albedo detail.
4. Cap/brim rebuild and eye upgrade.
5. Character lights for close-ups.
6. MSAA/alpha, saturation, SSS tuning.

## Sources
- Godot StandardMaterial3D (alpha scissor/hash, alpha antialiasing, SSS, anisotropy): https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html
- Godot 3D antialiasing (MSAA, TAA, alpha to coverage): https://docs.godotengine.org/en/stable/tutorials/3d/3d_antialiasing.html
- Godot ProjectSettings (SSS and anisotropic defaults): https://docs.godotengine.org/en/stable/classes/class_projectsettings.html
- Blender glTF export materials/extensions: https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html

Note: Graphy appears to be actively adding scripts in cover_art_dec25/scripts (hair_build.py, mara_hair.py); findings reflect the baseline state.
