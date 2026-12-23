
p="/workspace/milestone1-cafe-row-skate/scripts/build_cafe_row_assets.py"
s=open(p).read()
old="        for side in (-1, 1):\n            a = Vector((x + side * post / 2, 0, 2.62))"
if old in s:
    s=s.replace(old,"        for side in (-sx,):\n            a = Vector((x + side * post / 2, 0, 2.62))")
    open(p,"w").write(s); print("patched")
else:
    print("already", "for side in (-sx,)" in s)
