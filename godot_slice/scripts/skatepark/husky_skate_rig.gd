class_name HuskySkateRig
extends RefCounted

## Clean-room articulated skateboard rig hierarchy with automatic drop-in mesh loading
## for Graphy 2's meshes under res://assets/skatepark/husky_skate/ and procedural fallbacks.
##
## Hierarchy (Board local frame: +Z forward, +X left, +Y up):
##   Board (Node3D)
##     DeckPivot (Node3D)               # rotation.z = -deck_lean (gamma)
##       DeckVisual (Node3D)            # deck.glb or procedural curved kicktail deck + grip
##       FrontBushing (MeshInstance3D)  # color shifts with stiff (cyan) vs soft (amber)
##       RearBushing (MeshInstance3D)
##     FrontTruckPivot (Node3D)         # at (0, 0.055, +0.28); rotation.y = +truck_yaw (+sigma)
##       FrontTruckVisual (Node3D)      # truck_front.glb / truck.glb or procedural truck
##       WheelFL (Node3D)               # at (+0.09, -0.015, 0); rotation.x = wheel_spin
##       WheelFR (Node3D)               # at (-0.09, -0.015, 0); rotation.x = wheel_spin
##     RearTruckPivot (Node3D)          # at (0, 0.055, -0.28); rotation.y = -truck_yaw (-sigma)
##       RearTruckVisual (Node3D)       # truck_rear.glb / truck.glb or procedural truck
##       WheelRL (Node3D)               # at (+0.09, -0.015, 0); rotation.x = wheel_spin
##       WheelRR (Node3D)               # at (-0.09, -0.015, 0); rotation.x = wheel_spin

const DROPIN_DIR := "res://assets/skatepark/husky_skate"
const FRONT_TRUCK_POS := Vector3(0.0, 0.055, 0.28)
const REAR_TRUCK_POS := Vector3(0.0, 0.055, -0.28)
const DECK_PIVOT_POS := Vector3(0.0, 0.085, 0.0)
const WHEEL_OFFSET_L := Vector3(0.09, -0.015, 0.0)
const WHEEL_OFFSET_R := Vector3(-0.09, -0.015, 0.0)

