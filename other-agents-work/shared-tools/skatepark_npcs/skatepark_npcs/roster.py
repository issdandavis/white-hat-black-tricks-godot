"""Static content for the skatepark: zones, day phases, cast, schedules, clip + bark tables.

Everything here is plain data so it can be exported to
``skatepark_roster_and_reactions.json`` and consumed verbatim by the GDScript
adapter (``skatepark_npc_director.gd``). Keep the two in sync by regenerating
the JSON with ``python -m skatepark_npcs.export_config``.
"""
from __future__ import annotations

SCHEMA_VERSION = "skatepark_npcs/1.0"

# ---------------------------------------------------------------- zones
# pos is a schematic layout in metres (x = east, z = south) used only for
# distance / line-of-sight; the Godot scene supplies real positions.
ZONES = {
    "flatground_warmup": {"label": "Flatground warm-up pad", "pos": [-14.0, 6.0]},
    "bowl_lip": {"label": "Bowl lip", "pos": [12.0, -4.0]},
    "rail_bench_overlook": {"label": "Rail & bench overlook", "pos": [2.0, -10.0]},
    "boombox_curb": {"label": "Boombox curb", "pos": [-8.0, -8.0]},
    "ramp_deck": {"label": "Ramp deck", "pos": [8.0, 8.0]},
    "snack_shade": {"label": "Snack shack shade", "pos": [-16.0, -2.0]},
}
ZONE_IDS = list(ZONES)

# Undirected adjacency = line of sight between zones.
ADJACENCY = {
    "flatground_warmup": ["snack_shade", "boombox_curb", "ramp_deck"],
    "bowl_lip": ["ramp_deck", "rail_bench_overlook"],
    "rail_bench_overlook": ["bowl_lip", "ramp_deck", "boombox_curb"],
    "boombox_curb": ["rail_bench_overlook", "snack_shade", "flatground_warmup"],
    "ramp_deck": ["bowl_lip", "rail_bench_overlook", "flatground_warmup"],
    "snack_shade": ["boombox_curb", "flatground_warmup"],
}

# ---------------------------------------------------------------- day phases
PHASES = ["morning", "midday", "golden_hour", "dusk"]
PHASE_INFO = {
    "morning": {"label": "Morning", "clock": "08:30", "crowd_density": 0.5, "base_energy": 0.35,
                "note": "Quiet warm-ups on the flat; a couple of regulars stretch and sip coffee."},
    "midday": {"label": "Midday", "clock": "13:00", "crowd_density": 1.0, "base_energy": 0.65,
               "note": "Full crew: bowl session, rail line, filmer out, boombox on."},
    "golden_hour": {"label": "Golden hour", "clock": "17:30", "crowd_density": 0.875, "base_energy": 0.85,
                    "note": "Peak energy and best light; filmers chase the bowl, crowd gathers at the lip."},
    "dusk": {"label": "Dusk", "clock": "20:00", "crowd_density": 0.75, "base_energy": 0.45,
             "note": "Wind-down: crew drifts to the boombox curb and benches, a last bowl lap or two."},
}

ACTIVITIES = ["skating", "warming_up", "sitting_ledge", "filming", "resting_boombox",
              "watching_bowl", "snacking", "chatting"]

