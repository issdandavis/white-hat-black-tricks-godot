import sys; sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark')
from sklib import *
import subprocess
V1='v2/v1_backup/'; V2='v2/out_v2/'
def L(d,n): return read_any(d+n+'.ogg')
def sil(t): return np.zeros((int(t*SR),2))
def twice(x): return np.concatenate([x,x])
parts=[]
# A/B: metal grind v1 (join ~0.25 s before wrap) vs v2, two passes each
m1=twice(L(V1,'skate_grind_metal_loop')); parts += [fade(m1,0.05,0.3), sil(0.6)]
m2=twice(L(V2,'skate_grind_metal_loop')); parts += [fade(m2,0.05,0.3), sil(0.8)]
# ollie 03 v1 vs v2, then ollie 01/02 for context
for d,n in [(V1,'skate_ollie_pop_03'),(V2,'skate_ollie_pop_03'),(V1,'skate_ollie_pop_03'),(V2,'skate_ollie_pop_03')]:
    parts += [L(d,n), sil(0.5)]
for n in ['skate_ollie_pop_01','skate_ollie_pop_02','skate_ollie_pop_03']:
    parts += [L(V2,n), sil(0.45)]
parts.append(sil(0.5))
# full v2 sweep
def cut(x,t0,t1,fi=0.05,fo=0.3):
    y=x[int(t0*SR):int(t1*SR)].copy(); return fade(y,fi,fo)
parts += [cut(L(V2,'skate_roll_concrete_loop'),0,4.0,0.1,0.4), cut(L(V2,'skate_roll_wood_loop'),0,4.0,0.1,0.4), sil(0.3)]
for n in ['skate_push_01','skate_push_02','skate_push_03','skate_push_04']: parts += [L(V2,n), sil(0.3)]
for n in ['skate_land_concrete_01','skate_land_concrete_02','skate_land_concrete_03','skate_land_wood_01','skate_land_wood_02']: parts += [L(V2,n), sil(0.35)]
parts += [sil(0.3), fade(twice(L(V2,'skate_grind_metal_loop')),0.05,0.3), cut(L(V2,'skate_grind_stone_loop'),0,3.2,0.05,0.3)]
for n in ['skate_grind_lock_01','skate_grind_lock_02']: parts += [L(V2,n), sil(0.45)]
for n in ['skate_bail_01','skate_bail_02','skate_bail_03']: parts += [L(V2,n), sil(0.35)]
parts.append(sil(0.3))
for n in ['skate_combo_01','skate_combo_02','skate_combo_03','skate_combo_04']: parts += [L(V2,n)[:int(0.75*SR)], sil(0.05)]
parts += [L(V2,'skate_combo_bank'), sil(0.3), L(V2,'skate_combo_drop'), sil(0.6)]
def sweep():
    m=L(V2,'amb_harbor_skatepark_morning'); a=L(V2,'amb_harbor_skatepark_afternoon'); d=L(V2,'amb_harbor_skatepark_dusk')
    seg_len=int(6*SR); X=int(3*SR)
    t=np.linspace(0,1,X)[:,None]; fo=np.cos(t*np.pi/2); fi=np.sin(t*np.pi/2)
    p1=m[:seg_len+X]; p2=a[int(2*SR):int(2*SR)+seg_len+X]; p3=d[int(4*SR):int(4*SR)+seg_len+X]
    o=np.concatenate([p1[:seg_len], p1[seg_len:seg_len+X]*fo+p2[:X]*fi, p2[X:seg_len], p2[seg_len:seg_len+X]*fo+p3[:X]*fi, p3[X:seg_len+X]])
    return fade(o,1.0,1.5)
parts.append(gain_db(sweep(), -20.0 - lufs(sweep())))
parts.append(sil(0.6))
mu=L(V2,'mus_skatepark_day_loop'); parts.append(fade(mu[:int(14*SR)].copy(),0.05,2.5))
prev=np.concatenate(parts)
# section timestamps
t=0; marks=[]
for p in parts: marks.append(round(t,1)); t+=len(p)/SR
prev=normalize_lufs(prev,-17.0,-1.6)
sf.write('/tmp/skate_prev_v2.wav', prev, SR, subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/skate_prev_v2.wav','-c:a','libmp3lame','-b:a','192k','-ar','44100','../previews/skatepark_audio_preview_v2.mp3'], check=True)
print('preview %.1f s'%(len(prev)/SR),'lufs %.1f'%lufs(prev), true_peak('../previews/skatepark_audio_preview_v2.mp3'))
print('marks', marks[:12])
