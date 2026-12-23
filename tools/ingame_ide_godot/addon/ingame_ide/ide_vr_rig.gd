class_name IdeVrRig
extends Node3D
## VR (OpenXR) front-end (MIT, original): the IDE as a curved world-space panel with floating holo side panels
## (files left, output right, status strip above, virtual keyboard below), laser pointers, grab-to-move and resize.
## Without an XR runtime it runs in "flat_fallback": same panels, same pointers, driven by simulated events (tests,
## desktop preview). Place the rig at the player's feet facing -Z; panels sit at comfortable defaults.

const COMFORT := {
	"eye_height": 1.6,          # m, used when no XR camera height is known
	"distance": 1.15,           # m from the eyes to the main panel centre
	"eye_drop": 0.12,           # main panel centre this far below the eyes (neck comfort)
	"main_size": Vector2(1.3, 0.72),
	"main_radius": 1.5,         # gentle curve; 0 = flat
	"side_size": Vector2(0.55, 0.62),
	"side_yaw_deg": 38.0,
	"status_size": Vector2(1.1, 0.14),
	"keyboard_size": Vector2(0.9, 0.32),
	"keyboard_tilt_deg": -40.0,
	"px_per_m": 1300.0,
}

var core: IdeCore
var main_screen: IdeWorldScreen
var panels := {}             # name -> IdeWorldScreen
var keyboard: IdeVirtualKeyboard
var pointers: Array = []
var xr_active := false
var mode := "flat_fallback"
var presence: IdePresence
var station_id := ""
var agent_label: Label3D


func setup(c: IdeCore, opts := {}) -> IdeVrRig:
	core = c
	name = str(opts.get("name", "IdeVrRig"))
	var cfg := COMFORT.duplicate()
	cfg.merge(opts.get("comfort", {}), true)
	var eye := float(cfg["eye_height"])
	var d := float(cfg["distance"])
	var ppm := float(cfg["px_per_m"])
	var cy := eye - float(cfg["eye_drop"])
	var ms: Vector2 = cfg["main_size"]
	main_screen = _panel("Main", IdePanel.new().setup(core, {"layout": "editor", "source": "vr", "font_size": 22}),
		ms, float(cfg["main_radius"]), ppm, false)
	main_screen.position = Vector3(0, cy, -d)
	var ss: Vector2 = cfg["side_size"]
	var yaw := deg_to_rad(float(cfg["side_yaw_deg"]))
	var half := ms.x * 0.5 + 0.08
	for side in [["Files", "files", -1.0], ["Output", "output", 1.0]]:
		var p := _panel(side[0], IdePanel.new().setup(core, {"layout": side[1], "source": "vr", "holo": true, "font_size": 22}),
			ss, 0.0, ppm, true)
		var s: float = side[2]
		var edge := Vector3(s * half, cy, -d + 0.08)
		p.position = edge + Vector3(s * ss.x * 0.5 * cos(yaw), 0, ss.x * 0.5 * sin(yaw))
		p.rotation.y = -s * yaw
	var st: Vector2 = cfg["status_size"]
	var status := _panel("Status", IdePanel.new().setup(core, {"layout": "status", "source": "vr", "holo": true, "font_size": 24}),
		st, 0.0, ppm, true)
	status.position = Vector3(0, cy + ms.y * 0.5 + st.y * 0.5 + 0.06, -d + 0.05)
	status.rotation.x = deg_to_rad(-8.0)
	keyboard = IdeVirtualKeyboard.new().setup(core, {"source": "vr"})
	var ks: Vector2 = cfg["keyboard_size"]
	var kb := _panel("Keyboard", keyboard, ks, 0.0, ppm, true)
	kb.position = Vector3(0, cy - ms.y * 0.5 - 0.22, -d + 0.45)
	kb.rotation.x = deg_to_rad(float(cfg["keyboard_tilt_deg"]))
	if core.labs != null:
		var lp := _panel("Lab", IdeLabPanel.new().setup(core, {"source": "vr", "mode": "full"}),
			Vector2(ss.x * 0.9, ms.y + 0.1), 0.0, ppm, true)
		var op: IdeWorldScreen = panels["Output"]
		lp.position = op.position + Vector3(cos(yaw), 0, -sin(yaw)) * (ss.x * 0.95)
		lp.rotation.y = op.rotation.y
	agent_label = Label3D.new()
	agent_label.name = "AgentTyping"
	agent_label.font = IdeTheme.font()
	agent_label.font_size = 40
	agent_label.pixel_size = 0.0012
	agent_label.modulate = IdeTheme.GOLD
	agent_label.outline_size = 6
	agent_label.position = status.position + Vector3(0, st.y * 0.5 + 0.06, 0)
	agent_label.visible = false
	add_child(agent_label)
	core.event.connect(_on_core_event)
	return self


func _on_core_event(n: String, _d: Dictionary) -> void:
	if n == "agent_activity" and agent_label:
		agent_label.visible = core.is_agent_active()
		agent_label.text = "AGENT TYPING  " + core.agent_summary()


func _panel(n: String, ui: Control, sz: Vector2, radius: float, ppm: float, holo: bool) -> IdeWorldScreen:
	var s := IdeWorldScreen.new()
	s.setup(ui, {"name": n, "size": sz, "radius": radius, "px": Vector2i(int(sz.x * ppm), int(sz.y * ppm)), "holo": holo})
	add_child(s)
	panels[n] = s
	return s


func screens() -> Array:
	return panels.values().filter(func(s): return s.visible)


## Kneeboard (idea from flight-sim kneeboards, no code borrowed): a small panel on the off-hand or lap.
## anchor = off-hand XRController3D or a lap Node3D; head = the XR camera. See IdeKneeboard.
var kneeboard: IdeKneeboard


func add_kneeboard(anchor: Node3D, head: Node3D, opts := {}) -> IdeKneeboard:
	var layout := str(opts.get("layout", "output"))
	var sz: Vector2 = opts.get("size", Vector2(0.24, 0.17))
	var ui := IdePanel.new().setup(core, {"layout": layout, "source": "vr", "holo": true, "font_size": 20,
		"notes_path": str(opts.get("notes_path", "/README.txt"))})
	var s := _panel("Kneeboard", ui, sz, 0.0, float(opts.get("px_per_m", 2600.0)), true)
	kneeboard = IdeKneeboard.new()
	kneeboard.name = "KneeboardControl"
	add_child(kneeboard)
	kneeboard.setup(self, s, anchor, head, opts)
	return kneeboard


## Try OpenXR. Returns true when a headset session is live; otherwise stays in flat_fallback (no errors).
## Only attempts initialize() when the project enables OpenXR (xr/openxr/enabled), so desktop/headless runs stay clean.
func start_xr() -> bool:
	xr_active = false
	mode = "flat_fallback"
	var iface := XRServer.find_interface("OpenXR")
	if iface == null or not bool(ProjectSettings.get_setting("xr/openxr/enabled", false)):
		return false
	if iface.is_initialized() or iface.initialize():
		get_viewport().use_xr = true
		xr_active = true
		mode = "openxr"
	return xr_active


## Add a laser pointer under parent (an XRController3D in VR, any Node3D when simulating).
func add_pointer(parent: Node3D) -> IdeVrPointer:
	var p := IdeVrPointer.new()
	p.rig = self
	parent.add_child(p)
	pointers.append(p)
	if parent is XRController3D:
		p.bind_controller(parent)
	return p
