"""Writes districts/origin_seeds.json: the three seeded origins (SWTOR origin-world starts + Dragon Age: Origins
prologue seeds, adapted to Harbor End). Heights come from terrain/valley_heightmap.r16 (bilinear, same maths as
WKHeightmap.height_at); districts from district_query.py. Graphy 2 World Graphics Kit, ours (Dec 10)."""
import json, math, os, struct
import numpy as np
from district_query import query
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
meta = json.load(open(os.path.join(KIT, "terrain", "heightmap_meta.json")))
H = np.fromfile(os.path.join(KIT, "terrain", "valley_heightmap.r16"), dtype="<u2").reshape(meta["height"], meta["width"]).astype(np.float64)
H = meta["min_elevation_m"] + H / 65535.0 * (meta["max_elevation_m"] - meta["min_elevation_m"])
def y_at(x, z):
    fx = (x - meta["min_x"]) / meta["spacing_m"]; fz = (z - meta["min_z"]) / meta["spacing_m"]
    fx = min(max(fx, 0), meta["width"] - 1.001); fz = min(max(fz, 0), meta["height"] - 1.001)
    c, r = int(fx), int(fz); tx, tz = fx - c, fz - r
    return float(H[r, c] * (1 - tx) * (1 - tz) + H[r, c + 1] * tx * (1 - tz) + H[r + 1, c] * (1 - tx) * tz + H[r + 1, c + 1] * tx * tz)
def P(x, z, up=0.0, floor=None):
    y = (floor if floor is not None else y_at(x, z)) + up
    return [round(x, 2), round(y, 2), round(z, 2)]
def yaw_to(a, b):  # degrees, Godot rotation.y that turns +Z toward b
    return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
def cb(cid, xz, kind, note, up=0.0, floor=None):
    return {"id": cid, "district": query(*xz)[0], "xyz": P(xz[0], xz[1], up, floor), "kind": kind, "note": note}
NOOK_FLOOR = 0.05   # BackroomNook floor top (town pad y = 0)

