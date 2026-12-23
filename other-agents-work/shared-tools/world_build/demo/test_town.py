"""Build plans for the demo "Harbor Mini" test town: 3 x 2 regions of 40 m (120 m x 80 m).

Loosely follows docs/research/harbor_end_town_map.md (Cafe Row, Old Mill Square, College Hill along
Front St; Ferry Landing + Shore Dr on the water). Three builders each own one column:
  cafe_builder   r0_0 Cafe Row          + r0_1 Ferry Landing west (containers, boardwalk)
  plaza_builder  r1_0 Old Mill Square   + r1_1 the pier
  campus_builder r2_0 College Hill      + r2_1 Harbor Transit stop / east shore
Coordinates: metres, +x east, +z south. Steps marked border=True touch a seam band (they need seam
leases and are retried on seam conflicts). hold_s keeps the seam for a moment after the batch (as if the
agent were still doing border work), which makes the bus-stop race below a guaranteed collision. Real art-work props are used where they exist; town-scale
pieces use the builtin placeholder kit.
"""

CAFE = "props/cafe/"
HOBBY = "props/hobby/"
GULL = "props/gull/gull.glb"

STREET_Z = 34      # Front St centre line
SHORE_Z = 52       # Shore Dr centre line


def P(asset, x, z, y=0.0, rot=0.0, tags=(), solid=True, **kw):
    op = {"type": "place", "asset": asset, "pos": [x, y, z], "rot_y": rot, "tags": list(tags), "solid": solid}
    op.update(kw)
    return op


def Z(zone, x0, z0, x1, z1):
    return {"type": "paint_zone", "zone": zone, "rect": [x0, z0, x1, z1]}


def PATH(pid, kind, width, pts, tags=()):
    return {"type": "add_path", "id": pid, "kind": kind, "width": width, "points": pts, "tags": list(tags)}


def NPC(arch, x, z, count=1, tags=()):
    return {"type": "spawn_npc", "archetype": arch, "pos": [x, 0, z], "count": count, "tags": list(tags)}


def street_band(x0, x1):
    """Front St cross-section for one region (zones only)."""
    return [Z("sidewalk", x0, 29, x1, 31), Z("road", x0, 31, x1, 37), Z("sidewalk", x0, 37, x1, 40)]


def shore_band(x0, x1):
    return [Z("waterfront", x0, 40, x1, 49), Z("road", x0, 49, x1, 55), Z("waterfront", x0, 55, x1, 60),
            Z("water", x0, 60, x1, 80)]


def cafe_table(x, z, items):
    ops = [P("builtin:table", x, z, tags=["prop", "cafe"])]
    for i, (asset, dx, dz) in enumerate(items):
        ops.append(P(CAFE + asset, x + dx, z + dz, y=0.95, tags=["prop", "cafe"], solid=False))
    return ops


