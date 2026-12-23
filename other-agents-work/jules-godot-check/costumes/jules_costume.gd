extends RefCounted
class_name JulesCostume
# Put a Jules event costume on a loaded jules.glb. Tested in Godot 4.7.2 Forward+ (Graphy 2, Dec 5).
# usage:  JulesCostume.apply(jules_root, "res://costumes/jules_zeus.glb")   # zeus | knight | scifi
#         JulesCostume.clear(jules_root)                                    # back to the hoodie, jeans, cap, backpack
# The costume glbs carry the same 55-bone armature; the pieces are moved onto Jules's Skeleton3D (bone names match).
# Each jules_<name>.json next to the glb lists "hide_on_jules" (default clothes/hair to hide) and "toggle" (e.g. Knight_Visor).
const TAG := "costume_piece"
static func _meshes(n: Node, out: Array) -> void:
	if n is MeshInstance3D: out.append(n)
	for c in n.get_children(): _meshes(c, out)
static func _skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D: return n
	for c in n.get_children():
		var s := _skeleton(c)
		if s: return s
	return null
static func apply(jules: Node, glb_path: String) -> void:
	clear(jules)
	var info = JSON.parse_string(FileAccess.get_file_as_string(glb_path.get_basename() + ".json"))
	var all: Array = []; _meshes(jules, all)
	for mi in all:
		if String(mi.name) in info["hide_on_jules"]: mi.visible = false; mi.set_meta("hidden_by_costume", true)
	var cs: Node = (load(glb_path) as PackedScene).instantiate()
	var skel := _skeleton(jules); var pieces: Array = []; _meshes(cs, pieces)
	for mi in pieces:
		mi.get_parent().remove_child(mi); skel.add_child(mi); mi.skeleton = NodePath(".."); mi.set_meta(TAG, true)
	cs.queue_free()
static func clear(jules: Node) -> void:
	var all: Array = []; _meshes(jules, all)
	for mi in all:
		if mi.has_meta(TAG): mi.get_parent().remove_child(mi); mi.queue_free()
		elif mi.has_meta("hidden_by_costume"): mi.visible = true; mi.remove_meta("hidden_by_costume")
static func set_visor_up(jules: Node, up: bool) -> void:
	var all: Array = []; _meshes(jules, all)
	for mi in all:
		if String(mi.name) == "Knight_Visor": mi.visible = not up
