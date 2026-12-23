# Harbor End 4-Season Street, Weather & Crowd Wardrobe Kit (Graphy 2, Dec 17 2026)

Godot 4.7.2 Forward+, AgX, realistic PBR (no toon shading, no outlines). Built on top of
`harbor_end_street_mood/` and `harbor_end_crowd_system/`. This kit references their assets and does not duplicate them.

## Contents
| Path | What |
|---|---|
| `seasons/harbor_season_controller.gd` | `HarborSeasonController` (@tool). `enum Season { SPRING, SUMMER, FALL, WINTER }`, `apply_season()`, `next_season()`, `season_changed` signal |
| `seasons/harbor_crowd_seasons.gd` | `HarborCrowdSeasons`: wardrobe palettes, bone-attached props, umbrella hold pose, awning boost, far MultiMesh colours |
| `seasons/season_prop.gdshader` | Prop shader: umbrella nylon with rain beads, rib knit, lens, matte |
| `seasons/snow_cap_overlay.gdshader` | Snow-cap `next_pass` used on boulders, moss, curb cap/brick, roofs, awnings, trim, bark and lawns |
| `seasons/props/harbor_season_props.glb` | Original Blender 5.3 props, 7.2k tris total: umbrella (canopy + frame), beanie + pompom, ball cap, scarf ring + tail, sunglasses, daypack + straps |
| `shaders_updated/` | `wet_asphalt`, `wet_sidewalk`, `cherry_blossom_foliage`, `harbor_overcast_sky` (+ seasonal uniforms) |
| `crowd_updated/crowd_cloth_tint.gdshader` | Adds `quilt` (puffer baffles) and `plaid` (flannel) uniforms |
| `harbor_end_street_seasons.tscn` | Instances `harbor_end_street_populated.tscn` and adds HarborCrowdSeasons + HarborSeasonController |
| `renders/` | 4 hero stills (1280x720) and `render_seasons_quad.png` (1920x1080) |
| `tools/` | `verify_seasons.gd` (headless verify + renders), `build_season_props.py` (Blender) |
| `logs/verify_final.log` | Final verification run |

Every new shader uniform defaults to 0/off, so the updated shaders still render the original spring look and the earlier kits keep working.

## Drop-in steps
1. Use the res:// layout from the two earlier kits (street mood + crowd system).
2. Copy `seasons/` to `res://seasons/`.
3. Overwrite `res://shaders/*.gdshader` with `shaders_updated/*`, and `res://crowd/crowd_cloth_tint.gdshader` with `crowd_updated/`.
4. Copy `harbor_end_street_seasons.tscn` to `res://` and run it. The `season` inspector property switches the whole town.
5. In the real town, add a `Node` with `harbor_crowd_seasons.gd` (set `crowd_path` to your HarborCrowdManager). Then add a `Node3D` with `harbor_season_controller.gd` after the street in the tree (`street_path` points at the node that has the street dresser; `crowd_seasons_path` is optional).

## Runtime API
```gdscript
@onready var season_controller: HarborSeasonController = $HarborSeasonController
season_controller.apply_season(HarborSeasonController.Season.WINTER)
season_controller.next_season()
season_controller.season_changed.connect(func(s): print(season_controller.season_name()))
```
- The controller duplicates every material, environment and sky it touches at bind time, so shared .tres files never change. In the editor it calls `restore_saved_state()` before each save (NOTIFICATION_EDITOR_PRE_SAVE) and re-applies the season afterward.
- In the editor, the controller re-dresses the sky, lights, surfaces, foliage and snow. The crowd wardrobe only runs in-game, because the crowd manager isn't @tool.
- If you step the crowd manually (tests, cutscenes), call `crowd_seasons.tick(dt)` after `manager.step(dt)`.
- Exports: `spring_rain`, `winter_snowfall`, `particle_scale`, `weather_follows_camera`, `umbrella_share` (0.5), `awning_boost`, `props_visible_range` (60 m).

