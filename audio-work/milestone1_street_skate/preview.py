import sys; sys.path.insert(0,'.')
from m1lib import *
import soundfile as sf
O='out/'
parts=[]
def add(x, gap=0.25, g=0.0): parts.append((gain_db(x, g), gap))
asp = read_any(O+'skate_roll_asphalt_loop.ogg')
con = read_any('../skatepark/out/skate_roll_concrete_loop.ogg')
wood = read_any('../skatepark/out/skate_roll_wood_loop.ogg')
def fit(x, l):
    y = np.tile(x, (int(np.ceil(l/len(x))),1))[:l].copy(); return fade(y, 0.05, 0.15)
add(fit(con, int(2.5*SR)), 0.15); add(fit(wood, int(2.5*SR)), 0.15); add(fade(np.concatenate([asp, asp[:int(1.5*SR)]]), 0.03, 0.15), 0.4)
for n in ['skate_curb_drop_01','skate_curb_drop_02']: add(read_any(O+n+'.ogg'), 0.25)
parts[-1] = (parts[-1][0], 0.4)
for n in ['skate_stair_clatter_01','skate_stair_clatter_02']: add(read_any(O+n+'.ogg'), 0.25)
parts[-1] = (parts[-1][0], 0.4)
for n in ['skate_board_toss_01','skate_board_toss_02']: add(read_any(O+n+'.ogg'), 0.25)
parts[-1] = (parts[-1][0], 0.4)
for n in ['skate_board_pickup_01','skate_board_pickup_02']: add(read_any(O+n+'.ogg'), 0.25)
parts[-1] = (parts[-1][0], 0.6)
hm = read_any('../skatepark/out/amb_harbor_skatepark_morning.ogg'); hd = read_any('../skatepark/out/amb_harbor_skatepark_dusk.ogg')
cf = read_any(O+'amb_cafe_row_front_st_loop.ogg')
X = int(2.5*SR); t = np.linspace(0,1,X,endpoint=False)[:,None]
fo = np.cos(t*np.pi/2); fi = np.sin(t*np.pi/2)
def xf(a, b): return a*fo + b*fi
A = np.concatenate([hm, hm])[:int(6*SR)+X]
B = np.concatenate([cf, cf])
C = np.concatenate([hd, hd])
seg1 = A[:int(6*SR)]
x1 = xf(A[int(6*SR):int(6*SR)+X], B[:X])
seg2 = B[X:X+int(8*SR)]
x2 = xf(B[X+int(8*SR):X+int(8*SR)+X], C[:X])
seg3 = C[X:X+int(5*SR)]
amb = np.concatenate([seg1, x1, seg2, x2, seg3])
amb = gain_db(amb, 7.0)
amb = fade(amb, 0.5, 0.8)
add(amb, 0.6)
add(read_any(O+'sfx_campus_class_bell.ogg'), 0.3)
total = sum(len(p)+int(g*SR) for p,g in parts)
out = np.zeros((total, 2)); pos = 0; marks=[]
for p,g in parts:
    marks.append(round(pos/SR,2)); out[pos:pos+len(p)] += p; pos += len(p)+int(g*SR)
out = normalize_lufs(out, -16.0, -1.5)
sf.write('work/preview.wav', out, SR, subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','work/preview.wav','-c:a','libmp3lame','-b:a','192k','../previews/milestone1_street_audio_preview.mp3'], check=True)
print('dur', len(out)/SR, 'marks', marks)
