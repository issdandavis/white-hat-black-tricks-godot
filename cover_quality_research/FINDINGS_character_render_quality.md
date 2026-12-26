# WHBT character render quality: research findings (Dec 25, 2026)

Research only. No game files were changed. Godot was not run.

## What produced the baselines
- `scripts/baseline.py` renders in **Blender 5.3 Cycles** (48 samples, denoise, 700x800, AgX), not in Godot. `work/baseline_mara.log` says "Saved: renders/baseline_mara_face.png".
- Inputs: `models/jules_src_v11fix.glb` and `models/mara_src_v11fix.glb`. These are **not** the shipped models. md5 differs from `godot_slice/assets/characters/{jules/jules.glb, mara/mara.glb}`, and the files are larger (50.8/54.9 MB vs 35.9/39.1 MB).
- Baseline lighting: warm key area 120, cool fill 30, warm rim 150, and a world background of (0.35, 0.40, 0.50) at strength 0.6. That world is the plain gray-blue backdrop. There is no eye catchlight and no depth of field.
- `scripts/issac_cover_rig_dec25.py` is a newer Blender cover rig: Cycles, AgX Punchy, dark world (0.04, 0.06, 0.10) at 0.25, warm key, cool fill, cool rim spot, an eye-catch area light with visible_diffuse off, 85 mm at f/2.8, plus SSS skin, Principled Hair and cornea materials. It creates those materials but never assigns them to the characters.

## Asset causes
### Hair
- Hair is alpha **cards** over a solid shell.
  - Jules: `Jules_Hair` shell is 538 verts / 880 tris. `Jules_HairCards` is 1,682 tris in 1,040 islands, median 2 tris each, about 1 cm, flat-shaded.
  - Mara: `Mara_Hair` shell is 1,188 tris. `Mara_HairBun` is a solid 491 verts / 840 tris with an untextured material (base colour 0.032, 0.010, 0.009). `Mara_HairCards` is 11,230 tris in 739 islands, median 16 tris, strips about 7.7 cm long.
- Card materials use glTF `alphaMode: MASK`, cutoff 0.42, roughness 0.72, and no anisotropy. glTF cannot carry anisotropy.
- The card alpha is soft: 80% of Mara's card texels and 47% of Jules's are partly transparent. A 0.42 cutoff turns those soft strand edges into hard, jagged edges. That matches the shard look on Mara's hair and bun.
- Mara's cover GLB has no hair-card normal map. The shipped Mara folder has `mara_hair_cards_normal.png`, but it is not wired into the shipped GLB either.
- Mara's bun is a solid low-poly mesh. Its facets show wherever the cards do not cover it.

### Skin
- Face: 8,088 tris per character, smooth-shaded. Density is not the main problem.
- Cover face material: roughness is a constant 0.56, and there is no roughness texture. The shipped GLB has `face_rough`.
- Face normal maps are almost flat. The x/y channels have std about 2.9, and the 1st to 99th percentile is 120 to 135. The cover GLB sets normal scale to **0.28** (skin 0.20). The shipped GLB sets face normal scale to 1.5 and skin to 2.0.
- Face albedo is soft, blotchy colour with no pores or freckles.
- Subsurface weight is 0 in the imported cover materials. glTF has no SSS, so the Blender baseline skin is plain diffuse. That is the plastic look.

### Eyes and brows
- Each eye is one sphere, 1,023 verts / 1,840 tris, radius about 16 mm, with no separate cornea mesh. There is no iris depth or parallax.
- The eye texture is 1024x512. The iris is a strip about 40 px tall at the top, mapped to one pole. It has fibre detail but low resolution.
- Eye material: roughness 0.12 in the cover GLB (0.08 shipped), clearcoat 1.0. The baseline crops show no catchlight, because the rig has no small bright source for the eye to reflect.
- Brows: `*_Brow_L/R` are 144-tri cards with BLEND alpha 0.85, plus brow-strand cards. In the baseline they read as drawn-on brows.

