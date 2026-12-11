class_name AgentObs
extends RefCounted
## Agent bridge: builds the observation dict and the catalog of things an AI player can go to,
## interact with or talk to. Object ids are the game's own focus keys where one exists
## ("beat:bed", "npc:Mara", "beat:academy:enter:lab"), so `interact {id}` maps straight onto [E].
## Design: docs/design/agent_bridge.md

const SCHEMA_VERSION := 1
const NEAR_R := 15.0
const NEAR_MAX := 24

static func r3(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]

static func d2(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()

static func in_room(p: Vector3) -> bool:
	return p.x > 4000.0

## Every object the bridge knows right now: {id, name, kind, pos, verbs, reach}.
static func objects(main: Node) -> Array:
	var out: Array = []
	var w: WorldBuilder = main.world
	var st: GameState = main.state
	var d1: DayOne = main.day_one
	var ac: Academy = main.academy
	var add := func(id: String, name: String, kind: String, pos: Vector3, verbs: Array, reach := 1.0) -> void:
		# smart objects: verbs also come from what the object offers (smart_objects.gd)
		var offers := SmartObjects.offers_for(id)
		var vv := verbs.duplicate()
		for of in offers:
			if not of["verb"] in vv:
				vv.append(of["verb"])
		out.append({"id": id, "name": name, "kind": kind, "pos": pos, "verbs": vv, "reach": reach, "offers": offers})
	# home block
	add.call("beat:bed", "your bed", "object", w.refs["bed"], ["go_to", "interact", "sleep"], 1.3)
	add.call("pc", "your PC (CampusOS)", "object", w.refs["pc"], ["go_to", "interact"], 1.0)
	add.call("couch", "the green couch", "object", w.refs["couch_seat"], ["go_to", "interact"], 1.0)
	add.call("beat:radio", "the radio", "object", w.refs["radio"], ["go_to", "interact"], 0.9)
	add.call("beat:stop", "Cafe Row bus stop timetable", "object", w.refs["bus_stop"], ["go_to", "interact"], 1.6)
	if main.beats.dwelling_run(main.clock.minute) >= 0:
		add.call("beat:bus", "the bus (doors open)", "vehicle", Vector3(-11.5, 0, -0.5), ["go_to", "interact"], 2.0)
	add.call("beat:counter", "Mara's counter", "object", w.refs["cafe_counter_front"], ["go_to", "interact"], 1.0)
	# Phase 1: food / fun stations (needs.gd); interact spends money + game minutes and refills needs
	for sk in Needs.STATIONS:
		add.call("need:" + sk, str(Needs.STATIONS[sk]["name"]), "object", Needs.station_pos(sk), ["go_to", "interact"], 0.6)
	if st.flags.get("couch_choice", "") == "sit":
		add.call("beat:landing_sit", "the landing couch", "object", w.refs["landing_seat"], ["go_to", "interact"], 0.8)
	# FIRST DAY
	if d1 and d1.active():
		if d1.phone_prop.visible:
			add.call("beat:day1:phone", "phone + student ID", "object", d1.phone_prop.global_position, ["go_to", "interact"], 0.9)
		if d1.step_id() == "bus":
			add.call("beat:day1:bus", "the 07:40 to College Hill", "vehicle", DayOne.BUS_STOP, ["go_to", "interact"], 2.0)
		if d1.step_id() in ["roam", "home"] and not "latte" in d1.finds():
			add.call("beat:day1:latte", "the latte bet (Mara's counter)", "object", w.refs["cafe_counter_front"], ["go_to", "interact"], 1.0)
		if d1.guide.visible:
			add.call("ione", "IONE · orientation guide", "person", d1.guide.position, ["go_to"], 3.5)
		if d1.step_id() in ["roam", "home"] and not "lookout" in d1.finds():
			add.call("find:lookout", "Cedar Ridge outskirts lookout", "place", Vector3(205.0, TownData.ground_y(205.0, -20.0), -20.0), ["go_to"], 2.0)
	# DAY TWO (v11)
	var d2t: DayTwo = main.day_two
	if d2t and d2t.active():
		if d2t.id_prop.visible:
			add.call("beat:day2:id", "a student ID on the path", "object", d2t.id_prop.global_position, ["go_to", "interact"], 0.9)
		if d2t.held():
			var ww := d2t.wren_walker()
			if ww and ww.visible:
				add.call("beat:day2:return_wren", "Wren* (give her ID back)", "person", ww.global_position, ["go_to", "interact"], 1.6)
			add.call("beat:day2:return_box", "Learning Commons lost-and-found", "object", d2t.lostfound.global_position, ["go_to", "interact"], 1.2)
			if d2t.icarus.visible:
				add.call("beat:day2:sell", "Icarus House sophomore* (buys IDs)", "person", d2t.icarus.global_position, ["go_to", "interact"], 1.6)
	# unpacking
	var up: Unpacking = main.unpack
	if up:
		for k in up.box_nodes:
			if not up.remaining_in(k).is_empty() or (up.held != "" and up.item_def(up.held)[1] == k):
				add.call("beat:unpack_box:" + k, "the '%s' box" % Unpacking.BOXES[k][0], "object", (up.box_nodes[k] as Node3D).global_position, ["go_to", "interact"], 0.8)
		if up.held != "":
			add.call("beat:unpack_place", "the gold outline for what you're holding", "object", up.slot_point(up.held), ["go_to", "interact"], 0.6)
	# academy
	if ac:
		if ac.current == "":
			for id in Academy.DOORS:
				var dp: Vector3 = Academy.DOORS[id]["door"]
				var open: bool = ac.door_open(id)
				add.call("beat:academy:%s:%s" % ["enter" if open else "locked", id], str(Academy.DOORS[id]["title"]) + (" door" if open else " door (closed)"), "door", dp + Vector3(0, 0, 0.6), ["go_to", "interact"], 0.8)
		else:
			var info: Dictionary = ac.rooms[ac.current]
			var o: Vector3 = info["origin"]
			add.call("beat:academy:exit", "the way out", "door", o + Vector3(info["exit"].x, 0, info["exit"].z), ["go_to", "interact"], 0.8)
			add.call("beat:academy:seat", "your seat (gold square)", "object", o + info["seats"][int(info["player_seat"])], ["go_to", "interact"], 0.5)
			if ac.current == "dive":
				for ri in info["rigs"].size():
					add.call("beat:academy:rig" + ("" if ri == 0 else "#%d" % ri), "Rig %d" % (ri + 1), "object", o + info["rigs"][ri], ["go_to", "interact"], 0.6)
				add.call("beat:academy:bram", "Bram", "person", o + info["prof"], ["go_to", "talk"], 1.4)
	# people (they never follow Jules; the bridge never moves them)
	for n in main.npcs:
		if n.visible:
			add.call("npc:" + n.npc_name, n.npc_name, "person", n.global_position, ["go_to", "talk"], 1.4)
	for t in main.town_npcs:
		if t.visible and not t.far:
			add.call("town:" + t.npc_name, t.npc_name, "person", t.global_position, ["go_to", "talk"], 1.4)
	if main.gulls:
		for i in main.gulls.gulls.size():
			var gn: Node3D = main.gulls.gulls[i]["node"]
			if gn.visible:
				add.call("gull:%d" % i, "a gull", "animal", gn.global_position, ["go_to"], 4.0)
	return out

## Dec 9 observer roster: the people an observer at p is rendering right now (LOD "rendered"), nearest
## first. Anyone farther than ROSTER_R or culled to data-only simulation (TownWalker.far) is left out.
const ROSTER_R := 40.0
static func roster(main: Node, p: Vector3) -> Array:
	var out: Array = []
	var add := func(id: String, n: Node3D, spot: String, agentic: String) -> void:
		var dd := n.global_position.distance_to(p)
		if dd <= ROSTER_R and in_room(n.global_position) == in_room(p):
			out.append({"id": id, "name": n.get("npc_name"), "agentic_id": agentic, "spot": spot, "lod": "rendered", "distance": snappedf(dd, 0.01)})
	for n in main.npcs:
		if n.visible:
			add.call("npc:" + n.npc_name, n, n._current_spot, "")
	for t in main.town_npcs:
		if t.visible and not t.far:
			add.call("town:" + t.npc_name, t, t._current_spot, str(t.get_meta("agentic_id", "")))
	out.sort_custom(func(a, b): return a["distance"] < b["distance"] or (a["distance"] == b["distance"] and a["id"] < b["id"]))
	return out

## Named places for go_to: world + town spots (not hidden), academy doors, the two bus stops.
static func places(main: Node) -> Array:
	var out: Array = []
	var seen := {}
	for src in [main.world.spots, main.town.spots]:
		for k in src:
			var s: Dictionary = src[k]
			if bool(s.get("hidden", false)) or seen.has(k):
				continue
			seen[k] = true
			out.append({"id": "place:" + str(k), "name": str(k).replace("_", " "), "kind": "place", "pos": s["pos"], "verbs": ["go_to"], "reach": 1.2})
	out.append({"id": "place:hill_stop", "name": "College Hill bus stop", "kind": "place", "pos": DayOne.HILL_STOP, "verbs": ["go_to"], "reach": 1.5})
	out.append({"id": "place:cafe_row_stop", "name": "Cafe Row bus stop", "kind": "place", "pos": DayOne.BUS_STOP, "verbs": ["go_to"], "reach": 1.5})
	out.append({"id": "place:cedar_ridge", "name": "Cedar Ridge outskirts", "kind": "place", "pos": Vector3(205.0, TownData.ground_y(205.0, -20.0), -20.0), "verbs": ["go_to"], "reach": 2.0})
	return out

static func find(main: Node, id: String) -> Dictionary:
	for o in objects(main):
		if o["id"] == id:
			return o
	if id.begins_with("place:"):
		for o in places(main):
			if o["id"] == id:
				return o
	return {}

## The id the current FIRST DAY step points at (what the soft marker would show).
static func objective_target(main: Node) -> String:
	var tid := _objective_raw(main)
	# inside a room but the target is outside (or in another room): the way out comes first
	var ac: Academy = main.academy
	if tid != "" and ac and ac.current != "" and not tid in ["beat:academy:seat", "beat:academy:rig", "beat:academy:exit"] and not tid.begins_with("lampwell:"):
		return "beat:academy:exit"
	return tid

static func _objective_raw(main: Node) -> String:
	var d1: DayOne = main.day_one
	var d2t: DayTwo = main.day_two
	if d2t and d2t.active() and (d1 == null or not d1.active()):
		return _objective_day2(main, d2t)
	if d1 == null or not d1.active():
		return ""
	var ac: Academy = main.academy
	match d1.step_id():
		"unpack":
			if main.unpack.held != "":
				return "beat:unpack_place"
			for k in main.unpack.box_nodes:
				if not main.unpack.remaining_in(k).is_empty():
					return "beat:unpack_box:" + k
		"phone":
			return "beat:day1:phone"
		"bus":
			return "beat:day1:bus"
		"tour":
			return "ione"
		"class":
			var room := d1.class_room()     # pacing P1-4: after the 08:30 seat is gone, the next open class
			if ac.current == room:
				return "beat:academy:seat"
			if ac.current != "":
				return "beat:academy:exit"
			return "beat:academy:%s:%s" % ["enter" if ac.door_open(room) else "locked", room]
		"dive":
			if ac.current == "dive":
				return "beat:academy:rig"
			if ac.current != "":
				return "beat:academy:exit"
			return "beat:academy:%s:dive" % ("enter" if ac.door_open("dive") else "locked")
		"roam", "home":
			if d1.step_id() == "home" or d1.finds().size() >= 3:
				return "beat:bed"
			var p: Vector3 = main.player.global_position
			var best := ""
			var bd := INF
			for o in objects(main):
				var id: String = o["id"]
				if id == "beat:day1:latte" or id == "find:lookout" or id.begins_with("gull:"):
					var dd := d2(p, o["pos"])
					if dd < bd:
						bd = dd
						best = id
			return best
	return ""

static func _objective_day2(main: Node, d2t: DayTwo) -> String:
	var ac: Academy = main.academy
	if main.dive and main.dive.active == "lampwell":
		var n: DiveEnemy = main.dive.melee.nearest()
		return ("lampwell:" + n.uid) if n else "lampwell:next"
	match d2t.step_id():
		"class":
			if ac.current == "lecture":
				return "beat:academy:seat"
			if ac.current != "":
				return "beat:academy:exit"
			return "beat:academy:%s:lecture" % ("enter" if ac.door_open("lecture") else "locked")
		"id":
			if d2t.held():
				if str(main.state.flags.get("id_intent", "")) == "sell" and d2t.icarus.visible:
					return "beat:day2:sell"
				var ww := d2t.wren_walker()
				if ww and ww.visible:
					return "beat:day2:return_wren"
				return "beat:day2:return_box"
			if d2t.id_prop.visible:
				return "beat:day2:id"
			return "place:commons_steps"
		"dive":
			if main.clock.minute < Dive.LW_OPEN_MIN:
				return "beat:academy:exit" if ac.current != "" else "beat:academy:locked:lampwell_after_5pm"
			if ac.current == "dive":
				return "beat:academy:rig"
			if ac.current != "":
				return "beat:academy:exit"
			return "beat:academy:%s:dive" % ("enter" if ac.door_open("dive") else "locked")
		"home":
			return "beat:bed"
	return ""

## v11: the Lampwell Dive as the agent sees it (enemies carry their tell state).
static func dive_obs(main: Node) -> Variant:
	if main.dive == null or main.dive.active != "lampwell":
		return null
	var m: DiveMelee = main.dive.melee
	var en: Array = []
	for e in m.live_enemies():
		en.append((e as DiveEnemy).obs(m.pos))
	en.sort_custom(func(a, b): return a["dist"] < b["dist"] or (a["dist"] == b["dist"] and a["id"] < b["id"]))
	var w: Variant = null
	if m.wren and m.wren.visible:
		w = {"pos": r3(m.wren.position), "tags": m.stats["wren_tags"]}
	return {"world": "lampwell", "title": "Aethermoor · Floor 1: Lampwell Threshold", "act": m.act, "hearts": m.hearts, "pos": r3(m.pos),
		"yaw": snappedf(m.yaw, 0.001), "wave": m.wave, "wave_name": DiveMelee.WAVES[clampi(m.wave, 0, DiveMelee.WAVES.size() - 1)]["name"] if m.wave >= 0 else "",
		"wave_live": m.wave_live, "cleared": m.cleared, "flickers": m.flickers, "parry_open": m.parry_t <= m.parry_win, "parry_window": m.parry_win, "dive_focus": int(round(m.focus)),
		"dodge_cd": snappedf(m.dodge_cd, 0.01), "rise_cd": snappedf(m.rise_cd, 0.01), "rise_cooldown": m.rise_cooldown(),
		"party": w, "enemies": en, "stats": m.stats.duplicate()}

## obs.arcade: the running cabinet (ArcadeSession.obs) + the save's scores + whether Jules stands at the machine.
static func arcade_obs(main: Node) -> Dictionary:
	var ah = main.get("arcade_host")
	var o := {}
	if ah != null and is_instance_valid(ah) and (ah as ArcadeHost).session.sim != null:
		o = ArcadeBridgeOps.obs_block((ah as ArcadeHost).session, {})
	else:
		o = {"active": false, "cabinet": "", "result": null}
	var sb := ArcadeHost.save_block(main.state)
	o["hi"] = sb["hi"]
	o["plays"] = sb["plays"]
	var fa := Needs.focus_at(main.player.global_position)
	o["at_machine"] = not fa.is_empty() and fa[0] == "need:arcade"
	return o

static func build(main: Node, events: Array, step: int) -> Dictionary:
	var p: Vector3 = main.player.global_position
	var pl = main.player
	var clock: DayNight = main.clock
	var st: GameState = main.state
	var d1: DayOne = main.day_one
	var ac: Academy = main.academy
	var obs := {"schema_version": SCHEMA_VERSION, "step": step, "sim_s": snappedf(SimTime.ms / 1000.0, 0.001)}
	obs["day"] = clock.day
	obs["clock"] = clock.clock_text()
	obs["minute"] = snappedf(clock.minute, 0.01)
	obs["clock_on"] = not clock.paused
	obs["area"] = main.district_at(p)
	var place := ""
	var pbest := 6.0
	for o in places(main):
		var dd := p.distance_to(o["pos"])
		if dd < pbest:
			pbest = dd
			place = o["id"]
	obs["place"] = place
	var holding := ""
	if main.unpack and main.unpack.held != "":
		holding = str(main.unpack.item_def(main.unpack.held)[3])
	obs["jules"] = {"pos": r3(p), "yaw": snappedf(pl.yaw, 0.001), "gait": pl.gait, "board": pl.board_state,
		"seated": pl.seated, "holding": holding, "in_room": ac.current if ac else ""}
	obs["needs"] = Needs.obs(st)              # Phase 1: {energy, hunger, social, fun, low, mood, dive_focus, ...}
	obs["npc_memory"] = NpcMemory.obs(st)     # Phase 1: people Jules has met: {id: {name, talks, last_day, fam, talked_today, tags}}
	obs["meters"] = {"kind_cold": int(st.flags.get("kind_cold", 0)), "rule_rebel": int(st.flags.get("rule_rebel", 0)),
		"today": Meters.deeds_today(st), "story_day": int(st.flags.get("story_day", 0)), "energy": int(st.flags.get("energy", 100)),
		"id_choice": str(st.flags.get("id_choice", "")), "party_eligible": (st.flags.get("party_eligible", []) as Array).duplicate()}
	obs["money"] = st.money
	obs["credits"] = ac.credits() if ac else 0
	obs["license"] = ac.license_name() if ac else ""
	# objective
	var objv := {"mission": "", "step": "", "step_index": -1, "title": "", "lines": [], "target_id": "", "target_pos": null, "target_dist": null, "finds": []}
	if d1 and d1.active():
		var hl: Array = d1.hud_lines()
		objv["mission"] = "FIRST DAY"
		objv["step"] = d1.step_id()
		objv["step_index"] = d1.step()
		objv["title"] = str(DayOne.STEPS[d1.step()]["title"])
		objv["lines"] = hl
		objv["finds"] = d1.finds().duplicate()
		var tid := objective_target(main)
		objv["target_id"] = tid
		var to := find(main, tid)
		if not to.is_empty():
			objv["target_pos"] = r3(to["pos"])
			objv["target_dist"] = snappedf(p.distance_to(to["pos"]), 0.01)
	elif main.day_two and main.day_two.active():
		var d2t: DayTwo = main.day_two
		var hl2: Array = d2t.hud_lines()
		objv["mission"] = "DAY TWO"
		objv["step"] = d2t.step_id()
		objv["step_index"] = d2t.step()
		objv["title"] = str(DayTwo.STEPS[d2t.step()]["title"])
		objv["lines"] = hl2
		var tid2 := objective_target(main)
		objv["target_id"] = tid2
		if not tid2.begins_with("lampwell:"):
			var to2 := find(main, tid2)
			if not to2.is_empty():
				objv["target_pos"] = r3(to2["pos"])
				objv["target_dist"] = snappedf(p.distance_to(to2["pos"]), 0.01)
	elif main.day_two and bool(st.flags.get("day2_done", false)):
		objv["mission"] = "DAY TWO"
		objv["step"] = "done"
		objv["title"] = "DAY TWO complete"
	elif d1 and bool(st.flags.get("day1_done", false)):
		objv["mission"] = "FIRST DAY"
		objv["step"] = "done"
		objv["title"] = "FIRST DAY complete"
		objv["finds"] = d1.finds().duplicate()
	obs["objective"] = objv
	# focus (what [E] does right here)
	main._update_focus()
	obs["focus"] = {"id": main._focus, "hint": main.hud_hint.text} if main._focus != "" else null
	# nearby
	var near: Array = []
	var f: Vector3 = pl.facing()
	var f2 := Vector2(f.x, f.z)
	for o in objects(main) + places(main):
		var op: Vector3 = o["pos"]
		if in_room(op) != in_room(p):
			continue
		var dist := p.distance_to(op)
		if dist > NEAR_R:
			continue
		var dv := Vector2(op.x - p.x, op.z - p.z)
		var bearing := rad_to_deg(f2.angle_to(dv)) if dv.length() > 0.01 else 0.0
		near.append({"id": o["id"], "name": o["name"], "kind": o["kind"], "distance": snappedf(dist, 0.01),
			"bearing_deg": snappedf(bearing, 0.1), "pos": r3(op), "verbs": o["verbs"], "offers": o.get("offers", [])})
	near.sort_custom(func(a, b): return a["distance"] < b["distance"] or (a["distance"] == b["distance"] and a["id"] < b["id"]))
	obs["nearby"] = near.slice(0, NEAR_MAX)
	obs["roster"] = roster(main, p)
	# dialogue + menu
	var talk: String = main.hud_talk.text
	if talk != "":
		var i := talk.find(": ")
		obs["dialogue"] = {"speaker": talk.substr(0, i) if i > 0 else "", "line": talk.substr(i + 2).trim_prefix("\"").trim_suffix("\"") if i > 0 else talk}
	else:
		obs["dialogue"] = null
	var menu: ChoiceMenu = main.beats.menu
	if menu.is_open:
		var ch: Array = []
		for k in menu.options.size():
			ch.append({"index": k, "text": str(menu.options[k])})
		obs["menu"] = {"title": menu.title_l.text, "choices": ch}
	else:
		obs["menu"] = null
	obs["toast"] = main.hud_toast.text
	obs["busy"] = main.beats.busy()
	obs["in_dive"] = main.dive.active if main.dive else ""
	obs["dive"] = dive_obs(main)
	var sm: DaySummary = main.day_summary
	obs["summary"] = sm.data.duplicate(true) if sm and sm.is_open else null
	obs["events"] = events
	obs["done"] = bool(st.flags.get("day2_done", false)) if str(main.get_meta("agent_start", "day1")) == "day2" else bool(st.flags.get("day1_done", false))
	var m: float = clock.minute
	var nxt := -1
	for r in main.beats.bus_runs:
		if r >= m:
			nxt = r
			break
	var gone: bool = main.beats.last_bus_gone(m)
	obs["arcade"] = arcade_obs(main)          # Dec 9: Cafe Row cabinets (arcade_* actions); {active:false, hi, plays} when idle
	obs["last_bus"] = {"gone": gone, "next_bus": ("%02d:%02d" % [nxt / 60, nxt % 60]) if nxt >= 0 and not gone else "06:10",
		"minutes_to_last": snappedf(Beats.LAST_BUS + Beats.DWELL - m, 0.1) if not gone else 0.0, "last_bus": "23:45"}
	var tr = main.get("traffic")             # Dec 11: ambient traffic, only when it's on (off by default under the bridge)
	if tr != null and tr.density != "off":
		obs["traffic"] = tr.obs()
	var lan := LanMultiplayer.session(main)   # Dec 10: only in a LAN run (-- --lan-host / --lan-join)
	if lan != null:
		obs["lan"] = lan.obs()
	return obs
