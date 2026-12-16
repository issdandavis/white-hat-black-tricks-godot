# Three live views around one character, measured on this GPU.
#
#   Godot_console.exe --path <godot_slice> --resolution 1280x720 \
#       --script C:/dev/godot/harness/three_views.gd -- <out_dir>
#
# Loads the game's main scene, then gives the player three SubViewports that share the game world:
#   first  = from the eyes, along the way the character faces (the VR view)
#   second = from the eyes of the nearest NPC (or a point ahead) looking back at the character
#   third  = a chase camera behind and above
# For each config it lets frames settle, then measures wall frame time (vsync off) and each view's
# GPU render time, and saves one PNG per view. Writes report.json. Does not edit the game.
extends SceneTree

const CONFIGS := [
    {"name": "window_only_720p", "views": 0, "size": Vector2i(0, 0), "window_3d": true},
    {"name": "three_views_360p", "views": 3, "size": Vector2i(640, 360), "window_3d": false},
    {"name": "three_views_720p", "views": 3, "size": Vector2i(1280, 720), "window_3d": false},
    {"name": "window_plus_three_360p", "views": 3, "size": Vector2i(640, 360), "window_3d": true},
    # second pass in reverse order, so warm-up and shader compiles can't favour one config
    {"name": "window_plus_three_360p#2", "views": 3, "size": Vector2i(640, 360), "window_3d": true},
    {"name": "three_views_720p#2", "views": 3, "size": Vector2i(1280, 720), "window_3d": false},
    {"name": "three_views_360p#2", "views": 3, "size": Vector2i(640, 360), "window_3d": false},
    {"name": "window_only_720p#2", "views": 0, "size": Vector2i(0, 0), "window_3d": true},
]
const SETTLE := 150
const MEASURE := 180

var out_dir := ""
var main: Node
var player: Node3D
var vps := {}
var cfg_i := -1
var count := 0
var phase := "boot"
var last_us := 0
var wall := []
var gpu := {}
var report := []


func _initialize() -> void:
    out_dir = OS.get_cmdline_user_args()[0]
    DirAccess.make_dir_recursive_absolute(out_dir)
    DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
    main = load("res://scenes/main.tscn").instantiate()
    root.add_child(main)
    current_scene = main
    RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(), true)


func _make_views() -> void:
    for n in ["first", "second", "third"]:
        var vp := SubViewport.new()
        vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
        var cam := Camera3D.new()
        cam.fov = 90.0 if n == "first" else 65.0
        cam.near = 0.05
        vp.add_child(cam)
        root.add_child(vp)
        cam.current = true
        RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), true)
        vps[n] = {"vp": vp, "cam": cam}


func _nearest_npc() -> Node3D:
    var best: Node3D = null
    var best_d := 30.0
    for list_name in ["npcs", "town_npcs"]:
        for n in main.get(list_name):
            var d: float = n.global_position.distance_to(player.global_position)
            if d < best_d and d > 0.8:
                best_d = d
                best = n
    return best


func _place_cameras() -> void:
    var fwd: Vector3 = player.heading_dir()
    var eye := player.global_position + Vector3(0, 1.62, 0)
    var head := player.global_position + Vector3(0, 1.55, 0)
    vps["first"]["cam"].look_at_from_position(eye + fwd * 0.12, eye + fwd * 10.0 + Vector3(0, -0.6, 0))
    var npc := _nearest_npc()
    var watcher := (npc.global_position + Vector3(0, 1.6, 0)) if npc else (eye + fwd * 3.5)
    vps["second"]["cam"].look_at_from_position(watcher, head)
    vps["third"]["cam"].look_at_from_position(head - fwd * 4.5 + Vector3(0, 1.4, 0), head + fwd * 1.0)


func _apply(cfg: Dictionary) -> void:
    root.disable_3d = not cfg["window_3d"]
    for n in vps:
        var vp: SubViewport = vps[n]["vp"]
        var on: bool = cfg["views"] > 0
        vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
        if on:
            vp.size = cfg["size"]


func _median(a: Array) -> float:
    if a.is_empty():
        return -1.0
    var s := a.duplicate()
    s.sort()
    return s[s.size() / 2]


func _process(_delta: float) -> bool:
    var now := Time.get_ticks_usec()
    match phase:
        "boot":
            count += 1
            if main.get("player") and count > 30:
                player = main.player
                _make_views()
                phase = "next"
        "next":
            cfg_i += 1
            if cfg_i >= CONFIGS.size():
                _finish()
                return true
            _apply(CONFIGS[cfg_i])
            count = 0
            phase = "settle"
        "settle":
            _place_cameras()
            count += 1
            if count >= SETTLE:
                count = 0
                wall.clear()
                gpu = {"window": [], "cpu_window": [], "cpu_process": [], "cpu_physics": []}
                for n in vps:
                    gpu[n] = []
                    gpu["cpu_" + n] = []
                phase = "measure"
        "measure":
            _place_cameras()
            if count > 0:
                wall.append((now - last_us) / 1000.0)
                gpu["window"].append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()))
                gpu["cpu_window"].append(RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid()))
                gpu["cpu_process"].append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)
                gpu["cpu_physics"].append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
                for n in vps:
                    gpu[n].append(RenderingServer.viewport_get_measured_render_time_gpu(vps[n]["vp"].get_viewport_rid()))
                    gpu["cpu_" + n].append(RenderingServer.viewport_get_measured_render_time_cpu(vps[n]["vp"].get_viewport_rid()))
            count += 1
            if count > MEASURE:
                _record(CONFIGS[cfg_i])
                phase = "next"
    last_us = now
    return false


func _record(cfg: Dictionary) -> void:
    var row := {"config": cfg["name"], "wall_ms_median": _median(wall), "fps_median": 1000.0 / maxf(_median(wall), 0.001)}
    for k in gpu:
        row[("ms_" if k.begins_with("cpu_") else "gpu_ms_") + k] = snappedf(_median(gpu[k]), 0.01)
    if cfg["views"] > 0:
        for n in vps:
            vps[n]["vp"].get_texture().get_image().save_png(out_dir.path_join("%s_%s.png" % [cfg["name"], n]))
    report.append(row)
    print("three_views: ", JSON.stringify(row))


func _finish() -> void:
    var npc := _nearest_npc()
    var info := {"gpu": RenderingServer.get_video_adapter_name(), "player_pos": str(player.global_position),
        "second_person_from": (npc.get("npc_name") if npc else "point ahead (no NPC within 30 m)"), "rows": report}
    var f := FileAccess.open(out_dir.path_join("report.json"), FileAccess.WRITE)
    f.store_string(JSON.stringify(info, "  "))
    f.close()
    quit(0)
