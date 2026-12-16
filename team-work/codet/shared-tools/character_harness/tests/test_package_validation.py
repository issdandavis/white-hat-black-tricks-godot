import json
import shutil

import pytest
from conftest import SAMPLE, edit

from charharness import PackageError, load_package, validate_package
from charharness.package import has_errors


def errs(path, game=None):
    return [i for i in validate_package(path, game) if i.severity == "error"]


def test_sample_is_valid(pkg):
    assert not errs(pkg)


def test_missing_folder():
    with pytest.raises(PackageError):
        load_package("/nonexistent/pkg")


def test_missing_file(pkg):
    (pkg / "tests" / "spec.json").unlink()
    with pytest.raises(PackageError):
        load_package(pkg)


def test_bad_json(pkg):
    (pkg / "npc" / "wick.json").write_text("{nope", encoding="utf-8")
    with pytest.raises(PackageError):
        load_package(pkg)


def test_path_traversal_rejected(pkg):
    edit(pkg / "character.json", lambda d: d["files"].update(definition="../../etc/passwd"))
    with pytest.raises(PackageError):
        load_package(pkg)


@pytest.mark.parametrize("lic", ["GPL-3.0", "proprietary", "", "CC-BY-NC-4.0"])
def test_disallowed_licence(pkg, lic):
    edit(pkg / "character.json", lambda d: d.update(license=lic))
    assert errs(pkg)


@pytest.mark.parametrize("lic", ["MIT", "Apache-2.0", "BSD-3-Clause", "CC0-1.0", "CC-BY-4.0", "Zlib"])
def test_allowed_licences(pkg, lic):
    edit(pkg / "character.json", lambda d: d.update(license=lic))
    (pkg / "LICENSES.md").write_text(f"| pkg | {lic} | original |\n", encoding="utf-8")
    assert not errs(pkg)


def test_licence_log_must_mention_licence(pkg):
    edit(pkg / "character.json", lambda d: d.update(license="Apache-2.0"))
    assert any(i.path == "LICENSES.md" for i in errs(pkg))


def test_not_original_rejected(pkg):
    edit(pkg / "character.json", lambda d: d.update(original=False))
    assert errs(pkg)


def test_asset_needs_licence(pkg):
    edit(pkg / "character.json", lambda d: d.update(assets=[{"path": "x.png", "license": "GPL-2.0", "source": "somewhere"}]))
    assert errs(pkg)


@pytest.mark.parametrize("name", ["Jules", "Mara", "Theo", "Ines", "Izack"])
def test_reserved_names_rejected(pkg, name):
    def f(d):
        d["display_name"] = name
        d["engine_name"] = name
    edit(pkg / "character.json", f)
    assert errs(pkg)


def test_follow_jules_definition_rejected(pkg):
    def f(d):
        d["identity"]["follows"] = "jules"
        d["schedule"][0]["place"] = "jules"
    edit(pkg / "npc" / "wick.json", f)
    assert errs(pkg)


def test_follow_tag_in_actions_rejected(pkg):
    def f(d):
        d.setdefault("actions", {})["follow_jules"] = {"affords": "follow_player", "duration": 3, "needs": {}}
    edit(pkg / "npc" / "wick.json", f)
    assert errs(pkg)


def test_overlay_unknown_place_reference(pkg):
    edit(pkg / "world" / "overlay.json", lambda d: d["objects"][0].update(place="nowhere_land"))
    assert errs(pkg)


def test_overlay_duplicate_object_id(pkg):
    edit(pkg / "world" / "overlay.json", lambda d: d["objects"].append(dict(d["objects"][0])))
    assert errs(pkg)


def test_spec_unknown_place(pkg):
    edit(pkg / "tests" / "spec.json", lambda d: d["routine"][0].update(place="nowhere_land"))
    assert errs(pkg)


def test_spec_must_use_unknown_object(pkg):
    edit(pkg / "tests" / "spec.json", lambda d: d["smart_objects"].update(must_use=["ghost_obj"]))
    assert errs(pkg)


def test_spec_bad_format(pkg):
    edit(pkg / "tests" / "spec.json", lambda d: d.update(format="wrong/9"))
    assert errs(pkg)


def test_duplicate_across_packages(pkg, tmp_path):
    other = tmp_path / "other"
    shutil.copytree(SAMPLE, other)
    iss = validate_package(pkg, None, other_packages=[other])
    assert has_errors(iss)


def test_game_name_clash(pkg, tmp_path):
    game = tmp_path / "game"
    (game / "godot_slice" / "scripts").mkdir(parents=True)
    (game / "godot_slice" / "scripts" / "town_data.gd").write_text('const X = "Wick"\nvar npc_name = "Wick"\n', encoding="utf-8")
    iss = validate_package(pkg, game)
    assert isinstance(iss, list)   # smoke: never crashes on a minimal game tree
