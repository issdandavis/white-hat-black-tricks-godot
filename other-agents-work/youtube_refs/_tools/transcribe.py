import sys, os, time
from faster_whisper import WhisperModel
model_name = sys.argv[1]
ids = sys.argv[2:]
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
for vid in ids:
    d = f"/workspace/youtube_refs/{vid}"
    aud = [f for f in os.listdir(d) if f.startswith("audio.")]
    if not aud:
        print(vid, "no audio", flush=True); continue
    if os.path.exists(f"{d}/whisper_transcript.txt"):
        print(vid, "done already", flush=True); continue
    t0 = time.time()
    segs, info = m.transcribe(os.path.join(d, aud[0]), language="en", beam_size=1, vad_filter=True)
    with open(f"{d}/whisper_transcript.partial.txt", "w") as f:
        for s in segs:
            h=int(s.start//3600); mi=int(s.start%3600//60); se=int(s.start%60)
            f.write(f"[{h:02d}:{mi:02d}:{se:02d}] {s.text.strip()}\n"); f.flush()
    os.rename(f"{d}/whisper_transcript.partial.txt", f"{d}/whisper_transcript.txt")
    print(vid, "done", round(time.time()-t0), "s", flush=True)
