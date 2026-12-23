"""Schema + inference compatibility with Graphy 2's MLPathBender (ml_path_bender.gd)."""
import json
import re
from pathlib import Path

import numpy as np
import pytest

from skatepark_ml.policy import (ARCHITECTURE, INPUT_NAMES, OUTPUT_NAMES, OUT_SCALE, PolicyRunner,
                                 gdscript_reference_forward, validate_policy_schema, load_policy)

HERE = Path(__file__).resolve().parents[1]
POLICY = HERE / "artifacts" / "ml_path_bend_policy_skatepark.json"
GRAPHY_DIR = Path("/workspace/ml-locomotion-skate")
GRAPHY_GD = GRAPHY_DIR / "scripts" / "ml_path_bender.gd"
GRAPHY_POLICY = GRAPHY_DIR / "ml" / "ml_path_bend_policy.json"


@pytest.fixture(scope="module")
def policy():
    return json.loads(POLICY.read_text())


def test_policy_file_exists_and_schema_valid(policy):
    assert validate_policy_schema(policy) == []
    assert policy["architecture"] == ARCHITECTURE
    assert policy["activation"] == "tanh"
    assert policy["inputs"] == INPUT_NAMES
    assert policy["outputs"] == OUTPUT_NAMES
    assert np.allclose(policy["output_scale"], OUT_SCALE)


def test_same_key_set_as_graphy_policy(policy):
    if not GRAPHY_POLICY.exists():
        pytest.skip("Graphy 2 policy not present")
    g = json.loads(GRAPHY_POLICY.read_text())
    # every key Graphy 2 stores is present (ab_metrics is optional metadata kept in a separate file)
    missing = set(g) - set(policy) - {"ab_metrics"}
    assert not missing, missing
    for k in ["architecture", "activation", "inputs", "outputs"]:
        assert policy[k] == g[k]
    assert policy["output_scale"] == g["output_scale"]
    assert validate_policy_schema(g) == []


def test_gdscript_reads_exactly_these_keys_and_shapes():
    if not GRAPHY_GD.exists():
        pytest.skip("Graphy 2 script not present")
    src = GRAPHY_GD.read_text()
    keys = set(re.findall(r'd\["([A-Za-z0-9_]+)"\]', src))
    assert keys == {"input_mean", "input_std", "output_scale", "W1", "b1", "W2", "b2", "W3", "b3"}
    assert "inputs.size() != 11" in src
    assert "tanh(" in src
    outs = re.findall(r'"([a-z_]+)":\s*y\[(\d)\]', src)
    assert [o for o, _ in sorted(outs, key=lambda t: int(t[1]))] == OUTPUT_NAMES
    assert "w1[i][j]" in src and "w2[i][j]" in src and "w3[i][j]" in src


def test_controller_feeds_the_same_11_inputs_in_order():
    ctrl = GRAPHY_DIR / "scripts" / "locomotion_skate_controller.gd"
    if not ctrl.exists():
        pytest.skip("controller not present")
    src = ctrl.read_text()
    blocks = []
    for m in re.finditer(r"var ml_in := PackedFloat32Array\(\[", src):
        depth, i = 1, m.end()
        while depth and i < len(src):
            depth += {"[": 1, "]": -1}.get(src[i], 0)
            i += 1
        blocks.append(src[m.end():i - 1])
    assert blocks, "no ML input construction found"
    for b in blocks:
        items = [x.strip() for x in re.split(r",(?![^\[(]*[\])])", b) if x.strip()]
        assert len(items) == 11, items
        assert items[0] == "lateral_offset" and items[1] == "heading_error"
        assert "speed" in items[7]
        assert items[8].startswith("sin(") and items[9].startswith("cos(")


def test_reference_gdscript_math_matches_numpy(policy):
    rng = np.random.default_rng(1)
    runner = PolicyRunner(policy)
    X = rng.normal(size=(40, 11)) * np.array([0.3, 0.3, 0.25, 0.3, 0.3, 0.05, 0.05, 2.0, 0.7, 0.7, 0.5])
    X[:, 10] = 1.0
    ref = np.array([[gdscript_reference_forward(policy, row)[n] for n in OUTPUT_NAMES] for row in X])
    assert np.max(np.abs(ref - runner(X))) < 2e-5  # float32 vs float64


def test_outputs_bounded_by_output_scale(policy):
    rng = np.random.default_rng(2)
    X = rng.normal(size=(500, 11)) * 3.0
    Y = PolicyRunner(policy)(X)
    assert np.all(np.abs(Y) <= OUT_SCALE + 1e-9)
    assert np.all(np.isfinite(Y))


def test_malformed_input_returns_zero_like_gdscript(policy):
    assert all(v == 0.0 for v in gdscript_reference_forward(policy, [0.0] * 10).values())


def test_schema_validator_catches_problems(policy):
    bad = dict(policy)
    bad["W1"] = policy["W1"][:5]
    assert any("W1" in e for e in validate_policy_schema(bad))
    bad2 = {k: v for k, v in policy.items() if k != "b2"}
    assert any("b2" in e for e in validate_policy_schema(bad2))
    bad3 = dict(policy, inputs=list(reversed(INPUT_NAMES)))
    assert any("input" in e for e in validate_policy_schema(bad3))


def test_load_policy_roundtrip():
    assert load_policy(POLICY)["architecture"] == ARCHITECTURE


def test_policy_is_deterministic_and_skate_flag_changes_output(policy):
    runner = PolicyRunner(policy)
    x = np.array([[0.1, 0.05, 0.2, 0.0, 0.1, 0.0, 0.0, 4.2, 0.0, 1.0, 1.0]])
    assert np.array_equal(runner(x), runner(x))
    xw = x.copy()
    xw[0, 10] = 0.0
    assert not np.allclose(runner(x), runner(xw))
