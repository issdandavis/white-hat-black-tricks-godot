# Pass 5: new CC0 heads, painted hairline and brows, recessed eyes for Jules and Mara (Graphy 2, Dec 16 2026)

Issac [pt78u] said the Pass 4 faces looked "weird" and shared a Gemini target (`art-work/research/gemini_jules_mara_face_target.jpg`).
This pass **starts from the Pass 3 glbs, not Pass 4**, and does not vertex-bend the old head. Built and tested in `/workspace/slice-skinfix-check`. **`godot_slice` was not touched.**

## CC0 source
- **MakeHuman hm08 base mesh and anatomical modelling targets, via MPFB 2.0.18.** These are already vendored at `art-work/vendor/mpfb_src/data/` (`3dobjs/base.obj`, `targets/**`). The MakeHuman assets (base mesh, targets, expression units) are **CC0 1.0**: https://static.makehumancommunity.org/makehuman/faq/license.html (the MPFB2 add-on code is GPL, but we ship no add-on code, only meshes generated from its CC0 data). Source: https://github.com/makehumancommunity/mpfb2 and https://static.makehumancommunity.org/mpfb.html
- Nothing new was downloaded, so no temporary archives were left.
- Before using the heads, I checked them in Blender (Cycles clay renders, Pass 3 recipe vs Pass 5 recipe). They are real anatomical heads with brow ridges, cheekbones, a nose bridge and a jaw.

