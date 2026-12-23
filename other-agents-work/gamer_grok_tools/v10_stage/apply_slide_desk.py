#!/usr/bin/env python3
from pathlib import Path

# 1) hero_model stride bump for sprint
p = Path('/workspace/college-hacker-game/godot_slice/scripts/hero_model.gd')
s = p.read_text()
if 'func _loop_clip_speed' not in s:
    a = '''		if hint == "sprint" and spd > 3.6 and has_clip("sprint"):
		loco = "sprint"
		return [loco, spd / float(clip_speeds["sprint"])]
	if (hint == "jog" or hint == "sprint") and spd > 2.2 and has_clip("jog"):
		loco = "jog"
		return [loco, spd / float(clip_speeds["jog"])]
'''
    b = '''		if hint == "sprint" and spd > 3.6 and has_clip("sprint"):
		loco = "sprint"
		return [loco, spd / _loop_clip_speed("sprint")]
	if (hint == "jog" or hint == "sprint") and spd > 2.2 and has_clip("jog"):
		loco = "jog"
		return [loco, spd / _loop_clip_speed("jog")]
'''
    assert a in s, 'hint block missing'
    s = s.replace(a, b, 1)
    a = '		var err := absf(log(spd / float(clip_speeds[c])))\n'
    b = '		var err := absf(log(spd / _loop_clip_speed(c)))\n'
    assert a in s
    s = s.replace(a, b, 1)
    a = '	return [loco, spd / float(clip_speeds.get(loco, WALK_CLIP_SPEED))]\n'
    b = '	return [loco, spd / _loop_clip_speed(loco)]\n'
    assert a in s
    s = s.replace(a, b, 1)
    helper = '''
## Sprint clip speed_mps is a hair high: at game 5.2 m/s / 4.126 the feet lag ~0.2 m/s (x1.26).
## A small bump (treat the clip as slower) raises playback so the stride matches the body.
func _loop_clip_speed(clip: String) -> float:
	var v := float(clip_speeds.get(clip, WALK_CLIP_SPEED))
	if clip == "sprint":
		v = maxf(0.4, v - 0.16)
	return v

'''
    s = s.replace('func pick_loop(', helper + 'func pick_loop(', 1)
    p.write_text(s)
    print('hero_model stride bump ok')
else:
    print('hero_model already bumped')

# 2) agentic hookup: merge all_spots into the NPC's own spots copy so Theo can use library_desk
p = Path('/workspace/college-hacker-game/godot_slice/addons/agentic_npc/npc_hookup.gd')
s = p.read_text()
if 'library_desk / town spots' in s or 'merge_town_spots' in s:
    print('hookup already merged')
else:
    # find where the driver is created / target assigned
    print('--- hookup excerpt ---')
    print(s)
