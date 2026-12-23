import subprocess, re, os
O = "/workspace/college-hacker-game/audio-work/scenes/tribute_room"
W = O + "/_src/sfxw"; S = O + "/sfx"
def stats(p):
    out = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    tail = out[out.rfind("Summary"):]
    I = re.search(r"I:\s+(-?[\d.]+|-inf)", tail).group(1)
    P = re.search(r"Peak:\s+(-?[\d.]+|-inf)", tail).group(1)
    return I, P
def run(a): subprocess.run(a, check=True, capture_output=True)
jobs = [("strum1.wav","guitar_strum_01.ogg",-6),("strum2.wav","guitar_strum_02.ogg",-6),("strum3.wav","guitar_strum_03.ogg",-6),
        ("pickup.wav","guitar_pickup_setdown.ogg",-7),("amp_on.wav","amp_click_hum_on.ogg",-8),("amp_off.wav","amp_click_off.ogg",-7),
        ("sit.wav","floor_couch_sit.ogg",-8),("tape.wav","tape_deck_play.ogg",-7)]
for src, dst, tgt in jobs:
    I, P = stats(os.path.join(W, src))
    g = tgt - float(P)
    run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",os.path.join(W,src),"-af",f"volume={g:.2f}dB","-c:a","libvorbis","-b:a","160k","-ar","44100","-ac","2",os.path.join(S,dst)])
    print(dst, "src TP", P, "gain", round(g,2))
I, P = stats(os.path.join(W, "room_loop.wav"))
g = -26 - float(I)
run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",os.path.join(W,"room_loop.wav"),"-af",f"volume={g:.2f}dB","-c:a","libvorbis","-b:a","128k","-ar","44100","-ac","2",os.path.join(S,"room_tone_tribute_loop.ogg")])
print("room", I, P, "gain", round(g,2))
