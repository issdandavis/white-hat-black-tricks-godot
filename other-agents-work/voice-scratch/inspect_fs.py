import sys,glob,os,subprocess,numpy as np,soundfile as sf
from scipy.signal import find_peaks
from scipy.ndimage import uniform_filter1d
for f in sorted(glob.glob('/workspace/college-hacker-game/audio-work/third_party/freesound_cc0/fs*.mp3')):
    subprocess.run(['ffmpeg','-y','-v','error','-i',f,'-ar','44100','-ac','1','/tmp/_i.wav'])
    x,sr=sf.read('/tmp/_i.wav'); d=len(x)/sr
    pk=20*np.log10(np.abs(x).max()+1e-9)
    env=np.sqrt(np.maximum(uniform_filter1d(x**2,int(0.01*sr)),0)); e=20*np.log10(env+1e-6)
    thr=e.max()-30
    act=np.flatnonzero(e>thr); 
    p,_=find_peaks(e,height=e.max()-18,prominence=8,distance=int(0.08*sr))
    S=np.abs(np.fft.rfft(x*np.hanning(len(x))));fr=np.fft.rfftfreq(len(x),1/sr); cent=(S*fr).sum()/S.sum()
    print(f"{os.path.basename(f)[:-4]:10s} {d:5.2f}s pk {pk:5.1f} active {act[0]/sr:4.2f}-{act[-1]/sr:4.2f}s centroid {cent:5.0f}Hz peaks@{[round(t/sr,2) for t in p[:8]]}")