static func _mat(col: Color, rough: float = 0.55, metal: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	m.metallic = metal
	return m

static func _try_load_dropin(rel_names: Array) -> Node3D:
	for rel in rel_names:
		var path := "%s/%s" % [DROPIN_DIR, str(rel)]
		if ResourceLoader.exists(path):
			var res := load(path)
			if res is PackedScene:
				var inst := (res as PackedScene).instantiate()
				if inst is Node3D:
					return inst as Node3D
	return null

static func build_board() -> Node3D:
	var b := Node3D.new()
	b.name = "Board"
	b.set_meta("husky_rig", true)

	# --- DeckPivot ---
	var deck_pivot := Node3D.new()
	deck_pivot.name = "DeckPivot"
	deck_pivot.position = DECK_PIVOT_POS
	b.add_child(deck_pivot)

	var deck_visual := Node3D.new()
	deck_visual.name = "DeckVisual"
	deck_pivot.add_child(deck_visual)
	var custom_deck := _try_load_dropin(["deck.glb", "deck.gltf", "deck.tscn"])
	if custom_deck != null:
		deck_visual.add_child(custom_deck)
		deck_visual.set_meta("source", "dropin")
	else:
		_build_procedural_deck(deck_visual)
		deck_visual.set_meta("source", "procedural")

	# Visible bushings mounted under DeckPivot over front/rear truck kingpins
	var bush_mat := _mat(Color(0.20, 0.82, 0.96), 0.35, 0.0)
	for pair in [["FrontBushing", 0.28], ["RearBushing", -0.28]]:
		var bush := MeshInstance3D.new()
		bush.name = str(pair[0])
		var bm := CylinderMesh.new()
		bm.top_radius = 0.015
		bm.bottom_radius = 0.017
		bm.height = 0.022
		bush.mesh = bm
		bush.material_override = bush_mat
		bush.position = Vector3(0.0, -0.018, float(pair[1]))
		deck_pivot.add_child(bush)

	# --- FrontTruckPivot ---
	var front_pivot := _build_truck_pivot("FrontTruckPivot", FRONT_TRUCK_POS, ["truck_front.glb", "truck.glb"], "WheelFL", "WheelFR")
	b.add_child(front_pivot)

	# --- RearTruckPivot ---
	var rear_pivot := _build_truck_pivot("RearTruckPivot", REAR_TRUCK_POS, ["truck_rear.glb", "truck.glb"], "WheelRL", "WheelRR")
	b.add_child(rear_pivot)

	# --- Graphy 2 articulated PBR preset GLBs (harbor_board_stiff.glb / harbor_board_soft.glb) ---
	_try_mount_graphy_presets(b, deck_pivot, front_pivot, rear_pivot)

	return b

static func _try_mount_graphy_presets(b: Node3D, deck_pivot: Node3D, front_pivot: Node3D, rear_pivot: Node3D) -> void:
	var stiff_path := "%s/harbor_board_stiff.glb" % DROPIN_DIR
	var soft_path := "%s/harbor_board_soft.glb" % DROPIN_DIR
	if not ResourceLoader.exists(stiff_path) and not ResourceLoader.exists(soft_path):
		return
	var mesh_root := Node3D.new()
	mesh_root.name = "MeshRoot"
	# Graphy 2 GLBs use -Z = nose/forward; Player Board uses +Z = nose/forward.
	mesh_root.rotation.y = PI
	b.add_child(mesh_root)

	var rigs := {}
	var nodes := {}
	for pair in [["stiff", stiff_path], ["soft", soft_path]]:
		var key: String = str(pair[0])
		var path: String = str(pair[1])
		if not ResourceLoader.exists(path):
			continue
		var ps := load(path) as PackedScene
		if ps == null:
			continue
		var inst := ps.instantiate() as Node3D
		if inst == null:
			continue
		inst.name = "HarborBoard_%s" % key.capitalize()
		inst.visible = (key == "stiff")
		mesh_root.add_child(inst)
		var arig := ArticulatedBoardRig.new()
		if arig.bind(inst):
			rigs[key] = arig
			nodes[key] = inst

	if not rigs.is_empty():
		b.set_meta("graphy_rigs", rigs)
		b.set_meta("graphy_nodes", nodes)
		b.set_meta("mesh_source", "graphy2_glb")
		# Hide procedural placeholder geometry while keeping named pivots active & articulated
		deck_pivot.visible = false
		front_pivot.visible = false
		rear_pivot.visible = false

static func _build_procedural_deck(parent: Node3D) -> void:
	var deck_col := Color(0.95, 0.28, 0.48)
	var ply_mat := _mat(deck_col, 0.45, 0.05)
	var stripe_mat := _mat(Color(0.14, 0.88, 0.92), 0.4, 0.1)
	var grip_mat := _mat(Color(0.11, 0.10, 0.14), 0.92, 0.0)

	# Main flat deck body (world y = 0.085 + 0.025 = 0.11, matching original player.gd)
	var body := MeshInstance3D.new()
	body.name = "DeckBody"
	var bm := BoxMesh.new()
	bm.size = Vector3(0.23, 0.024, 0.56)
	body.mesh = bm
	body.material_override = ply_mat
	body.position = Vector3(0.0, 0.025, 0.0)
	parent.add_child(body)

	# Bottom graphic stripe (visible during flips & carves)
	var stripe := MeshInstance3D.new()
	stripe.name = "DeckStripe"
	var sm := BoxMesh.new()
	sm.size = Vector3(0.12, 0.004, 0.50)
	stripe.mesh = sm
	stripe.material_override = stripe_mat
	stripe.position = Vector3(0.0, 0.012, 0.0)
	parent.add_child(stripe)

	# Nose & tail angled kicks
	for side in [["NoseKick", 0.34, -0.24], ["TailKick", -0.34, 0.24]]:
		var kick := MeshInstance3D.new()
		kick.name = str(side[0])
		var km := BoxMesh.new()
		km.size = Vector3(0.215, 0.020, 0.15)
		kick.mesh = km
		kick.material_override = ply_mat
		kick.position = Vector3(0.0, 0.042, float(side[1]))
		kick.rotation.x = float(side[2])
		parent.add_child(kick)

	# Grip tape top layer (world y ~= 0.125..0.132)
	var grip := MeshInstance3D.new()
	grip.name = "GripTape"
	var gm := BoxMesh.new()
	gm.size = Vector3(0.215, 0.008, 0.55)
	grip.mesh = gm
	grip.material_override = grip_mat
	grip.position = Vector3(0.0, 0.040, 0.0)
	parent.add_child(grip)

static func _build_truck_pivot(pivot_name: String, pos: Vector3, dropin_names: Array, left_wheel_name: String, right_wheel_name: String) -> Node3D:
	var pivot := Node3D.new()
	pivot.name = pivot_name
	pivot.position = pos

	var visual := Node3D.new()
	visual.name = pivot_name.replace("Pivot", "Visual")
	pivot.add_child(visual)

	var custom_truck := _try_load_dropin(dropin_names)
	if custom_truck != null:
		visual.add_child(custom_truck)
		visual.set_meta("source", "dropin")
	else:
		_build_procedural_truck(visual)
		visual.set_meta("source", "procedural")

	pivot.add_child(_build_wheel(left_wheel_name, WHEEL_OFFSET_L))
	pivot.add_child(_build_wheel(right_wheel_name, WHEEL_OFFSET_R))
	return pivot

static func _build_procedural_truck(parent: Node3D) -> void:
	var metal := _mat(Color(0.76, 0.79, 0.84), 0.28, 0.82)
	var dark_metal := _mat(Color(0.25, 0.27, 0.32), 0.38, 0.75)

	# Baseplate
	var base := MeshInstance3D.new()
	base.name = "Baseplate"
	var bm := BoxMesh.new()
	bm.size = Vector3(0.065, 0.010, 0.085)
	base.mesh = bm
	base.material_override = dark_metal
	base.position = Vector3(0.0, 0.032, 0.0)
	parent.add_child(base)

	# Hanger / axle beam
	var hanger := MeshInstance3D.new()
	hanger.name = "Hanger"
	var hm := CylinderMesh.new()
	hm.top_radius = 0.011
	hm.bottom_radius = 0.011
	hm.height = 0.175
	hanger.mesh = hm
	hanger.material_override = metal
	hanger.rotation.z = PI * 0.5
	hanger.position = Vector3(0.0, -0.015, 0.0)
	parent.add_child(hanger)

	# Kingpin stem
	var kingpin := MeshInstance3D.new()
	kingpin.name = "Kingpin"
	var km := CylinderMesh.new()
	km.top_radius = 0.008
	km.bottom_radius = 0.008
	km.height = 0.045
	kingpin.mesh = km
	kingpin.material_override = dark_metal
	kingpin.position = Vector3(0.0, 0.008, 0.0)
	parent.add_child(kingpin)

static func _build_wheel(wheel_name: String, pos: Vector3) -> Node3D:
	var w_pivot := Node3D.new()
	w_pivot.name = wheel_name
	w_pivot.position = pos

	var custom_wheel := _try_load_dropin(["wheel.glb", "wheel.gltf"])
	if custom_wheel != null:
		w_pivot.add_child(custom_wheel)
		w_pivot.set_meta("source", "dropin")
		return w_pivot

	w_pivot.set_meta("source", "procedural")
	var tire := MeshInstance3D.new()
	tire.name = "Tire"
	var cm := CylinderMesh.new()
	cm.top_radius = 0.035
	cm.bottom_radius = 0.035
	cm.height = 0.038
	tire.mesh = cm
	tire.material_override = _mat(Color(0.20, 0.94, 0.98), 0.55, 0.0)
	tire.rotation.z = PI * 0.5
	w_pivot.add_child(tire)

	# Hub + spin indicator bar so rotation around X is visually unmistakable
	var spoke := MeshInstance3D.new()
	spoke.name = "SpinMark"
	var sm := BoxMesh.new()
	sm.size = Vector3(0.042, 0.046, 0.012)
	spoke.mesh = sm
	spoke.material_override = _mat(Color(0.12, 0.14, 0.18), 0.4, 0.5)
	w_pivot.add_child(spoke)

	return w_pivot

static func apply_articulation(board: Node3D, deck_lean: float, truck_yaw: float, wheel_spin: float, preset: String = "stiff", wheel_compression: Array = [], wheel_spins: Array = []) -> void:
	if board == null or not is_instance_valid(board):
		return
	var deck_pivot := board.get_node_or_null("DeckPivot") as Node3D
	if deck_pivot != null:
		deck_pivot.rotation.z = -deck_lean
		var bush_col := Color(0.20, 0.82, 0.96) if preset == "stiff" else Color(1.0, 0.58, 0.14)
		for bname in ["FrontBushing", "RearBushing"]:
			var bmesh := deck_pivot.get_node_or_null(bname) as MeshInstance3D
			if bmesh != null and bmesh.material_override is StandardMaterial3D:
				(bmesh.material_override as StandardMaterial3D).albedo_color = bush_col

	var front_pivot := board.get_node_or_null("FrontTruckPivot") as Node3D
	if front_pivot != null:
		front_pivot.rotation.y = truck_yaw
		for wname in ["WheelFL", "WheelFR"]:
			var w := front_pivot.get_node_or_null(wname) as Node3D
			if w != null:
				w.rotation.x = wheel_spin

	var rear_pivot := board.get_node_or_null("RearTruckPivot") as Node3D
	if rear_pivot != null:
		rear_pivot.rotation.y = -truck_yaw
		for wname in ["WheelRL", "WheelRR"]:
			var w := rear_pivot.get_node_or_null(wname) as Node3D
			if w != null:
				w.rotation.x = wheel_spin

	if board.has_meta("graphy_rigs"):
		var rigs: Dictionary = board.get_meta("graphy_rigs")
		var nodes: Dictionary = board.get_meta("graphy_nodes")
		var active_key := preset if rigs.has(preset) else ("stiff" if rigs.has("stiff") else str(rigs.keys()[0]))
		for k in nodes:
			var n := nodes[k] as Node3D
			if n != null and is_instance_valid(n):
				n.visible = (str(k) == active_key)
		var arig = rigs.get(active_key)
		if arig != null:
			# Positive deck_lean = left carve -> ArticulatedBoardRig expects negative roll for left carve
			arig.set_roll_rad(-deck_lean)
			arig.set_wheel_spin(wheel_spin)


# --- Dec 18: raycast bushing compression + per-wheel ground-synced spin (visual only) ---
const BUSHING_SQUASH := 0.38      # bushing mesh height scale loss at full compression
const TRUCK_SETTLE := 0.010      # m the truck/deck settles at full compression

## compression order FL, FR, RL, RR (0..1). Empty arrays leave the rig exactly as apply_articulation left it.
static func apply_wheel_contact(board: Node3D, compression: Array, spins: Array = []) -> void:
	if board == null or not is_instance_valid(board) or compression.size() < 4:
		return
	var c := [clampf(float(compression[0]), 0.0, 1.0), clampf(float(compression[1]), 0.0, 1.0), clampf(float(compression[2]), 0.0, 1.0), clampf(float(compression[3]), 0.0, 1.0)]
	var front: float = (c[0] + c[1]) * 0.5
	var rear: float = (c[2] + c[3]) * 0.5
	var left: float = (c[0] + c[2]) * 0.5
	var right: float = (c[1] + c[3]) * 0.5
	var deck_pivot := board.get_node_or_null("DeckPivot") as Node3D
	if deck_pivot != null:
		deck_pivot.position.y = DECK_PIVOT_POS.y - TRUCK_SETTLE * (front + rear) * 0.5
		# nose dips when the front bushings compress harder, deck rolls toward the compressed side (+X = left)
		deck_pivot.rotation.x = (front - rear) * 0.06
		for pair in [["FrontBushing", front], ["RearBushing", rear]]:
			var bmesh := deck_pivot.get_node_or_null(str(pair[0])) as MeshInstance3D
			if bmesh != null:
				bmesh.scale.y = 1.0 - BUSHING_SQUASH * float(pair[1])
	var names := [["FrontTruckPivot", "WheelFL", "WheelFR", 0, 1, front], ["RearTruckPivot", "WheelRL", "WheelRR", 2, 3, rear]]
	for t in names:
		var pivot := board.get_node_or_null(str(t[0])) as Node3D
		if pivot == null:
			continue
		var base_y := FRONT_TRUCK_POS.y
		pivot.position.y = base_y - TRUCK_SETTLE * 0.5 * float(t[5])
		# axle tilts with left/right compression difference of that truck
		pivot.rotation.z = (float(c[int(t[3])]) - float(c[int(t[4])])) * -0.05
		for wi in [3, 4]:
			var w := pivot.get_node_or_null(str(t[wi])) as Node3D
			if w == null:
				continue
			var idx := int(t[wi])
			var off: Vector3 = WHEEL_OFFSET_L if idx in [0, 2] else WHEEL_OFFSET_R
			w.position.y = off.y + TRUCK_SETTLE * float(c[idx])
			if spins.size() >= 4:
				w.rotation.x = float(spins[idx])
	board.set_meta("wheel_compression", c)
	board.set_meta("truck_compression", [front, rear])
	board.set_meta("side_compression", [left, right])