### Cap (Jules)
- The crown uses `jules_cap_albedo`, which is dark navy. The brim (`Jules_CapBrim`, 2,784 tris, no UVs) and the button use the flat navy material `Jules_Cap`.
- In the render the brim is near white (about 212, 209, 209), while the crown is blue-gray (about 60 to 100). The cause of the pale brim was not verified.

## Engine and render causes
- The baselines are Blender Cycles, so Godot's renderer settings did not produce them. They still matter for how the characters look in game.
- `godot_slice/project.godot`: `renderer/rendering_method="forward_plus"`, `anti_aliasing/quality/msaa_3d=1` (2x), `screen_space_aa=1` (FXAA), directional shadow size 4096, soft shadow filter quality 3.
- `scripts/day_night.gd` overrides the viewport at runtime:
  - `msaa_3d = DISABLED`
  - TAA only on High on a real GPU
  - FXAA on Medium
  - AgX tonemap, exposure 1.05, agx_contrast 1.15 (plus 0.08 at night)
  - glow, SSAO, SSIL, SDFGI and SSR, with the last three only on full High
- With MSAA off, alpha-to-coverage cannot soften scissor edges on hair cards. `hero_model.gd` does not set `alpha_antialiasing_mode`.
- `scripts/hero_model.gd` `_materials()` already sets up, in game:
  - skin SSS in skin mode, strength 0.35, or 0.5 on the face with `face_sss.png`. High quality only; lower tiers use Lambert wrap.
  - a warm emission fill of 0.06
  - rim 0.15
  - eyes with clearcoat 1.0 and roughness 0.02
  - hair cards with alpha scissor 0.42, roughness 0.7, specular 0.1, and anisotropy 0.6 with the flow map
- The SSS maps are sparse: only about 3.5% of texels are above 0.05.
- The shipped GLBs do not embed `face_sss` or the flow maps. Those are loaded from sidecar PNGs by `hero_model.gd`.

## Fixes, ranked by impact
1. **Hair (asset).** For the cover still, use Blender hair curves with Principled Hair, plus flyaways, and hide the cards. Graphy 2 is already testing this in `scripts/mara_hair.py`. For the game, rebuild the cards as finer strand cards with a strand alpha and a matching normal map, and cover the bun with cards. Use hair alpha hashed or dithered with TAA, or alpha-to-coverage with MSAA. Keep anisotropy with the flow map.
2. **Skin (asset plus material).**
   - Add pores and freckles to the face albedo, and a real pore or micro normal.
   - Restore the face normal scale to about 1.0 to 1.5.
   - Add a roughness map with variation (T-zone shinier).
   - Turn on SSS: Cycles Random Walk for the cover, and Godot `subsurf_scatter_skin_mode` in game.
3. **Lighting and background (render).** Replace the gray studio world with a dark cool night world and a harbor backdrop or HDRI. Use a warm key, a cool fill, and a warm or cool rim to catch the hair. Use 85 mm with shallow depth of field. Use AgX, optionally Punchy.
4. **Eyes (asset plus light).**
   - Add a cornea shell, or a parallax iris offset in a shader.
   - Use a higher-resolution iris.
   - Darken the limbal ring and add a wet tear line.
   - Add a small catchlight source. The cover rig already defines `Cover_EyeCatch`.
   - Lower the eye roughness.
5. **Anti-aliasing (render).** Render the cover still at a higher sample count or resolution. In game, keep TAA on, or MSAA 2x/4x with alpha-to-coverage for hair cards.
6. **Tonemap (render).** AgX is already used in both the baseline and the game. Tune exposure and contrast for night rather than switching tonemappers.
7. **Cap and cloth (asset).** Give the brim UVs and the cap texture, add fabric weave normals, and check why the brim renders pale.

Licenses: build new hair, skin and eye textures in-house, or use CC0, MIT, BSD, Apache-2.0 or CC-BY sources, and log them in `art-work/LICENSES.md`. Blender is GPL, and its output renders are not restricted.

## Not verified
- No Godot render of these characters was made, so the in-game look was not compared.
- Why Jules's brim renders pale.
- Whether the eye pole that carries the iris strip faces forward. The baseline does show irises.
- Exact card coverage of Mara's bun.
- Graphy 2 was still adding files to `work/` during this research.
