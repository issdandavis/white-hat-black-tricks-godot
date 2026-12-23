import struct
def vlq(n):
    b = [n & 0x7f]; n >>= 7
    while n: b.append((n & 0x7f) | 0x80); n >>= 7
    return bytes(reversed(b))
def write_midi(path, events, tpq=480, tempo_us=500000):
    """events: list of (tick, bytes) """
    ev = sorted(events, key=lambda e: e[0])
    tr = b'\x00\xff\x51\x03' + tempo_us.to_bytes(3, 'big')
    last = 0
    for t, b in ev:
        tr += vlq(t - last) + b; last = t
    tr += b'\x00\xff\x2f\x00'
    hdr = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tpq)
    open(path, 'wb').write(hdr + b'MTrk' + struct.pack('>I', len(tr)) + tr)
def render(mid, wav, sf2='/usr/share/sounds/sf2/MuseScore_General_Full.sf2', gain=0.6, extra=''):
    import subprocess
    subprocess.run(f'fluidsynth -ni -g {gain} -r 44100 -F {wav} {extra} {sf2} {mid}', shell=True, check=True, capture_output=True)
