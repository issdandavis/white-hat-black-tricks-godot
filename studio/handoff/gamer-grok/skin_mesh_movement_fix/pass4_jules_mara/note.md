# Pass 4: stylized heads, sculpted hair and a clean collar for Jules and Mara (Graphy 2, Dec 16 2026)

Issac [pt77u] asked for faces with Mirror's Edge-style cleanliness, made "more cartoon then mirrors edge". This pass covers **Jules and Mara only**. Pass 3 in `../files/` is untouched until Issac approves this look for the whole cast.
I built and tested it in the scratch copy `/workspace/slice-skinfix-check`. **`godot_slice` was not touched.**
Source: `art-work/src/skinfix_dec16_p4/`. `fix_p4.py` is the Blender pass that turns the Pass 3 glb into the Pass 4 glb. `brow_clean_p4.py` and `sheets_p4.py` are also there. Pass 3 backups are in `backup_p3/`.

## What changed
| Area | Change |
|---|---|
| Head sculpt (both) | A smooth spatial warp is applied to **every shape key's coordinates**, not only Basis, so expressions still close and open correctly. Eyes are 13% larger (Jules) and 17% larger (Mara), with the lids scaled with them and the middle of the lid opened about 12% (the corners stay sealed). The jaw and chin taper (12%). The nose wings are narrower and the tip is lifted slightly. The philtrum is shorter and the mouth corners turn up a little. The lips are fuller (Mara +14%, Jules +6%). The temples are narrower. Mara's forehead is shorter. The eye sockets get only the eye scale, so the rigid eyeballs never poke through the lids. Surface sculpt along the normals, added to Basis and to all keys alike: cheekbones, a brow ridge (stronger on Jules), an upper-lid crease groove, and an under-eye fill (this removes the dark socket smudge). These moves are carried to the brows, lashes, hair and cap by nearest-skin transfer. Maximum move is 10.4 mm; the average across the face is about 3.2 mm. |
| Mara hair | All jagged alpha cards are deleted (731 islands). 24 hidden ones are kept under the bun so the node keeps its 38 morphs. They are replaced by 118 solid sculpted clumps: lens-shaped ribbons with strand grooves, laid on the scalp shell and swept up into the bun. On top of those are soft curtain bangs from a centre part and two face-framing locks per side. That is about 21k verts, merged into `Mara_HairBun` so they use the Kajiya strand shader, with UV.y running along each strand. |
| Jules hair | The ragged cards are gone. One island is kept, hidden under the cap. They are replaced by 75 flat sculpted strips in two staggered rows, running from under the cap rim down to a tapered hairline with sideburns. That is 6.3k verts, merged into `Jules_Hair`, which now uses the strand shader too. |
| Jules collar | The saw-tooth top edge of the hoodie neckline (24.7 mm of jag) was squeezed onto a smooth Fourier-fitted rim, and a rolled rib band (1440 verts) runs along it. The tee collar used to float 4 cm up inside the jaw (it was the white fleck under the chin). It is now seated inside the neckline. |
| Skin | Face albedo: the mid-frequency mottling is removed (fine detail divided by broad tone, k=0.85). Pores are kept. `hero_skin.gd` adds the `FACE_P4`/`SKIN_P4` overrides: socket shade 0.06 (was 0.26 on Jules), lighter cavity and wrinkle, softer pores, warm SSS 0.30/0.32 through `sss_mode_skin`, and a little more blush. |
| Brows / eyes | Jules's brow card is repainted as one clean, defined shape with a faint hair grain (`jules_jules_brow_rgba.png`), and his speckly strand overlay is set to 0.35. Lashes are darker. In the eye shader the iris is larger (iris_r 0.178), the sclera is calmer (0.78), and the catchlight is bigger and brighter (1.8 / 0.9935). |

Switches: `-- --old-p4` restores the Pass 3 material values (the glbs stay Pass 4). `--old-p3` and `--old-skin` still work.

## Apply (on top of Pass 3)
```bash
P=studio/handoff/gamer-grok/skin_mesh_movement_fix/pass4_jules_mara/files; G=godot_slice
cp $P/scripts/hero_skin.gd $G/scripts/
cp $P/assets/characters/jules/* $G/assets/characters/jules/
cp $P/assets/characters/mara/*  $G/assets/characters/mara/
```
Copy the PNGs as well as the glbs. Godot does not overwrite texture files it has already extracted, so if the PNGs are left behind, the old mottled albedo and speckled brow stay on screen.
`tools/skinfix/shot.gd` is an optional render-tool update: a 6th shot field sets face shapes, and it adds `front`/`q34` framings.

## Verification
- `data/glb_compare_p4.txt`: Pass 3 → Pass 4 gives **GLB_COMPARE OK** for both. 55 joints, same mesh nodes (28/30), 24/22 clips, the same materials and images, and identical morph names (38 targets on all 8 morph meshes).
- `data/run_checks_p4.log`: PHASE1_SMOKE OK, ARCADE_SMOKE OK, SMOKE OK, SCALE AUDIT 75/0, **ALL CHECKS PASSED**, 0 ERROR lines.
- Every render logs `Vulkan 1.4.305 - Forward+` (llvmpipe, software).
- Expressions were rendered through HeroModel's JulesFace.set_shape: smile, blink (fully closed, no sclera showing), surprised (brow_up + eye_wide), and laugh. All deform cleanly.

## Previews
- `previews/p4_jules_mara_faces_compare.png`: Pass 3 vs Pass 4, golden hour and night HPS, dialogue close-up.
- `previews/p4_jules_mara_34_and_expressions.png`: front, 3/4, smile and blink for Pass 3 vs Pass 4, plus surprised and laugh for Pass 4.
- `previews/p4_jules_mara_hair.png`: hair in profile.
- Raw renders: `art-work/renders_skinfix_dec16_p4/{before_p3,after_p4}/`.

## Still needs polish
- Jules still reads long-faced and a bit heavy in the lower face and mouth. A deeper sculpt (cheek planes, nasolabial area) would need hand sculpting beyond a warp.
- Under the night HPS light, Jules's eye sockets still pick up some top-light shadow. It is much less muddy than before, but not gone.
- Mara's lips can look slightly pouty, and her bangs read as a smooth band from straight on. The clump grooves are regular, and adding 2–3 flyaway strands would help.
- Jules's strips read as a helmet with grooves rather than a fade.
- Triangle count went up: Mara about +18k (hair), Jules about +6.4k (hair and rib band). Hair LODs are generated by the importer.
- Theo and Gus have not been converted yet, so they will look mismatched next to the leads until they get the same pass.
