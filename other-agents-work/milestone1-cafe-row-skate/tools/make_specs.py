
import json, math, struct
import numpy as np
ROOT="/workspace/milestone1-cafe-row-skate"
def bounds(p):
    b=open(p,'rb').read(); ln=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+ln])
    mn=np.array([1e9]*3); mx=-mn; tris=0
    for m in g['meshes']:
        for pr in m['primitives']:
            a=g['accessors'][pr['attributes']['POSITION']]
            mn=np.minimum(mn,a['min']); mx=np.maximum(mx,a['max'])
            tris+=g['accessors'][pr['indices']]['count']//3
    r=lambda v:[round(float(x),3) for x in v]
    return {"min":r(mn),"max":r(mx),"size":r(mx-mn)}, tris
def V(p): return [round(float(x),3) for x in p]
def rail(a,b,kind,typ):
    return {"a":V(a),"b":V(b),"kind":kind,"start":V(a),"end":V(b),"height":round((a[1]+b[1])/2,3),"type":typ}
def lip(a,b,down,typ):
    return {"a":V(a),"b":V(b),"down":V(down),"start":V(a),"end":V(b),"height":round((a[1]+b[1])/2,3),"type":typ}

stair=json.load(open(f"{ROOT}/stair_info.json"))
lan=json.load(open(f"{ROOT}/lanterns.json"))
A={}
files={
 "cafe_row_curb_straight":"assets/cafe_row_curb_straight.glb",
 "cafe_row_curb_corner":"assets/cafe_row_curb_corner.glb",
 "cafe_row_stair_rail_set":"assets/cafe_row_stair_rail_set.glb",
 "cafe_row_waxed_ledge":"assets/cafe_row_waxed_ledge.glb",
 "harbor_wayfinding_signpost":"assets/harbor_wayfinding_signpost.glb",
 "skatepark_exit_arch_sign":"assets/skatepark_exit_arch_sign.glb",
}
B={k:bounds(f"{ROOT}/{v}") for k,v in files.items()}

# corner: arc centre in glTF. Blender centre (-0.6,-0.6) -> glTF (-0.6, 0, 0.6). Outer radius 1.2, lip radius ~1.165
c=(-0.6,0.6)
poly=[]
for i in range(9):
    t=math.radians(90*i/8)
    rr=1.165
    poly.append(V((c[0]+rr*math.cos(t), 0.18, c[1]-rr*math.sin(t))))
corner_lips=[]
for i in range(8):
    a=poly[i]; b=poly[i+1]
    mx=(a[0]+b[0])/2-c[0]; mz=(a[2]+b[2])/2-c[1]
    l=math.hypot(mx,mz)
    corner_lips.append(lip(a,b,(mx/l,0,mz/l),"curb"))

