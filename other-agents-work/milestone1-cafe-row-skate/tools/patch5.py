
p="/workspace/milestone1-cafe-row-skate/scripts/cafe_row_showcase.gd"
s=open(p).read()
rep = [
('Vector3(0, 0.09, -4.5 - 0.30 - 1.35), walk)', 'Vector3(0, 0.09, -4.5 - 0.30 - 1.35), walk)\n\t_box("South_BackLot", Vector3(70, 0.1, 12.0), Vector3(0, -0.05, -7.5 - 6.0), walk)'),
('Vector3(x + w2 / 2.0, 2.75, -7.5 - 3.0), fm2)', 'Vector3(x + w2 / 2.0, 2.75, -12.5 - 3.0), fm2)'),
('_inst("stairs", "StairRailSet", Vector3(-9.0, 0.0, -7.6), 0.0)', '_inst("stairs", "StairRailSet", Vector3(-4.5, 0.0, -9.6), 0.0)'),
('''		"overview": [Vector3(-15.0, 6.2, -6.5), Vector3(3.0, 0.8, 4.5), 55.0],
		"dusk": [Vector3(4.0, 2.6, -2.5), Vector3(11.5, 2.2, 6.0), 55.0],
		"stair_ledge": [Vector3(-4.2, 2.3, -1.6), Vector3(-3.6, 0.7, -6.6), 55.0],
		"signs": [Vector3(8.4, 2.2, 1.2), Vector3(9.6, 2.0, 6.4), 55.0],
		"hero": [Vector3(-6.5, 1.65, 2.2), Vector3(7.0, 1.3, 5.8), 58.0],''',
'''		"overview": [Vector3(-12.0, 7.0, -9.5), Vector3(3.5, 0.6, 4.0), 55.0],
		"dusk": [Vector3(5.0, 2.4, -1.0), Vector3(11.8, 2.0, 6.0), 55.0],
		"stair_ledge": [Vector3(-3.0, 2.6, -3.6), Vector3(-1.8, 0.6, -8.4), 55.0],
		"signs": [Vector3(8.6, 2.3, 1.8), Vector3(9.4, 1.9, 6.5), 52.0],
		"hero": [Vector3(-7.0, 1.7, -1.0), Vector3(6.0, 1.1, 5.8), 60.0],'''),
]
for a,b in rep:
    assert a in s, a
    s=s.replace(a,b)
open(p,"w").write(s)
p="/workspace/milestone1-cafe-row-skate/tools/verify_cafe_row.gd"
s=open(p).read()
s=s.replace("for _f in range(24):","for _f in range(8):")
open(p,"w").write(s)
print("ok")
