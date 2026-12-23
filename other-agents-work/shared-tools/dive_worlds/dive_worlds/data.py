"""Static design data for Dive worlds: ranks, themes, room archetypes, enemies, loot, palettes, lighting,
music cues and the .hack-style keyword tables.

Everything here is ORIGINAL. The anime/manhwa research (studio/design-research/DIVE_WORLDS_ANIME_MANHWA_DEC11.md)
supplied structural patterns only (floors, gates, ranks, scenario windows, keyword gates); no names, characters or
assets from those works appear in this file, and tests/test_originality.py enforces a ban list.

Canon rules from the design doc that the data respects: a Dive always has a log-out button, nobody dies (avatars
"de-res" and reload at the lobby), nothing is grim, and any hacking is fiction on made-up systems (HarborNet/CampusOS).
"""

RANKS = ["E", "D", "C", "B", "A", "S"]

# Per-rank tuning. level = enemy level band; rooms = rooms per floor (min, max); grid = floor grid (cols, rows).
RANK_RULES = {
    "E": {"floors": 1, "grid": [3, 3], "rooms": [5, 6], "level": [1, 5], "mobs": [2, 3], "puzzle_tier": 1,
          "boss_phases": 1, "red_gate_chance": 0.0, "time_limit_min": 20, "loops": 0.10, "hidden_chance": 0.5,
          "loot_weights": {"common": 70, "uncommon": 25, "rare": 5, "epic": 0, "legendary": 0}, "overflow_days": 0},
    "D": {"floors": 2, "grid": [3, 3], "rooms": [6, 7], "level": [5, 12], "mobs": [3, 4], "puzzle_tier": 1,
          "boss_phases": 1, "red_gate_chance": 0.0, "time_limit_min": 25, "loops": 0.15, "hidden_chance": 0.6,
          "loot_weights": {"common": 55, "uncommon": 32, "rare": 11, "epic": 2, "legendary": 0}, "overflow_days": 0},
    "C": {"floors": 2, "grid": [4, 3], "rooms": [7, 9], "level": [12, 20], "mobs": [3, 5], "puzzle_tier": 2,
          "boss_phases": 2, "red_gate_chance": 0.0, "time_limit_min": 30, "loops": 0.20, "hidden_chance": 0.8,
          "loot_weights": {"common": 40, "uncommon": 35, "rare": 18, "epic": 6, "legendary": 1}, "overflow_days": 7},
    "B": {"floors": 3, "grid": [4, 4], "rooms": [8, 10], "level": [20, 35], "mobs": [4, 6], "puzzle_tier": 2,
          "boss_phases": 2, "red_gate_chance": 0.15, "time_limit_min": 35, "loops": 0.25, "hidden_chance": 1.0,
          "loot_weights": {"common": 28, "uncommon": 35, "rare": 25, "epic": 10, "legendary": 2}, "overflow_days": 5},
    "A": {"floors": 4, "grid": [5, 4], "rooms": [10, 12], "level": [35, 55], "mobs": [5, 7], "puzzle_tier": 3,
          "boss_phases": 3, "red_gate_chance": 0.25, "time_limit_min": 45, "loops": 0.30, "hidden_chance": 1.0,
          "loot_weights": {"common": 18, "uncommon": 32, "rare": 30, "epic": 16, "legendary": 4}, "overflow_days": 4},
    "S": {"floors": 5, "grid": [5, 5], "rooms": [12, 14], "level": [55, 80], "mobs": [6, 8], "puzzle_tier": 3,
          "boss_phases": 3, "red_gate_chance": 0.35, "time_limit_min": 60, "loops": 0.35, "hidden_chance": 1.0,
          "loot_weights": {"common": 10, "uncommon": 28, "rare": 34, "epic": 21, "legendary": 7}, "overflow_days": 3},
}

