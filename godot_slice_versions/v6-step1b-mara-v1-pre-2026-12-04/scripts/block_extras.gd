class_name BlockExtras
extends RefCounted
## Borrowed-from-the-greats details for the first block (see
## docs/research/sims_skate3_zomboid.md): clutter in every room, things you
## can open (fridge, desk drawer, washers, snack machine, pastry case), a
## cutaway front wall when you're indoors, and warm light spilling onto the
## sidewalk at night.

var world: WorldBuilder
var openables: Array = []      # [{id, pos, hint, lines, pivot, open_rot, closed_rot, slide, timer}]
var cutaways: Array = []       # [{aabb, nodes}]
var spill_mats: Array[StandardMaterial3D] = []
var spill_lights: Array[OmniLight3D] = []
var _line_i := {}

func _init(w: WorldBuilder) -> void:
	world = w

func build() -> void:
	var y0 := WorldBuilder.FLOOR_Y
	var r := Node3D.new()
	r.name = "BlockExtras"
	world.root.add_child(r)
	# ---- openables ----
	# fridge door (kitchenette, apartment)
	var fp := Node3D.new()
	fp.position = Vector3(5.05, y0 + 0.95, -13.12)
	r.add_child(fp)
	world.box(fp, Vector3(0.8, 1.86, 0.06), Vector3(0.4, 0, 0.03), Color(0.55, 0.92, 0.95), false)
	world.box(fp, Vector3(0.05, 0.6, 0.06), Vector3(0.7, 0.2, 0.08), Color(0.95, 0.95, 1.0), false)
	world.box(r, Vector3(0.66, 1.6, 0.02), Vector3(5.45, y0 + 0.95, -13.16), Color(0.95, 1.0, 1.0), false, 1.2)   # fridge light
	world.box(r, Vector3(0.2, 0.25, 0.15), Vector3(5.3, y0 + 1.2, -13.3), Color(1.0, 0.9, 0.4), false)  # muffin box
	_add("fridge", Vector3(5.45, y0, -12.4), "[E] open the fridge", fp, Vector3(0, -1.75, 0), Vector3.ZERO, [
		"Fridge: oat milk, three eggs, one heroic lemon, and a muffin box labeled 'JULES ONLY (Mara)'.",
		"Fridge: still oat milk. Still the lemon. The lemon has seen things.",
		"Fridge: you stare into it like the answer's in there. It's a lemon."])
	# desk drawer pedestal under the PC desk
	world.box(r, Vector3(0.55, 0.62, 0.6), Vector3(-5.25, y0 + 0.31, -13.2), Color(0.45, 0.3, 0.2), true)
	var dp := Node3D.new()
	dp.position = Vector3(-5.25, y0 + 0.5, -12.88)
	r.add_child(dp)
	world.box(dp, Vector3(0.5, 0.2, 0.05), Vector3.ZERO, Color(0.55, 0.38, 0.25), false)
	world.box(dp, Vector3(0.18, 0.03, 0.03), Vector3(0, 0, 0.04), Color(0.95, 0.8, 0.3), false)
	_add("drawer", Vector3(-5.0, y0, -12.1), "[E] open the desk drawer", dp, Vector3.ZERO, Vector3.ZERO, [
		"Desk drawer: a USB stick labeled 'DO NOT', three bus transfers, and the lease. No couches over seven feet. Hm.",
		"Desk drawer: the bus transfers expire Friday. The couch does not.",
		"Desk drawer: a sticky note in your own handwriting: 'sandbox ONLY. future you is watching.'"], Vector3(0, 0, 0.35))
	# washers (the porthole spins harder when you open/poke it)
	_add("washer", Vector3(1.5, 0, -12.2), "[E] check a washer", null, Vector3.ZERO, Vector3.ZERO, [
		"Washer 4: one sock, abandoned. Not yours. Probably not yours.",
		"Washer 2: someone's hoodie that says HARBOR STATE UNIVERSITY. It still says 'community college' on the tag.",
		"Washer 6: empty and warm. The best kind of washer."])
	# snack machine
	var sn := Node3D.new()
	sn.position = Vector3(5.3, 1.5, -12.45)
	r.add_child(sn)
	world.box(sn, Vector3(0.18, 0.1, 0.06), Vector3.ZERO, Color(1.0, 0.45, 0.3), false)
	_add("snax", Vector3(5.3, 0, -11.8), "[E] use the SNAX machine", sn, Vector3.ZERO, Vector3.ZERO, [
		"SNAX: chips $1.50, mystery gum, and a granola bar from 2009. It drops the chips. Victory.",
		"SNAX: it eats a coin and thinks about it. Then: mystery gum. It's grape. Probably.",
		"SNAX: the 2009 granola bar is still there. It's become a landmark."], Vector3(0, -1.05, 0))
	# pastry case lid (cafe)
	var pc := Node3D.new()
	pc.position = Vector3(17.2, 1.6, -9.72)
	r.add_child(pc)
	world.box(pc, Vector3(1.6, 0.04, 0.6), Vector3(0, 0, -0.28), Color(0.85, 0.97, 1.0), false)
	_add("pastry", Vector3(17.2, 0, -9.0), "[E] peek in the pastry case", pc, Vector3(-0.9, 0, 0), Vector3.ZERO, [
		"Pastry case: the mysterious muffins. Mara says they're 'seasonal.' It's summer. Which season?",
		"Pastry case: one croissant left. It's looking at you. You're looking at it.",
		"Pastry case: a card says 'closers eat free after 23:00.' The closers ride the last bus."])
	# ---- clutter (lived-in rooms) ----
	var boxes_c := Color(0.85, 0.68, 0.45)
	for i in 3:
		world.box(r, Vector3(0.7, 0.5, 0.5), Vector3(4.3 - i * 0.15, y0 + 0.25 + i * 0.5, -5.2), boxes_c.darkened(i * 0.08), i == 0)
	world.make_sign(r, "KITCHEN??", Vector3(4.15, y0 + 1.25, -4.94), Color(0.2, 0.15, 0.3), 22)
	world.box(r, Vector3(0.6, 0.35, 0.45), Vector3(-1.5, y0 + 0.18, -9.8), Color(0.3, 0.75, 0.95), false)      # laundry basket
	for i in 4:
		world.box(r, Vector3(0.32, 0.06, 0.24), Vector3(-4.2, y0 + 0.03 + i * 0.065, -8.2), [Color(1, 0.4, 0.5), Color(0.3, 0.6, 1), Color(1, 0.85, 0.3), Color(0.5, 1, 0.6)][i], false)  # book stack
	world.box(r, Vector3(0.45, 0.05, 0.45), Vector3(4.6, y0 + 0.95, -12.9), Color(0.95, 0.85, 0.7), false)      # pizza box on the counter
	world.box(r, Vector3(0.9, 1.2, 0.03), Vector3(-1.0, y0 + 1.9, -13.88), Color(1.0, 0.35, 0.7), false, 0.35)  # poster
	world.make_sign(r, "HACK THE\nPLANET\n(legally)", Vector3(-1.0, y0 + 1.9, -13.85), Color(1, 1, 1), 18)
	world.box(r, Vector3(0.5, 0.25, 0.4), Vector3(-2.2, 1.15, -7.5), Color(0.95, 0.5, 0.8), false)            # laundry on the folding counter
	world.box(r, Vector3(0.7, 0.55, 0.5), Vector3(4.6, 0.28, -9.0), Color(0.4, 0.55, 0.95), false)              # laundry bag
	world.box(r, Vector3(0.12, 0.04, 0.3), Vector3(0.8, 0.02, -10.6), Color(1.0, 1.0, 1.0), false)              # the lost sock
	for xz in [Vector3(12.2, 0.79, -6.4), Vector3(13.9, 0.79, -6.0), Vector3(11.1, 1.11, -4.35)]:
		world.cyl(r, 0.05, 0.11, xz, Color(1, 1, 1))                                                             # cups
	world.box(r, Vector3(0.2, 0.25, 0.2), Vector3(13.6, 1.18, -10.3), Color(0.8, 0.95, 1.0), false)              # tip jar
	world.make_sign(r, "TIPS \u2192\nLAST BUS FUND", Vector3(13.6, 1.5, -9.9), WorldBuilder.NEON_GOLD, 14)
	world.box(r, Vector3(0.5, 0.9, 0.5), Vector3(-9.5, 0.45, -1.0), Color(0.35, 0.55, 0.45), true)                # trash can
	world.box(r, Vector3(0.5, 1.0, 0.45), Vector3(-15.8, 0.5, -1.0), Color(1.0, 0.45, 0.35), true)                # newspaper box
	world.make_sign(r, "HARBOR\nHERALD", Vector3(-15.8, 0.85, -0.76), Color(1, 1, 1), 14)
	# ---- warm light spilling onto the sidewalk at night ----
	for sp in [[Vector3(0, 0.025, -2.7), Vector2(7.5, 2.6)], [Vector3(15, 0.025, -2.6), Vector2(9.5, 2.8)], [Vector3(-16, 0.025, 11.0), Vector2(7, 2.4)], [Vector3(-6, 0.025, 11.0), Vector2(6, 2.4)]]:
		var mi := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = sp[1]
		mi.mesh = pm
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.albedo_color = Color(1.0, 0.8, 0.45, 0.0)
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		mi.material_override = m
		mi.position = sp[0]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		r.add_child(mi)
		spill_mats.append(m)
	for lp in [Vector3(0, 2.0, -3.2), Vector3(15, 2.0, -3.4)]:
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.78, 0.5)
		l.omni_range = 6.5
		l.light_energy = 0.0
		l.position = lp
		r.add_child(l)
		spill_lights.append(l)
	# ---- cutaways ----
	cutaways.append({"aabb": AABB(Vector3(-6, -0.5, -14), Vector3(12, 3.7, 10)), "nodes": world.refs.get("cut_laundry", [])})
	cutaways.append({"aabb": AABB(Vector3(10, -0.5, -12), Vector3(10, 4.1, 8)), "nodes": world.refs.get("cut_cafe", [])})