origins = []
# 1 Harbor Flats Local ------------------------------------------------------------------------------------------
sp = (-14.0, -431.0)
origins.append({
    "id": "harbor_flats_local", "name": "Harbor Flats Local", "variant": 0,
    "pitch": "Born on the Flats. Your family's repair shed is your whole world until a city alert on the shed radio says a Spirewater port contractor is hiring kids who 'know machines'. (Dwarf Commoner / Trooper on Ord Mantell energy: working-class, practical, rough start.)",
    "seed_refs": ["DA:O Dwarf Commoner (casteless, crime-lord errands, prove yourself by actions)", "SWTOR Trooper (practical start on a contested world)"],
    "starting_district": "industrial_flats",
    "spawn": {"xyz": P(*sp), "yaw_deg": yaw_to(sp, (60, -430)), "facing": "east, toward the water tower (red beacon)"},
    "opening_room": {"name": "family repair shed (industrial_utility_shed at -22,-432)", "lighting": "mercury work light #D9F2E6 + grey overcast through the roll door; one warm radio dial practical",
                      "props": ["origin_locker_trunk (variant 0)", "industrial_utility_shed", "utility_box_pair", "tv_news_monitor as a shop-radio/TV on a bench (optional)"]},
    "mood": {"world_lighting": 0, "name": "PNW_OVERCAST", "tint": "#9FB1A8", "grade": "cool sage, low saturation, high contrast on rust", "time": "07:10"},
    "camera_open": {"preset": "doorway_reveal", "from_xyz": P(-8.0, -431.0, 1.65), "look_xyz": P(-20.0, -432.0, 1.2), "fov": 50, "note": "from outside the roll door, push in on the player at the bench"},
    "clothing_accent": {"colour": "#C8642D", "secondary": "#22304A", "emblem": "tide wave + anchor (origin_trims row 0)", "where": "work-jacket patch, beanie, deck grip tape"},
    "origin_prop": {"prop": "origin_locker_trunk", "variant": 0, "xz": [-18.5, -429.0], "rot_y": 90.0},
    "callbacks": [
        cb("flats_tide_stencil_water_tower", (60, -430), "stencil", "rust-orange tide-wave stencil at the water tower ladder base; family tag from 'before'", up=0.0),
        cb("flats_ticker_mention", (60.9, 133.6), "screen_text", "café TV ticker line about the ferry/port the shed radio mentioned (HARBOR NEWS)", up=1.86),
        cb("flats_bridge_padlock", (-177.0, 124.0), "prop_decal", "orange padlock with the anchor tag on the creek footbridge rail", up=1.0),
        cb("flats_heron_blind_rope", (-342.0, -753.0), "prop_decal", "your dad's knot on the heron-blind rope; NPC remembers him", up=0.5),
        cb("flats_ridge_cairn_charm", (-410.83, 796.91), "prop_decal", "anchor charm tied to the lantern cairn (seen gold at night)", up=1.6),
        cb("flats_campus_maintenance_door", (708.0, 79.5), "door_sign", "Campus Hill maintenance door the Flats kid can open (staff-only sign, orange trim)", up=1.2),
    ],
})
# 2 Campus Hill Scholar -----------------------------------------------------------------------------------------
sp = (708.0, 85.0)
origins.append({
    "id": "campus_hill_scholar", "name": "Campus Hill Scholar", "variant": 1,
    "pitch": "Scholarship kid, move-in day at Harbor State. The dorm TV runs a Spirewater city alert on loop; your new RA is weirdly interested in your entrance-exam score. (Circle Mage / Jedi Consular on Tython energy: sheltered institution, a final test, watched by authority.)",
    "seed_refs": ["DA:O Mage (Circle tower, final test, watched by templars)", "SWTOR Jedi Consular (academy world, wisdom and diplomacy)"],
    "starting_district": "campus_hill",
    "spawn": {"xyz": P(*sp), "yaw_deg": yaw_to(sp, (762, 110)), "facing": "east-south-east, the 34 m bell tower over the dorm roofline"},
    "opening_room": {"name": "dorm lawn and lobby (district building at 708,67)", "lighting": "golden hour, warm-white banner lanterns #FFD9A8 coming on, lobby TV glow inside",
                      "props": ["origin_locker_trunk (variant 1)", "campus_banner_post", "tv_news_monitor in the lobby"]},
    "mood": {"world_lighting": 1, "name": "GOLDEN_HOUR", "tint": "#FFD9A8", "grade": "warm, soft, sandstone highlights; crimson + gold accents", "time": "18:40"},
    "camera_open": {"preset": "table_two_shot", "from_xyz": P(714.0, 90.0, 1.6), "look_xyz": P(708.0, 83.0, 1.1), "fov": 40, "note": "two-shot: player + RA over the trunk, bell tower in the gap"},
    "clothing_accent": {"colour": "#D6AC48", "secondary": "#60141E", "emblem": "open book under laurel (origin_trims row 1)", "where": "lanyard, scarf stripe, notebook sticker"},
    "origin_prop": {"prop": "origin_locker_trunk", "variant": 1, "xz": [708.0, 82.0], "rot_y": 0.0},
    "callbacks": [
        cb("scholar_banner_laurel", (626.0, 104.0), "banner", "laurel emblem on the banner-post path, crimson/gold", up=3.0),
        cb("scholar_wetland_sample_station", (-230.0, -640.0), "prop", "Harbor State water-sample station at the boardwalk start, laurel sticker, your lab partner's notes", up=0.9),
        cb("scholar_ridge_benchmark", (-405.0, 790.0), "plaque", "geology-dept survey benchmark disc at the overlook, engraved with the scholarship's founding year", up=0.05),
        cb("scholar_flats_textbook", (-24.0, -360.0), "prop", "a library textbook left in a Flats shed (overdue - your name on the card)", up=0.9),
        cb("scholar_gully_field_marker", (-330.0, 330.0), "marker", "biology field-study stake with a laurel tag deep in the gully", up=0.6),
        cb("scholar_arcade_highscore", (53.0, 139.7), "screen_text", "your initials already on the Dead Drop board (an RA set them... why?)", up=1.3, floor=NOOK_FLOOR),
    ],
})
# 3 Arcade Backroom Runner --------------------------------------------------------------------------------------
sp = (52.6, 145.4)
origins.append({
    "id": "arcade_backroom_runner", "name": "Arcade Backroom Runner", "variant": 2,
    "pitch": "You run errands and high scores out of the Pixel Arcade's backroom off Marquee Alley. The owner calls you to the booth: a Spirewater 'friend' wants a favour, and the TV behind him is showing the same city alert. (City Elf / Smuggler / Imperial Agent energy: street-smart, owes someone, a Godfather-style ask on day one - PG: favours, respect, no violence.)",
    "seed_refs": ["DA:O City Elf + Dwarf Commoner (street-level, owes a local boss)", "SWTOR Smuggler / Imperial Agent (charm, deals, spy-thriller ask)", "The Godfather (2006) walk-in backroom ask, respect"],
    "starting_district": "main_st",
    "spawn": {"xyz": P(*sp, floor=NOOK_FLOOR), "yaw_deg": yaw_to(sp, (50.2, 142.4)), "facing": "the booth under the amber pendant"},
    "opening_room": {"name": "BackroomNook (x 46..54.5, z 139..147.5) off Marquee Alley", "lighting": "sodium night: amber banker's pendant top light #FFB25E, cool blind-striped window fill #8FB0FF, teal CRT + blue TV glow",
                      "props": ["backroom_booth_lamp", "arcade_cabinet_spy", "tv_news_monitor (on a sideboard)", "origin_locker_trunk (variant 2)"]},
    "mood": {"world_lighting": 2, "name": "SODIUM_NIGHT", "tint": "#FF9A3C", "grade": "amber key vs cool blue fill, deep blacks (Willis), teal/coral accents", "time": "23:05"},
    "camera_open": {"preset": "over_shoulder_a", "rig": "BackroomNook/GodfatherCutsceneRig", "speakers": ["BackroomNook/SpeakerA", "BackroomNook/SpeakerB"], "fov": 36, "note": "doorway_reveal on entry, then OTS A/B on the ask, table_two_shot on the handshake"},
    "clothing_accent": {"colour": "#40E6C8", "secondary": "#FF3D6B", "emblem": "pixel bolt + joystick (origin_trims row 2)", "where": "hoodie drawstrings, cap badge, wrist tokens"},
    "origin_prop": {"prop": "origin_locker_trunk", "variant": 2, "xz": [46.65, 146.2], "rot_y": 90.0, "in_nook": True},
    "callbacks": [
        cb("runner_alley_chalk_bolt", (55.2, 152.0), "chalk_tag", "teal chalk pixel-bolt on the alley wall (route-gold glint nearby)", up=1.2),
        cb("runner_deadend_desire_path", (-119.0, 262.0), "sticker", "pixel-bolt sticker on a fir where the DEAD END desire path drops into the gully: your shortcut", up=1.4),
        cb("runner_flats_crate", (22.0, -432.0), "prop_decal", "a crate stencilled with the arcade's delivery mark at a Flats shed", up=0.8),
        cb("runner_wetland_token", (-342.0, -753.0), "token", "arcade token wedged in the heron-blind boardwalk (a dead drop)", up=0.2),
        cb("runner_campus_flyer", (604.0, 116.0), "flyer", "Dead Drop high-score-night flyer zip-tied to a campus banner post", up=1.6),
        cb("runner_ridge_view", (-414.0, 802.0), "vista", "from the overlook the arcade marquee blade is the brightest point in town", up=1.6),
    ],
})
out = {
    "kit": "Graphy 2 World Graphics Kit", "version": "2026-12-10", "license": "original (ours)",
    "units": "metres, +X east, +Z south, +Y up; yaw_deg = Godot rotation.y in degrees (0 = facing +Z)",
    "note": "Seeded origins for White Hat, Black Tricks. Each origin = starting district + opening room + mood + camera + clothing accent + a trunk variant + one callback in each of the six districts. Heights from terrain/valley_heightmap.r16; nook heights use the BackroomNook floor (y 0.05). PG.",
    "wiring": {"mood": "WorldLighting.mood = mood.world_lighting; apply()", "trunk": "WKAcademySetpiece.set_origin_variant(trunk, variant)",
               "camera": "WKGodfatherCutsceneRig.play_shot(camera_open.preset, speaker_a, speaker_b)", "district": "WKDistrictMap.district_at(x, z) == starting_district (checked by the builder)"},
    "districts_covered": ["campus_hill", "main_st", "industrial_flats", "wooded_gully", "wetland_basin", "high_ridge"],
    "origins": origins,
}
for o in origins:
    d = query(o["spawn"]["xyz"][0], o["spawn"]["xyz"][2])[0]
    assert d == o["starting_district"], (o["id"], d)
    o["callback_districts"] = sorted({c["district"] for c in o["callbacks"]})
p = os.path.join(KIT, "districts", "origin_seeds.json"); json.dump(out, open(p, "w"), indent=1)
for o in origins: print(o["id"], o["spawn"], o["callback_districts"])