# Room archetypes. zone = world_build zone type painted on the room; music = cue role.
ARCHETYPES = {
    "safe_town": {"label": "Safe Town", "zone": "dive_safe", "music": "town", "combat": False,
                  "pattern": "Rest stop with a waypoint, vendors and no combat (floor towns / root towns)."},
    "trial": {"label": "Trial", "zone": "dive_trial", "music": "trial", "combat": True,
              "pattern": "A test of skill that awards a gate sigil (floor tests)."},
    "puzzle": {"label": "Puzzle", "zone": "dive_puzzle", "music": "puzzle", "combat": False,
               "pattern": "Environmental logic: plates, beams, glyph memory."},
    "code_lock": {"label": "Code Lock", "zone": "dive_code", "music": "code", "combat": False,
                  "pattern": "A terminal door solved with a tiny CampusOS-style program (the game's hacking hook)."},
    "mob_arena": {"label": "Mob Arena", "zone": "dive_arena", "music": "arena", "combat": True,
                  "pattern": "Wave fight or hold-the-point."},
    "boss_gate": {"label": "Boss Gate", "zone": "dive_boss", "music": "boss", "combat": True,
                  "pattern": "Sealed boss room; opens when every sigil on the floor is held; the stair is beyond it."},
    "hidden": {"label": "Hidden Room", "zone": "dive_hidden", "music": "hidden", "combat": False,
               "pattern": "Secret cache behind a discover condition (hidden scenarios)."},
}

ZONE_DEFAULT_COLORS = {
    "dive_floor": "#2a2f3d", "dive_safe": "#ffd38a", "dive_trial": "#7fd1ff", "dive_puzzle": "#b9a6ff",
    "dive_code": "#57f2b0", "dive_arena": "#ff8a65", "dive_boss": "#ff3d6b", "dive_hidden": "#c7c7c7",
    "dive_void": "#10131a",
}
PATH_KINDS = ["dive_path", "dive_bridge", "dive_locked", "dive_hidden", "dive_gate"]