# ---------------------------------------------------------------- cast
# traits in [0, 1]: hype (how loudly they react), empathy (how readily they check on a bail),
# filmer (camera habit). favorite_spot is a zone id.
CAST = [
    {"npc_id": "marisol", "name": "Marisol Vega", "role": "bowl local",
     "hype": 0.90, "empathy": 0.50, "filmer": 0.20, "favorite_spot": "bowl_lip", "style": "fast bowl carver",
     "schedule": {
         "morning": ["flatground_warmup", "warming_up"],
         "midday": ["bowl_lip", "skating"],
         "golden_hour": ["bowl_lip", "skating"],
         "dusk": ["bowl_lip", "skating"]}},
    {"npc_id": "theo_k", "name": "Theo Kang", "role": "street / rail skater",
     "hype": 0.60, "empathy": 0.40, "filmer": 0.10, "favorite_spot": "rail_bench_overlook", "style": "technical rail grinder",
     "schedule": {
         "morning": None,
         "midday": ["rail_bench_overlook", "skating"],
         "golden_hour": ["rail_bench_overlook", "skating"],
         "dusk": ["rail_bench_overlook", "sitting_ledge"]}},
    {"npc_id": "priya", "name": "Priya Raman", "role": "filmer",
     "hype": 0.70, "empathy": 0.50, "filmer": 0.95, "favorite_spot": "rail_bench_overlook", "style": "fisheye filmer",
     "schedule": {
         "morning": None,
         "midday": ["rail_bench_overlook", "filming"],
         "golden_hour": ["bowl_lip", "filming"],
         "dusk": ["boombox_curb", "chatting"]}},
    {"npc_id": "gus", "name": "Gus Okafor", "role": "boombox DJ",
     "hype": 0.80, "empathy": 0.60, "filmer": 0.10, "favorite_spot": "boombox_curb", "style": "old-school cruiser",
     "schedule": {
         "morning": ["boombox_curb", "resting_boombox"],
         "midday": ["boombox_curb", "resting_boombox"],
         "golden_hour": ["boombox_curb", "resting_boombox"],
         "dusk": ["boombox_curb", "resting_boombox"]}},
    {"npc_id": "june", "name": "June Park", "role": "hype friend",
     "hype": 0.95, "empathy": 0.75, "filmer": 0.30, "favorite_spot": "ramp_deck", "style": "ramp airs",
     "schedule": {
         "morning": None,
         "midday": ["ramp_deck", "skating"],
         "golden_hour": ["ramp_deck", "skating"],
         "dusk": ["boombox_curb", "chatting"]}},
    {"npc_id": "dev", "name": "Dev Osei", "role": "older mentor",
     "hype": 0.50, "empathy": 0.95, "filmer": 0.10, "favorite_spot": "snack_shade", "style": "mellow coach",
     "schedule": {
         "morning": ["snack_shade", "snacking"],
         "midday": ["snack_shade", "snacking"],
         "golden_hour": ["rail_bench_overlook", "watching_bowl"],
         "dusk": None}},
    {"npc_id": "lena", "name": "Lena Fischer", "role": "beginner regular",
     "hype": 0.60, "empathy": 0.70, "filmer": 0.20, "favorite_spot": "flatground_warmup", "style": "learning ollies",
     "schedule": {
         "morning": ["flatground_warmup", "warming_up"],
         "midday": ["flatground_warmup", "skating"],
         "golden_hour": None,
         "dusk": None}},
    {"npc_id": "nico", "name": "Nico Alvarez", "role": "ramp local",
     "hype": 0.75, "empathy": 0.60, "filmer": 0.40, "favorite_spot": "ramp_deck", "style": "transition skater",
     "schedule": {
         "morning": None,
         "midday": ["ramp_deck", "watching_bowl"],
         "golden_hour": ["bowl_lip", "watching_bowl"],
         "dusk": ["rail_bench_overlook", "sitting_ledge"]}},
]
CAST_IDS = [c["npc_id"] for c in CAST]

# ---------------------------------------------------------------- animation clips
# Semantic slot -> motion_packs clip id. Every id is verified against the live
# 9-pack bank by tests/test_clips.py.
CLIPS = {
    # reactions
    "hype_big": "UAL2_Yes",                           # fist-pump "yes!"
    "hype_call": "UAL2_Idle_Rail_Call",               # calling out over a rail
    "hype_dance": "UAL1_Dance_Loop",                  # huge combo celebration
    "clap": "UAL1_Interact",                          # hand clap / tap (generic gesture)
    "board_tap": "UAL1_PickUp_Table",                 # bend to tap board on ground (stand-in)
    "film": "UAL2_Idle_TalkingPhone_Loop",            # holding phone up filming
    "wince_minor": "UAL1_Hit_Chest",
    "wince_hard": "UAL2_Hit_Knockback",
    "check_in": "18_08",                              # conversation with hand gestures
    "kneel_check": "UAL1_Fixing_Kneeling",            # kneel beside a slammed skater
    "retrieve_board": "02_06",                        # bend over, scoop up, rise
    "carry_board": "UAL2_Walk_Carry_Loop",
    "encourage": "141_16",                            # wave hello / encouraging wave
    "nod": "UAL2_Yes",
    "impressed": "UAL2_Idle_FoldArms_Loop",
    "head_turn": "UAL1_Idle_Loop",                    # head-turn handled procedurally on idle
    "sidestep": "127_13",                             # run side step left
    "jog": "UAL1_Jog_Fwd_Loop",
    "walk": "UAL1_Walk_Loop",
    # hangout idles by activity
    "idle_skating": "134_06",                         # skateboard push turn left
    "idle_warming_up": "111_32",                      # stretch and yawn
    "idle_sitting_ledge": "UAL2_Idle_Rail_Loop",
    "idle_filming": "UAL2_Idle_TalkingPhone_Loop",
    "idle_resting_boombox": "82_05",                  # sitting on ground relaxing
    "idle_watching_bowl": "UAL2_Idle_FoldArms_Loop",
    "idle_snacking": "UAL2_Consume",
    "idle_chatting": "UAL1_Sitting_Talking_Loop",
    "idle_stand": "UAL1_Idle_Loop",
}

