import subprocess, numpy as np, glob, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
def find(pack,pats):
    r=[]
    for pat in pats: r+=sorted(glob.glob(f"kn/{pack}/**/{pat}",recursive=True))
    return r
ps=find("kenney-interface-sounds",["click_00*.ogg","select_00[1-5,7-8].ogg","tick_00*.ogg","confirmation_00*.ogg","back_00*.ogg","pluck_00*.ogg","toggle_00*.ogg","glass_00[1-3,5-6].ogg"])+find("kenney-ui-audio",["click*.ogg","mouse*.ogg","rollover*.ogg"])+find("kenney-casino-audio",["chip-lay*.ogg","chips-collide*.ogg","chips-stack*.ogg"])+find("kenney-rpg-audio",["metalClick.ogg","metalLatch.ogg"])
cols=8; rows=(len(ps)+cols-1)//cols
fig,axs=plt.subplots(rows,cols,figsize=(cols*3,rows*2))
for ax,p in zip(axs.flat,ps):
    x,sr=load(p); x=x[:int(0.4*sr)]
    t=np.arange(len(x))/sr
    ax.plot(t,x,lw=0.4); ax.set_title(p.split('/')[-1].replace('.ogg',''),fontsize=8)
    # spectral centroid
    X=np.abs(np.fft.rfft(x*np.hanning(len(x)))); f=np.fft.rfftfreq(len(x),1/sr)
    ax.text(0.98,0.9,f"c={np.sum(f*X)/X.sum():.0f}Hz",transform=ax.transAxes,ha='right',fontsize=7)
for ax in list(axs.flat)[len(ps):]: ax.axis('off')
plt.tight_layout(); plt.savefig("ui_waves.png",dpi=60)
