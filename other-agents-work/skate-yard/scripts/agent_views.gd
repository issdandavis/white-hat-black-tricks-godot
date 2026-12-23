class_name AgentViews
extends Node
## Agent bridge: the three optional rendered views on top of the zero-person (JSON) view.
##   first  : from Jules's eyes, ~90° FOV
##   second : from whoever is watching Jules (conversation partner, else the nearest person with line
##            of sight), looking back at him; nobody? a point ahead of Jules looking back
##   third  : chase cam behind on a SpringArm3D (collision mask 1) so it never sits inside a wall
## Each is a SubViewport kept at UPDATE_DISABLED and rendered once (UPDATE_ONCE) only when a step
## asks for it. Headless (--agent-fast) has no renderer, so views are reported unavailable.
## Placement follows the three-views timing script Issac ran (tools_inbox/three_views_ref/three_views.gd):
## eye 1.62 m, first cam 0.12 m ahead looking 10 m out and 0.6 m down; watcher eye 1.6 m looking at the
## head (1.55 m), fallback 3.5 m ahead; chase cam 4.5 m back and 1.4 m up looking just ahead of the head.
## Differences: "forward" is player.facing() (heading_dir() only tracks the board), and the chase cam
## sits on a SpringArm3D so walls pull it in instead of clipping.

const DEFAULT_SIZE := Vector2i(640, 360)
const EYE := 1.62

var main: Node
var vps := {}
var cams := {}
var arm: SpringArm3D
var out_dir := ""
var port := 0

func setup(m: Node, p: int) -> AgentViews:
	main = m
	port = p
	process_mode = Node.PROCESS_MODE_ALWAYS
	out_dir = ProjectSettings.globalize_path("user://agent_views")
	DirAccess.make_dir_recursive_absolute(out_dir)
	for v in ["first", "second", "third"]:
		var vp := SubViewport.new()
		vp.name = "AgentView_" + v
		vp.size = DEFAULT_SIZE
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		vp.process_mode = Node.PROCESS_MODE_ALWAYS
		add_child(vp)
		var cam := Camera3D.new()
		cam.fov = 90.0 if v == "first" else 65.0
		cam.near = 0.05
		if v == "third":
			arm = SpringArm3D.new()
			arm.collision_mask = 1 | CameraColliders.LAYER
			arm.collision_mask = 1
			arm.spring_length = sqrt(4.5 * 4.5 + 1.4 * 1.4)   # 4.5 m back, 1.4 m up
			arm.margin = 0.25
			arm.process_mode = Node.PROCESS_MODE_ALWAYS
			vp.add_child(arm)
			arm.add_child(cam)
		else:
			vp.add_child(cam)
		vps[v] = vp
		cams[v] = cam
	return self

static func available() -> bool:
	return DisplayServer.get_name() != "headless"

func watcher() -> Dictionary:
	var p: Vector3 = main.player.global_position + Vector3(0, EYE, 0)
	var talk: String = main.hud_talk.text
	var cands: Array = []
	for n in main.npcs:
		if n.visible:
			cands.append([n.npc_name, n.global_position])
	for t in main.town_npcs:
		if t.visible and not t.far:
			cands.append([t.npc_name, t.global_position])
	if main.day_one and main.day_one.guide.visible:
		cands.append(["IONE", main.day_one.guide.position])
	# 1) the conversation partner
	for c in cands:
		var nm: String = str(c[0]).to_upper()
		if talk != "" and talk.to_upper().begins_with(nm.split(" ")[0].trim_suffix("*")):
			return {"who": c[0], "pos": c[1] + Vector3(0, 1.6, 0), "why": "talking"}
	# 2) the nearest person who can see him
	var space: PhysicsDirectSpaceState3D = main.player.get_world_3d().direct_space_state
	var best := {}
	var bd := 30.0
	for c in cands:
		var eye: Vector3 = c[1] + Vector3(0, 1.6, 0)
		var d := eye.distance_to(p)
		if d >= bd or d < 0.5:
			continue
		var q := PhysicsRayQueryParameters3D.create(eye, p, 1)
		q.exclude = [main.player.get_rid()]
		if space.intersect_ray(q).is_empty():
			bd = d
			best = {"who": c[0], "pos": eye, "why": "line_of_sight"}
	if not best.is_empty():
		return best
	# 3) nobody: a point ahead of Jules, looking back
	return {"who": "", "pos": p + main.player.facing() * 3.5, "why": "ahead"}

