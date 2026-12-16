import hashlib
import os

from PIL import Image

from dive_worlds.floormap import floor_map, render_all, world_card
from dive_worlds.generator import generate


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def test_render_all(tmp_path):
    w = generate(seed=7, rank="A", theme="tower_floor")
    paths = render_all(w, str(tmp_path))
    assert len(paths) == w["floors_count"] + 1
    for p in paths:
        im = Image.open(p)
        assert im.size[0] >= 700 and im.size[1] >= 500
    assert Image.open(paths[-1]).size == (1600, 900)


def test_maps_are_deterministic(tmp_path):
    w = generate(keywords=["midnight", "crowded", "song"])
    a = floor_map(w, 1, str(tmp_path / "a.png"))
    b = floor_map(w, 1, str(tmp_path / "b.png"))
    assert sha(a) == sha(b)


def test_red_gate_and_keyword_header(tmp_path):
    w = next(generate(seed=s, rank="S", theme="neon_night_market") for s in range(60)
             if generate(seed=s, rank="S", theme="neon_night_market")["red_gate"])
    fi = w["red_gate"]["floor"]
    p = floor_map(w, fi, str(tmp_path / "red.png"))
    assert os.path.getsize(p) > 5000
    card = world_card(w, str(tmp_path / "card.png"), floor_pngs=[p])
    assert os.path.getsize(card) > 20000


def test_card_without_thumbnails(tmp_path):
    w = generate(seed=1, rank="E", theme="campus_mirror")
    p = world_card(w, str(tmp_path / "c.png"), floor_pngs=[str(tmp_path / "missing.png")])
    assert os.path.exists(p)
