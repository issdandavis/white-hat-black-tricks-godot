"""Tests for Matrix-style Skill Packs, manifest, license verification, and CLI."""
from __future__ import annotations

import json
import pytest

from motion_packs.pack_loader import PACKS_DIR, jack_in, load_all_packs, load_pack, verify_pack
from motion_packs.load_pack import main as cli_main


EXPECTED_PACKS = ["locomotion", "combat_ufc", "tactical_fps", "vr_interact"]


def test_manifest_and_all_four_packs_exist():
    manifest = json.loads((PACKS_DIR / "manifest.json").read_text(encoding="utf-8"))
    for p in EXPECTED_PACKS:
        assert p in manifest["packs"]
        assert manifest["packs"][p]["num_clips"] == 6
        assert "CMU" in manifest["packs"][p]["license"]
        assert "mocap.cs.cmu.edu" in manifest["packs"][p]["attribution"]


@pytest.mark.parametrize("pack_name", EXPECTED_PACKS)
def test_verify_each_pack(pack_name: str):
    pack = load_pack(pack_name)
    assert pack.num_clips == 6
    errs = verify_pack(pack)
    assert errs == [], f"Pack verification errors: {errs}"


def test_jack_in_single_multi_and_all():
    bank_one = jack_in("combat_ufc")
    assert bank_one.pack_names == ["combat_ufc"]
    assert len(bank_one.all_clips) == 6

    bank_two = jack_in(["locomotion", "tactical_fps"])
    assert bank_two.pack_names == ["locomotion", "tactical_fps"]
    assert len(bank_two.all_clips) == 12

    bank_all = load_all_packs()
    assert len(bank_all.all_clips) == 146  # 4 original packs (24) + 5 Graphy 2 art packs (122), merged Dec 17, 2026
    assert bank_all.get_clip("02_01").pack_name == "locomotion"
    assert bank_all.get_clip("79_96").pack_name == "tactical_fps"


def test_cli_commands():
    assert cli_main(["list"]) == 0
    assert cli_main(["verify"]) == 0
    assert cli_main(["inspect", "vr_interact"]) == 0
    assert cli_main(["jack-in", "combat_ufc", "tactical_fps"]) == 0
