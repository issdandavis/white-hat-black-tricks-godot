import json
import struct
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import godot_asset_lint as gal  # noqa: E402

CLI = HERE / "godot_asset_lint.py"


def png(path: Path, size, color=(120, 80, 40), noise=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", size, color)
    if noise:
        px = im.load()
        for y in range(size[1]):
            for x in range(size[0]):
                px[x, y] = ((x * 37 + y * 11) % 256, (x * 7) % 256, (y * 13) % 256)
    im.save(path)


def imp(path: Path, mode=2, mips="true", normal=0, importer="texture"):
    path.with_name(path.name + ".import").write_text(
        '[remap]\n\nimporter="%s"\n\n[params]\n\ncompress/mode=%d\nmipmaps/generate=%s\ncompress/normal_map=%d\n'
        % (importer, mode, mips, normal))


def glb(path: Path, images=(), lods="true"):
    bin_ = b""
    views = []
    ims = []
    for name, data in images:
        views.append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data)})
        ims.append({"name": name, "bufferView": len(views) - 1, "mimeType": "image/png"})
        bin_ += data + b"\x00" * ((4 - len(data) % 4) % 4)
    j = {"asset": {"version": "2.0"}, "bufferViews": views, "images": ims,
         "accessors": [{"count": 3000}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 0}]}]}
    js = json.dumps(j).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    body = struct.pack("<I4s", len(js), b"JSON") + js
    if bin_:
        body += struct.pack("<I4s", len(bin_), b"BIN\x00") + bin_
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"glTF" + struct.pack("<II", 2, 12 + len(body)) + body)
    path.with_name(path.name + ".import").write_text(
        '[remap]\nimporter="scene"\n\n[params]\nmeshes/generate_lods=%s\n' % lods)


@pytest.fixture
def proj(tmp_path):
    p = tmp_path / "proj"
    p.mkdir()
    (p / "project.godot").write_text('config_version=5\n[application]\nrun/main_scene="res://main.tscn"\n')
    (p / "CREDITS.txt").write_text("assets/ok/\n")
    png(p / "assets/ok/good.png", (64, 64))
    imp(p / "assets/ok/good.png")
    (p / "main.tscn").write_text('[gd_scene]\n[ext_resource type="Texture2D" path="res://assets/ok/good.png" id="1"]\n')
    return p


def run(*args):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], capture_output=True, text=True)


def checks(rep):
    return {(f["check"], f["path"]) for f in rep["findings"]}


def test_clean_project_exit_0(proj, tmp_path):
    r = run(proj, "--out", tmp_path / "o", "--quiet")
    assert r.returncode == 0, r.stderr
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rep["summary"]["errors"] == 0
    assert (tmp_path / "o" / "report.md").read_text().startswith("# godot_asset_lint report")


def test_texture_checks(proj):
    png(proj / "assets/ok/npot.png", (100, 70))
    imp(proj / "assets/ok/npot.png")
    png(proj / "assets/ok/big.png", (4096, 64))
    imp(proj / "assets/ok/big.png", mode=0, mips="false")
    png(proj / "assets/ok/wall_normal.png", (32, 32))
    imp(proj / "assets/ok/wall_normal.png", normal=0)
    rep = gal.lint_project(proj, gal.load_config(None))
    c = checks(rep)
    assert ("texture_npot", "assets/ok/npot.png") in c
    assert ("texture_oversized", "assets/ok/big.png") in c
    assert ("texture_not_vram_compressed", "assets/ok/big.png") in c
    assert ("texture_no_mipmaps", "assets/ok/big.png") in c
    assert ("normal_map_flag", "assets/ok/wall_normal.png") in c
    assert not any(p == "assets/ok/good.png" for _, p in c)


def test_2d_and_nongame_exempt(proj):
    png(proj / "assets/ui/icon_npot.png", (30, 20))
    imp(proj / "assets/ui/icon_npot.png", mode=0, mips="false")
    png(proj / "renders/shot.png", (1070, 1150))
    rep = gal.lint_project(proj, gal.load_config(None))
    assert not any(f["path"].startswith(("assets/ui", "renders")) and f["severity"] != "info"
                   and not f["check"].startswith("license") for f in rep["findings"])


