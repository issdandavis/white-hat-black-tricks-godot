"""Harbor End (PA-inspired) layout options. Graphy 2, Dec 11 2026. All coordinates are game metres:
+x east, +z south, +y up, same frame as world_kit/terrain/heightmap_meta.json. Real coords are local metres
from First St & Lincoln St, Port Angeles (48.1190 N, 123.4300 W), same axes (north = -z). Real numbers come
from OSM/Nominatim (ODbL, reference only, never shipped)."""
SEA_Y = -3.0
TEST_BOX = (0, 120, 0, 80)          # Codet's test box x0,x1,z0,z1: keep clear
PLAY = (-958, 1090, -1026, 1022)    # heightmap extent

# real reference landmarks (local metres, from osm/geocode.json + OSM tiles); 'd' = straight-line metres from downtown
REAL = {
 "downtown":   dict(name="Downtown Front/First St (Lincoln St)", xz=(0,0)),
 "pier":       dict(name="City Pier + observation tower", xz=(202,-231)),
 "ferry":      dict(name="Coho ferry terminal (Black Ball)", xz=(-55,-314)),
 "valley_est": dict(name="Valley Creek estuary / ravine mouth", xz=(-613,-359)),
 "peabody":    dict(name="Peabody Creek ravine (mouth at downtown; ravine runs ~2 km south to the park visitor center)", xz=(3,-130)),
 "marina":     dict(name="Port Angeles Boat Haven (marina)", xz=(-1678,-697)),
 "mill":       dict(name="Paper mill at base of Ediz Hook (McKinley Paper)", xz=(-2794,-1718)),
 "hook_tip":   dict(name="Ediz Hook tip (Coast Guard Air Station)", xz=(1558,-2368)),
 "hospital":   dict(name="Olympic Medical Center", xz=(1167,413)),
 "college":    dict(name="Peninsula College", xz=(1250,2033)),
 "lincoln_pk": dict(name="Lincoln Park", xz=(-3353,423)),
 "onp_vc":     dict(name="Olympic NP visitor center / Hurricane Ridge Rd start", xz=(324,2176)),
 "ridge":      dict(name="Hurricane Ridge (visitor center), ~29 km by road", xz=(-5080,16500)),
 "airport":    dict(name="Fairchild Intl Airport", xz=(-5559,-222)),
 "high_school":dict(name="Port Angeles High School", xz=(-768,2077)),
 "victoria":   dict(name="Victoria, B.C. (ferry, 37 km)", xz=(4304,-33462)),
}

def V(name, xz, kind, real=None, zone="playable", note=""):
    return dict(name=name, xz=xz, kind=kind, real=real, zone=zone, note=note)

# ---------- Variant A: "Harbor Front" (downtown on the water, carved bay, playable spit) ----------
A = dict(
 id="A", title="Variant A: Harbor Front (downtown on the water)",
 carve=dict(kind="bay", shore_z=-100, x0=-700, x1=640, strait_x=(-250,400), spit=[(-260,-600),(-20,-650),(230,-690)], spit_w=34),
 landmarks=[
  V("Front Street (existing Main St)", (60,112), "downtown", "downtown"),
  V("Lantern Pier + Gull Tower", (150,-245), "pier", "pier", note="pier deck x144..156 z-100..-255 at the foot of a cross street; tower at the end"),
  V("Strait Ferry dock (ferry to Kestrel Isle)", (-95,-170), "ferry", "ferry", note="ferry sails NE into the backdrop"),
  V("Hollow Creek mouth (estuary pocket beach)", (-240,-115), "nature", "valley_est"),
  V("Pebble Creek Ravine (green strip through town)", (265,380), "nature", "peabody", note="x 235..295, z 160..640"),
  V("Snug Harbor Marina", (-380,-165), "job", "marina"),
  V("Hookbase Paper Mill + log yard", (-560,-340), "job", "mill"),
  V("Hookline Spit + Hookline Light", (230,-690), "nature", "hook_tip", note="spit grows out of the river-mouth marsh; harbour mouth opens NE between the tip and the east bluff"),
  V("Strait Valley Medical", (420,190), "job", "hospital"),
  V("Harbor State College (existing campus)", (700,120), "college", "college"),
  V("Cedar Park (pond, stumps, pump track)", (-640,60), "nature", "lincoln_pk"),
  V("Ridge Visitor Center (Gale Ridge Rd start)", (300,640), "route", "onp_vc"),
  V("Gale Ridge overlook (existing Aethermoor threshold)", (-414,802), "nature", "ridge", note="17-18 mi of real road -> ~1.6 km of switchbacks"),
  V("Airfield", None, "cut", "airport", zone="cut"),
  V("High school", None, "cut", "high_school", zone="cut", note="college game; fold its field into campus"),
  V("Kestrel Isle city lights (Victoria analog)", (900,-1700), "backdrop", "victoria", zone="backdrop"),
 ])

