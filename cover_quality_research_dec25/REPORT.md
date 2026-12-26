WHBT character quality: research findings (Dec 25, 2026, PT)

MAIN POINT
The two "baseline" renders never went through Godot. scripts/baseline.py renders the GLB in Blender Cycles (48 samples, AgX, own 3 area lights). No Godot setting can change them; what they show is the models and materials. An existing Godot Forward+ test render (other-agents-work/jules-mara-hands-sculpt/godot_v11_sub/renders/face_*.png, Dec 21, v11 assets, plain test scene) shows the same problems.
They also use cover_art_dec25/models/*_src_v11fix.glb (same bytes as godot_v11/assets_v11fix), NOT the shipped godot_slice GLBs. The v11fix files have no skin roughness maps (flat value; Mara face 0.56); the shipped ones do.

WHAT IS VISIBLE
Reference: photographic night-harbor portrait. Structured 6-panel dark cap with curved bill; messy side hair; stubble; Mara with loose bun, wispy bangs and stray strands, freckles, brown eyes; visible pores and skin variation; wet-looking eyes with catchlights; dark denim/leather jackets over hoodies; warm key on navy night.
Jules render: smooth dome + wide flat pale brim + button floating above it; almost no hair from the front; uniform smooth skin; heavy-lidded small eyes; flat brow cards; grey hoodie with a jagged collar edge.
Mara render: hair is a cap of flat angular flakes with a hard straight hairline, no bangs; lumpy bun; uniform smooth skin; green eyes; dotted/flat brows; orange top and apron (different outfit from the reference).

ASSET CAUSES (verified unless marked)
1. Skin detail is nearly absent. Shipped face normal maps (2048) tilt only 2.2 deg on average (99th percentile 5 deg). Roughness is nearly constant: 0.49 to 0.55 (5th to 95th percentile). Albedo is soft mottling.
2. Head mesh is modest: face surface 8,088 tris plus about 800 skin tris near the head. Smooth, generic forms (that the forms rather than the count are the bigger problem is my judgement).
3. Jules hair cards: 841 cards of 2 triangles each (1,682 tris), flat quads, over a painted scalp mesh (880 tris). The top ~75% of each card's alpha is empty.
4. Mara hair: 716 cards, 11,230 tris, scalp 1,188, bun 840 tris with an untextured flat material (Mara_Hair). Why the cards read as solid flakes is inferred (dense, mostly solid lower cards, hard cutout).
5. Eyes: two 1,840-tri spheres with a 1024x512 painted texture. No cornea bulge, iris depth, occlusion or tear-line geometry seen in the mesh list. Lashes are a flat colour at alpha 0.22.
6. Brows: 144-tri strip plus 300-tri strand cards per side.
7. Baseline renders do not reset the pose (idle animation active), which may add to the half-closed look (inferred).

PITH HELMET (verified)
a) Shape: Jules_CapBrim is a separate flat thin crescent, 20.4 cm wide and 8 cm deep, wider than the 16.6 cm crown (Jules_Cap, a smooth dome with ragged lower edge). From the front it reads as an all-round rim. Jules_CapButton floats at least 3 mm above the crown.
b) Pale colour: the flat material Jules_Cap is dark navy but carries KHR_materials_sheen colour 0.6 grey. Blender turns this into strong sheen, which goes white at grazing angles (the brim is seen nearly edge-on). I re-rendered with sheen = 0: brim and button turn navy, shape unchanged. Same sheen is on Jules_Hoodie, Jules_Tee, Jules_Backpack (white drawstrings are likely the same, inferred).
Godot's standard material has no sheen, and the Godot renders show a navy cap, so in game only the shape problem shows.
Fix: model a real cap (curved bill no wider than the crown, seams, seated button, one fabric material) and set sheen to 0 for the Blender renders.

ENGINE / MATERIAL CAUSES
A. Face subsurface is effectively off. hero_model.gd sets subsurf_scatter_texture = <hero>_face_sss.png (strength 0.5). Godot multiplies strength by that map's red channel, and the map is pure black on 90-91% of the face (mean 0.017 of 1). Only ears/nose/lip spots get it.
B. No character lighting. day_night.gd lights people with the sun, sky ambient and unshadowed street-lamp spots. No key/rim/eye light, no ReflectionProbe, so eye clearcoat only reflects the sky (dull at night: inferred).
C. No portrait camera: gameplay FOV 62, no depth of field.
D. Hair/brows use alpha scissor (cards 0.42, brows 0.35, strands 0.22), giving hard edges and speckled brows.
E. project.godot's msaa_3d=1 and screen_space_aa=1 are overridden at runtime by day_night.gd set_quality(): MSAA off; TAA on High, FXAA on Medium. Editing project.godot will not change AA in game.
F. High preset (default on a real GPU) already has AgX, SSAO, SSIL, SDFGI, SSR, volumetric fog, glow, 4096 shadows with 4 splits. Missing GI/tonemap/shadows is not why faces look low quality.
Import settings are not the bottleneck: face textures are VRAM compressed with high_quality=true and mipmaps, no size limit; LOD generation on (close-up uses full detail: inferred).
Note: shipped face/skin roughness textures have blue (metallic) = 255; hero_model.gd forces metallic 0 on the body so it is fine in game, but any new import path must do the same.

RANKED CHANGES (GTX 1660 Ti costs are my estimates, nothing measured on that GPU)
1. ASSET: new heads for both (better forms, roughly 20-40k tris, baked pore/form normal, roughness variation, stubble/freckles/lip detail). Cost: negligible frame time for two heroes; some VRAM.
2. ASSET: new hair grooms (layered cards with real strand alpha, bangs/flyaways, roughly 15-30k tris each). About 0.5-2 ms in close-up from overdraw.
3. MATERIAL, quick, do first: repaint/replace face_sss so most skin is about 0.6-1.0, thin areas highest; then retune strength; optionally add transmittance for ears. Near zero extra cost, SSS pass is already on.
4. ASSET: eyes (cornea/iris shader, occlusion shell, tear line, real lashes, slightly more open lids). Negligible.
5. ENGINE: character lighting rig for close-ups/dialogue (warm key, cool rim, eye catchlight, on a character light layer) plus a small reflection probe. About 0.3-1 ms per shadowed light.
6. ASSET: cap and wardrobe to match the reference (jackets, hoodies, fabric normal + roughness). Negligible.
7. ENGINE: hair edges: try alpha hash with TAA on High, or MSAA 2x with alpha-to-coverage (alternative to TAA trade-off). Hash about free; MSAA about 1-2 ms plus VRAM.
8. ENGINE: portrait camera (FOV about 30-35, depth of field) for dialogue and cover shots. About 0.5-1.5 ms only while active.
Do not expect much from: switching renderer, more shadow resolution, more GI. SDFGI+SSIL+SSR+fog may already be heavy on a 1660 Ti; profile before adding cost.

LIMITS AND FLAGS
- The reference is a photo-real portrait. Items 1-4 close much of the gap, but I would not promise that look in real time on a 1660 Ti. An offline Blender cover render would not change the game.
- Standing art direction is realistic world with cartoon-funny characters; the reference faces are realistic. Worth confirming which applies to Jules and Mara.
- I did not run Godot or measure performance.
- Unapplied Dec 19 upgrade in studio/handoff/gamer-grok/jules_mara_mesh_upgrade fixes hands/materials/clothing clipping; its own face render still shows the same head, hair and cap, so it is not the fix.

FILES
I edited no game files under godot_slice/, moved or deleted nothing, committed and pushed nothing. My notes and test render are in /workspace/cover_quality_research_dec25/. One side effect: a tracked Blender tool cache, other-agents-work/gamedev/tools/blender/blender-5.3.0-linux-x64/portable/extensions/.cache/compat.dat, now shows as modified (it was clean when I started; most likely from my one Blender run). Blender also re-touched its log files there without content changes. I left both as they are.