def test_giant_file(proj):
    png(proj / "assets/ok/huge.png", (1024, 1024), noise=True)
    imp(proj / "assets/ok/huge.png")
    cfg = gal.load_config(None)
    cfg["giant_file_mb"] = 0.02
    rep = gal.lint_project(proj, cfg)
    assert ("giant_file", "assets/ok/huge.png") in checks(rep)


def test_orphan_import_and_missing_import(proj):
    (proj / "assets/ok/gone.png.import").write_text("[remap]\n")
    png(proj / "assets/ok/noimp.png", (16, 16))
    rep = gal.lint_project(proj, gal.load_config(None))
    c = checks(rep)
    assert ("orphan_import", "assets/ok/gone.png.import") in c
    assert ("missing_import", "assets/ok/noimp.png") in c


def test_missing_reference_error_and_exit_1(proj, tmp_path):
    (proj / "main.gd").write_text('extends Node\nvar t = load("res://assets/ok/deleted.png")\n')
    r = run(proj, "--out", tmp_path / "o", "--quiet")
    assert r.returncode == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    f = [f for f in rep["findings"] if f["check"] == "missing_reference"]
    assert f and f[0]["path"] == "res://assets/ok/deleted.png" and f[0]["referenced_by"] == ["main.gd"]


def test_dynamic_comment_optional_refs_not_errors(proj):
    (proj / "main.gd").write_text(
        'extends Node\n'
        '## doc: res://docs/only_in_comment.png\n'
        'var a = load("res://assets/ok/%s.png" % name)  # res://nope/comment.png\n'
        'var b = load("res://assets/ok/" + name + ".png")\n'
        'const M := "res://assets/ok/opt.json"\n'
        'func f():\n\tif not FileAccess.file_exists(M):\n\t\treturn\n'
        'func g():\n\tamb.play_take("res://assets/ok/good", 3)\n')
    (proj / "x.example.json").write_text('{"clip": "res://assets/ok/example_missing.res"}')
    rep = gal.lint_project(proj, gal.load_config(None))
    assert rep["summary"]["errors"] == 0, [f for f in rep["findings"] if f["severity"] == "error"]
    c = checks(rep)
    assert ("missing_reference_optional", "res://assets/ok/opt.json") in c
    assert ("missing_reference_example", "res://assets/ok/example_missing.res") in c


def test_duplicates(proj):
    png(proj / "assets/ok/big_a.png", (256, 256), noise=True)
    png(proj / "assets/ok/big_b.png", (256, 256), noise=True)
    rep = gal.lint_project(proj, gal.load_config(None))
    d = [f for f in rep["findings"] if f["check"] == "duplicate_file"]
    assert d and set(d[0]["copies"]) == {"assets/ok/big_a.png", "assets/ok/big_b.png"}


def test_glb_summary_embedded_duplicate_and_lods(proj):
    data = (proj / "assets/ok/good.png").read_bytes()
    glb(proj / "assets/ok/hero.glb", images=[("good", data)], lods="false")
    rep = gal.lint_project(proj, gal.load_config(None))
    m = [m for m in rep["stats"]["models"] if m["path"] == "assets/ok/hero.glb"][0]
    assert m["triangles"] == 1000 and m["embedded_images"] == 1
    assert m["embedded_images_with_identical_sibling_png"] == 1
    assert ("lods_disabled", "assets/ok/hero.glb") in checks(rep)


def test_license_coverage(proj):
    png(proj / "assets/new/thing.png", (8, 8), color=(1, 2, 3))
    imp(proj / "assets/new/thing.png")
    rep = gal.lint_project(proj, gal.load_config(None))
    assert ("license_unlogged", "assets/new/") in checks(rep)
    (proj / "CREDITS.txt").write_text("assets/ok/\nassets/new/thing.png by us\n")
    rep = gal.lint_project(proj, gal.load_config(None))
    assert ("license_unlogged", "assets/new/") not in checks(rep)


def test_no_license_log_is_error(proj):
    (proj / "CREDITS.txt").unlink()
    rep = gal.lint_project(proj, gal.load_config(None))
    assert any(f["check"] == "license_log_missing" for f in rep["findings"])


