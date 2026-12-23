# Harbor End v5: graphics + performance pass (status, Fri Dec 4 2026, PT)

Goal for this pass (from Issac): look less like a cartoon and more like a grounded,
detailed small town (next-gen school-life vibe + clean parkour city + skate streets),
and run smoothly. No story work. Art target: `docs/research/next_gen_look_reference.md`.

Backup before this pass: `godot_slice_versions/v5-pre-chars-2026-12-04/`.

## Speed numbers (measured on the bot computer)

How: `--bench` mode flies the same camera path through the town (street level, 13
waypoints, from Cafe Row via downtown, College Hill, the shore, to the yards), 160 frames
by day (15:00) and 160 at night (22:10), 1280x720, quality **medium**, Forward+ renderer.

**Important:** the bot computer has no graphics card. It draws everything on the CPU
(software Vulkan), so a few frames per second is normal here. Use the numbers to compare
before and after. On a real graphics card both versions are many times faster.

| | Before (v4 art pass) | After (v5) | Change |
|---|---|---|---|
| Day: average frame time | 158.8 ms (6.3 fps) | 162.5 ms (6.15 fps) | +2% (about the same) |
| Day: slowest 5% of frames | 232.8 ms | 225.9 ms | 3% better |
| Night: average frame time | 166.8 ms (6.0 fps) | 176.3 ms (5.67 fps) | +6% |
| Night: slowest 5% of frames | 232.3 ms | 232.3 ms | same |
| Day: draw calls per frame | 875 | 743 | **15% fewer** |
| Day: triangles per frame | 537k | 348k | **35% fewer** |
| Night: draw calls per frame | 1026 | 855 | **17% fewer** |
| Night: objects drawn | 1231 | 1027 | 17% fewer |

In plain words: the town now has about 115 more buildings plus parking lots, cars, bikes,
murals, posters, real surface textures, a cloud sky and new characters. The engine still
draws fewer things per frame than before, and the frame time stayed about the same (day)
or slightly worse (night, because of shop light pools and bloom).

Measured cost of each effect at medium (day, 60 frames, with that effect switched off):
contact shadows (SSAO) about 26 ms, bloom about 23 ms, sun shadows about 18 ms,
edge smoothing (FXAA) about 4 ms. Sky, decals and fog cost almost nothing.
(Run it yourself: `BENCH_OFF=ssao BENCH_FRAMES=60 BENCH_DAYONLY=1 ... -- --bench`.)

What changed for speed:
- Visibility ranges: building walls vanish past 460 m (inside the fog anyway), trim at
  300 m, windows at 360 m, signs at 140–190 m with a fade, posters at 40–60 m, small props at 230 m.
- Occluders: every building has a box occluder; occlusion culling is on (Forward+).
- Trees, lamps, benches, planters, parked cars and bikes are MultiMeshes per district,
  so far districts hide and get culled.
- Characters: each body part is one merged mesh (about 14 draws per person, was about 45).
- One shared surface shader with a single texture sample per map (instead of 3x triplanar).
- Medium quality: 2 shadow cascades, 70 m shadow distance, 2048 shadow map, cheaper
  SSAO, two bloom levels and bloom only once it's dark, 3D drawn at 80% resolution with
  FSR sharpening (menus stay sharp). High keeps 4 cascades, full resolution, bounce light,
  wet-street reflections and light volumetric fog.
- Sky clouds and stars are drawn at half resolution; the reflection map is tiny (64).

## Look changes (look-reference top 10)

1. **Done.** Muted base colours: walls go through `TownArt.mute`, lawn is now `#6B9A6E`, trees are deeper green, people's clothes are slightly muted. Accents and neon are not muted.
2. **Done.** Gold end caps on every short rail and quarter-pipe coping; the rail spur gets coral caps. Coral/gold paint is a bit shinier. Ledges already had coral copings and gold ends; their lip is shinier now.
3. **Partly.** Readable made-up posters on infill shops and alleys (band night, lost cat, skate jam...), a corner-mart board, P signs at parking lots, many new shop names. Not done: laundry cork board, bus-stop ads, cafe chalkboard.
4. **Done.** Wear placed on purpose: oil and grime at every crossing, grime at ledge bases, oil stains, manholes, puddles and cracks along roads, a friendly made-up tag in each alley. No trash piles.
5. **Done.** Blue day sky with drifting clouds, less nearby haze, slightly blue fill light, crisp 2-cascade shadows.
6. **Done.** Night sky much less purple (stars now), warm light pools on the sidewalk in front of every signed shop, wet-looking asphalt.
7. **Done.** Brick (warmer, rough) for campus and some downtown, painted siding for houses, ribbed metal (smoother) in the yards, plaster/concrete downtown.
8. **Done.** Empty windows are darker, glossy panes that reflect the sky; lit rooms still glow warm at night.
9. **Done.** New characters (below).
10. **Not changed.** The 62° street camera and 74° low camera were kept as they are; no fisheye.

