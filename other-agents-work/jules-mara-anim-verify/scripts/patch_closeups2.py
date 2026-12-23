p = "/workspace/jules-mara-anim-verify/godot_proj/verify_and_render.gd"
s = open(p).read()
a = 'view_dir = Vector3(0.75, 0.95, -0.55).normalized()   # from front-side above, over the laptop'
assert a in s
s = s.replace(a, 'view_dir = Vector3(0.15, 0.55, 1.0).normalized()    # from in front of the desk, slightly above, looking at the keys')
s = s.replace('dist := 0.70', 'dist := 0.62')
open(p,"w").write(s)
print("ok")
