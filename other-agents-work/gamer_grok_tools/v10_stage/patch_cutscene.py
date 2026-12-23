import re
G='/workspace/college-hacker-game/godot_slice/scripts/'
def sub(path, a, b, count=1):
    s=open(G+path).read()
    assert a in s, (path, a[:60])
    s=s.replace(a,b,count); open(G+path,'w').write(s)

# beats: silent setup for the cutscene opener
sub('beats.gd','''func start_couch_choice() -> void:''','''func start_couch_choice(ask := true) -> void:''')
sub('beats.gd','''	player.frozen = true
	_ask("couch", "The couch is jammed on the landing. Mara's sitting on it. Your upstairs neighbor is holding out a soda.",
		["Keep wrestling the couch", "Sit and meet him"])
''','''	player.frozen = true
	if ask:
		_ask("couch", "The couch is jammed on the landing. Mara's sitting on it. Your upstairs neighbor is holding out a soda.",
			["Keep wrestling the couch", "Sit and meet him"])

## v10: the Moving Day cutscene's last panel asks the same question; its answer lands here.
func couch_from_cutscene(i: int) -> void:
	_couch_decided(clampi(i, 0, 1))
''')

# main: player node, opener
sub('main.gd','''var day_one: DayOne             # v10: FIRST DAY mission (day_one.gd)
''','''var day_one: DayOne             # v10: FIRST DAY mission (day_one.gd)
var cutscenes: CutscenePlayer   # v10: still-panel cutscenes (cutscene_player.gd)
''')
sub('main.gd','''	day_one = DayOne.new()
	add_child(day_one)
	day_one.setup(self)
''','''	day_one = DayOne.new()
	add_child(day_one)
	day_one.setup(self)
	cutscenes = CutscenePlayer.new()
	add_child(cutscenes)
''')
sub('main.gd','''	elif GameState.pending.get("post_intro", false):
		GameState.pending = {}
		beats.start_couch_choice()
	elif GameState.has_save():
		load_game()
	else:
		beats.start_couch_choice()
''','''	elif GameState.pending.get("post_intro", false):
		GameState.pending = {}
		call_deferred("_opening")
	elif GameState.has_save():
		load_game()
	else:
		call_deferred("_opening")
''')
sub('main.gd','''func _exit_tree() -> void:''','''## v10: a new game opens on the Moving Day cutscene (still panels, pan/zoom, bubbles); its 2-choice
## ending is the couch choice, then play goes live on the landing. -- --no-cutscene skips it.
func _opening() -> void:
	if "--no-cutscene" in OS.get_cmdline_user_args() or CutscenePlayer.load_data("moving_day").is_empty():
		beats.start_couch_choice()
		return
	beats.start_couch_choice(false)
	var hud_was: bool = hud_clock.get_parent().visible
	hud_clock.get_parent().visible = false
	var c := await cutscenes.play("moving_day")
	hud_clock.get_parent().visible = hud_was
	if c >= 0:
		beats.couch_from_cutscene(c)
	else:
		beats.start_couch_choice()

func _exit_tree() -> void:''')
print("patched")
