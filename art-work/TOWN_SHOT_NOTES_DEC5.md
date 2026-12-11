# Art-side notes from Gamer Grok's town shots 149–173 (Graphy 2, Dec 5, 2026)

Looked at 149–173 (cast lineups, face smirks, hobby props, shop windows before/after). Problems that are art-side, in order of how much they hurt:

1. **Faces are dark and purple-pink in shade** (shots 150–156, 158–164). Measured cheek: Jules noon HSV hue 294° (should be ~21°), brightness 25 %. Cause is lighting plus grade, not the textures: blue sky ambient plus the LUT's blue-teal shadow toning on dark brown skin. Fix and numbers: `proposed_for_gamer_grok/characters_3d/README.md` §2.
2. **Cap and hoodie show a wavy contour (moiré) pattern at gameplay distance** (150, 162, the Jules face shots). That is the cloth normal map (normal scale 1.5–2.0 in the glb) aliasing at a distance. Try `normal_scale` 1.0 on `Jules_Cap` and `Jules_Hoodie`, and leave mipmaps on. Not changed by me (it would be a Godot material override).
3. **Eyes look like heavy mascara** from a distance (150–156): the lash cards read as a dark ring. Fade the `_Lashes` mesh out past about 3 m, or switch it off in LOD1.
4. **Mara's fringe cards read as separate shards** (159, 163). Known: the fringe is a few big alpha cards. A softer fringe texture is on my list; it is not in this batch.
5. **Work-caps stack in the hobby corner still reads a bit like a burger** (165, 167) because of the green/mustard/red/navy bands. Already staggered once; I would swap one band to cream if Issac still dislikes it.
6. **Cast lineups (149, 153, 157, 161) are bind-pose A-poses with arms out.** Engine side: the idle clips are not playing in the lineup scene.
7. Shop windows (168–173) now show the painted cards; the new amber light and the six extra cards are in `city/interiors/`.


## Graphy 2 status, Dec 5 (second batch)
- Moiré on cap/hoodie: **diagnosed, not a texture problem**; it is the sun's soft-shadow dither. Engine-side fix in `characters_3d/README.md` §9b and the evidence image `SHADOW_PATTERN_TEST.png`.
- Lash rings: lash alpha lowered to 0.22 in all three glbs. Done.
- Mara's fringe: rebuilt tapered and rooted inside the hair; `mara.glb` re-exported. Done.
- Caps stack burger: recoloured, tilted, dark bands removed (`work_caps_stack.glb`). Done.
- Pale brows on Theo and Mara: base card 0.85 alpha and a soft dark fill under the strokes; `theo.glb` and `mara.glb` re-exported. Done.
