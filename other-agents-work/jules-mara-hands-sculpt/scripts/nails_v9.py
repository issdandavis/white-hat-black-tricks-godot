"""v9 wrapper (fixes nail_col undefined when the nail material already exists).
v8 fingernails: same plate construction as nails.py, but the thumb nail frame is built from the
thumb's own dorsal direction (found by ray-casting around the distal thumb) instead of the hand's
dorsal normal, which does not match the rotated thumb and produced the broken v7 thumb nails.
Usage: blender -b <sculpt.blend> -P nails_v8.py -- <nails.json> <out.blend> <charname> [skin rgb]"""
import bpy, sys as _s; _s.path.append("/workspace/jules-mara-hands-sculpt/scripts"); from handlib import bone_weights
src = open('/workspace/jules-mara-hands-sculpt/scripts/nails.py').read()
old = """    def frame(s):
        c, d = point_at(s)
        dn = dorsal - d * dorsal.dot(d); dn /= np.linalg.norm(dn)
        lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
        return c, d, dn, lat"""
new = """    thumb_dn = None
    if f == 'thumb':
        # probe: cast outward from the distal thumb axis in a ring of directions; the nail side is
        # the dorsal-most direction whose hit is on the thumb surface (close to the axis)
        c0, d0 = point_at((s0 + s1) * 0.5)
        hd = dorsal - d0 * dorsal.dot(d0); hd /= np.linalg.norm(hd)
        hl = np.cross(d0, hd); hl /= np.linalg.norm(hl)
        # distal thumb vertices -> PCA; smallest axis = thumb thickness direction = nail normal
        Wt = bone_weights(body)
        tidx = [vi for vi in range(len(verts)) if sum(Wt[vi].get(f'thumb_0{jj}_{side}', 0.0) for jj in (2, 3)) > 0.5]
        TP = np.array([verts[vi] for vi in tidx])
        X = TP - TP.mean(0)
        ev, evec = np.linalg.eigh(np.cov(X.T))
        tn = evec[:, 0]
        if tn.dot(dorsal) < 0: tn = -tn
        best = (float(tn.dot(hd)), tn)
        for kang in range(0):
            ang = 2 * math.pi * kang / 72
            vec = hd * math.cos(ang) + hl * math.sin(ang)
            hit = bvh.ray_cast(Vector(c0), Vector(vec), 0.04)
            if hit[0] is None: continue
            dist = float(np.linalg.norm(np.array(hit[0]) - c0))
            if dist > 0.016: continue   # jumped to palm / other finger
            score = float(vec.dot(hd))
            if best is None or score > best[0]:
                best = (score, vec)
        thumb_dn = best[1] if best else hd
        print('THUMB dorsal', side, np.round(thumb_dn, 3), 'score', None if best is None else round(best[0], 2))
    def frame(s):
        c, d = point_at(s)
        base = thumb_dn if thumb_dn is not None else dorsal
        dn = base - d * base.dot(d); dn /= np.linalg.norm(dn)
        lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
        return c, d, dn, lat"""
assert old in src
src = src.replace(old, new)
# thickness offset uses `dorsal`; for thumb use thumb_dn -> replace bottom offset
old2 = "V.append(surf[j][i] - dorsal * 0.0007)"
assert old2 in src
src = src.replace(old2, "V.append(surf[j][i] - (thumb_dn if thumb_dn is not None else dorsal) * 0.0007)")
old3 = "    skin = tuple(float(x) for x in args[3].split(',')) if len(args) > 3 else (0.561, 0.373, 0.259)"
assert old3 in src
src = src.replace(old3, old3 + "\n    nail_col = tuple(min(1.0, c * 1.10 + add) for c, add in zip(skin, (0.07, 0.075, 0.07)))")
old4 = "for fi in info:"
src = src.replace(old4, "skin = tuple(float(x) for x in args[3].split(',')) if len(args) > 3 else (0.561, 0.373, 0.259)\nnail_col = tuple(min(1.0, c * 1.10 + add) for c, add in zip(skin, (0.07, 0.075, 0.07)))\n" + old4, 1)
exec(compile(src, 'nails_v8', 'exec'))
