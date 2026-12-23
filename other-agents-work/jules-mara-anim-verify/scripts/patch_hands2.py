p = "/workspace/jules-mara-anim-verify/scripts/build_jules_mara_anims.py"
s = open(p).read()
rep = [
 ('"adduct": 4.0, "thumb": (10, 8, 5, 0),\n    },\n    "gesture"', '"adduct": 7.0, "thumb": (6, 4, 3, 16),\n    },\n    "gesture"'),
 ('"adduct": 5.0, "thumb": (8, 6, 4, 0),', '"adduct": 8.0, "thumb": (5, 4, 3, 14),'),
 ('"adduct": 6.0, "thumb": (12, 8, 4, 0),', '"adduct": 8.0, "thumb": (6, 4, 3, 12),'),
 ('"adduct": 4.0, "thumb": (8, 6, 4, 0),', '"adduct": 6.0, "thumb": (5, 4, 3, 10),'),
 ('"adduct": 3.0, "thumb": (28, 14, 8, -10),', '"adduct": 5.0, "thumb": (24, 12, 6, 0),'),
 ('"adduct": 3.0, "thumb": (26, 18, 10, -6),', '"adduct": 5.0, "thumb": (22, 14, 8, 4),'),
]
for a,b in rep:
    assert s.count(a)==1, a
    s = s.replace(a,b)
old = '''            if j == 1 and tz1:
                q = q @ Quaternion((0, 0, 1), math.radians(tz1))'''
new = '''            if j == 1 and tz1:
                # tz1 > 0 = thumb tucked toward the index finger (L: -Z, R: +Z)
                q = q @ Quaternion((0, 0, 1), math.radians((-1.0 if side == "l" else 1.0) * tz1))'''
assert old in s
s = s.replace(old, new)
open(p,"w").write(s)
print("ok")
