
import os
K='/workspace/college-hacker-game/art-work/src/dorm_workbench_dec16/godot_kit/'
def ed(p, pairs):
    s=open(p).read()
    for a,b in pairs:
        assert a in s, (p,a); s=s.replace(a,b)
    open(p,'w').write(s)
ed(K+'workbench_book_scanner.tscn',[('light_energy = 1.2\nspot_range = 0.85','light_energy = 0.45\nspot_range = 0.85')])
ed(K+'dorm_props_desk.tscn',[('position = Vector3(-0.75, 1.25, -0.15)\nlight_color = Color(1, 0.76, 0.5, 1)\nlight_energy = 1.5\nshadow_enabled = true\nshadow_bias = 0.05','position = Vector3(-0.75, 1.36, -0.15)\nlight_color = Color(1, 0.76, 0.5, 1)\nlight_energy = 1.7'),
  ('light_energy = 2.5\nspot_range = 1.4','light_energy = 2.5\nshadow_enabled = true\nspot_range = 1.4')])
ed(K+'dorm_lighting_env.tres',[('ambient_light_energy = 0.45','ambient_light_energy = 0.6'),('tonemap_exposure = 1.15','tonemap_exposure = 1.3')])
P='/workspace/dorm-preview/preview/preview.gd'
ed(P,[('	_mi(_boxm(Vector3(12.2, 2.8, 0.2)), Vector3(0, 1.4, -14), plaster)\n','	_mi(_boxm(Vector3(12.2, 2.8, 0.2)), Vector3(0, 1.4, -14), plaster)\n	_mi(_boxm(Vector3(12, 0.1, 10)), Vector3(-1, 2.85, -9), plaster)\n'),
  ('Vector3(-2.15, 2.2, -12.25), Vector3(-5.35, 0.95, -11.45), 62.0','Vector3(-2.75, 1.95, -12.05), Vector3(-5.4, 1.0, -11.5), 60.0')])
print('ok')