# ---------------------------------------------------------------- barks ({trick} is substituted)
BARKS = {
    "cheer": [
        "Let's go!", "Clean!", "Yes {name}!", "That was buttery!",
        "Bolts!", "Stomped that {trick}!", "Proper style right there!",
        "Locked right in!"
    ],
    "cheer_big": [
        "OHHH! HUGE!", "No way! {trick}!", "That's the one!", "HUGE air!",
        "Cleared the whole lip!", "Did you see that height?!", "Unreal {trick}!"
    ],
    "board_tap": [
        "*tap tap tap*", "*board tap*", "*tail slap*",
        "*double board tap*", "*rhythmic deck tap*", "*respect tap*"
    ],
    "clap": [
        "*clap clap*", "Nice!", "Smooth.", "Clean roll-away.",
        "Dialed!", "Effortless.", "Love that line."
    ],
    "film": [
        "Got it on film!", "That's going in the edit!", "Hold on, replaying that.",
        "Clipped it!", "Fisheye caught every frame!", "Save that angle!"
    ],
    "milestone_3": [
        "Three in a row!", "Combo's building!", "Keep it rolling!",
        "Hitting a rhythm now!", "Three deep—don't stop!"
    ],
    "milestone_5": [
        "FIVE COMBO! Park's watching!", "Unreal chain!", "Somebody get this on video!",
        "Five straight—whole park's up!", "That line belongs in a skate mag!"
    ],
    "gather": [
        "Yo, come see this!", "Everybody to the {zone}!", "Get over here!",
        "Eyes on the {zone}, right now!", "Crowd up—they're heating up!"
    ],
    "wince_minor": [
        "Ooh.", "Ah, close one.", "You good?", "Almost had the catch!",
        "Clipped the coping.", "Tough slip."
    ],
    "wince_hard": [
        "OOOH!", "Ohh, that hurt.", "Yikes...", "Heavy slam!",
        "Heard that deck snap from here!", "Oof, rough landing!"
    ],
    "check_in": [
        "You alright?", "Hey, you okay? Need a hand?", "Shake it off, you good?",
        "Take a breather, you good?", "Wrists okay?"
    ],
    "kneel_check": [
        "Don't move yet, you okay?", "Easy, take a second.", "Anything hurt?",
        "Sit a sec, catch your breath.", "You took a real hit—you good?"
    ],
    "retrieve_board": [
        "I got your board!", "Here's your board, champ.", "Board's coming back!",
        "Caught your deck before the fence!", "Rolling your board back over!"
    ],
    "encourage": [
        "Shake it off!", "Run it back!", "You'll stick it next try!",
        "Everybody bails!", "Next try's the make!", "You've got the pop—go again!"
    ],
    "nod": ["*nods*", "Clean line.", "Nice carve.", "Good flow.", "Solid speed."],
    "impressed": ["Whoa.", "Smooth carve.", "Okay, style.", "Silky.", "Carved that lip deep."],
    "sidestep": ["Whoa, heads up!", "Watch it!", "Coming through!", "Hot line!"],
    "head_turn": ["", ""],
    # Fable Bowerstone-inspired session reputation & memory barks
    "rep_comeback": [
        "Back on it after that slam!", "Way to bounce right back!",
        "Shook off the bail and stomped it!", "That's the comeback make!"
    ],
    "rep_legend": [
        "Park's yours today—everybody's watching!", "Word's out, you're running the whole lot!",
        "Local legend session right here!", "Best line at Harbor all week!"
    ],
    "rep_signature_zone": [
        "Ownin' the {zone} today!", "You've got the {zone} completely dialed!",
        "Nobody's touching your {zone} lines today!", "Living at the {zone} right now!"
    ],
    "rep_rough_session": [
        "Rough afternoon, keep at it—next one sticks.", "Brutal stretch, take a breath and reset.",
        "Concrete's winning round two—you've still got this.", "Slow the push down, you'll lock it in."
    ],
    # Ambient inter-NPC peer banter & time-of-day atmosphere callouts
    "ambient_peer": [
        "Pass the aux—let's put something upbeat on.",
        "Your trucks sounding loose—need a skate tool?",
        "Did you see that nosegrind earlier on the rail?",
        "I'm warming up one more flatground line before the bowl.",
        "Check the fisheye battery before golden hour hits.",
        "Save me a spot on the ledge after this lap.",
        "Waxed that curb fresh this morning—slides like butter.",
        "Let's trade lines at the {zone} in a minute."
    ],
    "ambient_morning": [
        "Nothing beats quiet morning concrete and hot coffee.",
        "Dew's almost dry on the flat—good warm-up air.",
        "Early crew always gets the cleanest lines."
    ],
    "ambient_midday": [
        "Whole crew's out now—bowl's humming!",
        "Sun's high, wax is soft—prime ledge weather.",
        "Good energy across the whole lot today."
    ],
    "ambient_golden_hour": [
        "Golden light on the coping—filmers, get ready!",
        "Best hour of the day right here—sky's unreal.",
        "Long shadows, warm breeze—peak skatepark hour."
    ],
    "ambient_dusk": [
        "Floodlights are humming on—time for one last lap.",
        "Air's cooling off—curb crew's winding down.",
        "Under the lamps at dusk hits different."
    ],
}

