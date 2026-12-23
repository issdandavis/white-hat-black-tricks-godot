extends SceneTree
## Builds res://harbor_end_street_populated.tscn: the GRA-32 street (instanced, untouched) + a crowd
## frame matching the street's -4 degree pitch, tagged life spots, 3 crowd cameras and the crowd director.
## usage: xvfb-run -a godot --headless --path . --script tools/crowd/build_populated.gd

const GRADE_DEG := 4.0
const SPOTS := [
	# name, type, x, z, facing_deg (0 = +Z uphill, -90 = toward the storefronts, +90 = toward the road from the shops), occupied, dwell min/max
	["Books_Window", "WINDOW_SHOP", -13.45, -5.0, -90, true, 8, 18],
	["Books_Awning", "AWNING_SHELTER", -13.25, -9.6, 90, false, 10, 22],
	["Tideline_Window_A", "WINDOW_SHOP", -13.45, -12.1, -90, true, 8, 18],
	["Tideline_Chat", "CHAT_PAIR", -12.75, -15.6, 0, true, 14, 30],
	["Tideline_Window_B", "WINDOW_SHOP", -13.45, -17.7, -90, false, 6, 14],
	["Tideline_Hardware_Awning", "AWNING_SHELTER", -13.3, -19.0, 70, true, 12, 26],
	["Hardware_Window_A", "WINDOW_SHOP", -13.45, -21.2, -90, true, 8, 16],
	["Hardware_Window_B", "WINDOW_SHOP", -13.45, -23.4, -90, false, 6, 14],
	["Hardware_Chat", "CHAT_PAIR", -12.6, -28.4, 0, true, 14, 30],
	["Netside_Window", "WINDOW_SHOP", -13.45, -33.2, -90, false, 6, 14],
	["Far_Curb_Phone", "PHONE_PAUSE", -10.8, -7.4, 160, true, 6, 14],
	["Far_Curb_Phone_2", "PHONE_PAUSE", -10.8, -36.0, 20, false, 5, 12],
	["Cherry_Lean", "LEAN_CURB", 2.2, -3.6, -90, true, 10, 22],
	["Cherry_Chat", "CHAT_PAIR", 1.95, -8.2, 0, true, 14, 30],
	["Cherry_Phone", "PHONE_PAUSE", 2.05, -14.5, -120, false, 5, 12],
	["Rockery_Lean", "LEAN_CURB", 2.2, -19.5, -90, false, 8, 18],
	["Rockery_Lean_2", "LEAN_CURB", 2.2, -31.0, -90, false, 8, 18],
	["Uphill_Phone", "PHONE_PAUSE", 2.0, 14.0, 180, false, 5, 12],
	["Cherry_Phone_Near", "PHONE_PAUSE", 2.05, 0.6, -150, true, 6, 14],
	["Books_Corner_Chat", "CHAT_PAIR", -12.55, -0.8, 0, true, 14, 30],
]
const CAMS := [
	["Cam_CrowdHero", Vector3(-0.7, 1.8, 8.5), Vector3(-4.6, 0.95, -42.0), 54.0],
	["Cam_CrowdSidewalk", Vector3(-2.1, 1.5, 2.6), Vector3(1.6, 1.0, -10.0), 50.0],
	["Cam_CrowdFlow", Vector3(-3.2, 9.0, 17.0), Vector3(-5.4, 0.3, -42.0), 56.0],
]

func _init() -> void:
	call_deferred("_run")

func _run() -> void:
	var LifeSpot = load("res://crowd/crowd_life_spot.gd")
	var Manager = load("res://crowd/harbor_crowd_manager.gd")
	var root := Node3D.new()
	root.name = "HarborEndStreetPopulated"
	var street: Node3D = (load("res://harbor_end_street_preview.tscn") as PackedScene).instantiate()
	street.name = "StreetPreview"
	root.add_child(street)
	var frame := Node3D.new()
	frame.name = "CrowdFrame"
	frame.rotation_degrees.x = -GRADE_DEG       # same pitch as StreetPreview/Street
	root.add_child(frame)
	var spots := Node3D.new()
	spots.name = "LifeSpots"
	frame.add_child(spots)
	for s in SPOTS:
		var n: Node3D = LifeSpot.new()
		n.name = s[0]
		n.set("spot_type", ["WINDOW_SHOP", "CHAT_PAIR", "LEAN_CURB", "AWNING_SHELTER", "PHONE_PAUSE"].find(s[1]))
		n.position = Vector3(s[2], 0.15, s[3])
		n.rotation_degrees.y = 90.0 if s[1] == "CHAT_PAIR" else float(s[4])
		n.set("start_occupied", s[5])
		n.set("dwell_min", float(s[6]))
		n.set("dwell_max", float(s[7]))
		spots.add_child(n)
	for c in CAMS:
		var cam := Camera3D.new()
		cam.name = c[0]
		cam.fov = c[3]
		cam.near = 0.05
		cam.far = 6000.0
		cam.transform = Transform3D(Basis.looking_at(c[2] - c[1], Vector3.UP), c[1])
		frame.add_child(cam)
	var mgr: Node3D = Manager.new()
	mgr.name = "HarborCrowd"
	var bodies: Array[PackedScene] = []
	for id in ["mara", "theo", "gus"]:
		bodies.append(load("res://assets/characters/%s/%s.glb" % [id, id]))
	mgr.set("body_scenes", bodies)
	mgr.set("body_ids", PackedStringArray(["mara", "theo", "gus"]))
	root.add_child(mgr)
	_own(root, root)
	var ps := PackedScene.new()
	print("PACK err=", ps.pack(root))
	print("SAVE tscn err=", ResourceSaver.save(ps, "res://harbor_end_street_populated.tscn"))
	root.free()
	quit()

func _own(n: Node, owner: Node) -> void:
	for c in n.get_children():
		c.owner = owner
		if c.scene_file_path == "":
			_own(c, owner)
