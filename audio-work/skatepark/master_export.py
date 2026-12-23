from sklib import *
import soundfile as sf, glob, os, json
os.makedirs('out', exist_ok=True)
y = sf.read('work/music_loop_pre.wav', dtype='float64')[0]
y = hp(y, 30)
y = normalize_lufs(y, -17.0, -1.6)
sf.write('work/mus_skatepark_day_loop.wav', y, SR, subtype='FLOAT')
names = sorted(os.path.basename(f)[:-4] for f in glob.glob('work/*.wav') if os.path.basename(f).startswith(('skate_', 'amb_', 'mus_')))
for n in names:
    x, sr = sf.read(f'work/{n}.wav', dtype='float64')
    assert sr == SR
    write_ogg(f'out/{n}.ogg', x, 6)
print(len(names), names)