assets={
 "cafe_row_curb_straight":{
   "file":files["cafe_row_curb_straight"],
   "description":"4.0 m modular straight street curb, 0.30 m deep, 0.18 m tall, chamfered road-side lip with dark skate-wax strip, 3 expansion joints, gutter apron bevel.",
   "aabb":B["cafe_row_curb_straight"][0],"triangles":B["cafe_row_curb_straight"][1],
   "pivot":"bottom-centre, y=0","road_side_local":"+Z","sidewalk_side_local":"-Z",
   "modular":{"length_m":4.0,"snap_axis":"X","tile_step_m":4.0},
   "collision":{"type":"box","aabb":B["cafe_row_curb_straight"][0]},
   "rails_local":[],
   "lips_local":[lip((-2.0,0.18,0.118),(2.0,0.18,0.118),(0,0,1),"curb")],
   "placement":"Sit the road-side face on the road edge line (Front St road edges at z = +/-4.5 from centre line). Curb depth 0.30 m eats into the sidewalk, not the road. Rotate 180 deg about Y on the north kerb so +Z local faces the road.",
   "lane_clearance":"No intrusion into traffic lanes or the gutter beyond the existing kerb line; sidewalk walking width unchanged."
 },
 "cafe_row_curb_corner":{
   "file":files["cafe_row_curb_corner"],
   "description":"90-degree corner curb, 1.2 m outer radius, 0.30 m deep, 0.18 m tall, waxed outer lip, radial expansion joints.",
   "aabb":B["cafe_row_curb_corner"][0],"triangles":B["cafe_row_curb_corner"][1],
   "pivot":"bottom-centre of AABB, y=0","arc_centre_local":[-0.6,0.0,0.6],
   "arc_span_local":"outer arc runs from (+0.6, 0.18, +0.6) to (-0.6, 0.18, -0.6); ends are radial cuts that butt straight curb segments",
   "outer_radius_m":1.2,"inner_radius_m":0.9,
   "collision":{"type":"convex_or_trimesh","aabb":B["cafe_row_curb_corner"][0],"note":"use trimesh or 6 rotated box segments along the arc"},
   "rails_local":[],
   "lips_local":corner_lips,
   "lip_polyline_local":poly,
   "placement":"Place at sidewalk corners so the arc centre is 1.2 m in from both kerb lines; straight segments butt the radial ends.",
   "lane_clearance":"Stays inside the corner sidewalk radius; does not enter crosswalks or lanes."
 },
 "cafe_row_stair_rail_set":{
   "file":files["cafe_row_stair_rail_set"],
   "description":"5-step coastal concrete stair set, 2.4 m walking width (3.08 m incl. cheek walls), 0.35 m treads, 0.17 m risers, 1.75 m run, 0.85 m rise, 0.85 m top landing, flared cheek walls, centre galvanized handrail (Ø0.055 m) 0.86 m above the nosing line at 25.9 deg with horizontal lead-ins and flange baseplates.",
   "aabb":B["cafe_row_stair_rail_set"][0],"triangles":B["cafe_row_stair_rail_set"][1],
   "pivot":"bottom-centre, y=0; stairs ascend toward -Z (bottom of stairs at +Z)",
   "collision":{"type":"trimesh_or_ramp_proxy","aabb":B["cafe_row_stair_rail_set"][0],
     "stair_ramp_proxy":{"note":"invisible ramp collider along the nosing line for rolling down/up; disable step collision when using it",
        "bottom":[0.0,0.0,1.3],"top":[0.0,0.85,-0.45],"width":2.4,"slope_deg":25.9,
        "bottom_ground":[0.0,0.0,1.3],"top_landing":[0.0,0.85,-0.45]},
     "cheek_walls":[{"min":[-1.54,0.0,-1.3],"max":[-1.2,1.15,1.3]},{"min":[1.2,0.0,-1.3],"max":[1.54,1.15,1.3]}]},
   "rails_local":[
     rail(stair["rail_bottom_leadin_end"],stair["rail_slope_start"],"flat","handrail"),
     rail(stair["rail_slope_start"],stair["rail_slope_end"],"down","handrail"),
     rail(stair["rail_slope_end"],stair["rail_top_leadin_end"],"flat","handrail")],
   "rail_spline_points_local":{"start":stair["rail_bottom_leadin_end"],"slope_start":stair["rail_slope_start"],"mid":V([(a+b)/2 for a,b in zip(stair["rail_slope_start"],stair["rail_slope_end"])]),"slope_end":stair["rail_slope_end"],"end":stair["rail_top_leadin_end"]},
   "lips_local":[],
   "placement":"Bottom of stairs (+Z) at sidewalk level. Needs ~3.0 m depth; on Front St put it in a widened sidewalk pocket, plaza edge or the skatepark exit apron, not across the 3.0 m walking strip.",
   "lane_clearance":"Keep >= 1.2 m clear pedestrian passage beside the stair if placed on a sidewalk; never on the road or bus lane."
 },
 "cafe_row_waxed_ledge":{
   "file":files["cafe_row_waxed_ledge"],
   "description":"3.6 x 0.85 m mossy stacked-stone street planter ledge, 0.48 m grind height, dark waxed concrete coping rim (low roughness ~0.18) on both long lips, recessed soil bed with low fern tufts (max height 0.625 m incl. ferns).",
   "aabb":B["cafe_row_waxed_ledge"][0],"triangles":B["cafe_row_waxed_ledge"][1],
   "pivot":"bottom-centre, y=0",
   "collision":{"type":"box","aabb":{"min":[-1.8,0.0,-0.427],"max":[1.8,0.48,0.427],"size":[3.6,0.48,0.855]},"note":"collision top at grind height 0.48; ferns are non-colliding decoration"},
   "rails_local":[],
   "lips_local":[
     lip((-1.8,0.48,-0.425),(1.8,0.48,-0.425),(0,0,-1),"ledge"),
     lip((-1.8,0.48,0.425),(1.8,0.48,0.425),(0,0,1),"ledge")],
   "placement":"Place on y=0.18 sidewalk, long axis parallel to the street, against the building front (back of sidewalk).",
   "lane_clearance":"0.85 m deep: against the facade it leaves ~1.85 m of the 3.0 m sidewalk clear (>= 1.2 m required)."
 },
 "harbor_wayfinding_signpost":{
   "file":files["harbor_wayfinding_signpost"],
   "description":"2.65 m cedar + galvanized steel wayfinding post on mossy-stone footing (0.28 m base footprint), three double-sided cedar plaques facing +Z: '<- HARBOR END SKATEPARK', 'CAFE ROW · FRONT ST ->', 'HARBOR STATE CAMPUS ^'.",
   "aabb":B["harbor_wayfinding_signpost"][0],"triangles":B["harbor_wayfinding_signpost"][1],
   "pivot":"bottom-centre, y=0","front_face_local":"+Z",
   "collision":{"type":"box","aabb":{"min":[-0.14,0.0,-0.14],"max":[0.14,2.65,0.14],"size":[0.28,2.65,0.28]},"note":"post + footing only; plaques start at y=1.5 (above head height)"},
   "rails_local":[],"lips_local":[],
   "placement":"Back edge of sidewalk, footing flush to the building line, front (+Z) facing the street/approach.",
   "lane_clearance":"0.28 m footprint at the back of the sidewalk keeps >= 2.4 m pedestrian width."
 },
 "skatepark_exit_arch_sign":{
   "file":files["skatepark_exit_arch_sign"],
   "description":"Cedar + galvanized portal: 4.4 m clear span between posts, 3.3 m clear headroom, 0.45 m deep, transom 'HARBOR END SKATEPARK · FRONT ST & CAFE ROW' on both faces, two warm 2650K lantern sconces on the +Z face.",
   "aabb":B["skatepark_exit_arch_sign"][0],"triangles":B["skatepark_exit_arch_sign"][1],
   "pivot":"bottom-centre, y=0","front_face_local":"+Z (lantern side)",
   "clear_span_m":4.4,"clear_headroom_m":3.3,
   "collision":{"type":"boxes","boxes":[
       {"name":"post_L","min":[-2.575,0.0,-0.225],"max":[-2.125,3.7,0.225]},
       {"name":"post_R","min":[2.125,0.0,-0.225],"max":[2.575,3.7,0.225]},
       {"name":"header_transom","min":[-2.71,3.3,-0.225],"max":[2.71,4.162,0.225]}],
     "note":"leave the 4.4 m x 3.3 m opening clear"},
   "lantern_lights":lan,
   "rails_local":[],"lips_local":[],
   "placement":"Straddle the skatepark exit path / sidewalk opening; opening faces along Z.",
   "lane_clearance":"Posts sit outside the walking path; do not place posts in the road or bus lane."
 },
}
spec={
 "asset_set":"Milestone 1: Park-to-Cafe-Row Living Town - street-skate assets",
 "units":"meters","up":"+Y (glTF)","pivot":"bottom-centre at y=0",
 "conventions":{
   "rails_local":"same dict as skatepark.gd / skatepark_builder.gd: {a: Vector3, b: Vector3, kind: 'flat'|'down'|'kinked'|'rail'}; 'start','end','height','type' are duplicated aliases for readability",
   "lips_local":"same dict as skatepark: {a: Vector3, b: Vector3, down: Vector3} where down points off the lip toward the drop/road; aliases start/end/height/type added",
   "coordinates":"asset-local; transform by the instance transform when placing",
   "godot_parse_example":"var a := Vector3(d.a[0], d.a[1], d.a[2])"
 },
 "town_reference":{"front_st_road_width_m":9.0,"front_st_road_edges_z":[-4.5,4.5],"sidewalk_m":1.5,"note":"from godot_slice/scripts/town_data.gd ROADS and data/traffic_lanes.json (read-only)"},
 "assets":assets,
}
json.dump(spec,open(f"{ROOT}/rail_ledge_specs.json","w"),indent=1)
print("ok")