## What changed
| Area | Change |
|---|---|
| Head (both) | The Body head was **replaced** by a freshly generated hm08 head from new CC0 target recipes (`src/variants_p5.json`, `gen_heads.py`). Jules: oval head, narrower chin, a less square jaw, defined cheekbones, a narrower nose tip, a brow set forward (recessed eyes), less eye bag, proportions 1.0, age 0.40, race mix shifted slightly (african 0.40 / caucasian 0.45 / asian 0.15). Mara: a more oval and narrower head, cheekbones, a slimmer nose with a lifted tip, a shorter forehead, fuller lips with a cupid's bow, a lifted outer eye corner, and slightly larger eyes. The topology is the same hm08, matched 1:1 (median 0.4–0.5 mm ICP residual), so **all 55-bone skin weights are unchanged**. Every one of the 38 shape keys = new head + that key's original expression delta. A neck fade from collar to jaw means zero change at the collar: no seam and no holes. Mean face move: Jules 4.7 mm, Mara 2.7 mm, maximum about 7 mm. |
| Eyes | Eyeballs and the `eye.L`/`eye.R` bone rest positions follow a weighted least-squares fit of each socket. Blinks close fully. In the eye shader, iris_r is back to a natural 0.166 (Pass 4 used 0.178), the catchlight is smaller and softer, the sclera is a little darker, and there is a **new `lid_shadow` uniform** (0.55 on the leads, default 0) that shades the top of the eyeball under the upper lid. |
| Brows | The floating brow cards drew a hard dark line, which was the "Sharpie" look. They are now **hidden** in P5 mode; the nodes and their morphs are kept. The brow is painted hair by hair (`brow_p5.py`, a soft feathered texture: upright medial hairs, a tapering tail, an arch on Mara). It is projected onto the face albedo through the card's own UVs, so the brow moves with the forehead morphs. |
| Lashes | Lash alpha is tightened (0.30–0.75). The lash card's low-alpha area used to render as a flat brown band under the eye; that band is gone. |
| Hair | All jagged alpha cards are deleted. A **feathered hairline and strand streaks are painted on the scalp** in the face albedo (`paint_p5.py`: 3D hairline per azimuth, edge noise, strands that flow into Mara's bun and fall down and back on Jules). A **scalp shell** (`*_HairCards` node, which keeps its name, skin and 38 morphs) is the scalp pushed out 2.6–5.8 mm, tapering to 0 at the hairline. It uses the same albedo, so the shell edge lines up with the painted hairline. On Jules it stays 1.2 mm inside the cap. Flow is stored in vertex colour and drives a Kajiya highlight (`shaders/hero_hair_p5.gdshader`, new). The old Pass 3 `*_Hair` shell is reduced to one hidden face so the node is kept. The bun texture is brightened to match. |
| Skin | The face albedo is rebuilt from Pass 3 with the mid-frequency mottling removed, a calmer and less orange grade, soft cheek, nose and ear warmth, and a lifted under-eye (no dark circles). In `hero_skin.gd` the P5 settings are: socket shade 0, lighter cavity, wrinkle and spots, normal strength 0.55, specular 0.26, and SSS 0.34/0.36. |
| Jules collar | The Pass 4 rib band and seated tee collar are reused (same code). |

Switches: `-- --old-p5` restores the Pass 4 material values (the glbs stay Pass 5). `--old-p4`, `--old-p3` and `--old-skin` still work.

## Apply (on top of Pass 3/4)
```bash
P=studio/handoff/gamer-grok/skin_mesh_movement_fix/pass5_jules_mara/files; G=godot_slice
cp $P/scripts/hero_skin.gd $G/scripts/; cp $P/shaders/hero_hair_p5.gdshader $P/shaders/hero_eye.gdshader $G/shaders/
cp $P/assets/characters/jules/* $G/assets/characters/jules/
cp $P/assets/characters/mara/*  $G/assets/characters/mara/
godot --headless --path $G --import
```
Copy the PNGs too (`*_face_albedo.png`, `*_brow_rgba.png`, `mara_mara_hair_albedo.png`). Godot does not overwrite PNGs it has already extracted.
`hero_eye.gdshader` gains only the `lid_shadow` uniform, default 0, so Theo and Gus are unchanged.

## Verification
- `data/glb_compare_p5.txt`: **joints 55 SAME, mesh nodes SAME (28/30), animations SAME (24/22), morph target names SAME (38 on every morph mesh).** The compare prints FAIL only because the HairCards material `*_HairCards` was intentionally replaced by `*_HairP5` and the card textures were dropped. That is expected and not a rig, shape or clip change.
- `data/run_checks_p5.log`: PHASE1_SMOKE OK, ARCADE_SMOKE OK, SMOKE OK, SCALE AUDIT 75/0, **ALL CHECKS PASSED**, 0 ERROR lines.
- All renders: `Vulkan 1.4.305 - Forward+` (llvmpipe). Smile, blink (fully closed, no sclera and no eyeball poke-through visible) and laugh deform cleanly.
- Triangles: Jules 61.7k (Pass 3: 60.8k), Mara 59.2k (Pass 3: 70.3k; the cards are gone).

## Previews
- `previews/p5_jules_mara_faces_compare.png`: Pass 3 vs Pass 5, golden hour and night HPS, dialogue close-up.
- `previews/p5_jules_mara_expressions.png`: 3/4, front, smile, blink and laugh, Pass 3 vs Pass 5.
- Raw renders: `art-work/renders_skinfix_dec16_p5/after_p5/` (iterations are in `iter/`).

## Honest comparison with the Gemini target
Better than Pass 3 and Pass 4: no Sharpie brows, no jagged hair cards, no clay helmet, no dark under-eye bands, even skin, and eyes that sit under a shaded lid.
It is still **well short of the Gemini image**, which is a photoreal paint-over:
- **Jules** reads bland and a bit wide and puffy. His eyes are small, with no strong upper-lid line. His brows are softer but faint. Only a little hair shows under the cap. A pale band of forehead shows between the cap brim and the brows.
- **Mara**: the hairline is clean and sleek, but her forehead is still large and her face broad and flat-cheeked. Her eyes read slightly wide and staring. Her brows are thin and light compared with the target's defined arches. The bun texture is too red. There are no wispy strands by the ears yet.
- Both are limited by MakeHuman's low-poly face (about 4k head verts), by not having baked AO or a cavity map in the sockets and nostrils, and by software (llvmpipe) rendering.

Next steps toward the target: a hand-sculpted and baked normal and AO map pass (eyelid creases, nasolabial folds, lip line), larger and darker brows and upper lash line, Jules's cap seated lower, Mara's bun recoloured plus 2–3 wisps, and then roll out to Theo and Gus.
