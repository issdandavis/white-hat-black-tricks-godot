import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from skatepipe import pipeline  # noqa: E402

MINI = os.path.join(ROOT, "tests", "fixtures", "mini_slice")
REAL_SLICE = pipeline.DEFAULT_SLICE
REAL_KIT = pipeline.DEFAULT_KIT
HAVE_REAL_SLICE = os.path.isfile(os.path.join(REAL_SLICE, "scripts", "town_data.gd"))
HAVE_REAL_KIT = os.path.isfile(os.path.join(REAL_KIT, "terrain", "valley_heightmap.r16"))


@pytest.fixture(scope="session")
def mini():
    sc, gr, worlds = pipeline.scan_and_graph(MINI, None)
    return sc, gr, worlds


@pytest.fixture(scope="session")
def mini_runs(mini):
    """One seed, med band, every planned run on the mini town (telemetry kept)."""
    from skatepipe import runner
    sc, gr, worlds = mini
    g = gr["domains"]["harbor_end"]
    nodes = {n["id"]: n for n in g["nodes"]}
    specs = runner.plan_suite(g, sc["domains"]["harbor_end"], "harbor_end", pipeline.world_version(sc), 1, ("med",), None, None)
    out = []
    for sp in specs:
        res, ticks = runner.run_one(worlds["harbor_end"], nodes, sp, sc["thresholds"])
        out.append((sp, res, ticks))
    return out


@pytest.fixture(scope="session")
def real_harbor():
    if not HAVE_REAL_SLICE:
        pytest.skip("godot_slice not present")
    from skatepipe import scanner
    return scanner.scan(REAL_SLICE, None, None)


@pytest.fixture(scope="session")
def real_valley():
    if not HAVE_REAL_KIT:
        pytest.skip("world kit not present")
    from skatepipe import scanner
    return scanner.scan(None, REAL_KIT, None)


def feats(scan, domain="harbor_end"):
    return {f["id"]: f for f in scan["domains"][domain]["features"]}
