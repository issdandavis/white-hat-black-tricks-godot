#!/usr/bin/env python3
"""Build an Ardour 8 dialogue-scene session from a timing JSON.

Ardour's headless Lua tool (ardour8-lua) can create a session, add tracks and
busses, load plugins, and save. It cannot import audio files: SourceFactory is
not bound in Lua, and Editor:do_import only exists in the GUI. This helper
creates the mixer in Lua, then writes Source and Region entries into the
.ardour XML so each clip sits at the requested start time. The session can be
opened in the Ardour GUI for hand tweaks, and ardour8-export can bounce a mix.

Timing JSON (paths may be absolute, or relative to this audio-work folder):

{
  "name": "mock_cafe_door",
  "sample_rate": 44100,
  "tracks": {"Ambience": {"gain_db": -6}, "Music": {"gain_db": -18}},
  "ambience": {"file": "ambience/amb_cafe_interior.ogg", "start": 0.0},
  "music":    {"file": "music/harbor_end_jaunt.ogg", "start": 0.0},
  "lines": [
    {"file": "voice/spoken_samples/izack_1.ogg", "start": 1.4, "track": "Izack"}
  ],
  "sfx": [
    {"file": "sfx/doors/door_cafe_open_1.ogg", "start": 0.6}
  ]
}

Each line/sfx/ambience/music object also accepts optional gain_db (baked into
that clip) and start (seconds).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
import soundfile as sf

AUDIO_WORK = Path(__file__).resolve().parent.parent
STUDIO_TEMPLATES = AUDIO_WORK / "studio" / "templates"
LUA_LIB = Path(__file__).resolve().parent / "ardour_build_session.lua"
ARDOUR_LUA = "ardour8-lua"
ARDOUR_EXPORT = "ardour8-export"

# Matches TempoMap superclocks-per-second in Ardour 8 sessions we create.
SUPERCLOCK_PER_SECOND = 282_240_000

# Default character tracks on a blank dialogue template.
TEMPLATE_CHARACTERS = ("Jules", "Izack", "Mara", "Dean", "Gus", "Theo")

KIND_COLOR = {
    "dialogue": 0xF0C36AFF,
    "ambience": 0x6EC4C8FF,
    "sfx": 0xF08A5CFF,
    "music": 0xA07CC5FF,
}


@dataclass
class Clip:
    path: Path
    start: float
    track: str
    gain_db: float = 0.0
    kind: str = "dialogue"


@dataclass
class Scene:
    name: str
    sample_rate: int = 44100
    track_gains: dict = field(default_factory=dict)
    clips: list = field(default_factory=list)

    def character_names(self) -> list[str]:
        names = []
        for c in self.clips:
            if c.kind == "dialogue" and c.track not in names:
                names.append(c.track)
        return names

    def end_seconds(self) -> float:
        end = 0.0
        for c in self.clips:
            end = max(end, c.start + duration_seconds(c.path))
        return end


def duration_seconds(path: Path) -> float:
    info = sf.info(str(path))
    return info.frames / float(info.samplerate)


def resolve_audio(path_str: str, base: Path) -> Path:
    p = Path(path_str).expanduser()
    if not p.is_absolute():
        cand = (base / p).resolve()
        if cand.exists():
            return cand
        cand = (AUDIO_WORK / p).resolve()
        if cand.exists():
            return cand
        raise FileNotFoundError(f"audio file not found: {path_str}")
    if not p.exists():
        raise FileNotFoundError(f"audio file not found: {p}")
    return p


def clip_from_obj(obj: dict, track: str, kind: str, base: Path) -> Clip:
    if "file" not in obj:
        raise ValueError(f"{kind} entry is missing 'file': {obj}")
    return Clip(
        path=resolve_audio(obj["file"], base),
        start=float(obj.get("start", 0.0)),
        track=track,
        gain_db=float(obj.get("gain_db", 0.0)),
        kind=kind,
    )


def load_scene(json_path: Path) -> Scene:
    data = json.loads(json_path.read_text())
    base = json_path.parent
    name = data.get("name") or json_path.stem
    scene = Scene(name=name, sample_rate=int(data.get("sample_rate", 44100)))
    scene.track_gains = {
        k: float(v.get("gain_db", 0.0))
        for k, v in (data.get("tracks") or {}).items()
        if isinstance(v, dict)
    }
    if data.get("ambience"):
        scene.clips.append(clip_from_obj(data["ambience"], "Ambience", "ambience", base))
    if data.get("music"):
        scene.clips.append(clip_from_obj(data["music"], "Music", "music", base))
    for obj in data.get("lines") or []:
        track = obj.get("track") or obj.get("character")
        if not track:
            raise ValueError(f"line is missing track/character: {obj}")
        scene.clips.append(clip_from_obj(obj, track, "dialogue", base))
    for obj in data.get("sfx") or []:
        scene.clips.append(clip_from_obj(obj, "SFX", "sfx", base))
    if not scene.clips:
        raise ValueError(f"{json_path} has no ambience, music, lines or sfx")
    return scene


def sc_per_sample(sr: int) -> int:
    if SUPERCLOCK_PER_SECOND % sr != 0:
        raise ValueError(f"sample rate {sr} does not divide superclock {SUPERCLOCK_PER_SECOND}")
    return SUPERCLOCK_PER_SECOND // sr


def pos_a(samples: int, sr: int) -> str:
    return f"a{int(samples) * sc_per_sample(sr)}"


def len_a(length: int, start: int, sr: int) -> str:
    return f"{pos_a(length, sr)}@{pos_a(start, sr)}"


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=True, text=True, **kw)


def write_wav(src: Path, dest: Path, sr: int, gain_db: float) -> int:
    """Resample to session rate, stereo float WAV, apply clip gain. Return frames."""
    audio, in_sr = sf.read(str(src), always_2d=True)
    audio = np.asarray(audio, dtype=np.float64)
    if audio.shape[1] == 1:
        audio = np.repeat(audio, 2, axis=1)
    elif audio.shape[1] > 2:
        audio = audio[:, :2]
    if in_sr != sr:
        # Linear resample is good enough for a session preview; Ardour can
        # also play the original if you replace the file later.
        n_out = int(round(audio.shape[0] * sr / in_sr))
        t_in = np.linspace(0.0, 1.0, audio.shape[0], endpoint=False)
        t_out = np.linspace(0.0, 1.0, n_out, endpoint=False)
        resampled = np.empty((n_out, audio.shape[1]), dtype=np.float64)
        for ch in range(audio.shape[1]):
            resampled[:, ch] = np.interp(t_out, t_in, audio[:, ch])
        audio = resampled
    if gain_db:
        audio = audio * (10 ** (0.05 * gain_db))
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    if peak > 1.0:
        audio = audio / peak
        print(f"  warning: clipped {src.name} (peak {peak:.3f}); normalized to 0 dBFS")
    dest.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(dest), audio.astype(np.float32), sr, subtype="FLOAT")
    return int(audio.shape[0])


def track_specs_for_scene(scene: Scene) -> list[dict]:
    specs = [{"name": n, "kind": "dialogue", "gain_db": scene.track_gains.get(n, 0.0)}
             for n in scene.character_names()]
    # Beds always exist so the mixer layout matches the template.
    for name, kind in (("Ambience", "ambience"), ("SFX", "sfx"), ("Music", "music")):
        specs.append({"name": name, "kind": kind, "gain_db": scene.track_gains.get(name, 0.0)})
    return specs


def write_driver_lua(path: Path, cfg: dict) -> None:
    # Keep the generated file self-contained: load the library, then build.
    # Encode the config as a Lua table.
    def lua_value(obj, indent=0):
        sp = "  " * indent
        if obj is None:
            return "nil"
        if isinstance(obj, bool):
            return "true" if obj else "false"
        if isinstance(obj, (int, float)):
            return repr(obj) if isinstance(obj, int) else (f"{obj:.10g}")
        if isinstance(obj, str):
            return json.dumps(obj)
        if isinstance(obj, list):
            if not obj:
                return "{}"
            inner = ",\n".join(sp + "  " + lua_value(x, indent + 1) for x in obj)
            return "{\n" + inner + "\n" + sp + "}"
        if isinstance(obj, dict):
            parts = []
            for k, v in obj.items():
                key = k if k.isidentifier() else f"[{json.dumps(k)}]"
                parts.append(f"{sp}  {key} = {lua_value(v, indent + 1)}")
            return "{\n" + ",\n".join(parts) + "\n" + sp + "}"
        raise TypeError(type(obj))

    path.write_text(
        f"-- Generated by ardour_session.py; do not edit by hand.\n"
        f'dofile({json.dumps(str(LUA_LIB))})\n'
        f"CONFIG = {lua_value(cfg)}\n"
        f"build_session(CONFIG)\n"
        f"quit()\n"
    )


def create_mixer(session_dir: Path, session_name: str, sr: int,
                 tracks: list[dict], range_samples: int) -> None:
    if session_dir.exists():
        shutil.rmtree(session_dir)
    session_dir.parent.mkdir(parents=True, exist_ok=True)
    # create_session fails if the session directory already exists, even if empty.
    cfg = {
        "session_dir": str(session_dir),
        "session_name": session_name,
        "sample_rate": sr,
        "range_samples": int(range_samples),
        "dialogue_bus": "Dialogue",
        "tracks": tracks,
    }
    with tempfile.NamedTemporaryFile("w", suffix=".lua", delete=False, dir="/tmp") as fh:
        driver = Path(fh.name)
    try:
        write_driver_lua(driver, cfg)
        proc = run([ARDOUR_LUA, str(driver)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        sys.stderr.write(e.stdout or "")
        sys.stderr.write(e.stderr or "")
        raise
    finally:
        # Keep the last driver for debugging if something fails later.
        debug_copy = session_dir / "_build_session.lua"
        try:
            shutil.copy(driver, debug_copy)
            os.unlink(driver)
        except OSError:
            pass
    print(proc.stdout, end="" if proc.stdout.endswith("\n") else "\n")
    if proc.stderr.strip():
        # Engine MIDI buffer notes are normal.
        for line in proc.stderr.splitlines():
            if "MIDI" in line or "MTC" in line:
                continue
            print("ardour-lua:", line, file=sys.stderr)
    if not (session_dir / f"{session_name}.ardour").exists():
        raise RuntimeError(f"ardour8-lua did not write {session_name}.ardour")


def next_id(root: ET.Element) -> int:
    current = int(root.attrib.get("id-counter", "1"))
    current += 1
    root.attrib["id-counter"] = str(current)
    return current


def add_source(sources: ET.Element, root: ET.Element, name: str,
               origin: str, channel: int) -> int:
    sid = next_id(root)
    ET.SubElement(sources, "Source", {
        "name": name,
        "take-id": "",
        "type": "audio",
        "flags": "",
        "id": str(sid),
        "channel": str(channel),
        "origin": origin,
        "gain": "1",
    })
    return sid


def region_attrs(name: str, rid: int, src0: int, src1: int,
                 start_in_source: int, length: int, position: int,
                 sr: int, whole_file: bool) -> dict:
    hidden = "1" if whole_file else "0"
    auto = "1" if whole_file else "0"
    return {
        "name": name,
        "muted": "0",
        "opaque": "1",
        "locked": "0",
        "video-locked": "0",
        "automatic": auto,
        "whole-file": "1" if whole_file else "0",
        "import": "1",
        "external": "0",
        "sync-marked": "0",
        "left-of-split": "0",
        "right-of-split": "0",
        "hidden": hidden,
        "position-locked": "0",
        "valid-transients": "0",
        "start": pos_a(start_in_source, sr),
        "length": len_a(length, position, sr),
        "sync-position": pos_a(0, sr),
        "layer": "0",
        "ancestral-start": pos_a(0, sr),
        "ancestral-length": len_a(length, 0, sr),
        "stretch": "1",
        "shift": "1",
        "layering-index": "0",
        "tags": "",
        "rgroup": "0",
        "contents": "0",
        "region-fx": "0",
        "id": str(rid),
        "type": "audio",
        "first-edit": "nothing",
        "source-0": str(src0),
        "source-1": str(src1),
        "master-source-0": str(src0),
        "master-source-1": str(src1),
        "channels": "2",
    }


def inject_clips(session_dir: Path, session_name: str, scene: Scene,
                 prepared: list[tuple[Clip, Path, int]]) -> int:
    """Add sources/regions for prepared (clip, wav, frames). Return end samples."""
    session_file = session_dir / f"{session_name}.ardour"
    tree = ET.parse(session_file)
    root = tree.getroot()
    sr = int(root.attrib.get("sample-rate", scene.sample_rate))
    sources = root.find("Sources")
    regions = root.find("Regions")
    playlists = root.find("Playlists")
    if sources is None or regions is None or playlists is None:
        raise RuntimeError("session XML is missing Sources, Regions or Playlists")

    playlist_by_track = {}
    for pl in playlists:
        name = pl.attrib.get("name", "")
        track = name.rsplit(".", 1)[0] if name else name
        playlist_by_track[track] = pl

    end_samples = 0
    used = {}  # wav path -> (src0, src1, frames, whole_region_id)

    for clip, wav, frames in prepared:
        key = str(wav)
        if key not in used:
            origin = str(wav.resolve())
            src0 = add_source(sources, root, wav.name, origin, 0)
            src1 = add_source(sources, root, wav.name, origin, 1)
            wid = next_id(root)
            wr = ET.SubElement(regions, "Region", region_attrs(
                wav.stem, wid, src0, src1, 0, frames, 0, sr, True))
            used[key] = (src0, src1, frames, wid)
        src0, src1, frames, _wid = used[key]
        position = int(round(clip.start * sr))
        end_samples = max(end_samples, position + frames)
        pl = playlist_by_track.get(clip.track)
        if pl is None:
            raise RuntimeError(f"no playlist for track {clip.track!r}; have {sorted(playlist_by_track)}")
        rid = next_id(root)
        ET.SubElement(pl, "Region", region_attrs(
            f"{wav.stem}", rid, src0, src1, 0, frames, position, sr, False))
        print(f"  place {clip.track:12s}  t={clip.start:7.3f}s  {wav.name}")

    tail = int(0.25 * sr)
    end_samples += tail
    loc = root.find("Locations")
    if loc is not None and len(loc):
        session_loc = None
        for node in loc:
            if "IsSessionRange" in node.attrib.get("flags", ""):
                session_loc = node
                break
        if session_loc is not None:
            session_loc.attrib["start"] = pos_a(0, sr)
            session_loc.attrib["end"] = pos_a(end_samples, sr)
    root.attrib["session-range-is-free"] = "0"

    # ElementTree will otherwise write an undeclared namespace-less file, which
    # Ardour still reads. Keep the XML declaration.
    session_bak = session_file.with_suffix(".ardour.pre_inject")
    shutil.copy(session_file, session_bak)
    tree.write(session_file, encoding="UTF-8", xml_declaration=True)
    print(f"wrote regions, session end {end_samples / sr:.3f}s -> {session_file}")
    return end_samples


def load_and_resave(session_dir: Path, session_name: str) -> None:
    """Open the injected session in ardour8-lua so Ardour can validate it."""
    lua = f"""
