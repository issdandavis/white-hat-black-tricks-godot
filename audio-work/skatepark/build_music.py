"""Original skatepark day groove: 108 BPM, 32 bars, rendered with MuseScore General SoundFont (FluidSynth).
Seamless loop: render 2 extra bars, fold their tail/decay back onto the start, cut at the bar-32 boundary."""
from midi_util import *
from sklib import *
import soundfile as sf, json, subprocess
BPM = 108; TPQ = 480; BEAT = 60/BPM
rng = np.random.default_rng(7)
ev = []
def prog(ch, p, vol=100, pan=64, rev=40, cho=0):
    ev.append((0, bytes([0xC0|ch, p]))); ev.append((0, bytes([0xB0|ch, 7, vol])))
    ev.append((0, bytes([0xB0|ch, 10, pan]))); ev.append((0, bytes([0xB0|ch, 91, rev]))); ev.append((0, bytes([0xB0|ch, 93, cho])))
def note(ch, n, beat, dur, v, hum=0.012):
    rr = np.random.default_rng(int(round((beat % 128) * 96)) * 131 + ch * 17 + int(n))   # same feel each time the 32-bar form repeats
    t = beat + (rr.uniform(-hum, hum) if ch != 9 else 0)
    v = int(np.clip(v + rr.integers(-5, 6), 1, 127))
    ev.append((max(0, int(t*TPQ)), bytes([0x90|ch, n, v]))); ev.append((int((t+dur)*TPQ), bytes([0x80|ch, n, 0])))
EP, BA, GT, MA, DR = 0, 1, 2, 3, 9
prog(EP, 4, 96, 58, 45, 30); prog(BA, 33, 104, 64, 15); prog(GT, 26, 80, 92, 50, 20); prog(MA, 12, 78, 36, 55); prog(DR, 0, 100, 64, 30)
# chords: (bass root, rhodes voicing, guitar voicing)
C = {
 'Fmaj7': (41, [57, 60, 64, 69], [65, 69, 72]),
 'Dm9':   (38, [57, 60, 64, 65], [62, 65, 69]),
 'Bbmaj7':(46, [57, 62, 65, 69], [65, 70, 74]),
 'C13':   (36, [58, 62, 64, 69], [64, 69, 70]),
 'Gm9':   (43, [58, 62, 65, 69], [62, 67, 70]),
 'Am7':   (45, [55, 60, 64, 67], [64, 67, 72]),
 'Fmaj9': (41, [57, 60, 64, 67], [65, 69, 72]),
}
A = ['Fmaj7','Dm9','Bbmaj7','C13']; B = ['Fmaj9','Am7','Gm9','C13']
form = [A, A, B, A, B, A, B, A]   # 8 sections x 4 bars = 32 bars
bars = [c for sec in form for c in sec]
SW = 0.08  # swing on off-beat 8ths (beats)
def sw(b):
    frac = b - np.floor(b)
    return b + (SW if abs(frac-0.5) < 1e-6 else 0)
mel_A = [(0, 81, .5), (0.5, 84, .5), (1.5, 81, 1), (3, 79, .5), (4.5, 77, .5), (5, 76, 1.5), (7, 77, 1),
         (8.5, 74, .5), (9, 77, 1), (10.5, 81, .5), (11, 79, 1), (12, 76, .5), (12.5, 79, .5), (13, 82, 1), (14.5, 79, 1.5)]
mel_B = [(0, 84, 1), (1.5, 81, .5), (2, 79, 1), (3.5, 81, .5), (4, 79, .5), (4.5, 76, 1), (6, 72, 1), (7.5, 76, .5),
         (8, 77, 1.5), (10, 74, .5), (10.5, 77, 1), (12, 79, .5), (12.5, 76, .5), (13, 74, 1), (14.5, 72, 1)]
