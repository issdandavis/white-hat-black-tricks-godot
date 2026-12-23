import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from world_build import init_world  # noqa: E402


@pytest.fixture
def assets_dir(tmp_path):
    d = tmp_path / "assets"
    (d / "props").mkdir(parents=True)
    (d / "props" / "crate.glb").write_bytes(b"glTF-not-really")
    (d / "props" / "lamp.glb").write_bytes(b"glTF-not-really")
    (d / "LICENSES.md").write_text(
        "| File / folder | What it is | Source | License |\n"
        "|---|---|---|---|\n"
        "| `props/` | test props | Written for tests | Ours (project) |\n")
    return str(d)


@pytest.fixture
def world(tmp_path, assets_dir):
    """3x2 regions of 20 m, seam band 3 m."""
    return init_world(str(tmp_path / "w"), name="t", cols=3, rows=2, region_size=20.0, seam_width=3.0,
                      min_clearance=0.5, npc_per_region=4, npc_total=6, asset_root=assets_dir, seam_ttl=30,
                      assets={"props/crate.glb": {"footprint": [1.0, 1.0], "height": 1.0}})


def place(x, z, asset="props/crate.glb", **kw):
    op = {"type": "place", "asset": asset, "pos": [x, 0, z]}
    op.update(kw)
    return op