### Surfaces
`scripts/tex_gen.gd` makes all textures in code at startup (about 0.6 s): brick, siding,
plaster, concrete panels, ribbed metal, asphalt with cracks and shiny puddle patches,
slab sidewalks, grass. Each has a bump and a roughness map. `shaders/town_surface.gdshader`
applies them. `scripts/look_pass.gd` swaps the old flat colours for these and places decals.

### Characters (`scripts/person.gd`)
- Grounded proportions: about 1.75–1.8 m, a real-sized head (only slightly big so faces
  read), tapered chest, shoulders, longer legs. The animation rig is unchanged, so walking,
  sitting and skating still work.
- New clothes: blazer, sweater vest, long coat (plus hoodie, jacket, tracksuit, tee, apron,
  all redone). Pants, skirts or shorts, socks, two-tone sneakers, belts.
- New hair: bob, ponytail, twin tails, curly, undercut, swept (plus short, buzz, bun, long, spiky).
- Faces: eyes with white, iris, pupil and a highlight, lash line, brows (flat/arched/angry),
  cheeks, nose, ears, jaw. Blinking and talking still work.
- Jules: hoodie, cap, **backpack**, dark jeans. All 12 people (Jules, Mara, Dot*, Rex*,
  Theo*, Kip*, Ines*, Gus*, Wren*, Sal*, Ottilie*, Dev*, Moss*, June*, Rafa*) have new looks.

### Town infill (`scripts/town_infill.gd`)
The grass gaps along every road are filled automatically with: 44 infill shops,
48 taller backdrop buildings behind them, 3 corner marts, 8 parking lots (21 parked cars),
10 alleys (dumpsters, fences, pallets, string lights, a tag), 12 mural walls with benches
and planters, 62 parked bikes. A lot is skipped if it would touch a building or anything
solid, a road or sidewalk, a ramp, stairs, a terrace edge, a rail/ledge/quarter-pipe, a bus
stop, a story spot, an NPC walking path, the plaza, Cafe Row, the depot or College Hill.
So the bus loop and skate lines stay clear. Everything new has collision; buildings have occluders.

### Roof props
Air-conditioner boxes, vent stacks, stair huts and water towers (tank and legs) on roofs are solid now.

## Checks
- `tests/run_checks.sh`: ALL CHECKS PASSED (smoke: npcs=4, town_npcs=10, route_edges=252, bus loop 1428 m).
- `tests/` pytest: 45 passed. `choicescript_tests` pytest: 30 passed; `python3 -m hbt_cs.run --seeds 20 --runs 5`: 20/20 + 20/20, 34/34 checks.
- Last bus is still 23:45. Godot 4.3 is still installed.

## Still placeholder / not done
- Cars don't drive yet (no traffic). Parked cars and bikes only.
- Infill buildings can't be entered, and they have no climb routes (crates/landings) like the original buildings. Their roofs are solid.
- Faces are simple shapes, with no textures or expressions beyond blink, talk and the brow style.
- High quality (bounce light, reflections, volumetric fog) has not been seen on a real graphics card; the bot computer can only run medium in a sensible time.
- The web build stays on low quality (no SSAO/decals in the browser renderer).
- Some streets near crossings still have open grass, where the safety rules said no.

## Files
- Screenshots: `screenshots-town/69–79_before_*.png`, `80–92_after_*.png` (91–92 are new close-ups, after only).
- Video: `renders/characters_and_town_v3.mp4`.
- New code: `scripts/tex_gen.gd`, `scripts/look_pass.gd`, `scripts/town_infill.gd`, `shaders/town_surface.gdshader`, `shaders/town_sky.gdshader`.
- Changed: `person.gd`, `town_art.gd`, `town_builder.gd`, `world_builder.gd`, `day_night.gd`, `art_kit.gd`, `main.gd` (`--bench`, `--shots4`, `--tour4`), looks in `player.gd`, `intro.gd`, `npc_roster.gd`, `town_roster.gd`, `beats.gd` (look copy only), `project.godot` (occlusion culling).