NBARS_TOTAL = 34  # 32 + 2 extra for tail folding
for bar in range(NBARS_TOTAL):
    ch = bars[bar % 32]; root, voic, gvoic = C[ch]
    b0 = bar*4
    sec = (bar % 32)//4
    intro = sec == 0
    # Rhodes: syncopated comping
    for (off, dur, v) in [(0, 1.4, 78), (1.5, 0.9, 66), (2.5, 1.3, 72)] if bar % 2 == 0 else [(0.5, 1.0, 68), (2, 1.8, 76), (3.5, 0.5, 60)]:
        for n in voic: note(EP, n, sw(b0+off), dur, v - 4*voic.index(n)//2)
    # bass groove
    fifth = root + 7; octv = root + 12
    patt = [(0, root, .45, 100), (0.75, root, .2, 70), (1.5, octv, .4, 84), (2, fifth, .45, 90), (2.75, root+ (10 if ch!='C13' else 10), .2, 68), (3.5, root + 12 - 2 if bar % 2 else fifth, .4, 78)]
    nxt = C[bars[(bar+1) % 32]][0]
    for (off, n, d, v) in patt:
        if off == 3.5: n = nxt + (1 if nxt > root else -1) if abs(nxt-root) > 0 else n  # chromatic approach
        note(BA, n, sw(b0+off), d, v)
    # guitar skank on off-beats
    if not intro or bar >= 2:
        for off in [0.5, 1.5, 2.5, 3.5]:
            for n in gvoic: note(GT, n, sw(b0+off), 0.22, 62 if off in (1.5, 3.5) else 54)
    # drums
    for off in [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]:
        note(DR, 42, sw(b0+off), 0.2, 70 if off == int(off) else 52, hum=0)
    if bar % 2 == 1 and not intro: note(DR, 46, sw(b0+3.5), 0.3, 60, hum=0)   # open hat lift
    for off, v in [(0, 100), (2.5, 86)] + ([(1.75, 70)] if bar % 2 else []):
        note(DR, 36, b0+off, 0.3, v, hum=0)
    for off in [1, 3]:
        note(DR, 38 if not intro else 37, b0+off, 0.3, 88, hum=0)
    if bar % 4 == 3:  # little fill
        for j, off in enumerate([3.25, 3.5, 3.75]):
            note(DR, 38, sw(b0+off), 0.2, 50 + 10*j, hum=0)
    if not intro and bar % 2 == 0:
        note(DR, 54, b0+1.5, 0.2, 40, hum=0)  # tambourine
# marimba melody: sections 2..7 (skip intro and let section 6 be guitar/rhodes breathing)
for sec in range(1, 8):
    if sec == 5: continue
    mel = mel_A if (sec % 2 == 1) else mel_B
    for (b, n, d) in mel:
        note(MA, n, sw(sec*16 + b), d*0.9, 84)
    if sec == 7:  # turnaround phrase leading back to top
        pass
write_midi('work/music.mid', ev, TPQ, int(60e6/BPM))
render('work/music.mid', 'work/music_raw.wav', gain=0.5)
y, sr = sf.read('work/music_raw.wav', dtype='float64')
bar_s = 4*BEAT
Lb = int(round(32*bar_s*SR))
# find start: first note onset
on = np.argmax(np.abs(y).max(1) > 1e-3)
print('raw', len(y)/sr, 'onset', on/sr, 'loop samples', Lb, 'loop s', Lb/sr)
# seamless: take the SECOND cycle (bars 33..64 would be ideal); we rendered bars 33-34 after the loop point.
# loop = bars 1..32, but its head is replaced by the audio that follows the loop point (bars 33-34 = repeat of bars 1-2,
# which carries the decay of bar 32), crossfading back into bars 1-2 once that decay has died away.
A = y[on:on+Lb].copy()
B = y[on+Lb:]
nB = len(B)
loop = A.copy()
t = np.linspace(0, 1, nB)
w = (0.5 - 0.5*np.cos(np.pi*t))[:, None]   # 0 -> 1
loop[:nB] = B*(1-w) + A[:nB]*w
print('B len', nB/sr, 'B start', np.round(B[:3,0],4), 'A end', np.round(A[-3:,0],4))
sf.write('work/music_loop_pre.wav', loop, SR, subtype='FLOAT')