func _add(id: String, pos: Vector3, hint: String, pivot: Node3D, open_rot: Vector3, closed_rot: Vector3, lines: Array, slide := Vector3.ZERO) -> void:
	openables.append({"id": id, "pos": pos, "hint": hint, "pivot": pivot, "open_rot": open_rot, "closed_rot": closed_rot,
		"lines": lines, "slide": slide, "home": pivot.position if pivot else Vector3.ZERO, "timer": 0.0})
	_line_i[id] = 0

func focus(p: Vector3) -> Dictionary:
	for o in openables:
		if p.distance_to(o["pos"]) < 1.3:
			return o
	return {}

## Open it (animate), return what Jules finds.
func use(o: Dictionary) -> String:
	o["timer"] = 3.5
	var i: int = _line_i[o["id"]]
	_line_i[o["id"]] = (i + 1) % o["lines"].size()
	if o["id"] == "washer":
		for d in world.spinners:
			if d.position.z < -12.0 and d.position.y < 2.0:
				d.set_meta("speed", float(d.get_meta("speed")) + 6.0)
	return o["lines"][i]

func tick(delta: float, p: Vector3, night: float) -> void:
	for o in openables:
		var piv: Node3D = o["pivot"]
		if o["timer"] > 0.0:
			o["timer"] -= delta
		var open := 1.0 if o["timer"] > 0.0 else 0.0
		if piv:
			piv.rotation = piv.rotation.lerp(o["open_rot"] * open + o["closed_rot"] * (1.0 - open), 8.0 * delta)
			piv.position = piv.position.lerp(o["home"] + o["slide"] * open, 8.0 * delta)
		if o["id"] == "washer" and open == 0.0:
			for d in world.spinners:
				if d.position.z < -12.0 and d.position.y < 2.0 and float(d.get_meta("speed")) > 8.0:
					d.set_meta("speed", float(d.get_meta("speed")) - 6.0)
	for m in spill_mats:
		m.albedo_color.a = 0.32 * night
	for l in spill_lights:
		l.light_energy = 1.4 * night
	var head := p + Vector3(0, 1.0, 0)
	for c in cutaways:
		var inside: bool = c["aabb"].has_point(head)
		for n in c["nodes"]:
			for ch in n.get_children():
				if ch is MeshInstance3D:
					ch.visible = not inside
