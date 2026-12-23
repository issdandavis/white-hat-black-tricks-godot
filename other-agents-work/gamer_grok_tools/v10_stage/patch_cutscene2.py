G='/workspace/college-hacker-game/godot_slice/scripts/'
def sub(path, a, b):
    s=open(G+path).read(); assert a in s, (path,a[:60]); s=s.replace(a,b,1); open(G+path,'w').write(s)
sub('main.gd','''	await _smoke_move(e)
''','''	await _smoke_move(e)
	await _smoke_cutscene(e)
''')
s=open(G+'main.gd').read()
s+='''

## v10 cutscene player: JSON loads, panels play in order, inserts + SFX pop, the choice returns, Esc skips to it.
func _smoke_cutscene(e: Array[String]) -> void:
	var d := CutscenePlayer.load_data("moving_day")
	var panels: Array = d.get("panels", [])
	_mcheck(e, panels.size() == 3 and ResourceLoader.exists(String(d["dir"]) + String(panels[0]["tex"])), "cutscene: moving_day.json loads (%d panels, art found)" % panels.size())
	var cs := cutscenes
	cs.auto = true
	cs.auto_line_secs = 0.05
	cs.auto_choice = 1
	cs.log_events.clear()
	var c := await cs.play("moving_day")
	var kinds := cs.log_events.map(func(x: Array) -> String: return String(x[0]))
	var lines := kinds.count("line")
	_mcheck(e, c == 1 and kinds.count("panel") == 3 and lines == 15 and kinds.count("insert") == 2 and "sfx" in kinds and "choice_shown" in kinds and not cs.visible,
		"cutscene: plays 3 panels, %d lines, 2 inserts, THUNK, then the choice (got %d)" % [lines, c])
	cs.log_events.clear()
	cs.auto_line_secs = 3.0
	cs.auto_choice = 0
	get_tree().create_timer(1.0).timeout.connect(cs.skip)
	c = await cs.play("moving_day")
	kinds = cs.log_events.map(func(x: Array) -> String: return String(x[0]))
	_mcheck(e, c == 0 and "skip" in kinds and kinds.count("panel") == 2 and "choice_shown" in kinds, "cutscene: Esc skips straight to the choice panel (%s)" % str(kinds))
	cs.auto = false
	cs.auto_line_secs = -1.0
	beats.start_couch_choice(false)
	_mcheck(e, not beats.menu.is_open and player.frozen, "cutscene: the landing is set up silently behind the cutscene")
	player.frozen = false
	npc("Mara").release()
	npc("Theo* (3A)").release()
	npc("Mara").model.sitting = false
'''
open(G+'main.gd','w').write(s)

# screenshots of the cutscene (v10_demo.gd)
s=open(G+'v10_demo.gd').read()
s+='''

# ---------------------------------------------------------------- cutscene shots
## -- --shots_v10_cutscene [--shots_base=280]: the Moving Day opener, one frame per panel beat
static func shots_cutscene(main: Node) -> void:
	var cnt := [int(V8Demo._arg("--shots_base=", "280"))]
	GameState.delete_save()
	main.hud_clock.get_parent().visible = false
	var cs: CutscenePlayer = main.cutscenes
	cs.auto = false
	var done := [false]
	cs.finished.connect(func(_c: int) -> void: done[0] = true)
	cs.play("moving_day")
	await V8Demo._wait(main, 2.5)
	cs._next = true
	await V8Demo._wait(main, 1.5)
	await _save(main, cnt, "cutscene_p1_arrival")
	for i in 7:
		cs._next = true
		await V8Demo._wait(main, 0.3)
	await V8Demo._wait(main, 1.4)
	cs._next = true
	await V8Demo._wait(main, 0.8)
	await _save(main, cnt, "cutscene_p6_couch_jam")
	for i in 3:
		cs._next = true
		await V8Demo._wait(main, 0.3)
	await V8Demo._wait(main, 1.0)
	for i in 3:
		cs._next = true
		await V8Demo._wait(main, 0.4)
	await V8Demo._wait(main, 2.0)
	await _save(main, cnt, "cutscene_p8_choice")
	cs._pick(0)
	await V8Demo._wait(main, 1.0)
	main.get_tree().quit()
'''
open(G+'v10_demo.gd','w').write(s)
s=open(G+'main.gd').read()
s=s.replace('"--movie_v10", "--movie_v10_loco"]:','"--movie_v10", "--movie_v10_loco", "--shots_v10_cutscene"]:',1)
s=s.replace('"--movie_v10_loco": "_movie_v10_loco"}[automation]','"--movie_v10_loco": "_movie_v10_loco", "--shots_v10_cutscene": "_shots_v10_cutscene"}[automation]',1)
s=s.replace('''func _movie_v10_loco() -> void:
	await V10Demo.movie_loco(self)
''','''func _movie_v10_loco() -> void:
	await V10Demo.movie_loco(self)

func _shots_v10_cutscene() -> void:
	await V10Demo.shots_cutscene(self)
''',1)
open(G+'main.gd','w').write(s)
print("patched2")