PLANS = {
    "cafe_builder": [
        # --- r0_0 Cafe Row ------------------------------------------------------------------
        {"region": "r0_0", "label": "zones", "border": True,
         "ops": [Z("caferow", 0, 0, 40, 29)] + street_band(0, 40)},
        {"region": "r0_0", "label": "shops", "ops": [
            P("builtin:shop", 9, 9, tags=["shop", "building"]),        # Harbor Coin Laundry
            P("builtin:shop", 20, 9, tags=["shop", "building"]),       # Cafe Row Coffee
            P("builtin:shop", 31, 9, tags=["shop", "building"]),       # Pixel Arcade
        ]},
        {"region": "r0_0", "label": "cafe_terrace", "ops":
            cafe_table(16, 19, [("cafe_cup_saucer.glb", -0.2, 0.1), ("cafe_sugar_jar.glb", 0.2, -0.1)]) +
            cafe_table(20, 19, [("cafe_togo_cup.glb", 0.0, 0.0), ("cafe_napkin_holder.glb", 0.25, 0.2)]) +
            cafe_table(24, 19, [("cafe_menu_card.glb", 0.0, 0.0), ("cafe_tip_jar.glb", -0.25, 0.15)])},
        {"region": "r0_0", "label": "street_kit", "ops": [
            P("builtin:lamp", 6, 28, tags=["lamp", "street"]), P("builtin:lamp", 18, 28, tags=["lamp", "street"]),
            P("builtin:lamp", 30, 28, tags=["lamp", "street"]),
            P("builtin:bench", 12, 26, tags=["bench", "street"]), P("builtin:bench", 26, 26, tags=["bench", "street"]),
            P("builtin:planter", 9, 23, tags=["street"]), P("builtin:tree", 4, 20, tags=["tree", "nature"]),
        ]},
        {"region": "r0_0", "label": "npcs", "ops": [
            NPC("barista.cafe_row", 20, 15), NPC("student.regular", 18, 21, count=2), NPC("shopkeeper.laundry", 9, 15)]},
        {"region": "r0_0", "label": "front_st_west", "border": True,
         "ops": [PATH("front_st_w", "road", 6, [[2, STREET_Z], [40, STREET_Z]])]},
        {"barrier": "bus_stop"},
        {"region": "r0_0", "label": "bus_shelter_west", "border": True, "hold_s": 0.4,
         "ops": [P("builtin:bus_shelter", 37.5, 27, tags=["street"])]},
        # --- r0_1 Ferry Landing west -----------------------------------------------------------
        {"region": "r0_1", "label": "zones", "border": True, "ops": shore_band(0, 40)},
        {"region": "r0_1", "label": "shore_dr_west", "border": True,
         "ops": [PATH("shore_dr_w", "road", 6, [[2, SHORE_Z], [40, SHORE_Z]])]},
        {"region": "r0_1", "label": "yard", "ops": [
            P("builtin:container", 14, 46.5, tags=["prop", "yards"], solid=True),
            P("builtin:crate", 23, 45.5, tags=["prop"]), P("builtin:crate", 24.3, 45.5, tags=["prop"]),
            P(GULL, 18, 57, tags=["nature", "gull"], solid=False),
            P("builtin:bench", 30, 57, tags=["bench", "street"]),
            NPC("neighbor.fisher", 26, 58)]},
    ],
    "plaza_builder": [
        # --- r1_0 Old Mill Square ----------------------------------------------------------------
        {"region": "r1_0", "label": "zones", "border": True,
         "ops": [Z("downtown", 40, 0, 80, 29), Z("plaza", 46, 6, 74, 27)] + street_band(40, 80)},
        {"region": "r1_0", "label": "civic", "ops": [P("builtin:building", 60, 9, tags=["building"])]},
        {"region": "r1_0", "label": "skate_plaza", "ops": [
            P("builtin:ledge", 52, 17, tags=["skate"]), P("builtin:ledge", 68, 17, tags=["skate"]),
            P("builtin:rail", 60, 22, tags=["skate"]),
            P("builtin:planter", 49, 9, tags=["street"]), P("builtin:tree", 49, 9, y=0.7, tags=["tree", "nature"], solid=False),
            P("builtin:planter", 71, 9, tags=["street"]), P("builtin:tree", 71, 9, y=0.7, tags=["tree", "nature"], solid=False),
            P("builtin:bench", 55, 25, tags=["bench", "street"]), P("builtin:bench", 65, 25, tags=["bench", "street"])]},
        {"region": "r1_0", "label": "busker", "ops": [
            P(HOBBY + "practice_amp.glb", 48, 24, rot=20, tags=["prop"]),
            P(HOBBY + "guitar_case_electric.glb", 49.2, 24.6, tags=["prop"], solid=False),
            NPC("neighbor.busker", 48.5, 23), NPC("student.skater", 60, 18.5, count=3)]},
        {"region": "r1_0", "label": "front_st_mid", "border": True,
         "ops": [PATH("front_st_m", "road", 6, [[40, STREET_Z], [80, STREET_Z]]),
                 PATH("dock_rd_n", "road", 6, [[60, STREET_Z], [60, 40]])]},
        {"barrier": "bus_stop"},
        {"region": "r1_0", "label": "bus_shelter_east", "border": True, "hold_s": 0.4,
         "ops": [P("builtin:bus_shelter", 42.5, 27, tags=["street"])]},
        # --- r1_1 the pier ------------------------------------------------------------------------
        {"region": "r1_1", "label": "zones", "border": True, "ops": shore_band(40, 80) + [Z("plaza", 57, 60, 63, 77)]},
        {"region": "r1_1", "label": "roads", "border": True, "ops": [
            PATH("dock_rd_s", "road", 6, [[60, 40], [60, SHORE_Z]]),
            PATH("shore_dr_m", "road", 6, [[40, SHORE_Z], [80, SHORE_Z]]),
            PATH("pier_walk", "footpath", 4, [[60, 55], [60, 75]])]},
        {"region": "r1_1", "label": "pier", "ops": [
            P(GULL, 58.2, 70, rot=90, tags=["nature", "gull"], solid=False),
            P(GULL, 61.8, 66, rot=200, tags=["nature", "gull"], solid=False),
            P("builtin:lamp", 57.5, 62, tags=["lamp", "street"]), P("builtin:lamp", 62.5, 74, tags=["lamp", "street"]),
            NPC("neighbor.ferry_worker", 61, 72), NPC("jogger.pier", 59, 64)]},
    ],
    "campus_builder": [
        {"probe_claim": "r2_1"},   # expected to bounce off the ghost's lease
        # --- r2_0 College Hill ----------------------------------------------------------------------
        {"region": "r2_0", "label": "zones", "border": True,
         "ops": [Z("college", 80, 0, 120, 29), Z("grass", 88, 14, 112, 26)] + street_band(80, 120)},
        {"region": "r2_0", "label": "halls", "ops": [
            P("builtin:building", 92, 8, tags=["building"]), P("builtin:building", 108, 8, tags=["building"])]},
        {"region": "r2_0", "label": "quad", "ops": [
            P("builtin:tree", 90, 16, tags=["tree", "nature"]), P("builtin:tree", 110, 16, tags=["tree", "nature"]),
            P("builtin:tree", 90, 24, tags=["tree", "nature"]), P("builtin:tree", 110, 24, tags=["tree", "nature"]),
            P("builtin:lamp", 97, 20, tags=["lamp", "street"]), P("builtin:lamp", 103, 20, tags=["lamp", "street"]),
            PATH("quad_walk", "footpath", 3, [[100, 13], [100, 31]]),
            NPC("student.walker", 95, 22, count=3), NPC("librarian.learning_commons", 105, 22)]},
        {"region": "r2_0", "label": "front_st_east", "border": True,
         "ops": [PATH("front_st_e", "road", 6, [[80, STREET_Z], [118, STREET_Z]])]},
        # --- r2_1 east shore --------------------------------------------------------------------------
        {"region": "r2_1", "label": "zones", "border": True, "ops": shore_band(80, 120)},
        {"region": "r2_1", "label": "shore_dr_east", "border": True,
         "ops": [PATH("shore_dr_e", "road", 6, [[80, SHORE_Z], [118, SHORE_Z]])]},
        {"region": "r2_1", "label": "transit", "ops": [
            P("builtin:bus_shelter", 100, 47, tags=["street"]), P("builtin:lamp", 94, 47, tags=["lamp", "street"]),
            P("builtin:bench", 106, 57, tags=["bench", "street"]), NPC("bus_driver.harbor_transit", 100, 45, count=2)]},
        {"replay": "transit"},     # simulate a crash + blind retry of the same batch: must not duplicate
    ],
}

STYLE_RULES = {"rules": [
    {"id": "trees_on_soft_ground", "type": "tag_allowed_zones", "tag": "tree",
     "zones": ["grass", "park", "plaza", "caferow", "college", "downtown"]},
    {"id": "nothing_solid_in_water", "type": "zone_forbids_tags", "zone": "water",
     "tags": ["building", "bench", "shop"], "severity": "error"},
    {"id": "lamp_spacing", "type": "min_spacing", "tag": "lamp", "meters": 5},
    {"id": "everything_tagged", "type": "require_any_tag",
     "tags": ["prop", "building", "shop", "street", "nature", "skate", "lamp", "bench", "tree"]},
    {"id": "npcs_on_walkable", "type": "npc_allowed_zones",
     "zones": ["sidewalk", "plaza", "caferow", "downtown", "college", "grass", "waterfront", "park"]},
]}
