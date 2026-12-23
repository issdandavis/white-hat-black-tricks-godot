"""Add finger-joint bending over time to the baked task/cutscene clips (staged copy).
Usage: python add_finger_motion.py in_anim.glb out_anim.glb
Finger bones curl about their local X axis (same convention as poselib.set_fingers: +curl bends toward the palm).
The baked pose is kept as the base; motion is added as a delta on top, so the authored hand shape stays the rest of each motion."""
import sys, json, struct, math
import numpy as np
sys.path.insert(0, '/workspace/gra50_bend_wrinkles_growth')
from glb import load, acc

FPS = 24.0
FING = ['index', 'middle', 'ring', 'pinky']

def qx(deg):
    h = math.radians(deg) / 2
    return np.array([math.sin(h), 0.0, 0.0, math.cos(h)])

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw*bx + ax*bw + ay*bz - az*by,
                     aw*by - ax*bz + ay*bw + az*bx,
                     aw*bz + ax*by - ay*bx + az*bw,
                     aw*bw - ax*bx - ay*by - az*bz])

def pulse(ph, width=0.35):
    """0..1 tap pulse: smooth bump once per cycle, 0 elsewhere. ph in cycles."""
    x = (ph % 1.0)
    if x >= width: return 0.0
    return 0.5 - 0.5 * math.cos(2 * math.pi * x / width)

# motion definitions: return dict bone -> (dx_deg) curl delta at normalized time u (0..1) and time t
def typing(u, t, side, bone):
    # typing: fingers rest on keys in the baked pose; each finger lifts (negative curl = extend) then taps back down.
    # 6 taps per loop, fingers staggered like real typing; lift peaks between contacts so the baked contact pose recurs.
    f, j, s = bone
    order = {'index': 0, 'middle': 2, 'ring': 1, 'pinky': 3, 'thumb': 5}
    cyc = 6.0
    ph = cyc * u + order[f] / 6.0 + (0.5 if side == 'r' else 0.0)
    lift = pulse(ph, 0.6)
    if f == 'thumb':
        return [0, -2.0, -1.0][j - 1] * pulse(3.0 * u + (0.3 if side == 'l' else 0.0), 0.6)
    amp = {1: -7.0, 2: -12.0, 3: -6.0}[j]   # lift
    return amp * lift

def gesture(u, t, side, bone):
    f, j, s = bone
    if side == 'r':
        # gesturing palm-up hand: fingers open and relax in waves while explaining (extend a bit, then curl back)
        base = math.sin(2 * math.pi * 2.0 * u + {'index': 0, 'middle': 0.6, 'ring': 1.2, 'pinky': 1.8}.get(f, 0.3))
        if f == 'thumb':
            return [3.0, 4.0, 2.0][j - 1] * math.sin(2 * math.pi * 2.0 * u + 0.3)
        amp = {1: 9.0, 2: 12.0, 3: 6.0}[j]
        return amp * base
    else:
        # background hand: slow relaxed flex/extend like a loose hanging hand
        base = math.sin(2 * math.pi * 1.0 * u + {'index': 0, 'middle': 0.4, 'ring': 0.8, 'pinky': 1.2}.get(f, 0.2))
        if f == 'thumb':
            return [2.0, 3.0, 1.5][j - 1] * base
        amp = {1: 6.0, 2: 9.0, 3: 5.0}[j]
        return amp * base

def phone(u, t, side, bone):
    f, j, s = bone
    if side == 'r':
        # thumb holding the phone: taps/scrolls the screen 3 times per loop (thumb bends and straightens)
        if f == 'thumb':
            return [6.0, 14.0, 10.0][j - 1] * pulse(3.0 * u, 0.5)
        # fingers cradling the back: slight grip tighten with each tap
        return [1.5, 2.5, 1.5][j - 1] * pulse(3.0 * u + 0.1, 0.5)
    else:
        # free left hand: relaxed slow curl
        base = 0.5 - 0.5 * math.cos(2 * math.pi * 1.0 * u + {'index': 0, 'middle': 0.3, 'ring': 0.6, 'pinky': 0.9}.get(f, 0.1))
        if f == 'thumb':
            return [2.0, 3.0, 2.0][j - 1] * base
        return [5.0, 8.0, 4.0][j - 1] * base

MOTIONS = {'type_laptop_desk': typing, 'talk_excited_explain': gesture, 'check_phone_stand': phone}

def parse_bone(name):
    for f in FING + ['thumb']:
        for j in (1, 2, 3):
            for s in 'lr':
                if name == f'{f}_0{j}_{s}':
                    return (f, j, s)
    return None

def main(inp, outp):
    j, b = load(inp)
    b = bytearray(b)
    names = [n.get('name', '') for n in j['nodes']]
    report = {}
    def add_acc(arr, typ):
        arr = np.asarray(arr, dtype=np.float32)
        while len(b) % 4: b.append(0)
        off = len(b); raw = arr.tobytes(); b.extend(raw)
        j['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)})
        a = {'bufferView': len(j['bufferViews']) - 1, 'componentType': 5126, 'count': int(arr.shape[0]), 'type': typ}
        if typ == 'SCALAR':
            a['min'] = [float(arr.min())]; a['max'] = [float(arr.max())]
        j['accessors'].append(a)
        return len(j['accessors']) - 1
    for an in j.get('animations', []):
        clip = an.get('name')
        fn = MOTIONS.get(clip)
        if fn is None: continue
        n_changed = 0
        for c in an['channels']:
            if c['target']['path'] != 'rotation': continue
            bone = parse_bone(names[c['target']['node']])
            if bone is None: continue
            s = an['samplers'][c['sampler']]
            t = acc(j, b, s['input'])[:, 0].astype(float)
            q = acc(j, b, s['output']).astype(float)
            if s.get('interpolation') == 'CUBICSPLINE':
                q = q[1::3]
            t0, t1 = t[0], t[-1]
            times = np.arange(t0, t1 + 1e-6, 1.0 / FPS)
            if abs(times[-1] - t1) > 1e-4: times = np.append(times, t1)
            # base rotation: interpolate existing keys (slerp-lite: linear normalized)
            base = []
            for tt in times:
                k = np.searchsorted(t, tt, side='right') - 1
                k = min(max(k, 0), len(t) - 1)
                if k >= len(t) - 1 or t[k + 1] == t[k]:
                    base.append(q[k]); continue
                a_ = (tt - t[k]) / (t[k + 1] - t[k])
                q0, q1 = q[k], q[k + 1]
                if np.dot(q0, q1) < 0: q1 = -q1
                qq = q0 * (1 - a_) + q1 * a_; base.append(qq / np.linalg.norm(qq))
            out = []
            for tt, qb in zip(times, base):
                u = (tt - t0) / max(t1 - t0, 1e-9)
                d = fn(u, tt, bone[2], bone)
                out.append(qmul(qb, qx(d)))
            s['input'] = add_acc(times, 'SCALAR')
            s['output'] = add_acc(np.array(out), 'VEC4')
            s['interpolation'] = 'LINEAR'
            n_changed += 1
        report[clip] = n_changed
    j['buffers'][0]['byteLength'] = len(b)
    js = json.dumps(j, separators=(',', ':')).encode()
    while len(js) % 4: js += b' '
    while len(b) % 4: b.append(0)
    j['buffers'][0]['byteLength'] = len(b)
    js = json.dumps(j, separators=(',', ':')).encode()
    while len(js) % 4: js += b' '
    total = 12 + 8 + len(js) + 8 + len(b)
    with open(outp, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(b), 0x004E4942)); f.write(bytes(b))
    print('ADDED', json.dumps(report))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
