"""Run a Jules pipeline script on another character's blend with name swaps.
usage: blender -b <char>_build.blend --python runfor.py -- <script.py> <Pre> ["old=>new" ...]"""
import sys, os, bpy
argv = sys.argv[sys.argv.index("--") + 1:]
path, PRE = argv[0], argv[1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), path) if not os.path.isabs(path) else path).read()
for r in argv[2:]:
    a, b = r.split("=>")
    assert a in src, "missing: " + a
    src = src.replace(a, b)
src = src.replace("Jules_", PRE + "_")
exec(compile(src, path, "exec"), {"__name__": "__main__", "__file__": os.path.abspath(path)})
