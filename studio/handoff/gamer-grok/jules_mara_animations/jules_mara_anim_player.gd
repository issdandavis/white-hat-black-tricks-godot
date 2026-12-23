class_name JulesMaraAnimPlayer
extends RefCounted
## Drop-in AnimationLibrary loader for Jules & Mara everyday-task + cutscene clips.
## Works with either the lean animation-only .glb (jules_tasks_cutscenes.glb / mara_tasks_cutscenes.glb)
## OR the pre-baked native Godot .res AnimationLibrary (jules_tasks_cutscenes.res / mara_tasks_cutscenes.res).
##
## Usage:
##   var loader := JulesMaraAnimPlayer.new()
##   var report := loader.attach_to_character(jules_instance, "res://.../jules_tasks_cutscenes.glb", "tasks_cutscenes")
##   loader.play("talk_excited_explain", 0.2)

const DEFAULT_LIB_NAME := "tasks_cutscenes"

const LOOP_CLIPS := {
	"idle_casual": true,
	"walk_casual": true,
	"jog_campus": true,
	"sit_chair_idle": true,
	"type_laptop_desk": true,
	"check_phone_stand": true,
	"pickup_interact": false,
	"lean_hangout_idle": true,
	"talk_casual_gesture": true,
	"talk_excited_explain": true,
	"listen_nod_react": true,
	"wave_greet": false,
	"laugh_shrug": false,
	"sit_talk_hangout": true,
}

var anim_player: AnimationPlayer
var skeleton: Skeleton3D
var library_name: String = DEFAULT_LIB_NAME
var loaded_clips: Array[String] = []

func attach_to_character(char_root: Node, source_path: String, lib_name: String = DEFAULT_LIB_NAME) -> Dictionary:
	library_name = lib_name
	loaded_clips.clear()
	var report := {
		"ok": false,
		"clips_loaded": 0,
		"tracks_checked": 0,
		"tracks_matched": 0,
		"missing_bones": [],
		"errors": [],
	}

	anim_player = _find_node_of_type(char_root, "AnimationPlayer") as AnimationPlayer
	skeleton = _find_node_of_type(char_root, "Skeleton3D") as Skeleton3D
	if anim_player == null:
		anim_player = AnimationPlayer.new()
		anim_player.name = "AnimationPlayer"
		char_root.add_child(anim_player)
	if skeleton == null:
		report["errors"].append("Target character has no Skeleton3D")
		return report

	var root_node: Node = anim_player.get_node_or_null(anim_player.root_node)
	if root_node == null:
		root_node = char_root
	var skel_rel_path := String(root_node.get_path_to(skeleton))

	var lib := AnimationLibrary.new()
	var res = ResourceLoader.load(source_path)
	if res == null:
		report["errors"].append("Failed to load resource: %s" % source_path)
		return report

	var raw_anims: Dictionary = {}
	if res is AnimationLibrary:
		for nm in (res as AnimationLibrary).get_animation_list():
			raw_anims[String(nm)] = (res as AnimationLibrary).get_animation(nm).duplicate(true)
	elif res is PackedScene:
		var tmp := (res as PackedScene).instantiate()
		var tmp_ap := _find_node_of_type(tmp, "AnimationPlayer") as AnimationPlayer
		if tmp_ap == null:
			tmp.free()
			report["errors"].append("PackedScene has no AnimationPlayer: %s" % source_path)
			return report
		for lib_key in tmp_ap.get_animation_library_list():
			var src_lib := tmp_ap.get_animation_library(lib_key)
			for nm in src_lib.get_animation_list():
				raw_anims[String(nm)] = src_lib.get_animation(nm).duplicate(true)
		tmp.free()
	else:
		report["errors"].append("Unsupported resource type for %s" % source_path)
		return report

	var missing_set := {}
	for clip_name in raw_anims.keys():
		var anim: Animation = raw_anims[clip_name]
		anim.loop_mode = Animation.LOOP_LINEAR if LOOP_CLIPS.get(clip_name, false) else Animation.LOOP_NONE
		for t_idx in anim.get_track_count():
			report["tracks_checked"] += 1
			var old_path := String(anim.track_get_path(t_idx))
			var colon := old_path.find(":")
			if colon >= 0:
				var bone_name := old_path.substr(colon + 1)
				if skeleton.find_bone(bone_name) >= 0:
					anim.track_set_path(t_idx, NodePath("%s:%s" % [skel_rel_path, bone_name]))
					report["tracks_matched"] += 1
				else:
					missing_set[bone_name] = true
		lib.add_animation(clip_name, anim)
		loaded_clips.append(clip_name)

	if anim_player.has_animation_library(library_name):
		anim_player.remove_animation_library(library_name)
	anim_player.add_animation_library(library_name, lib)

	report["clips_loaded"] = loaded_clips.size()
	report["missing_bones"] = missing_set.keys()
	report["ok"] = (loaded_clips.size() > 0 and report["missing_bones"].is_empty() and report["errors"].is_empty())
	return report

func save_library_res(out_res_path: String) -> int:
	if anim_player == null or not anim_player.has_animation_library(library_name):
		return ERR_DOES_NOT_EXIST
	var lib := anim_player.get_animation_library(library_name)
	return ResourceSaver.save(lib, out_res_path)

func play(clip_name: String, blend: float = 0.15, speed: float = 1.0) -> bool:
	if anim_player == null:
		return false
	var full := "%s/%s" % [library_name, clip_name]
	if not anim_player.has_animation(full):
		return false
	anim_player.play(full, blend, speed)
	return true

func seek_pose(clip_name: String, normalized_t: float) -> bool:
	if not play(clip_name, 0.0, 0.0):
		return false
	var full := "%s/%s" % [library_name, clip_name]
	var length := anim_player.get_animation(full).length
	anim_player.seek(clampf(normalized_t, 0.0, 1.0) * length, true)
	return true

static func _find_node_of_type(root: Node, type_name: String) -> Node:
	if root.is_class(type_name):
		return root
	for c in root.get_children():
		var hit := _find_node_of_type(c, type_name)
		if hit != null:
			return hit
	return null