def test_junk_logs_and_bak_kept(proj):
    (proj / "logs").mkdir()
    (proj / "logs/run.log").write_text("x")
    (proj / "assets/ok/tmp.tmp").write_text("x")
    (proj / "main.gd.bak-2026").write_text("x")
    rep = gal.lint_project(proj, gal.load_config(None))
    c = checks(rep)
    assert ("junk_file", "assets/ok/tmp.tmp") in c
    assert any(ch == "log_files" for ch, _ in c)
    assert not any("bak" in p for _, p in c)
    assert rep["stats"]["backup_files_kept"] == 1


def test_stale_import_cache(proj):
    d = proj / ".godot/imported"
    d.mkdir(parents=True)
    (proj / "assets/ok/good.png.import").write_text(
        '[remap]\npath.bptc="res://.godot/imported/good.png-aaaa.bptc.ctex"\n'
        'path.astc="res://.godot/imported/good.png-aaaa.astc.ctex"\ncompress/mode=2\nmipmaps/generate=true\n')
    for n in ["good.png-aaaa.bptc.ctex", "good.png-aaaa.astc.ctex", "good.png-aaaa.ctex", "good.png-bbbb.ctex"]:
        (d / n).write_bytes(b"x" * 10)
    rep = gal.lint_project(proj, gal.load_config(None))
    ic = rep["stats"]["import_cache"]
    assert ic["stale_old_versions"] == 1
    assert ic["unreferenced_current_variants"] == 1


def test_possibly_unused(proj):
    png(proj / "assets/ok/lonely.png", (8, 8), color=(9, 9, 9))
    imp(proj / "assets/ok/lonely.png")
    rep = gal.lint_project(proj, gal.load_config(None))
    assert ("possibly_unused", "assets/ok/lonely.png") in checks(rep)
    assert ("possibly_unused", "assets/ok/good.png") not in checks(rep)


def test_deterministic(proj, tmp_path):
    png(proj / "assets/ok/npot.png", (100, 70))
    run(proj, "--out", tmp_path / "a", "--quiet", "--fail-on", "never")
    run(proj, "--out", tmp_path / "b", "--quiet", "--fail-on", "never")
    assert (tmp_path / "a" / "report.json").read_bytes() == (tmp_path / "b" / "report.json").read_bytes()
    assert (tmp_path / "a" / "report.md").read_bytes() == (tmp_path / "b" / "report.md").read_bytes()


def test_read_only(proj, tmp_path):
    before = sorted((p.relative_to(proj).as_posix(), p.stat().st_mtime_ns) for p in proj.rglob("*"))
    run(proj, "--out", tmp_path / "o", "--quiet")
    after = sorted((p.relative_to(proj).as_posix(), p.stat().st_mtime_ns) for p in proj.rglob("*"))
    assert before == after


def test_fail_on_levels(proj):
    png(proj / "assets/ok/npot.png", (100, 70))
    imp(proj / "assets/ok/npot.png")
    assert run(proj, "--quiet").returncode == 0
    assert run(proj, "--quiet", "--fail-on", "warn").returncode == 1
    assert run(proj, "--quiet", "--fail-on", "never").returncode == 0


def test_bad_input_exit_2(tmp_path, proj):
    assert run(tmp_path / "missing").returncode == 2
    assert run(tmp_path).returncode == 2
    cfg = tmp_path / "c.json"
    cfg.write_text('{"nope": 1}')
    assert run(proj, "--config", cfg).returncode == 2
    cfg.write_text('{bad')
    assert run(proj, "--config", cfg).returncode == 2
    assert run().returncode == 2


def test_config_override(proj, tmp_path):
    png(proj / "assets/ok/npot.png", (100, 70))
    imp(proj / "assets/ok/npot.png")
    cfg = tmp_path / "c.json"
    cfg.write_text('{"two_d_globs": ["assets/ok/npot.png"]}')
    run(proj, "--config", cfg, "--json-out", tmp_path / "r.json", "--quiet")
    rep = json.loads((tmp_path / "r.json").read_text())
    assert ("texture_npot", "assets/ok/npot.png") not in checks(rep)