AUDIO_CUES = {
    "cheer": "sfx_crowd_cheer_small",
    "cheer_big": "sfx_crowd_cheer_big",
    "board_tap": "sfx_board_tap",
    "clap": "sfx_clap",
    "film": "sfx_phone_shutter",
    "milestone_3": "sfx_crowd_cheer_small",
    "milestone_5": "sfx_crowd_roar",
    "gather": "sfx_crowd_callout",
    "wince_minor": "sfx_crowd_ooh_soft",
    "wince_hard": "sfx_crowd_ooh_loud",
    "check_in": "sfx_voice_concern",
    "kneel_check": "sfx_voice_concern",
    "retrieve_board": "sfx_board_pickup",
    "encourage": "sfx_voice_encourage",
    "nod": "",
    "impressed": "sfx_voice_murmur",
    "sidestep": "sfx_voice_heads_up",
    "head_turn": "",
    "rep_comeback": "sfx_crowd_cheer_small",
    "rep_legend": "sfx_crowd_cheer_big",
    "rep_signature_zone": "sfx_crowd_cheer_small",
    "rep_rough_session": "sfx_voice_encourage",
    "ambient_peer": "sfx_voice_murmur",
    "ambient_morning": "sfx_voice_murmur",
    "ambient_midday": "sfx_voice_murmur",
    "ambient_golden_hour": "sfx_voice_murmur",
    "ambient_dusk": "sfx_voice_murmur",
}

# ---------------------------------------------------------------- tuning
TUNING = {
    "sight_radius_m": 26.0,          # beyond this, even adjacent zones don't react
    "near_radius_m": 6.0,            # same-zone distance counted as "close"
    "cooldown_s": {                  # per-NPC, per-channel anti-spam windows
        "trick": 1.5,
        "milestone": 4.0,
        "bail": 3.0,
        "pass": 1.0,
        "bark_recency_window": 6,
    "ambient_interval_s": 14.0,
    "comeback_window_s": 35.0,
},
    "combo_window_s": 4.0,           # combo resets if no landed trick within this window
    "bail_return_cooldown_s": {"minor": 4.0, "hard": 8.0},
    "hype_decay_per_s": 0.03,
    "big_air_m": 1.2,
    "big_clip_air_m": 1.0,
    "milestone_counts": [3, 5],
}
