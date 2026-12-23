from sklib import *
import soundfile as sf, json
SRC = json.load(open('work/sfx_sources.json'))
for raw, name, tgt in [('combo_1','skate_combo_01',-18),('combo_2','skate_combo_02',-18),('combo_3','skate_combo_03',-18),('combo_4','skate_combo_04',-18),('combo_bank','skate_combo_bank',-17.5),('combo_drop','skate_combo_drop',-19)]:
    x = sf.read(f'work/{raw}_raw.wav', dtype='float64')[0]
    x = trim_onset(x, -45, 0.001)
    x = trim_tail(x, -60, 0.05)
    if name == 'skate_combo_drop':
        x = lp(x, 2500); x = x[:int(0.9*SR)]
    x = fade(x, 0.001, 0.08)
    x = normalize_lufs(x, tgt, -1.8)
    sf.write(f'work/{name}.wav', x, SR, subtype='FLOAT')
    print(name, '%.2f'%(len(x)/SR), '%.1f'%lufs(x), 'peak %.1f'%(20*np.log10(np.abs(x).max())))
