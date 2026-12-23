import json, math
SW_S, SW_N = -1.5, 10.5
N = {}
def node(i, district, zone, x, z, frame="world", **kw):
    d = {"district": district, "zone": zone, "pos": [x, z], "frame": frame}
    d.update(kw); N[i] = d

# campus_classes (west end of Front St: the walk up to Harbor State via the west corridor)
node("campus_gate_w", "campus_classes", "campus_walk_west", -36.0, SW_S)
# cafe_row south sidewalk
node("bus_stop_s", "cafe_row", "cafe_row_bus_stop", -13.5, -2.5)
node("cw_cafe_s", "front_st_corridor", "crosswalk_cafe_row_south", -0.5, SW_S)
node("cafe_tables", "cafe_row", "cafe_row_outdoor_tables", 3.0, -2.6)
node("stairs_3a", "cafe_row", "apartment_3a_stairs", 7.2, SW_S)
node("cafe_door", "cafe_row", "cafe_row_coffee_door", 15.0, -2.3, door_of="cafe_row_coffee")
node("pawn_door", "cafe_row", "harbor_pawn_door", 30.0, -2.4, door_of="harbor_pawn")
node("skate_gate", "front_st_corridor", "skatepark_street_gate", 40.0, -2.3, door_of="skatepark")
# north sidewalk (Pixel Arcade side)
node("arcade_front", "cafe_row", "pixel_arcade_front", -16.0, 10.6)
node("cw_cafe_n", "front_st_corridor", "crosswalk_cafe_row_north", -0.5, SW_N)
node("north_walk_e", "front_st_corridor", "front_st_north_sidewalk", 15.0, SW_N)
# interiors (room-local, Interiors.BASE scenes)
node("cafe_inside", "cafe_row", "cafe_row_coffee_interior", 0.0, 3.4, frame="interior_local", interior="cafe_row_coffee")
node("pawn_inside", "cafe_row", "harbor_pawn_interior", 0.0, 3.0, frame="interior_local", interior="harbor_pawn")
node("park_spawn", "harbor_skatepark", "park_entrance", 0.0, 15.5, frame="park_local", interior="skatepark")
# park zones: first slot of SkateparkNpcCast.ZONE_SLOTS (room-local)
for zid, (x, z) in {"flatground_warmup": (-10.5, 15.8), "bowl_lip": (-18.2, -7.8), "rail_bench_overlook": (12.2, 14.5),
                    "boombox_curb": (-17.2, 15.4), "ramp_deck": (4.5, -14.5), "snack_shade": (-6.0, -17.4)}.items():
    node("park_" + zid, "harbor_skatepark", zid, x, z, frame="park_local", interior="skatepark")

E = []
def dist(a, b):
    return math.hypot(N[a]["pos"][0]-N[b]["pos"][0], N[a]["pos"][1]-N[b]["pos"][1])
def edge(a, b, kind="walk", length=None, **kw):
    d = {"a": a, "b": b, "kind": kind, "len": round(length if length is not None else dist(a, b), 3)}
    d.update(kw); E.append(d)

south = ["campus_gate_w", "bus_stop_s", "cw_cafe_s", "cafe_tables", "stairs_3a", "cafe_door", "pawn_door", "skate_gate"]
for a, b in zip(south, south[1:]): edge(a, b)
north = ["arcade_front", "cw_cafe_n", "north_walk_e"]
for a, b in zip(north, north[1:]): edge(a, b)
edge("cw_cafe_s", "cw_cafe_n", "cross", crosswalk="cw_cafe_row")
edge("cafe_door", "cafe_inside", "door", 2.0)
edge("pawn_door", "pawn_inside", "door", 2.0)
edge("skate_gate", "park_spawn", "portal", 3.0)
for z in ["flatground_warmup", "bowl_lip", "rail_bench_overlook", "boombox_curb", "ramp_deck", "snack_shade"]:
    edge("park_spawn", "park_" + z, "walk")

clips = {"walk": "UAL1_Walk_Loop", "walk_carry_board": "UAL2_Walk_Carry_Loop", "wait": "UAL1_Idle_Loop",
         "jog": "UAL1_Jog_Fwd_Loop"}
