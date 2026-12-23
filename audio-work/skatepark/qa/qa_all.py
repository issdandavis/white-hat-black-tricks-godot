import sys, os, glob, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sklib import *
rows = []
for f in sorted(glob.glob('out/*.ogg')):
    n = os.path.basename(f)[:-4]
    pr = subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,sample_rate,channels','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip()
    x = read_any(f)
    I, tp = true_peak(f)
    m = np.abs(x).max(1); pk = m.max()
    loop = ('loop' in n) or n.startswith('amb_')
    on = np.argmax(m > pk*10**(-40/20))/SR*1000
    r = dict(file=n+'.ogg', fmt=pr, dur=round(len(x)/SR, 3), lufs=round(lufs(x), 1), tp=tp, loop=loop)
    if not loop:
        r['onset_ms'] = round(on, 1)
        r['end_db'] = round(20*np.log10(m[-int(0.001*SR):].max()/pk + 1e-12), 1)
    else:
        mm = x.mean(1)
        z = np.concatenate([mm, mm[:64]])
        d = np.abs(np.diff(z))
        r['wrap_step'] = round(float(d[len(mm)-1]), 5)
        r['median_step'] = round(float(np.median(d)), 5)
        r['p999_step'] = round(float(np.percentile(d, 99.9)), 5)
        w = int(0.05*SR)
        a = np.sqrt(np.mean(mm[-w:]**2)); b = np.sqrt(np.mean(mm[:w]**2))
        r['seam_level_jump_db'] = round(float(20*np.log10(b/a)), 2)
        # compare against the typical 50ms level change inside the loop
        e = np.array([np.sqrt(np.mean(mm[k*w:(k+1)*w]**2)) for k in range(len(mm)//w)])
        r['typical_50ms_change_db'] = round(float(np.median(np.abs(20*np.log10(e[1:]/e[:-1])))), 2)
    rows.append(r)
json.dump(rows, open('qa/qa_results.json', 'w'), indent=1)
for r in rows:
    print(' '.join(f'{k}={v}' for k, v in r.items()))
