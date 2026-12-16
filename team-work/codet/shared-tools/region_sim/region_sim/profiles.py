"""Settlement profiles (data). Names Spirewater, Harbor End, Gantry Ridge and Saltgrass Landing come from the
game's existing region map (studio/design-research/region_map.md). Coldwater Bend and Hemlock Hollow are new,
original placeholder names (pending Issac's OK). Factions are placeholders for Peyton/Issac to rename.

Zone kinds and what they mean:
  residential  homes                     commercial  shops, diners, bars     downtown  towers, offices, nightlife
  industrial   warehouses, mills         harbor      docks, fish, ferry      campus    Harbor State College
  park         parks, trails             farm        orchards, hay           logging   timber yards (eat forest)
  roadside     gas, truck stop, motel    rodeo       rodeo/fair grounds      civic     clinic, fire, police, school
"""

ZONE_COLORS = {
    "residential": "#c9b6ff", "commercial": "#f6a37a", "downtown": "#ffd36b", "industrial": "#a39b8f",
    "harbor": "#7fe7e0", "campus": "#8fd3ff", "park": "#5fa84a", "farm": "#d9d27a", "logging": "#8a6a3c",
    "roadside": "#ff7a59", "rodeo": "#e0a060", "civic": "#ff9ecb",
}
ZONE_KINDS = list(ZONE_COLORS)

# jobs per developed cell per density level; homes (resident agents) per residential cell per level
JOBS = {"commercial": 3, "downtown": 6, "industrial": 4, "harbor": 3, "campus": 5, "farm": 1, "logging": 2,
        "roadside": 2, "rodeo": 1, "civic": 2, "park": 0, "residential": 0}
HOMES_PER_LEVEL = 4

# Sims-style "advertisements": what each zone offers to a resident's needs (The Sims' smart objects idea).
ADS = {
    "commercial": {"hunger": 35, "fun": 10, "social": 10},
    "downtown": {"hunger": 30, "fun": 30, "social": 25},
    "park": {"fun": 25, "social": 15, "hygiene": 0},
    "campus": {"social": 20, "fun": 10},
    "harbor": {"fun": 15, "hunger": 10},
    "roadside": {"hunger": 25, "hygiene": 10},
    "rodeo": {"fun": 45, "social": 35},
    "civic": {"hygiene": 15, "social": 5},
}

# Stronghold-style resources produced per developed cell per level per day
PRODUCES = {
    "logging": {"wood": 4.0}, "farm": {"food": 4.0}, "harbor": {"food": 2.5, "goods": 1.0},
    "industrial": {"goods": 3.0, "stone": 0.6}, "roadside": {"fuel": 5.0}, "campus": {"knowledge": 2.0},
    "downtown": {"knowledge": 0.5, "goods": 0.5}, "commercial": {}, "rodeo": {"food": 0.5},
}
# what a new building level costs (Stronghold: builders need wood and stone in the stockpile)
BUILD_COST = {"wood": 2.0, "stone": 0.6}
RESIDENT_FOOD = 0.25        # food per resident agent per day
COMMUTE_FUEL = 0.04         # fuel per commuter per day
START_STOCK = {"wood": 160.0, "stone": 80.0, "food": 220.0, "goods": 60.0, "fuel": 90.0, "knowledge": 0.0}

