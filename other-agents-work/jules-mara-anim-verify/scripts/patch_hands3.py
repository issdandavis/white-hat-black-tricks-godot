p = "/workspace/jules-mara-anim-verify/scripts/build_jules_mara_anims.py"
s = open(p).read()
rep = [
 ("hand_euler=(-35, -12 - 10 * g2, -92 - 8 * g1),", "hand_euler=(-8, -12 - 10 * g2, -92 - 8 * g1),"),
 ("hand_euler=(35, -10 + 10 * g2, -90 + 8 * g1),", "hand_euler=(8, -10 + 10 * g2, -90 + 8 * g1),"),
 ("hand_euler=(-48 * env, h_y, h_z),", "hand_euler=(-12 * env, h_y, h_z),"),
 ("hand_euler=(48 * env, h_y, h_z),", "hand_euler=(12 * env, h_y, h_z),"),
 ('"index":  (38, 55, 35), "middle": (45, 62, 40), "ring": (50, 66, 42), "pinky": (55, 70, 45),',
  '"index":  (30, 42, 24), "middle": (34, 46, 26), "ring": (38, 50, 28), "pinky": (42, 54, 30),'),
]
for a,b in rep:
    assert s.count(a)==1, a
    s = s.replace(a,b)
open(p,"w").write(s)
print("ok")
