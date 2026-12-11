# Fidelity push: city and engine notes for Gamer Grok (Graphy 2, Fri Dec 4 2026, PT)

Issac's ask: "Mirror's Edge, GTA 4 to 6 level". He then said faces and characters matter most, so the
**character handoff comes first**: `../characters_3d/README.md`. This page is the smaller city part.
The look rules are in `art-work/ART_DIRECTION.md` §12.

Nothing here is applied. `godot_slice/` is untouched. There is **no patch file** this time. `day_night.gd` already has
most of the switches (SSAO, SSIL, SDFGI, SSR, volumetric fog, FSR, AgX). So this is a short list of changes,
plus one shader and the textures.

## Files
| File | What it is |
|---|---|
| `wet_road.gdshader` | One road material from dry to rainy: darkens when wet, puddles become flat mirrors (SSR picks up signs and headlights), optional rain ripples. Uses world-space UVs, so road meshes need no UV work. It compiles in Godot 4.7.2 (checked headless in a scratch project outside godot_slice). |
| `../../city/textures_2k/` | 2K PBR sets (albedo `diff`, normal `nor_gl` (OpenGL style, which is what Godot wants), `rough`, `ao`): `asphalt_02`, `concrete_pavement` (sidewalk), `red_brick_03`, `white_stucco_02` (painted stucco), `painted_metal_shutter` (shop shutters, metal). All CC0 from Poly Haven. |
| `../../city/textures_2k/asphalt_02_wet/` | Our wet version of asphalt_02 (darker albedo, low roughness, flat normals in puddles) and a tileable `puddle_mask_2k.png` for the shader. |
| `../../city/textures_2k/storefront_glass/` | Glass smudge roughness (1K) and a tint. Use with a transparent StandardMaterial3D (metallic 0, roughness from the map, albedo alpha about 0.25). Put the "fake interior" cards (punch list #5) behind it. |
| `../../city/decals/` | Decal textures (RGBA albedo plus roughness): `puddle`, `crack`, `grime` (wall-base dirt, **no graffiti**), `roadpaint_white`, `roadpaint_yellow_double`. |
| `../../city/CITY_TEXTURES_CONTACT.png` | A contact sheet of all of the above. |

## Engine settings (changes to `scripts/day_night.gd` `set_quality()`)
Today: high = SDFGI + SSIL + SSR + volumetric fog + FXAA at full res; medium = SSAO + FXAA at 80 % with FSR 1.

1. **Anti-aliasing.** FXAA smears the new 2K detail and makes thin things (wires, rails, lashes) crawl.
   - On **high**, switch to FSR 2 (it has its own temporal AA built in):
     `vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2`, `vp.scaling_3d_scale = 0.77` (FSR 2 "quality"), `vp.screen_space_aa = SCREEN_SPACE_AA_DISABLED`, `vp.use_taa = false` (FSR 2 replaces it).
   - On **medium**, keep FSR 1 at 0.8 plus FXAA. That's cheaper on old laptops.
   - The wet streets need temporal AA most: SSR on a mirror-flat puddle shimmers without it.
2. **GI.** Keep SDFGI outdoors on high (cascades 4, min cell 0.4 m is right for a town). For interiors (Jules's room, the cafe, the basement) use a baked **VoxelGI** node per room, or LightmapGI for the basement. SDFGI leaks light through thin walls.
3. **SSR.** Keep it on for high only. Set `ssr_max_steps = 64`, `ssr_fade_in = 0.15`, `ssr_fade_out = 2.0`, `ssr_depth_tolerance = 0.2`. It only shows on glossy surfaces, so the wet-road roughness is what makes it read.
4. **SSAO and SSIL.** These are fine as they are. On medium, add SSIL at half resolution if the frame budget allows (it's the "bounce light" from Mirror's Edge).
5. **Volumetric fog.** This is the GTA haze. Use density 0.0022 by day (see punch list #1: 0.006 turns the street grey), 0.004 on rain nights with `volumetric_fog_albedo` a little warm and `anisotropy 0.6` so streetlights get a glow cone. Give street lamps `light_volumetric_fog_energy = 1.5`.
6. **Tonemap.** Keep **AgX** (already set). It rolls bright signs and windows off softly instead of clipping them. Mirror's Edge's high-key look comes from exposure about 1.1 by day and a slight lift in `adjustment_brightness`, not from switching tonemapper. At night, drop exposure to 0.9 and let the emissive signs (energy 2 to 4) carry the frame.
7. **Weather hook.** Add a `wetness` value (0 to 1) to the weather or time-of-day state. Each frame, set it on the road material (`set_shader_parameter("wetness", w)`). Also lower building roughness a little when wet (a global shader uniform `global uniform float town_wetness` is the clean way).

## Decals
- Use `Decal` nodes (Forward+; check the web/Compatibility build separately). For each decal, set `texture_albedo` = `*_albedo.png`, use albedo alpha as the mask, and set `texture_orm` = `*_orm.png` (already packed: AO 1, roughness in G, metal 0).
- Placement rules (GTA-style density, Fable-style mood):
  - 1 crack and 1–2 puddle decals per 10 m of road
  - grime along every wall base and under every downpipe
  - road paint at every crossing and centre line
  - **no graffiti and no trash piles**
- Set `Decal.distance_fade_enabled = true`, begin 40 m, length 10 m. Decals are cheap but not free.
- Set `cull_mask` so decals don't land on characters.

## Density: LOD and occlusion
- **Mesh LOD:** leave "Generate LODs" on at glb import (the default). Set `mesh_lod_threshold` to 1.0 on high and 2.0 on medium (Viewport property).
- **Visibility ranges (HLOD):** for each shopfront prop group (awning, sign, window card, bins), set `visibility_range_end` to about 60 m, and add one merged low-poly block per street that switches on past 60 m.
- **Occlusion culling:** turn on `rendering/occlusion_culling/use_occlusion_culling`, add an `OccluderInstance3D` per block, and bake it. The buildings hide most of the town from street level, so this is the biggest win for adding crowds and traffic.
- **Crowds and traffic:** use `MultiMeshInstance3D` for parked cars and far pedestrians (impostor cards past 40 m). Full rigged characters only within about 25 m, with a cap of 12 on screen.

## Budgets for laptop-class hardware (integrated or entry GPU, 1080p)
| | Medium (target 60 fps on an Iris Xe / Radeon 680M class) | High (target 60 fps on an RTX 3050 laptop class) |
|---|---|---|
| Draw calls on screen | ≤ 1,500 | ≤ 3,000 |
| Triangles on screen | ≤ 1.5 M | ≤ 4 M |
| Texture memory | ≤ 1 GB (VRAM-compressed, 1K on far props) | ≤ 2 GB |
| Shadow casters | sun + 4 omni with shadows | sun + 8 |
| Characters, full rig | ≤ 6 | ≤ 12 |
| Post | SSAO very low, FSR 1 0.8, FXAA, no SDFGI/SSR/fog | everything above, FSR 2 0.77 |

Import every 2K texture with **VRAM compressed** and mipmaps on (`compress/mode = VRAM Compressed`, and `normal_map = Enable` for `nor_gl`). A 2K BC7 map is 4 MB with mips, so a full 4-map set is about 16 MB.

## Honest limits
- The textures are real 2K PBR (CC0 scans, plus my own wet and decal versions). But the *town models* are still the greybox shapes from `town.gd`. GTA's look comes as much from modelled detail (window frames, sills, kerbs, drainpipes, sign boxes) as from the textures. That modelling is the next big job for the city, and it's not started.
- I did not make the Harbor End corner concept renders. The box has no GPU (Cycles runs on 8 CPU cores), so the time went to the character, as Issac asked.
- I could not measure fps on real laptop hardware. The budgets above are standard targets for this class, not numbers I measured.