C = {
 "idle_stand": "UAL1_Idle_Loop", "talk": "UAL1_Idle_Talking_Loop", "sit": "UAL1_Sitting_Idle_Loop",
 "sit_talk": "UAL1_Sitting_Talking_Loop", "snack": "UAL2_Consume", "phone": "UAL2_Idle_TalkingPhone_Loop",
 "watch": "UAL2_Idle_FoldArms_Loop", "ledge": "UAL2_Idle_Rail_Loop", "skate": "134_06", "warm": "111_32",
 "dance": "UAL1_Dance_Loop", "boombox": "82_05", "work": "UAL1_Interact", "serve": "UAL2_Walk_Carry_Loop",
 "wave": "100STYLE_Waving_FW", "rushed": "100STYLE_Rushed_FW", "phonewalk": "100STYLE_OnPhoneLeft_FW",
 "yes": "UAL2_Yes", "carry": "UAL2_Walk_Carry_Loop", "formal": "UAL1_Walk_Formal_Loop",
}
def S(n, act, clip, mode="walk", absent=False):
    d = {"node": n, "activity": act, "clip": C[clip], "mode": mode}
    if absent: d["absent"] = True
    return d

cast = []
def npc(i, name, kind, role, home, speed, sched, skate=3.0):
    cast.append({"npc_id": i, "name": name, "kind": kind, "role": role, "home": home,
                 "speed_mps": speed, "skate_speed_mps": skate, "schedule": sched})

B = ["morning_pre_class", "midday_class_bell_rush", "afternoon_cafe_row_hangout", "dusk_string_lights"]
def sched(*rows): return dict(zip(B, rows))

# 8 skaters (ids match skatepark_roster_and_reactions.json cast).
# Slots = MASTER_ROADMAP_DEC18.md 4.2: morning pre-class (park flat warm-up), midday class-bell rush
# (Front St / Cafe Row), afternoon Cafe Row hangout, dusk string-light session (park).
npc("marisol", "Marisol Vega", "skater", "bowl local", "stairs_3a", 1.4, sched(
    S("park_flatground_warmup", "warming_up", "warm", "skate"),
    S("campus_gate_w", "in_class", "formal"),
    S("cafe_tables", "hangout", "sit_talk"),
    S("park_bowl_lip", "skating", "skate", "skate")))
npc("theo_k", "Theo Kang", "skater", "street / rail skater", "campus_gate_w", 1.4, sched(
    S("cafe_door", "coffee_before_class", "phonewalk"),
    S("stairs_3a", "class_bell_street_skate", "carry", "skate"),
    S("cafe_tables", "hangout", "sit_talk"),
    S("park_rail_bench_overlook", "sitting_ledge", "ledge")))
npc("priya", "Priya Raman", "skater", "filmer", "campus_gate_w", 1.35, sched(
    S("park_rail_bench_overlook", "filming_warmup", "phone"),
    S("arcade_front", "class_bell_filming", "phone"),
    S("cafe_tables", "filming", "phone"),
    S("park_bowl_lip", "filming", "phone")))
npc("gus", "Gus Okafor", "skater", "boombox DJ", "park_boombox_curb", 1.3, sched(
    S("park_boombox_curb", "resting_boombox", "boombox"),
    S("park_boombox_curb", "resting_boombox", "boombox"),
    S("cafe_tables", "playing_tunes", "boombox"),
    S("park_boombox_curb", "resting_boombox", "boombox")))
npc("june", "June Park", "skater", "hype friend", "stairs_3a", 1.45, sched(
    S("park_flatground_warmup", "warming_up", "warm", "skate"),
    S("campus_gate_w", "in_class", "formal"),
    S("pawn_door", "hangout", "talk"),
    S("park_ramp_deck", "skating", "skate", "skate")))
npc("dev", "Dev Osei", "skater", "older mentor", "cafe_inside", 1.25, sched(
    S("cafe_inside", "morning_coffee", "snack"),
    S("park_snack_shade", "snacking", "snack"),
    S("cafe_inside", "coffee_break", "sit_talk"),
    S("park_rail_bench_overlook", "watching_bowl", "watch")))
npc("lena", "Lena Fischer", "skater", "beginner regular", "campus_gate_w", 1.35, sched(
    S("campus_gate_w", "early_class", "rushed"),
    S("bus_stop_s", "class_bell_walk", "phonewalk"),
    S("cafe_tables", "snack_break", "snack"),
    S("park_flatground_warmup", "skating", "skate", "skate")))
npc("nico", "Nico Alvarez", "skater", "ramp local", "north_walk_e", 1.4, sched(
    S("park_ramp_deck", "warming_up", "warm", "skate"),
    S("campus_gate_w", "in_class", "formal"),
    S("cafe_door", "hangout", "talk"),
    S("park_rail_bench_overlook", "sitting_ledge", "ledge")))
# 5 town / cafe locals
npc("mara_barista", "Mara (barista)", "town", "barista", "cafe_door", 1.3, sched(
    S("cafe_inside", "opening_shift", "serve"),
    S("cafe_inside", "barista_shift", "serve"),
    S("cafe_tables", "clearing_tables", "work"),
    S("cafe_inside", "closing_shift", "serve")))
