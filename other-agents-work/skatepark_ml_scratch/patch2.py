from pathlib import Path
p=Path('/workspace/shared-tools/skatepark_ml/tests/test_policy_schema.py'); s=p.read_text()
s=s.replace('''    blocks = re.findall(r"var ml_in := PackedFloat32Array\\(\\[(.*?)\\]\\)", src, flags=re.S)''','''    blocks = []\n    for m in re.finditer(r"var ml_in := PackedFloat32Array\\(\\[", src):\n        depth, i = 1, m.end()\n        while depth and i < len(src):\n            depth += {"[": 1, "]": -1}.get(src[i], 0)\n            i += 1\n        blocks.append(src[m.end():i - 1])''')
s=s.replace('''re.split(r",(?![^\\[\\]()]*[\\]\\)])", b)''','''re.split(r",(?![^\\[(]*[\\])])", b)''')
p.write_text(s)