# ---------------------------------------------------------------- themes
# Each theme: name parts, enemy families, bosses, loot flavour, palette, lighting preset id, music base, props.
THEMES = {
    "cyber_ruin": {
        "label": "Cyber Ruin",
        "tone": "Rust & Signal",
        "blurb": "Collapsed server towers overgrown with cable vines; dead billboards flicker back to life as you pass.",
        "name_a": ["Rustline", "Static", "Dead-Channel", "Cablewood", "Ironbloom", "Low-Signal"],
        "name_b": ["Vault", "Stacks", "Relay", "Yard", "Archive", "Sprawl"],
        "path": "dive_path",
        "enemies": {
            "grunt": ["Scrap Crawler", "Rust Mite"], "ranged": ["Billboard Sentry", "Arc Drone"],
            "tank": ["Rebar Brute"], "swarm": ["Spark Gnat Cloud"], "elite": ["Signal Ghoul"],
        },
        "bosses": [
            {"name": "Archivist of Rust", "mechanics": ["cable lash sweeps", "shield pylons must be hacked", "floor sparks"]},
            {"name": "The Dial-Tone Colossus", "mechanics": ["sound rings to jump", "weak point on the antenna", "adds every 30s"]},
            {"name": "Mother Router", "mechanics": ["splits into three nodes", "reconnect beam", "lag field slows time"]},
        ],
        "loot": ["Copper Thread", "Signal Shard", "Rusted Keycard", "Patch Fragment", "Old Firmware Chip"],
        "palette": {"sky_top": "#1b1f2a", "sky_horizon": "#c8643c", "ground": "#3a332e", "accent": "#ff9a3d",
                    "accent2": "#3df2ff", "ui_bg": "#0d1a24", "ui_border": "#3df2ff", "ui_text": "#e6fbff",
                    "warning": "#ff3d3d"},
        "lighting": "copper_dusk", "music_mood": "industrial synth, broken radio textures", "bpm": 112,
    },
    "floating_archipelago": {
        "label": "Floating Archipelago",
        "tone": "Sky Glass",
        "blurb": "Islands of grass and glass drift above a sea of clouds, stitched together by light bridges.",
        "name_a": ["Skyglass", "Driftwind", "Cloudhook", "Lantern", "Highreed", "Updraft"],
        "name_b": ["Shoals", "Isles", "Reach", "Steps", "Moorings", "Atoll"],
        "path": "dive_bridge",
        "enemies": {
            "grunt": ["Puff Ray", "Reed Sprite"], "ranged": ["Kite Archer"], "tank": ["Stonewing Ox"],
            "swarm": ["Gale Moths"], "elite": ["Thunderhead Heron"],
        },
        "bosses": [
            {"name": "The Anchor-Whale", "mechanics": ["island tilts", "ride the bridge rails", "lightning lanes"]},
            {"name": "Warden of the Updraft", "mechanics": ["wind pushback", "glide between pillars", "feather storms"]},
            {"name": "Glass Choir Kite", "mechanics": ["mirror copies", "note-matching weak points", "falling shards"]},
        ],
        "loot": ["Cloud Silk", "Bridge Prism", "Wind Bead", "Skyglass Pane", "Heron Plume"],
        "palette": {"sky_top": "#5aa9ff", "sky_horizon": "#ffe7c2", "ground": "#8fd47a", "accent": "#ffffff",
                    "accent2": "#7ff0ff", "ui_bg": "#0f2a44", "ui_border": "#9ae8ff", "ui_text": "#f2fbff",
                    "warning": "#ff6b6b"},
        "lighting": "high_noon_sky", "music_mood": "airy strings, chimes, soaring melody", "bpm": 96,
    },
    "tower_floor": {
        "label": "Tower Floor",
        "tone": "Marble & Test",
        "blurb": "One floor of an endless tower; every hall is an exam hall and the examiner is watching.",
        "name_a": ["Ascent", "Examiner's", "Spiral", "Ivory", "Hundred-Step", "Ledger"],
        "name_b": ["Floor", "Gallery", "Hall", "Terrace", "Landing", "Court"],
        "path": "dive_path",
        "enemies": {
            "grunt": ["Proctor Doll", "Ink Wisp"], "ranged": ["Lantern Monk"], "tank": ["Column Knight"],
            "swarm": ["Paper Cranes"], "elite": ["Test-Giver Mask"],
        },
        "bosses": [
            {"name": "The Proctor Eternal", "mechanics": ["question rounds: answer by standing on tiles", "timer ring", "wrong answers spawn adds"]},
            {"name": "Gatekeeper of the Ledger", "mechanics": ["balances two scales", "steal weight orbs", "phase swap"]},
            {"name": "Stair-Serpent", "mechanics": ["coils around the stair", "climb as it moves", "tail slam shockwave"]},
        ],
        "loot": ["Exam Seal", "Ink Stone", "Marble Chip", "Proctor Bell", "Gold Leaf"],
        "palette": {"sky_top": "#20183a", "sky_horizon": "#e9c97b", "ground": "#e8e1d4", "accent": "#e9c97b",
                    "accent2": "#7b8cff", "ui_bg": "#14102a", "ui_border": "#e9c97b", "ui_text": "#fff8e6",
                    "warning": "#ff4f6d"},
        "lighting": "golden_hall", "music_mood": "choir pads, taiko, rising tension", "bpm": 104,
    },
    "campus_mirror": {
        "label": "Corrupted Campus Mirror",
        "tone": "Inverted Harbor",
        "blurb": "Harbor State College reflected wrong: the quad is upside down, the library hums, the bell tower counts backwards.",
        "name_a": ["Mirror", "Afterhours", "Inverted", "Static", "Backwards", "Glitch"],
        "name_b": ["Quad", "Library", "Commons", "Annex", "Bell Tower", "Union"],
        "path": "dive_path",
        "enemies": {
            "grunt": ["Hall Monitor Echo", "Backpack Mimic"], "ranged": ["Projector Wraith"],
            "tank": ["Vending Golem"], "swarm": ["Sticky-Note Swarm"], "elite": ["Dean's Shadow"],
        },
        "bosses": [
            {"name": "The Reversed Bell", "mechanics": ["time rings rewind adds", "ring the four quad bells", "silence zones"]},
            {"name": "Overdue Librarian-Thing", "mechanics": ["bookshelf mazes shift", "return 'overdue' orbs", "shush shockwave"]},
            {"name": "The Grade Engine", "mechanics": ["letter-grade projectiles", "curve the score: hack two pylons", "final-exam phase"]},
        ],
        "loot": ["Mirror Lanyard", "Inverted Pin", "Bell Rope Fiber", "Glitched ID Card", "Quad Pebble"],
        "palette": {"sky_top": "#2b0f3a", "sky_horizon": "#57f2b0", "ground": "#4b3f5c", "accent": "#ff5fd2",
                    "accent2": "#57f2b0", "ui_bg": "#1a0c24", "ui_border": "#ff5fd2", "ui_text": "#fdeaff",
                    "warning": "#ff3d6b"},
        "lighting": "mirror_night", "music_mood": "detuned school-bell motif, lo-fi glitch", "bpm": 88,
    },
    "neon_night_market": {
        "label": "Neon Night Market",
        "tone": "Lantern Neon",
        "blurb": "Endless stalls under paper lanterns and neon signs in made-up glyphs; every vendor sells a rumor.",
        "name_a": ["Lantern", "Midnight", "Glowstall", "Rumor", "Steam", "Paper-Moon"],
        "name_b": ["Market", "Alley", "Bazaar", "Arcade Row", "Night Fair", "Crossing"],
        "path": "dive_path",
        "enemies": {
            "grunt": ["Lantern Imp", "Coin Beetle"], "ranged": ["Firework Hawker"], "tank": ["Noodle-Cart Ogre"],
            "swarm": ["Moth Lights"], "elite": ["Masked Barker"],
        },
        "bosses": [
            {"name": "The Ringmaster of Stalls", "mechanics": ["stalls rearrange", "win a carnival game to stun", "firework barrage"]},
            {"name": "Neon Koi Dragon", "mechanics": ["swims through signs", "light-up weak scales", "steam vents"]},
            {"name": "Auctioneer of Rumors", "mechanics": ["bid with collected tokens", "fake doubles", "gavel slams"]},
        ],
        "loot": ["Lantern Paper", "Neon Tube", "Rumor Token", "Koi Scale", "Steam Bun (heals)"],
        "palette": {"sky_top": "#0a0820", "sky_horizon": "#ff3d9a", "ground": "#22203a", "accent": "#ff3d9a",
                    "accent2": "#ffd166", "ui_bg": "#120a24", "ui_border": "#ffd166", "ui_text": "#fff3d6",
                    "warning": "#ff4545"},
        "lighting": "neon_midnight", "music_mood": "city-pop bass, festival drums, synth leads", "bpm": 118,
    },
    "data_forest": {
        "label": "Data Forest",
        "tone": "Moss Code",
        "blurb": "A forest grown from old save files: trees of stacked text, fireflies made of cursor blinks.",
        "name_a": ["Mossbyte", "Cursorwood", "Old-Save", "Rootkit", "Fernline", "Hollow"],
        "name_b": ["Grove", "Thicket", "Glade", "Roots", "Canopy", "Clearing"],
        "path": "dive_path",
        "enemies": {
            "grunt": ["Bit Beetle", "Moss Slime"], "ranged": ["Seed Spitter"], "tank": ["Stump Golem"],
            "swarm": ["Cursor Fireflies"], "elite": ["Root Warden"],
        },
        "bosses": [
            {"name": "The Elder Save File", "mechanics": ["loads old versions of itself", "branch roots", "corrupt rings"]},
            {"name": "Canopy Stag", "mechanics": ["charges between trunks", "antler weak point", "leaf blizzard"]},
            {"name": "Rootkit Matriarch", "mechanics": ["hides in roots", "pull roots with the hack tool", "spore clouds"]},
        ],
        "loot": ["Moss Thread", "Save Crystal Shard", "Root Fiber", "Firefly Jar", "Bark Token"],
        "palette": {"sky_top": "#0f2a1e", "sky_horizon": "#c6ff8a", "ground": "#2f5233", "accent": "#c6ff8a",
                    "accent2": "#5ad1ff", "ui_bg": "#0b1f16", "ui_border": "#c6ff8a", "ui_text": "#f0ffe6",
                    "warning": "#ff5a5a"},
        "lighting": "firefly_dusk", "music_mood": "kalimba, soft synth arps, forest ambience", "bpm": 92,
    },
}
REQUIRED_THEMES = ["cyber_ruin", "floating_archipelago", "tower_floor", "campus_mirror", "neon_night_market"]