npc("ada_commuter", "Ada Lin", "town", "student commuter", "campus_gate_w", 1.5, sched(
    S("bus_stop_s", "waiting_bus", "phonewalk"),
    S("arcade_front", "class_bell_rush", "rushed"),
    S("cw_cafe_s", "heading_to_cafe", "phonewalk"),
    S("bus_stop_s", "last_bus", "phone")))
npc("ben_commuter", "Ben Ito", "town", "student commuter", "north_walk_e", 1.45, sched(
    S("arcade_front", "morning_arcade", "idle_stand"),
    S("cafe_inside", "class_bell_coffee", "sit_talk"),
    S("cafe_tables", "hangout", "sit"),
    S("park_snack_shade", "watching_session", "watch")))
npc("vic_shopkeeper", "Vic (pawn shop)", "town", "shopkeeper", "pawn_door", 1.2, sched(
    S("pawn_door", "opening_shop", "work"),
    S("pawn_inside", "shop_shift", "idle_stand"),
    S("pawn_door", "sweeping_front", "work"),
    S("pawn_inside", "closing_shop", "idle_stand")))
npc("rio_busker", "Rio Santos", "town", "busker", "arcade_front", 1.3, sched(
    S("arcade_front", "setting_up", "carry"),
    S("north_walk_e", "busking", "dance"),
    S("cw_cafe_n", "busking_corner", "dance"),
    S("cafe_tables", "listening_to_crew", "sit_talk")))

cfg = {
 "schema_version": "milestone1_town_schedules/1.0",
 "blocks": {
   "morning_pre_class": {"label": "Morning pre-class session", "clock": "07:30", "start_min": 420, "end_min": 540, "duration_s": 300.0, "park_phase": "morning", "busy_spot": "harbor_skatepark/flatground_warmup"},
   "midday_class_bell_rush": {"label": "Midday class-bell rush", "clock": "12:00", "start_min": 540, "end_min": 870, "duration_s": 300.0, "park_phase": "midday", "busy_spot": "front_st_corridor+cafe_row street curbs/ledges"},
   "afternoon_cafe_row_hangout": {"label": "Afternoon Cafe Row hangout", "clock": "15:30-17:30", "start_min": 870, "end_min": 1110, "duration_s": 300.0, "park_phase": "golden_hour", "busy_spot": "cafe_row outdoor tables / cafe front"},
   "dusk_string_lights": {"label": "Dusk string-light session", "clock": "19:00", "start_min": 1110, "end_min": 1440, "duration_s": 300.0, "park_phase": "dusk", "busy_spot": "harbor_skatepark boombox curb / ledges"}},
 "slot_aliases": {"morning": "morning_pre_class", "midday": "midday_class_bell_rush", "golden_hour": "afternoon_cafe_row_hangout", "golden": "afternoon_cafe_row_hangout", "dusk": "dusk_string_lights"},
 "districts": {
   "harbor_skatepark": {"label": "Harbor End Skatepark (live build: 'Cafe Row Skatepark', Interiors door 'skatepark' at Front St x 40)", "frame": "park_local"},
   "front_st_corridor": {"label": "Front St sidewalks, crosswalks and traffic lane", "frame": "world"},
   "cafe_row": {"label": "Cafe Row outdoor tables, sidewalk, cafe / pawn interiors, Pixel Arcade front", "frame": "world"},
   "campus_classes": {"label": "Harbor State College class commute (west end of Front St)", "frame": "world"}},
 "geometry": {"front_st_c": 4.5, "front_st_half_w": 4.5, "sidewalk_south_z": SW_S, "sidewalk_north_z": SW_N,
   "front_st_oneway_eastbound": True, "doors": {
     "cafe_row_coffee": [15.0, -3.3], "harbor_pawn": [30.0, -3.4], "skatepark": [40.0, -3.4]},
   "door_hours_min": {"cafe_row_coffee": [360, 1380], "harbor_pawn": [600, 1260], "skatepark": [0, 1441]},
   "interior_base": [-5000.0, 0.0, 5000.0]},
 "crosswalks": {"cw_cafe_row": {"name": "Cafe Row", "x": -0.5, "road_c": 4.5, "road_half_w": 4.5,
    "half_band_m": 1.6, "south": "cw_cafe_s", "north": "cw_cafe_n"}},
 "tuning": {"min_vehicle_gap_m": 14.0, "walk_speed_mps": 1.4, "skate_speed_mps": 3.0,
    "depart_jitter_s": 6.0, "player_near_miss_m": 1.5, "player_collision_m": 0.6},
 "clips": clips, "nodes": N, "edges": E, "cast": cast,
}
out = "/workspace/shared-tools/skatepark_npcs/data/milestone1_town_schedules.json"
json.dump(cfg, open(out, "w"), indent=1, sort_keys=True)
print("wrote", out, len(N), "nodes", len(E), "edges", len(cast), "npcs")