# ---------- Variant B: "Bluff Town" (keep the kit; port on the north flats) ----------
B = dict(
 id="B", title="Variant B: Bluff Town (keep the kit, port on the north flats)",
 carve=dict(kind="natural", shore_z=-600, spit=[(-900,-700),(-600,-930),(-150,-990),(300,-1010),(700,-1060)], spit_w=34),
 landmarks=[
  V("Main St (existing, inland 'upper town')", (60,112), "downtown", "downtown"),
  V("Lantern Pier + Gull Tower (end of Pier Rd)", (150,-700), "pier", "pier", note="Pier Rd runs straight north from Main St"),
  V("Strait Ferry dock", (-160,-660), "ferry", "ferry"),
  V("Hollow Creek estuary (existing creek to the bay)", (-260,-610), "nature", "valley_est"),
  V("Pebble Creek Ravine", (265,380), "nature", "peabody"),
  V("Snug Harbor Marina", (260,-640), "job", "marina"),
  V("Hookbase Paper Mill (existing industrial flats)", (40,-430), "job", "mill"),
  V("Hookline Spit tip + Light", (700,-1060), "nature", "hook_tip", zone="backdrop", note="tip sits in the backdrop ring"),
  V("Strait Valley Medical", (420,190), "job", "hospital"),
  V("Harbor State College (existing campus)", (700,120), "college", "college"),
  V("Cedar Park", (-640,60), "nature", "lincoln_pk"),
  V("Ridge Visitor Center", (300,640), "route", "onp_vc"),
  V("Gale Ridge overlook (existing)", (-414,802), "nature", "ridge"),
  V("Airfield", None, "cut", "airport", zone="cut"),
  V("High school", None, "cut", "high_school", zone="cut"),
  V("Kestrel Isle city lights", (900,-1700), "backdrop", "victoria", zone="backdrop"),
 ])

# activities (shared unless 'A'/'B' given) : (label, category, xzA, xzB)
ACTIVITIES = [
 ("Classes, library, lecture halls", "college", (700,120), (700,120)),
 ("Corner cafe shifts (barista)", "job", (-41,129), (-41,129)),
 ("Main St retail (record shop, thrift, hardware)", "job", (75,131), (75,131)),
 ("Hookbase Mill / port: dock hand, forklift", "job", (-560,-340), (40,-430)),
 ("Snug Harbor Marina: boat yard, bait shop", "job", (-380,-165), (260,-640)),
 ("Flats Rd auto shop (trades: mechanic)", "job", (-55,-60), (-55,-60)),
 ("Strait Valley Medical: orderly / volunteer", "job", (420,190), (420,190)),
 ("Arcade (Main St)", "hobby", (130,128), (130,128)),
 ("All-ages venue / music practice room", "hobby", (-8,131), (-8,131)),
 ("Pier fishing + crabbing", "hobby", (150,-240), (150,-740)),
 ("Skate: pier plaza ledges", "skate", (150,-90), (150,-610)),
 ("Skate: Bench St Stairs (existing)", "skate", (630,124), (630,124)),
 ("Skate: mill loading docks (night)", "skate", (-520,-300), (80,-460)),
 ("Skate: Gale Ridge Rd downhill", "skate", (300,700), (300,700)),
 ("Pump track (Cedar Park)", "skate", (-610,80), (-610,80)),
 ("Ravine trails + footbridge (existing)", "nature", (-176,124), (-176,124)),
 ("Spit beach: driftwood, seals, sunsets", "nature", (-20,-662), (-150,-985)),
 ("Marsh heron blind (existing)", "nature", (-342,-753), (-342,-753)),
]

# movement routes (polylines)
ROUTES = {
 "A": {
  "Strait Line Trail (rail-trail: walk/bike/skate)": [(-900,-470),(-640,-420),(-420,-250),(-240,-115),(-100,-108),(330,-108),(480,-170),(700,-260),(1000,-300)],
  "Bus loop (Route 1)": [(60,112),(420,190),(700,120),(560,-60),(150,-90),(-95,-90),(-380,-150),(-560,-300),(-360,40),(-60,110),(60,112)],
  "Gale Ridge Rd (skate downhill)": [(300,640),(220,700),(320,760),(140,800),(-100,760),(-300,820),(-414,802)],
  "Spit road": [(-330,-560),(-260,-600),(-20,-650),(230,-690)],
 },
 "B": {
  "Strait Line Trail (rail-trail: walk/bike/skate)": [(-900,-640),(-500,-620),(-260,-610),(60,-600),(400,-610),(700,-560),(1000,-500)],
  "Bus loop (Route 1)": [(60,112),(420,190),(700,120),(500,-300),(260,-600),(60,-600),(-160,-620),(-100,-300),(-60,110),(60,112)],
  "Pier Rd": [(150,104),(150,-700)],
  "Gale Ridge Rd (skate downhill)": [(300,640),(220,700),(320,760),(140,800),(-100,760),(-300,820),(-414,802)],
  "Spit road": [(-900,-700),(-600,-930),(-150,-990),(300,-1010)],
 },
}
