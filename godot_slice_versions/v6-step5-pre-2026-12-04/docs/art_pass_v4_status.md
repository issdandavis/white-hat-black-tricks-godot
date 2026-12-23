# Harbor End art pass (v4), status as of Fri Dec 4, 2026 (PT)

Backup of the game before this pass: `../godot_slice_versions/v4-pre-graphics-2026-12-04/`.

## What changed (plain words)
- **Buildings are real buildings now, not boxes.** Every one of the 60 town buildings (plus the
  shops across from Cafe Row and a new row of apartments behind it) is built from parts:
  - white "concrete" corners, floor lines and roof edges
  - window rows with frames and sills; at night about half of them glow warm
  - shop fronts with big windows, a door, a coloured sign board and a striped awning
  - roof clutter: AC units, vent pipes, stair huts, water tanks on legs, antennas
- **Different kinds of buildings per area.** Larkspur Heights has houses with pointed coloured
  roofs, porches, shutters, chimneys and hedges. Harbor State has college buildings with
  columns, steps and a little clock tower. Cedar Spur Yards has ribbed warehouses with
  saw-tooth roofs and roll-up doors.
- **Three hero spots:**
  - **Cafe Row:** trim on the laundromat/apartment and the cafe, a striped laundromat awning,
    a water tank above the block, a chalkboard sign and planters at Mara's cafe, low-poly
    trees, curbs, full storefronts across the street, and a skyline behind.
  - **Old Mill Square skate plaza:** tile lines, a coral-and-gold border, coral copings on
    every ledge, a sign gateway, lantern masts, benches, planters with trees, and a proper mill
    wheel over a water trough.
  - **Harbor State College:** a big gate with banners at the top of the Hill Stairs, quad
    paths, a fountain with benches, tree rows, lantern masts and hedges.
- **Streets:** curbs, zebra crossings at every crossing, new lamp posts with arms and little
  banners, benches, flower planters, three kinds of low-poly trees, and new bus shelters
  with a glowing ad panel.
- **Skate rails and ledges are painted** coral (with gold ends on ledges), so the things you
  can ride stand out like in a Mirror's Edge-style city. They glow a little at night.
- **Lighting:**
  - a crisper sun with stronger shadows by day
  - a small moon at night
  - more glow on signs and windows at night
  - slightly punchier colours at night
  - lighter fog so the town is less hazy
- **Graphics quality setting (F2 in game):**
  - **low** is the browser build: no extra shadow tricks.
  - **medium** adds soft contact shadows. The bot's videos and screenshots use this one.
  - **high** is the default on a real PC: adds bounced light and global lighting.
  - The choice is saved.
- **Characters:** limbs, bodies and heads are faceted low-poly shapes instead of smooth pills.
  It's the same rig, so animations, skating and sitting all still work.

## Still placeholder
- Characters are only a little different: same proportions, no new clothes or faces.
- Building insides exist only on Cafe Row. Roof props have no collision, so you can walk
  through a vent on a roof.
- The town layout didn't change: there's still lots of grass between buildings in places.
- There are no textures (it's all flat colour, which is on purpose for this style), no cars
  driving, and no rain.

## Honest limits
- The bot computer has no graphics card. All captures are software-rendered on "medium",
  so "high" (global lighting) has **not** been seen in a screenshot. Try F2 on your PC and
  tell us if it looks off.
- The browser build runs on "low": no contact shadows or bounce light, and simpler glow.

## Files
- New code: `scripts/art_kit.gd` (mesh kit) and `scripts/town_art.gd` (buildings, street
  kit, hero spots).
- Changed: `town_builder.gd`, `world_builder.gd` (trees and storefronts handed to the art
  code; spots and signs unchanged), `day_night.gd` (lighting + quality), `person.gd`
  (faceted shapes), `main.gd` (F2 + the `--shots3` before/after mode).
- Asset and license log: `docs/art_assets_and_licenses.md` (everything is our own code).
- Before/after screenshots: `../screenshots-town/47–57` (before) and `58–68` (after), with
  the same camera, time and spot in each pair.
- Tour video: `../renders/open_world_tour_v2.mp4`.