## What each season changes
- **SPRING:** rain-cleared overcast sky. Road wetness is 0.90 and sidewalks 0.85, with puddles. Pink canopy and fallen petals. Light drizzle (3,400 GPU rain streaks around the camera). Rain-shell palettes with damp cloth. Open umbrellas (forest, navy, burgundy, mustard, charcoal) on ~43% of rigged NPCs. The right arm is aimed into a hold pose and the fingers use the grip_r curl. Umbrellas fold away in chats and under awnings. Awning-shelter dwell is x1.6 and walkers get an extra nudge toward awnings.
- **SUMMER:** crisp blue coastal sky with crisp-edged cumulus. Sun at 54° from behind-right (energy 3.1), a light haze, and the mist cards dropped to alpha 0.22 so there's no white band. Asphalt and concrete are dry, lighter and warmer, with no puddles or clearcoat. Cherry and shrubs turn emerald and petals are hidden. Lamps are off and windows dim. Light palettes, ball caps (Gus uses his own cap), sunglasses, daypacks, and a x1.05 pace.
- **FALL:** sun at 10.5° elevation and 198° azimuth, straight down the street corridor (energy 2.6, exposure 0.9). This gives a golden backlit road and long shadows. Indigo zenith over an amber-gold horizon haze. Damp road (0.55) and sidewalks (0.5). Procedural leaf litter pools toward the gutters and drain side, and petal cards are re-coloured as leaves. The canopy is gold, burnt orange and rust, and the shrubs are russet-gold. Warm windows (2.6) and lamps. Flannel plaid on ~60% of tops, ochre/burgundy/olive palettes, beanies on ~21% and scarves on ~11%.
- **WINTER:** steel-blue overcast dusk. Sun at 5° with a weak peach tint. Brighter Olympics and frosted foothills. Warm sodium lamps (energy 9) and orange windows (4.2); no blue moonlight. Slushy road (wetness 0.72) with snow banked in the gutters and dark tire tracks. Sidewalk snow sits in the joints, along the drain side and on the curb lip, and the walking line stays trodden. Snow caps cover the boulders, curb, roofs, awnings, trim, bark and lawns. The cherry canopy is hidden, so the bare mossy branches show, and the rhododendrons stay evergreen. Gentle GPU snowfall (3,200 flakes). Quilted puffer/parka palettes, beanies on ~64% (18/28), scarves on ~68% (19/28), puffer collars on most of the rest, and a brisk x1.1 pace. Far Tier-2 MultiMesh walkers re-colour every season.

## Performance (GTX 1660 Ti 6 GB)
- `apply_season()` takes 3.4–7.7 ms on one frame. The crowd plus wardrobe takes 0.62–0.77 ms per tick (28 rigged + 44 far), measured on the box CPU.
- Props: 1–4 small MeshInstances per visible NPC. They are culled past 60 m and hidden with the body at Tier 2. Prop materials are cached (one per colour per season).
- Snow caps are a `next_pass` that is only attached in Winter (21 materials), so the other seasons cost nothing extra.
- Weather: one GPUParticles3D at a time, about 3.2–3.4k quads, with no shadows. Lower `particle_scale` (e.g. 0.5) on low-end machines.

## Verification (logs/verify_final.log)
Godot 4.7.2 Forward+ Vulkan (llvmpipe under xvfb). The script ran SPRING, SUMMER, FALL, WINTER, simulated 3 s of the live crowd per season, ran its checks after the frames processed, then rendered.
- 0 errors, 0 warnings, 0 failed checks. The checks cover canopy and petal visibility, snow next_pass on/off, umbrella canopy ≥0.40 m above the head and ≤0.27 m off-centre with a ≤0.073 m grip gap, head props ≤0.125 m from the head bone, and the lowest foot within -0.016 to +0.062 m of the sidewalk.
- Prop counts (of 28 rigged): Spring 12 umbrellas (7 open on screen), 3 packs. Summer 7 caps, 12 sunglasses, 10 packs. Fall 6 beanies, 3 scarves, 1 pack. Winter 18 beanies, 19 scarves, 6 puffer collars, 2 packs.

Gus still needs `gus.glb` copied into the slice (see the crowd kit's HANDOFF).
