class_name VoiceHooks
extends RefCounted
## Dec 9: voice-hook event stub for MELON DIABLO to fill later.
## Every spoken NPC line from a kit-built character raises one event:
##   {"type": "voice_hook", "npc": "dez", "key": "work_shift/0", "text": "...", "clip": "res://audio/voice/dez/work_shift_0.ogg", "has_clip": false}
## When the .ogg exists it is played (positional, on the speaker); until then the event is the hook:
## the bridge logs it (event kind "voice"), and MELON DIABLO's list of lines to record is just
## every (npc, key, text) in data/npcs/<id>.json dialogue.lines.
## No TTS at runtime, no network, no keys.

static var events: Array = []     # drained by the agent bridge (_drain_logs "voice")

static func clip_path(npc: String, key: String) -> String:
	return "res://audio/voice/%s/%s.ogg" % [npc, key.replace("/", "_")]

static func request(speaker: Node3D, npc: String, key: String, text: String) -> Dictionary:
	var cp := clip_path(npc, key)
	var has := ResourceLoader.exists(cp)
	var ev := {"type": "voice_hook", "npc": npc, "key": key, "text": text, "clip": cp, "has_clip": has}
	events.append(ev)
	if events.size() > 256:
		events.pop_front()
	if has and speaker != null and speaker.is_inside_tree():
		var p := AudioStreamPlayer3D.new()
		p.stream = load(cp)
		p.unit_size = 4.0
		p.position = Vector3(0, 1.6, 0)
		speaker.add_child(p)
		p.finished.connect(p.queue_free)
		p.play()
	return ev