# Godot WorldEnvironment/DirectionalLight3D friendly presets (colours as #rrggbb, energies as floats).
LIGHTING = {
    "copper_dusk": {"sun_color": "#ffb27a", "sun_energy": 0.9, "sun_pitch_deg": -12, "ambient_color": "#3a4a66",
                    "ambient_energy": 0.6, "fog_color": "#6b4a3a", "fog_density": 0.012, "glow_intensity": 0.9,
                    "glow_bloom": 0.15, "tonemap": "filmic", "exposure": 1.0},
    "high_noon_sky": {"sun_color": "#fff6e0", "sun_energy": 1.3, "sun_pitch_deg": -60, "ambient_color": "#bfe3ff",
                      "ambient_energy": 1.0, "fog_color": "#e8f4ff", "fog_density": 0.004, "glow_intensity": 0.5,
                      "glow_bloom": 0.05, "tonemap": "filmic", "exposure": 1.05},
    "golden_hall": {"sun_color": "#ffe1a0", "sun_energy": 1.0, "sun_pitch_deg": -35, "ambient_color": "#5a4a7a",
                    "ambient_energy": 0.7, "fog_color": "#d9c08a", "fog_density": 0.006, "glow_intensity": 0.8,
                    "glow_bloom": 0.1, "tonemap": "aces", "exposure": 1.0},
    "mirror_night": {"sun_color": "#a07bff", "sun_energy": 0.35, "sun_pitch_deg": -25, "ambient_color": "#2a1240",
                     "ambient_energy": 0.5, "fog_color": "#3a1a52", "fog_density": 0.02, "glow_intensity": 1.2,
                     "glow_bloom": 0.25, "tonemap": "aces", "exposure": 0.95},
    "neon_midnight": {"sun_color": "#6a7bff", "sun_energy": 0.25, "sun_pitch_deg": -20, "ambient_color": "#1a1236",
                      "ambient_energy": 0.45, "fog_color": "#2a1240", "fog_density": 0.015, "glow_intensity": 1.4,
                      "glow_bloom": 0.3, "tonemap": "aces", "exposure": 1.0},
    "firefly_dusk": {"sun_color": "#ffd59a", "sun_energy": 0.6, "sun_pitch_deg": -10, "ambient_color": "#1f3a2a",
                     "ambient_energy": 0.55, "fog_color": "#24402e", "fog_density": 0.018, "glow_intensity": 1.0,
                     "glow_bloom": 0.2, "tonemap": "filmic", "exposure": 1.0},
    # room-role overrides (multiplied/blended in generator)
    "safe_warm": {"sun_color": "#ffd9a0", "sun_energy": 1.0, "ambient_energy": 0.9, "glow_intensity": 0.6},
    "boss_rim": {"sun_energy": 0.5, "ambient_energy": 0.35, "glow_intensity": 1.5, "fog_density": 0.025},
    "hidden_dim": {"sun_energy": 0.3, "ambient_energy": 0.4, "glow_intensity": 1.1},
    "red_gate": {"sun_color": "#ff4a3d", "ambient_color": "#3a0a0a", "fog_color": "#4a0f0f", "glow_intensity": 1.3},
}

