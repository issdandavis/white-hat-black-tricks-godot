# OpenStreetMap data (cached)

(c) OpenStreetMap contributors. The data is available under the Open Database License (ODbL 1.0):
https://www.openstreetmap.org/copyright and https://opendatacommons.org/licenses/odbl/1-0/

These files are raw Overpass API responses for a corridor about 4 km either side of US 101 from Port
Angeles to Hoquiam, WA (plus SR 112/110/113 spurs). region_sim uses them **only as a statistical and
structural reference** (junction spacing, road-class mix, dead-end ratios...) to build the corridor
profile `region_sim/profiles/olympic_101.json`. The generator produces original, invented road
networks; raw OSM geometry is not shipped into the game. If you redistribute this folder, keep this
notice (share-alike applies to the database).
