extends SceneTree
## Stride probe: local planted-foot speed vs body speed, LocoBlend vs AnimationPlayer, per gait.
var hm: Node3D
var f := 0
func _process(_d: float) -> bool:
	f += 1
	if f == 2:
		hm = HeroModel.new()
		hm.set("hero", OS.get_environment("CHAR") if OS.get_environment("CHAR") != "" else "jules")
		get_root().add_child(hm)
		hm.call("build")
	if f == 4:
		var lb = hm.get("loco_blend")
		var ap: AnimationPlayer = hm.get("_ap")
		var skel: Skeleton3D = hm.get("_skel")
		print("POINTS ", lb.points)
		for case in [[1.5, "walk"], [1.1, "walk"], [3.3, "jog"], [5.2, "sprint"]]:
			for mode in ["tree", "ap"]:
				var spd: float = case[0]
				var vs := []
				var prev := []
				var r: Array = hm.call("pick_loop", spd, "" if case[1] == "walk" else case[1])
				if mode == "ap":
					lb.tree.active = false
					ap.play("%s_%s" % [hm.get("hero"), r[0]], 0.0)
					ap.speed_scale = r[1]
				else:
					lb.tree.active = true
				for i in 240:
					if mode == "tree":
						lb.tick(1.0 / 60.0, spd, case[1] if case[1] != "walk" else "")
					else:
						ap.advance(1.0 / 60.0)
					var cur := []
					for b in ["ball_l", "ball_r"]:
						cur.append(skel.get_bone_global_pose(skel.find_bone(b)).origin)
					if prev.size() and i > 60:
						var k := 0 if cur[0].y < cur[1].y else 1
						vs.append((cur[k].z - prev[k].z) * 60.0)
					prev = cur
				vs.sort()
				print("STRIDE %s %s spd=%.2f loop=%s scale=%.2f  planted local z-vel median=%.2f  (should be -%.2f)  rate=%.3f blend=%.2f" % [mode, case[1], spd, r[0], r[1], vs[vs.size() / 2], spd, lb.rate, lb.blend_pos])
		return true
	return false
