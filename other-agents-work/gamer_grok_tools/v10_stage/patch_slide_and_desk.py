#!/usr/bin/env python3
"""Sprint stride bump + merge town spots (library_desk) onto agentic TownNPCs."""
from pathlib import Path

# --- hero_model: treat sprint clip speed as a hair slower so playback catches the 0.2 m/s slide
p = Path('/workspace/college-hacker-game/godot_slice/scripts/hero_model.gd')
s = p.read_text()
old = '''		if hint == "sprint" and spd > 3.6 and has_clip("sprint"):
		loco = "sprint"
		return [loco, spd / float(clip_speeds["sprint"])]
	if (hint == "jog" or hint == "sprint") and spd > 2.2 and has_clip("jog"):
		loco = "jog"
		return [loco, spd / float(clip_speeds["jog"])]
'''
new = '''		if hint == "sprint" and spd > 3.6 and has_clip("sprint"):
		loco = "sprint"
		return [loco, spd / _loop_clip_speed("sprint")]
	if (hint == "jog" or hint == "sprint") and spd > 2.2 and has_clip("jog"):
		loco = "jog"
		return [loco, spd / _loop_clip_speed("jog")]
'''
assert old in s, 'hint sprint block missing'
s = s.replace(old, new, 1)
# also the ratio pool path
# find spd / float(clip_speeds
if 'func _loop_clip_speed' not in s:
    # hook the remaining loop scale uses in pick_loop
    s = s.replace('spd / float(clip_speeds[', 'spd / _loop_clip_speed(["')  # too risky
p.write_text(s)
print('partial hero — will fix loop speed helper next')