PROFILES = [
    {"id": "harbor_end", "name": "Harbor End", "kind": "college_town", "tier": "core",
     "role": "college town on the harbor at the river mouth: Harbor State College on the hill, Cafe Row, ferry",
     "districts": {"campus": 0.24, "residential": 0.34, "commercial": 0.18, "harbor": 0.14, "park": 0.06, "civic": 0.04},
     "layout": ["organic", "grid", "radial"], "start_residents": 70, "radius_cells": 10,
     "economy": "students, cafes, the ferry and the fish market; imports goods from Spirewater",
     "faction": "Harbor State student crews and the Annex B night shift (placeholder)",
     "mood": "rainy postcard harbor by day, neon and the last bus at 23:45 by night",
     "link_to": "spirewater"},
    {"id": "spirewater", "name": "Spirewater", "kind": "big_city", "tier": "core",
     "role": "the big city upriver: Crown Row towers, the Lantern Quarter, warehouses on the river",
     "districts": {"downtown": 0.26, "residential": 0.36, "commercial": 0.14, "industrial": 0.16, "park": 0.05, "civic": 0.03},
     "layout": ["grid", "radial", "organic"], "start_residents": 140, "radius_cells": 15,
     "economy": "offices, nightlife, factories; buys lumber, food and fuel from the outskirts",
     "faction": "Crown Row Syndicate (placeholder; the Godfather-style family business)",
     "mood": "glass, rain, sirens and money; the news that leaks into Harbor End comes from here",
     "link_to": "harbor_end"},
    {"id": "gantry_ridge", "name": "Gantry Ridge", "kind": "crossroads", "tier": "satellite",
     "role": "gas-station crossroads where the highways meet: truck stop, diner, motel, rail sidings",
     "districts": {"roadside": 0.40, "residential": 0.25, "industrial": 0.25, "commercial": 0.10},
     "layout": ["strip", "grid"], "start_residents": 12, "radius_cells": 6,
     "economy": "fuel, truck stop, motel, freight transfer (a Breezewood-style town of gas and motels)",
     "faction": "Night Haulers truckers' union (placeholder)",
     "mood": "sodium lights at 2 a.m., idling semis, a diner that never closes",
     "link_to": "spirewater"},
    {"id": "coldwater_bend", "name": "Coldwater Bend", "kind": "river_highway_town", "tier": "satellite",
     "role": "Omak-style river town: highway strip, one Main Street, rodeo grounds across the river, orchards",
     "districts": {"farm": 0.32, "residential": 0.28, "commercial": 0.18, "rodeo": 0.10, "roadside": 0.06, "civic": 0.06},
     "layout": ["main_street", "strip"], "start_residents": 12, "radius_cells": 7,
     "economy": "orchards, hay and cattle, the rodeo weekend, a regional shopping strip",
     "faction": "Bend Stampede Association (placeholder)",
     "mood": "dry sun, river cottonwoods, rodeo weekend crowds, wildfire smoke in August",
     "link_to": "gantry_ridge"},
    {"id": "hemlock_hollow", "name": "Hemlock Hollow", "kind": "logging_town", "tier": "satellite",
     "role": "forest logging town up the valley: timber yards, a sawmill, a quarry road",
     "districts": {"logging": 0.42, "residential": 0.30, "industrial": 0.16, "commercial": 0.12},
     "layout": ["main_street", "organic"], "start_residents": 10, "radius_cells": 6,
     "economy": "timber and stone for the cities' building boom; forest runs out if over-logged",
     "faction": "Hemlock Timber Co-op (placeholder)",
     "mood": "fog in the firs, woodsmoke, chainsaws at dawn, everyone knows your truck",
     "link_to": "spirewater"},
    {"id": "saltgrass_landing", "name": "Saltgrass Landing", "kind": "fishing_hamlet", "tier": "satellite",
     "role": "quiet river/coast hamlet: ferry dock, fish shacks, one retired engineer's barn",
     "districts": {"harbor": 0.40, "residential": 0.40, "farm": 0.10, "commercial": 0.10},
     "layout": ["organic", "main_street"], "start_residents": 8, "radius_cells": 5,
     "economy": "fish and ferry traffic; sells food to Harbor End",
     "faction": "the Landing's old families (placeholder)",
     "mood": "foghorns, gulls, salt grass, nothing happens until it does",
     "link_to": "harbor_end"},
]


def profiles_for(satellites):
    """The two cores plus the first `satellites` satellite towns (2-4)."""
    cores = [p for p in PROFILES if p["tier"] == "core"]
    sats = [p for p in PROFILES if p["tier"] == "satellite"][:satellites]
    return cores + sats