AudioEngine:set_backend("None (Dummy)", "", "")
AudioEngine:start()
s = load_session({session_dir.as_posix()!r}, {session_name!r})
if s == nil then
  io.stderr:write("load_session failed\\n")
  os.exit(1)
end
print("loaded", s:name(), "sr", s:sample_rate())
nreg = 0
-- RegionFactory.regions is a static method
local ok, rl = pcall(function() return ARDOUR.RegionFactory.regions() end)
if ok and rl then
  -- RegionMap may not be iterable the same way; just save.
  print("RegionFactory.regions ok")
end
local saved = s:save_state("")
print("resave", saved)
close_session()
quit()
"""
    with tempfile.NamedTemporaryFile("w", suffix=".lua", delete=False, dir="/tmp") as fh:
        fh.write(lua)
        driver = fh.name
    try:
        proc = run([ARDOUR_LUA, driver], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as e:
        sys.stderr.write(e.stdout or "")
        sys.stderr.write(e.stderr or "")
        raise RuntimeError("ardour8-lua could not reload the injected session") from e
    finally:
        try:
            os.unlink(driver)
        except OSError:
            pass
    print(proc.stdout, end="" if (proc.stdout or "").endswith("\n") else "\n")
    err = "\n".join(
        line for line in (proc.stderr or "").splitlines()
        if "MIDI" not in line and "MTC" not in line and "WARNING: Your system has a limit" not in line
        and "locked memory" not in line and "ulimit" not in line
        and "normally controlled" not in line and line.strip()
    )
    if "error" in (proc.stdout + proc.stderr).lower() and "load_session failed" in (proc.stderr + proc.stdout):
        raise RuntimeError("session reload reported an error")
    if err:
        print(err, file=sys.stderr)


def export_mix(session_dir: Path, session_name: str, dest: Path, sr: int) -> None:
    dest = dest.resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    run([
        ARDOUR_EXPORT,
        "-s", str(sr),
        "-b", "float",
        "-o", str(dest),
        str(session_dir),
        session_name,
    ])
    if not dest.exists():
        # Some versions write into the session export/ folder when -o is odd.
        fallback = session_dir / "export"
        found = list(fallback.glob("*.wav")) if fallback.exists() else []
        if found:
            shutil.copy(found[-1], dest)
        else:
            raise RuntimeError(f"ardour8-export did not write {dest}")
    print(f"exported {dest} ({dest.stat().st_size} bytes)")


def prepare_media(session_dir: Path, session_name: str, scene: Scene) -> list[tuple[Clip, Path, int]]:
    media = session_dir / "interchange" / session_name / "audiofiles"
    media.mkdir(parents=True, exist_ok=True)
    prepared = []
    used_names = set()
    for i, clip in enumerate(scene.clips, start=1):
        stem = f"{i:02d}_{clip.track}_{clip.path.stem}"
        # Keep names unique if the same file is used more than once at different gains.
        if clip.gain_db:
            stem += f"_{clip.gain_db:+.1f}dB".replace(".", "p")
        wav_name = stem + ".wav"
        n = 2
        while wav_name in used_names:
            wav_name = f"{stem}_{n}.wav"
            n += 1
        used_names.add(wav_name)
        wav = media / wav_name
        print(f"  wav {clip.path.name} -> {wav_name}")
        frames = write_wav(clip.path, wav, scene.sample_rate, clip.gain_db)
        prepared.append((clip, wav, frames))
    return prepared


def build_scene(scene: Scene, out_dir: Path, export_path: Optional[Path] = None) -> Path:
    session_dir = out_dir / scene.name
    range_samples = int(round((scene.end_seconds() + 0.5) * scene.sample_rate))
    print(f"building session {scene.name} in {session_dir} ({range_samples / scene.sample_rate:.2f}s)")
    create_mixer(session_dir, scene.name, scene.sample_rate,
                 track_specs_for_scene(scene), range_samples)
    prepared = prepare_media(session_dir, scene.name, scene)
    inject_clips(session_dir, scene.name, scene, prepared)
    load_and_resave(session_dir, scene.name)
    if export_path:
        export_mix(session_dir, scene.name, export_path, scene.sample_rate)
    return session_dir


def write_template(dest: Optional[Path] = None) -> Path:
    dest = dest or (STUDIO_TEMPLATES / "DialogueScene")
    tracks = [{"name": n, "kind": "dialogue"} for n in TEMPLATE_CHARACTERS]
    tracks += [
        {"name": "Ambience", "kind": "ambience"},
        {"name": "SFX", "kind": "sfx"},
        {"name": "Music", "kind": "music"},
    ]
    create_mixer(dest, "DialogueScene", 44100, tracks, 44100 * 8)
    print(f"template session: {dest / 'DialogueScene.ardour'}")
    return dest


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("timing_json", nargs="?", help="scene timing JSON")
    ap.add_argument("--out", type=Path, help="parent folder for the new session (default: audio-work/scenes)")
    ap.add_argument("--export", type=Path, help="bounce a float WAV mix with ardour8-export")
    ap.add_argument("--write-template", nargs="?", const="__default__",
                    help="write the blank DialogueScene template and exit")
    args = ap.parse_args(argv)

    if args.write_template is not None:
        dest = None if args.write_template == "__default__" else Path(args.write_template)
        write_template(dest)
        return 0
    if not args.timing_json:
        ap.error("timing JSON is required unless --write-template is used")

    scene = load_scene(Path(args.timing_json))
    out_dir = args.out or (AUDIO_WORK / "scenes")
    build_scene(scene, out_dir, args.export)
    return 0


if __name__ == "__main__":
    sys.exit(main())