RARITY_COLORS = {"common": "#cfd6e0", "uncommon": "#5cf28a", "rare": "#4aa8ff", "epic": "#c46bff", "legendary": "#ffb238"}
CARRYBACK = ["jacket stripe", "skateboard grip graphic", "enamel pin", "phone case skin", "dorm poster", "sneaker lace color"]

# System-window styles (the UI layer reads these). Colours fall back to the theme palette.
MESSAGE_STYLES = {
    "window": {"frame": "single", "sound": "ui_chime", "panel": "glass"},
    "warning": {"frame": "double", "sound": "ui_alarm", "panel": "red_glass"},
    "scenario": {"frame": "bracket", "sound": "ui_scenario", "panel": "glass_tall"},
    "watcher": {"frame": "chat", "sound": "ui_whisper", "panel": "chat_bubble"},
    "levelup": {"frame": "burst", "sound": "ui_levelup", "panel": "gold_glass"},
}

# Watchers: the audience/sponsor pattern. Titles are original.
WATCHER_TITLES = [
    "Midnight Archivist", "The Kind Static", "Lighthouse Who Blinks Twice", "Collector of Wrong Turns",
    "Patron of Late Buses", "The Quiet Moderator", "Keeper of Spare Keys", "Applause in the Wires",
    "Old Arcade Ghost", "The Gentle Firewall", "Tea-Stained Oracle", "Fan of Long Shots",
]

# Manhwa-style panel shots for cutscenes (camera language, not art).
PANEL_SHOTS = ["wide_establishing", "low_angle_hero", "extreme_closeup_eyes", "over_shoulder", "silhouette_backlit",
               "impact_frame", "split_panel_faceoff", "vertical_reveal_scroll", "chibi_beat"]
