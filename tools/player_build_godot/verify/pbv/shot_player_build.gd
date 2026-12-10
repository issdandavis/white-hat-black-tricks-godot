## Verification screenshots of the live builder inside Graphy 2's Harbor Valley kit (golden hour).
## Args after `--`: --outdir=<folder>. Writes verify_ghost_hud.png (Build Mode: SAO HUD, holo ghost + snap ring,
## a piece mid-materialize, the save toast) and verify_built_structure.png (Build Mode off, finished build).
## Needs xvfb + Vulkan (lavapipe is fine). Prints `PBV_SHOT {json}`. MIT License - original code.
extends Node3D

const BASE := Vector3(60, 0, -100)   # on the town pad (y=0), near its north edge, hills behind

var outdir := "/tmp"

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--outdir="):
			outdir = a.substr(9)
	_run.call_deferred()

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func _snap(name: String) -> String:
	await RenderingServer.frame_post_draw
	var path := outdir.path_join(name)
	var err := get_viewport().get_texture().get_image().save_png(path)
	return path if err == OK else ""

func _run() -> void:
	var t0 := Time.get_ticks_msec()
	PBVCommon.install_game_input()
	var world: Node3D = (load("res://world_kit/scenes/harbor_valley_world.tscn") as PackedScene).instantiate()
	world.set("placeholder_town", false)
	add_child(world)
	var light: Node = world.get_node("WorldLighting")
	light.set("mood", 1)   # golden hour
	var kit_cam: Camera3D = world.get_node("Camera")
	kit_cam.set_process(false)
	kit_cam.set_physics_process(false)
	kit_cam.set_process_input(false)
	kit_cam.set_process_unhandled_input(false)
	var hm: Object = world.get("heightmap")
	var ground := float(hm.call("height_at", BASE.x, BASE.z)) if hm else 0.0
	var base := Vector3(BASE.x, ground, BASE.z)
	var pc := PBVCommon.make_player(self, base + Vector3(12, 0.05, 7), true)
	var player: CharacterBody3D = pc[0]
	player.rotation.y = deg_to_rad(22.0)   # turned a little toward the tower so the build is in frame
	var cam: Camera3D = pc[1]
	cam.make_current()
	var ctl := PlayerBuildController.new().setup(self, player, cam, {"kit_path": "res://world_kit", "slot": "shot", "heightmap": hm})
	ctl.animate = false
	var plan := [["floor", Vector3(2, 0, -6), 0.0, false], ["ramp", Vector3(2, 0, -6), 0.0, false],
		["floor", Vector3(2, 4, -10), 0.0, true], ["wall", Vector3(0.5, 0, -10), 0.0, false],
		["wall", Vector3(3.5, 0, -10), 0.0, false], ["doorway", Vector3(2, 0, -11.5), 0.0, false],
		["wall", Vector3(0.5, 4, -10), 0.0, true], ["doorway", Vector3(3.5, 4, -10), 0.0, true],
		["roof", Vector3(2, 8, -10), 0.0, true], ["platform", Vector3(6, 4, -10), 270.0, true],
		["sodium_streetlamp", Vector3(-1, 0, -3), 0.0, false], ["fir_a", Vector3(-4, 0, -10), 0.0, false]]
	var placed := 0
	var mid_id := ""
	await _frames(2)
	for step in plan:
		var r := ctl.place_at(step[0], base + (step[1] as Vector3), step[2], {"on_piece": step[3], "by": "shot"})
		if r.get("ok", false):
			placed += 1
			if step[0] == "doorway" and step[3]:
				mid_id = String(r["id"])
		else:
			print("PBV shot place failed ", step, " ", r)
		await get_tree().physics_frame
	# --- shot 1: Build Mode on, wall ghost aimed at the open cell east of the tower, upper doorway mid-materialize
	ctl.set_active(true)
	ctl.set_category("structures")
	ctl.select_index(0)   # wall
	var mid: Node3D = ctl.nodes.get(mid_id)
	await _frames(3)
	ctl.save()
	await _frames(3)
	if mid:
		PBFx.set_progress(mid, mid.position.y, mid.position.y + 3.8, 0.45)
	Engine.time_scale = 0.0   # hold the toast and the half-materialized doorway still for the capture
	await _frames(8)
	var st := ctl.status()
	var shot1 := await _snap("verify_ghost_hud.png")
	# --- shot 2: Build Mode off, everything solid, three-quarter view
	Engine.time_scale = 1.0
	if mid:
		PBFx.set_progress(mid, mid.position.y, mid.position.y + 3.8, 1.0)
	ctl.set_active(false)
	player.visible = false
	cam.top_level = true
	cam.global_position = base + Vector3(15, 6.5, 9)
	cam.look_at(base + Vector3(3, 3.2, -8), Vector3.UP)
	cam.fov = 58
	await _frames(10)
	var shot2 := await _snap("verify_built_structure.png")
	var res := {"ghost_hud": shot1, "built": shot2, "placed": placed, "ghost_valid": st.get("candidate", {}).get("valid", false),
		"candidate": st.get("candidate", {}), "hud_toast": ctl.hud.toast_text if ctl.hud else "", "ground_y": ground,
		"ms": Time.get_ticks_msec() - t0}
	print("PBV_SHOT ", JSON.stringify(res))
	get_tree().quit(0 if shot1 != "" and shot2 != "" and placed == plan.size() else 1)