## Render the requested views once and save PNGs. Returns {name: path or null, "_info": {...}}.
## focus (Dec 9, character harness): a world point (a person's head) every view aims at instead.
func capture(names: Array, step: int, size := DEFAULT_SIZE, focus: Variant = null) -> Dictionary:
	var out := {}
	if not available():
		for n in names:
			out[n] = null
		out["_unavailable"] = "headless (--agent-fast): no renderer, views are off"
		return out
	var pl = main.player
	var eye0: Vector3 = pl.global_position + Vector3(0, EYE, 0)
	var head: Vector3 = pl.global_position + Vector3(0, 1.55, 0)
	var fwd: Vector3 = pl.facing()
	var aim := typeof(focus) == TYPE_VECTOR3
	if aim:
		var fl: Vector3 = focus - eye0
		fl.y = 0.0
		if fl.length() > 0.05:
			fwd = fl.normalized()
	var want: Array = []
	for n in names:
		if n == "arcade":
			# Dec 9: the running Cafe Row cabinet's own 480x270 viewport (ArcadeHost), rendered once like the others
			var ah = main.get("arcade_host")
			if ah != null and is_instance_valid(ah) and (ah as ArcadeHost).view != null:
				vps["arcade"] = (ah as ArcadeHost).vp
				vps["arcade"].render_target_update_mode = SubViewport.UPDATE_ONCE
				want.append(n)
			else:
				out[n] = null
			continue
		if not vps.has(n):
			out[n] = null
			continue
		var vp: SubViewport = vps[n]
		vp.size = size
		var cam: Camera3D = cams[n]
		match n:
			"first":
				# Dec 12 (roadmap 0.5): standing nose-to-a-wall gave a full-frame brick still. Keep the eye inside
				# the head, a short near plane, and when nothing is being aimed at and a wall is right in front,
				# look along the most open nearby direction instead (deterministic: 16 fixed yaws, nearest wins ties).
				cam.near = 0.05
				var fv := fwd
				if not aim and _clear(eye0, fwd, pl) < 1.4:
					var best := -1.0
					for i in 16:
						var a := TAU * float(i) / 16.0
						var d := fwd.rotated(Vector3.UP, a if i <= 8 else a - TAU)
						var room := _clear(eye0, d, pl) - 0.15 * absf(a if i <= 8 else a - TAU)
						if room > best + 0.01:
							best = room
							fv = d
				var eye := eye0 + fv * 0.02
				var look: Vector3 = focus if aim else eye0 + fv * 10.0 + Vector3(0, -0.6, 0)
				cam.global_transform = Transform3D(Basis.IDENTITY, eye).looking_at(look, Vector3.UP)
			"second":
				if aim:
					# a bystander 3.2 m off to the side of the subject, eye height, looking at them
					var side := fwd.cross(Vector3.UP).normalized()
					var from: Vector3 = focus + side * 3.2 - fwd * 0.8
					from.y = focus.y + 0.05
					cam.global_transform = Transform3D(Basis.IDENTITY, from).looking_at(focus, Vector3.UP)
					out["_second_from"] = {"who": "bystander", "why": "focus"}
					vp.render_target_update_mode = SubViewport.UPDATE_ONCE
					want.append(n)
					continue
				var w := watcher()
				out["_second_from"] = {"who": w["who"], "why": w["why"]}
				cam.global_transform = Transform3D(Basis.IDENTITY, w["pos"]).looking_at(head, Vector3.UP)
			"third":
				# the apartment is a roofless dollhouse whose walls have no colliders, so the arm can't feel
				# them: indoors the chase cam tilts up over the walls instead (~45 degrees)
				var pitch := -atan2(1.4, 4.5)
				if AgentActions.zone(pl.global_position) in ["apt", "landing"]:
					pitch = -0.8
				arm.global_transform = Transform3D(Basis(Vector3.UP, atan2(-fwd.x, -fwd.z)) * Basis(Vector3.RIGHT, pitch), head)
				arm.add_excluded_object(pl.get_rid())
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		want.append(n)
	if want.is_empty():
		return out
	await get_tree().physics_frame          # the SpringArm settles against walls
	await RenderingServer.frame_post_draw
	for n in want:
		var img: Image = (vps[n] as SubViewport).get_texture().get_image()
		var path := "%s/p%d_s%05d_%s.png" % [out_dir, port, step, n]
		img.save_png(path)
		out[n] = path
		(vps[n] as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	vps.erase("arcade")
	return out

## Free distance (m, capped at 6) from p along d, ignoring the player's own body.
func _clear(p: Vector3, d: Vector3, pl) -> float:
	var space: PhysicsDirectSpaceState3D = (main as Node3D).get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(p, p + d * 6.0)
	q.exclude = [pl.get_rid()]
	var hit := space.intersect_ray(q)
	return 6.0 if hit.is_empty() else p.distance_to(hit["position"])