PANEL_FX = ["speed_lines_radial", "speed_lines_parallel", "screen_tone", "glow_rim", "sparkle_bokeh",
            "chromatic_split", "sweat_drop", "focus_burst", "ink_splash"]

# ---------------------------------------------------------------- code-lock puzzles (CampusOS tie)
# Each kind has a reference implementation in generator.CODE_PUZZLES; descriptions here.
CAMPUSOS_SHELL = ["ls", "cat", "pwd", "cd", "edit", "run", "submit", "lab", "ping", "scan", "help"]
CAMPUSOS_LABS = {"intro_python_01": "Grade Calculator", "harbornet_diag_00": "Ping Report"}

# ---------------------------------------------------------------- objectives
TRIAL_KINDS = ["time_trial", "survive_waves", "no_hit_run", "escort_drone", "parkour_bell"]
PUZZLE_KINDS = ["pressure_plates", "light_beams", "glyph_memory", "weight_scales"]
ARENA_KINDS = ["clear_waves", "hold_point", "tag_elites"]
HIDDEN_CONDITIONS = ["interact with the cracked wall", "return here at in-game night", "finish the previous puzzle with no hints",
                     "follow the glitching sign", "stand still on the waypoint for 10 seconds", "listen for the off-key chime"]

# ---------------------------------------------------------------- keyword mode (.hack-style three-word gates)
# slot 1 decides the field/theme, slot 2 the mood (level + population + light), slot 3 the twist (enemy bias + rule).
KEYWORDS = {
    1: {
        "rusted": {"theme": "cyber_ruin", "level": 0}, "humming": {"theme": "cyber_ruin", "level": 2},
        "drifting": {"theme": "floating_archipelago", "level": 0}, "skyward": {"theme": "floating_archipelago", "level": 2},
        "climbing": {"theme": "tower_floor", "level": 1}, "examined": {"theme": "tower_floor", "level": 3},
        "mirrored": {"theme": "campus_mirror", "level": 1}, "afterhours": {"theme": "campus_mirror", "level": 2},
        "lanternlit": {"theme": "neon_night_market", "level": 0}, "midnight": {"theme": "neon_night_market", "level": 2},
        "mossy": {"theme": "data_forest", "level": 0}, "rooted": {"theme": "data_forest", "level": 2},
    },
    2: {
        "quiet": {"level": -2, "population": 0.7, "light": "dim", "loops": -0.05},
        "gentle": {"level": -1, "population": 0.85, "light": "warm", "loops": 0.0},
        "restless": {"level": 1, "population": 1.15, "light": "flicker", "loops": 0.05},
        "boiling": {"level": 3, "population": 1.3, "light": "hot", "loops": 0.05},
        "forgotten": {"level": 2, "population": 0.9, "light": "dim", "loops": 0.1, "hidden_bonus": 1},
        "crowded": {"level": 1, "population": 1.4, "light": "neon", "loops": 0.15},
        "frozen": {"level": 2, "population": 1.0, "light": "cold", "loops": -0.05},
        "golden": {"level": 0, "population": 1.0, "light": "warm", "loops": 0.0, "loot_bonus": 1},
    },
    3: {
        "lantern": {"level": 0, "enemy_bias": "swarm", "rule": "light_radius: enemies flee lit areas"},
        "clock": {"level": 1, "enemy_bias": "elite", "rule": "timed_floors: each floor has a visible countdown"},
        "mirror": {"level": 1, "enemy_bias": "ranged", "rule": "doubles: one fake of every elite"},
        "giant": {"level": 3, "enemy_bias": "tank", "rule": "giant_boss: boss scale x2, extra phase"},
        "echo": {"level": 1, "enemy_bias": "grunt", "rule": "echo_rooms: cleared rooms replay once"},
        "key": {"level": 0, "enemy_bias": "grunt", "rule": "extra_lock: one more code-lock door per floor"},
        "storm": {"level": 2, "enemy_bias": "ranged", "rule": "weather: lightning lanes on open rooms"},
        "song": {"level": 1, "enemy_bias": "swarm", "rule": "rhythm: attacks on the beat deal bonus damage"},
    },
}
