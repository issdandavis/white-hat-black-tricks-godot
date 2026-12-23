# SALTWATER DECKS — Harbor End Skateboard Shop (Graphy 2, Dec 16 2026)

Shop name **SALTWATER DECKS** ("Shaped · Repaired · Named") is a placeholder; swap freely. Owner/shaper: **Freya Lindqvist** (NPC bible).
Nothing was written to `godot_slice`. godot_slice was not copied (disk tight).

## Install
Copy `files/` into the game as `res://skate_shop/` (keep the internal layout: `skate_shop.tscn`, `skate_shop.gd`, `props/*.glb`, `props/textures/*`).
Verified: the handoff scene loads headless in a clean project (`LOADED children=8 collisions=48 script=true`; 48 = 24 CollisionShape3D nodes counted twice by the search, one per body).

## Contents (tri counts from the *.stats.json files)
| Asset | Tris | Size (m) |
|---|---|---|
| skate_shop_building.glb (shell, storefront, slanted corrugated teal awning, display window, recessed door + OPEN sign, hand-painted sign, sidewalk/curb, mini practice curb + rail, sticker-bombed lamppost + bench, planter, interior cedar walls/ceiling, hours poster, price board) | 2,028 | building footprint 10.24 x 8.24, height 5.75; with sidewalk/street slab extent 15 x 15.3 |
| prop_deck_rack.glb (wall rack, 8 original PG decks: Gull Patrol, Big Swell, Harbor State, Hacker Glyph, Cedar Grain, Tidepool, Ferry Wake, Biscuit) | 2,412 | 3.9 wide, wall-mounted |
| prop_freya_workbench.glb (vice, sandpaper, grip tape roll, parts tray, retired board + goodbye note) | 984 | 2.4 x 0.92 x 1.47 |
| prop_checkout_counter.glb (register, wheel/bearing jar, sticker bin) | 694 | 2.28 x 0.78 x 1.47 |
| prop_skateboard.glb (Gull Patrol) | 476 | 0.80 long, length along local X |
| prop_spare_deck.glb (Ferry Wake, leaning 12 deg) | 228 | ~0.8 tall |
Total ~6,820 tris. Textures 512–1024 px; all original/procedural (see src/gen_textures.py) plus CC0 world-kit materials.

## Prefab
- `skate_shop.tscn`: building + 5 props placed, 24 StaticBody3D colliders (walls x11, roof, ground, sidewalk, bench, lamppost, planter, practice curb, rail, plus one per prop).
- Lights: 4 warm interior pendants, 2 sign spotlights, awning glow, door glow, sodium street lamp (warm ~2200 K pendants vs sodium street, per night rule).
- Night toggle: `skate_shop.night = true/false` or `set_night()`; N key toggles in play. NightLights group holds the exterior/sign lights.
- Orientation: front faces **+Z** (Godot). Door at (2.9, 0.16, 4.0), 1.4 m wide; sidewalk top 0.16 m.
- Freya work station point (prop local): (0, 0, 1.1).

## Shore Drive placement
Put it on the Shore Drive storefront row near Gull Grind / Hookline Auto, front (+Z) facing the street, sidewalk slab flush with the existing sidewalk. Keep Codet's test box (x 0..120, z 0..80) clear. Leave ~2 m clear in front of the practice curb/rail for skating.

## Previews (Godot 4.7.2 Forward+, Vulkan, software render)
previews/skateshop_golden.png, skateshop_window.png, skateshop_night.png, plus skateshop_interior.png, skateshop_props.png, skateshop_door.png, skateshop_bench.png.

## Honest weak spots
- Golden-hour exterior: the display glass is milky/reflective, so the interior barely reads from outside in daylight (it reads fine at night). Lower glass roughness/alpha or add a reflection probe.
- Siding is sage/olive clapboard rather than the requested teal/ochre; teal appears on the awning, door and trim only.
- Side-wall windows are blank pale panes.
- Props are blocky: the vice is a teal cube, the register a black box, the wheel/bearing jar is an oversized cylinder of colored cylinders, and the retired board on the bench reads as a black silhouette; goodbye note is hard to see.
- Deck rack decks are small on a large back wall; wall is otherwise bare.
- Interior is sparse (lots of empty floor) and the skateshop_window shot is taken from inside looking at the deck wall, not through the street window.
- Door is a closed static mesh with no opening logic; entry collider must be opened/removed by Gamer Grok for walk-in.
- Preview ground is a flat placeholder; not placed in the real town yet.
