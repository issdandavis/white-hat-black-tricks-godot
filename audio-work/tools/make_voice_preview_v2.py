"""Build a listen-through of the babble voices.
  voices_preview.mp3     — older reel (crowd + v1 robot babble + spoken samples); left in place
  voices_preview_v2.mp3  — v2 human-mumble babble: each main character's speak line and two barks,
                           then two townsfolk. ffmpeg concat *filter* (not the concat demuxer),
                           0.45 s gap, two-pass loudnorm to -16 LUFS, target 40–60 s.
"""
import os, subprocess, json, re, soundfile as sf
A = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
P = lambda r: os.path.join(A, r)

# (file, label) — speak + 2 barks for mains; speak + 1 bark for two townsfolk
items = []
for who, barks in [
    ("jules", ("bark_laugh_1", "bark_hmm_1")),
    ("mara",  ("bark_laugh_1", "bark_surprised_1")),
    ("izack", ("bark_hmm_1", "bark_happy_1")),
    ("gus",   ("bark_laugh_1", "bark_hmm_1")),
    ("theo",  ("bark_happy_1", "bark_laugh_1")),
    ("dean",  ("bark_annoyed_1", "bark_hmm_1")),
]:
    items.append((f"voice/babble_nonsense_v3/{who}/speak_1.ogg", f"{who} speak"))
    # a second line so the new mumble has enough time to be judged, and to hit 40–60 s
    items.append((f"voice/babble_nonsense_v3/{who}/speak_2.ogg", f"{who} question"))
    for b in barks:
        items.append((f"voice/babble_nonsense_v3/{who}/{b}.ogg", f"{who} {b}"))
for who, bark in (("townsfolk_a", "bark_hmm_1"), ("townsfolk_b", "bark_laugh_1")):
    items.append((f"voice/babble_nonsense_v3/{who}/speak_1.ogg", f"{who} speak"))
    items.append((f"voice/babble_nonsense_v3/{who}/{bark}.ogg", f"{who} bark"))

inputs, chains, tags = [], [], []
for i, (f, _) in enumerate(items):
    inputs += ["-i", P(f)]
    chains.append(
        f"[{i}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,"
        f"asetpts=PTS-STARTPTS,apad=pad_dur=0.45[a{i}]"
    )
    tags.append(f"[a{i}]")
graph = ";".join(chains) + ";" + "".join(tags) + f"concat=n={len(items)}:v=0:a=1[cat]"
tmp = "/tmp/voices_v2_cat.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", graph,
                "-map", "[cat]", "-ar", "44100", "-ac", "2", tmp], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp,
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True)
m = json.loads(re.search(r"\{[^{}]*\}", r.stderr[r.stderr.rindex("{"):], re.S).group(0))
ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
      f"offset={m['target_offset']}:linear=true")
out = P("previews/voices_preview_v2.mp3")
os.makedirs(os.path.dirname(out), exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", ln, "-ar", "44100",
                "-ac", "2", "-c:a", "libmp3lame", "-q:a", "2", out], check=True)
info = sf.info(out)
print(f"wrote {out}  {info.duration:.2f}s")
