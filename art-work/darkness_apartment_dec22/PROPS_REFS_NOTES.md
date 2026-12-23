# Photo-referenced apartment props (Dec 22, 2026)

Issac asked: "Look up a bunch of pictures of stuff online and then use those."
This rebuilds the apartment's blocky props as recognisable objects, modelled by eye from the
openly licensed reference photos in \`../refs_apartment_props_dec22/\`.

**Status: built as a separate module, NOT yet swapped into \`apartment.gd\`.** The apartment
playthrough worker was still running its Godot playthrough, so \`apartment.gd\`, \`player.gd\`
and the other scene scripts were left untouched.

## Files

| File | What it is |
|---|---|
| \`scripts/props_refs.gd\` | \`class_name PropsRefs\`. Static builders for every prop. Depends only on Godot, not on builder.gd or apartment.gd. |
| \`scripts/props_preview.gd\` + \`scenes/props_preview.tscn\` | Standalone showroom with all the new props. Does not load apartment.gd. |
| \`shots/props_refs/*.png\` | Preview renders of that showroom. |
| \`assets/props_refs/\` | Reserved for exported .glb copies if wanted later (empty for now; the props are generated in code). |

Preview render command (only when no other Godot render is running):

    cd /workspace/college-hacker-game/art-work/darkness_apartment_dec22
    timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" /workspace/gamedev/bin/godot --path . --rendering-driver opengl3 res://scenes/props_preview.tscn -- --shots

## Props and the photos they follow

All paths are relative to \`../refs_apartment_props_dec22/img/\`. Licences are in \`../refs_apartment_props_dec22/sources.json\`.
No photo is used as a texture. Every material is original: procedural noise for wood, fabric, bread crumb and stone, and labels drawn in code with a made-up brand ("HARBOR LAGER", "PIER 9 AMBER", "GULL PALE ALE"). So there are no licence or look problems from photo textures.

| Prop (builder) | Reference photos | What was taken from them |
|---|---|---|
| Fridge, open and closed (\`PropsRefs.fridge\`) | wiki_refrigerator_1 (open, lit, night), wiki_refrigerator_2 (door bins, eggs), wiki_refrigerator_3 (top-freezer seam, rounded doors), wiki_refrigerator_6 (wire shelves, freezer drawer) | Hollow body with a white liner, a top interior lamp housing, glass shelves with pale front trim, two crisper drawers, clear door bins holding bottles, condiments and eggs, a vertical bar handle on each door, a freezer seam, gasket, magnets, note and photo. Contents: beer bottles, milk carton, leftovers tub, butter, apples, oranges, tomatoes, lettuce, cheese wheel, cans, yoghurt, jars. |
| Beer bottle (\`PropsRefs.beer_bottle\`) | beer_1, wiki_beer_5, wiki_beer_2, wiki_beer_6, wiki_beer_3 | Long-neck profile: straight body, rounded shoulder, long neck, lip ring. Brown or green glass, amber beer inside, body label, neck label, crimped crown cap. |
| Sandwich (\`PropsRefs.sandwich(parent, pos, layers)\`) | sandwich_2 (club cross-section), sandwich_4, sandwich_3, wiki_sandwich_6, wiki_sandwich_4 | Layers: bread, cheese slice, frilly lettuce, tomato slices, folded ham, top bread. \`layers\` 1..4 follows the apartment's sandwich_step (1 bread, 2 +cheese, 3 +lettuce, 4 finished with top slice). |
| Bread slice / loaf (\`bread_slice\`, \`bread_loaf\`) | bread_1, bread_2 | Rounded-square slice with a brown crust rim and pale, slightly domed crumb. Loaf with cut slices leaning on it. |
| Cutting board (\`cutting_board\`) | bread_1 (board with juice groove and plank seams) | Rounded-corner wooden board, juice groove, plank seams. |
| Kitchen run (\`kitchen_run\`) | kitchen_1, kitchen_2, kitchen_3 | Raised-panel doors with round knobs, a three-drawer stack, toe kick, stone counter with a rounded front lip, tile backsplash, upper cabinets with doors and bottom trim, steel sink with a curved faucet and two handles. Front faces -Z. |
| CRT TV and stand (\`crt_tv\`, \`tv_stand\`) | tv_1, tv_2, tv_3, tv_4 | Wood-grain cabinet, dark bezel with silver trim, slightly bulging curved screen, right-hand control panel with two knobs, buttons and speaker slots, tapered back housing, feet. The screen mesh is named \`TVScreen\`. Stand has a shelf with VHS tapes. |
| Couch (\`couch\`) | couch_1, couch_3, lamp_1 | Rounded seat cushions, loose back cushions leaning back, boxed arms with rolled tops, skirt seam, wood feet, two throw pillows, blanket over one arm. |
| Lamps (\`table_lamp\`, \`floor_lamp\`) | lamp_1, lamp_2, lamp_3, apartment_1 | Turned ceramic table-lamp base with a brass ring, slim floor-lamp pole on a round foot, fabric shades with trim rings, spokes and a finial, glowing shade. |
| Books and bookshelf (\`book\`, \`bookshelf\`) | bookshelf_3, bookshelf_4 | Books with separate page blocks, covers and a rounded spine with bands, varied sizes and colours, some leaning, one horizontal stack. Wood case with back panel and plinth. |

Ignored as irrelevant: beer_2 (bottle cap), fridge_2/3/4, wiki_kitchen_1/2/4, wiki_sandwich_1/2/5 (maps), bread_3/4.

## How to swap into apartment.gd (after the apartment worker has finished)

Back up first: \`cp scripts/apartment.gd scripts/apartment.gd.bak_before_props_refs\`.
Add at the top, next to the other preloads:

    const PR := preload("res://scripts/props_refs.gd")

1. **Fridge** (\`_build_kitchen\`, the block starting \`# fridge\`, about lines 280-305).
   Keep the \`fridge\` Node3D, its \`FRIDGE_POS\`, its \`rotation.y = PI\`, the StaticBody and \`fridge_light\`.
   Delete the old body, inside, shelves, food, bottles and door boxes, then add:

       var new_fridge := PR.fridge(fridge, Vector3.ZERO, 0.0)
       fridge_pivot = new_fridge.get_node("FridgeDoorPivot")
       fridge_beer = new_fridge.find_child("FridgeBeer", true, false)

   The new fridge uses the same local convention (front -Z, hinge on the left front edge at about (-0.4, 0, -0.36)),
   and the door opens with a positive \`rotation.y\`, the same as line 715 (\`fridge_pivot.rotation.y = fridge_open * deg_to_rad(110.0)\`).
   \`_take_beer()\` hides \`fridge_beer\`, which still works.

2. **Beer bottle** (\`_beer_bottle\`, about line 345). Replace the body of \`_beer_bottle(parent, pos)\` with:

       return PR.beer_bottle(parent, pos, 0, true)

   \`center_origin = true\` keeps the old origin at mid-body, so the held offset \`Vector3(0, 0.08, 0.03)\` in \`_take_beer\`
   and the table placement in \`_place_food_on_table\` stay correct.

3. **Bread and sandwich steps** (\`_bread_slice\` about line 357, \`_sandwich_advance\` about line 668).
   - \`_bread_slice()\` body: \`return PR.bread_slice()\`. Same centre origin and about the same thickness.
   - Step 2 cheese: replace the cheese box with \`var c := PR.cheese_slice(self, BOARD_POS + Vector3(0, 0.047, 0), 20)\`.
   - Step 3 lettuce: replace the lettuce box with \`var l := PR.lettuce_leaf(self, BOARD_POS + Vector3(0, 0.051, 0), -12)\`.
   - Step 4 top bread: keep it, but raise it to \`BOARD_POS + Vector3(0, 0.066, 0)\` if it sinks into the lettuce.

4. **Held and table sandwich** (\`_make_sandwich_prop\` about line 579, and step 5 in \`_sandwich_advance\`).
   - \`_make_sandwich_prop()\` body: \`return PR.sandwich(null, Vector3.ZERO, 4)\` (origin at the bottom, same as now).
   - Step 5 \`HeldSandwich\`: \`var sw := PR.sandwich(null, Vector3.ZERO, 4)\`, then \`sw.name = "HeldSandwich"\`, then attach as now.

5. **Cutting board and counter items** (\`_build_kitchen\`, "cutting board and sandwich fixings").
   Replace the \`CuttingBoard\` box with \`PR.cutting_board(self, BOARD_POS)\` (origin at the bottom, top at +0.024, same as the old 0.024 box).
   Replace \`BreadBag\` with \`PR.bread_loaf(self, Vector3(3.25, 0.93, 3.15))\`.

6. **Cabinets, counters, uppers** (\`_build_kitchen\`, from "back counter along +z wall").
   The old counter is at \`Vector3(3.75, ..., 3.18)\`, length 4.6, front facing -Z. Hide or delete \`CounterFront\`, \`CounterFrontTop\`,
   the \`CabDoor\`/\`CabHandle\` loop, \`Backsplash\`, \`UpperCab\`, \`UpperCab2\`, and the old sink/faucet, then:

       PR.kitchen_run(self, Vector3(3.75, 0, 3.18), 4.6, 0.64)

   Counter top ends up at about y = 0.905, matching the old 0.905 top, so the board and fixings stay put.
   The sink is at local x = -1.45 (world x about 2.3), the same place as the old sink. Check that the collision of the old
   \`CounterFront\` box is kept (leave that box in place with its mesh hidden: \`get_node("CounterFront").visible = false\`) so Jules still bumps into the counter.

7. **TV** (\`_build_tv\`). Delete \`TVBody\`, \`TVFoot\`, \`TVSpeaker\` and \`TVKnob\`, and the separate \`TVScreen\` quad,
   then \`var tv := PR.crt_tv(self, Vector3(-0.9, 0.52, 3.12), tv_viewport.get_texture())\`.
   The new screen faces -Z, toward the couch, like the old one. Optionally replace \`TVStand\` with \`PR.tv_stand(self, Vector3(-0.9, 0, 3.15))\`.
   Keep \`tv_light\`.

8. **Couch** (\`_build_living_room\`, "couch: seat base..."). Delete \`CouchBase\`, cushions, back, arms and feet,
   and add \`PR.couch(self, Vector3(-0.9, 0, COUCH_Z))\`. Seat cushion top is about y = 0.485, close to \`SEAT_TOP\` 0.47;
   check the seated pose and nudge the couch down by about 0.015 if Jules floats or sinks.
   The couch has its own pillows and blanket, so the old \`Pillow\`/\`Blanket\` can go.

9. **Lamps** (\`_lamp\`). In \`_lamp\`, instead of the old cylinders:
   \`if floor_lamp: PR.floor_lamp(self, pos, shade_color) else: PR.table_lamp(self, pos - Vector3(0, 0, 0), shade_color)\`.
   Keep the \`B.omni\` lights. The table lamp expects \`pos\` at the table top; the old call passes the side-table top (y 0.56).

10. **Bookshelf** (\`_build_living_room\`, "bookshelf on back wall"). Delete \`Bookshelf\`, \`ShelfBoard\` and the \`Book\` loop, then
    \`var bs := PR.bookshelf(self, Vector3(-3.75, 0, -3.25)); bs.rotation_degrees.y = 0\`. Its open side faces +Z (into the room).

After swapping, rerun the playthrough only when no other render is running:

    timeout 2400 xvfb-run -a -s "-screen 0 1280x720x24" /workspace/gamedev/bin/godot --path . --rendering-driver opengl3 -- --playthrough
