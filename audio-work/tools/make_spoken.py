"""Spoken sample lines (3 per main character) made with Kokoro-82M (Apache-2.0 open-weight TTS) running offline
through kokoro-onnx (MIT). Needs the voice venv:  /workspace/voice-venv/bin/python make_spoken.py
Models live in ../third_party/kokoro-onnx/ (see fetch_kokoro.sh). Output: ../voice/spoken_samples/<char>_<n>.ogg
All lines are placeholder jokes written by MELON DIABLO from the writing drafts' character notes; Issac can swap them."""
import os, json, sys
import numpy as np
from voice_common import *
from kokoro_onnx import Kokoro

OUT = os.path.join(A, "voice", "spoken_samples")
# character -> (kokoro voice or blend, speed, lines)
CAST = {
    "jules": (("am_liam", 1.0), 1.06, [
        "I'm not a hacker anymore. I'm a consultant who happens to know things.",
        "Okay, the couch won. Hercules had better odds.",
        "Sure, I'll sit on a legendary sofa. What's the worst that could happen?"]),
    "mara": (("af_nova", 1.0), 1.12, [
        "Caffeine's not a personality. But sure, what'll it be?",
        "Dramatic bow: nine out of ten. Fart noise: disqualified.",
        "Hephaestus is sulking again. Do not touch the steam wand."]),
    "izack": (("am_michael", 1.0), 0.84, [
        "Chalk is a lost art, and I mourn it daily. Also, your calibration is off.",
        "A good measurement admits what it left out. Write that down.",
        "Sit, sit. Office hours are real. The coffee is not."]),
    "gus": (("am_onyx", 1.0), 0.88, [
        "Twenty-eight nights I sailed that loop, like Odysseus, but with more potholes.",
        "Last bus leaves at eleven forty-five. The sea waits for no one.",
        "Mind the step, hero. The Cyclops is the parking meter."]),
    "theo": (("bm_fable", 1.0), 1.02, [
        "Hear ye, hear ye! The landing has been waiting for a knight!",
        "Behold, Excalibur's sofa! Only the worthy may sit. Also, shoes off.",
        "I sing of soda, and of the man who carried it up the stairs."]),
    "dean": (("bm_daniel", 1.0), 0.90, [
        "This tribunal will come to order. And it will stay in order.",
        "Nobody rides the last bus. The sensors are accurate. I have a mural.",
        "Is that thunder? No. It is the radiator. Please ignore my hair."]),
}
if __name__ == "__main__":
    k = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    log = []
    for who, ((vname, _), speed, lines) in CAST.items():
        lang = "en-gb" if vname.startswith("b") else "en-us"
        for i, line in enumerate(lines, 1):
            s, sr = k.create(line, voice=vname, speed=speed, lang=lang)
            s = np.asarray(s, dtype=np.float64)
            s = np.concatenate([np.zeros(int(0.05 * sr)), s, np.zeros(int(0.15 * sr))])
            x = to_stereo44(s, sr)
            x = fade_edges(x, 0.005, 0.03)
            x = level_clip(x, -18.0)
            write_ogg(os.path.join(OUT, f"{who}_{i}.ogg"), x)
            log.append([f"voice/spoken_samples/{who}_{i}.ogg", len(x) / SR, f"Kokoro voice {vname} speed {speed}: {line}"])
    json.dump(log, open(os.path.join(A, "voice", "spoken_samples", "_lines.json"), "w"), indent=1)
