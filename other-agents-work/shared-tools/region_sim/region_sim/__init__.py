"""region_sim: seeded region generator + city/terrain agent simulation for White Hat, Black Tricks.

Terrain agents shape mountains, rain-erode slopes, carve rivers by flow accumulation and keep lakes.
City agents found settlements, lay highways/arterials/streets and grow zones day by day, driven by
Sims-style residents (needs, jobs, commutes) and a Stronghold-style resource stockpile.
Outputs region JSON, PNG maps, a per-day growth log and a world_build (wb) world + heightmap.
Standard library only. See README.md.
"""
__version__ = "1.0.0"
SCHEMA = "region-sim/1"

from .errors import RSError, BadInput, EnvError  # noqa: F401,E402
