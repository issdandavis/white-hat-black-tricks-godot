"""Resolve and check asset licenses.

Policy (Gamer Grok / house rules): only original work or CC0 may go into an export. Builtin
placeholder shapes are allowed and marked `placeholder`. Anything unknown or under another licence
fails validation.

Sources, searched in this order (later records don't override a more specific path already set, but
an explicit forbidden record always wins):
  * world.json `licenses.extra`  {asset_path: {license, source}}
  * Markdown tables and prose in files listed by `licenses.files` (default: LICENSES.md and every
    README.md under asset_root, including art-work/LICENSES.md and art-work/props/README.md)
Paths in those docs may be written as `art-work/props/cafe/foo.glb` even when asset_root is
art-work/; a leading asset-root folder name is stripped. Brace expansion (`{a,b}.glb`) and `*`
globs are understood.
"""
import glob
import os
import re

from . import checks as C
from .errors import BadInput

# kind -> allowed in an export
KIND_ALLOWED = {"original": True, "cc0": True, "placeholder": True, "forbidden": False, "other": False, "unknown": False}

KIND_RE = [
    # more specific first
    (re.compile(r"\bnot licensed\b|\ball rights reserved\b|\bproprietary\b|\breference only\b"), "forbidden"),
    (re.compile(r"\bcc0\b|creative commons zero|\bpublic domain\b"), "cc0"),
    (re.compile(r"ours?\s*\(project\)|\bour own work\b|\bour own\b|\boriginal work\b|\boriginal,?\s+built\b|"
                r"\boriginal\b|\bours\b"), "original"),
]

TICK = re.compile(r"`([^`]+)`")
BRACE = re.compile(r"\{([^{}]+)\}")
MD_ROW = re.compile(r"^\|(.+)\|$")


def classify_license(text):
    """Map a free-text license/source sentence to a kind."""
    if not text or not str(text).strip():
        return "unknown"
    t = str(text).lower()
    if "placeholder" in t:
        return "placeholder"
    for rx, kind in KIND_RE:
        if rx.search(t):
            return kind
    return "other"


def _brace_expand(s):
    m = BRACE.search(s)
    if not m:
        return [s]
    out = []
    for part in m.group(1).split(","):
        out.extend(_brace_expand(s[:m.start()] + part.strip() + s[m.end():]))
    return out


def _norm_doc_path(p, asset_root):
    """Turn a path as written in a license doc into an asset-root-relative path (or a glob)."""
    p = p.strip().strip("\"'").replace("\\", "/")
    if p.startswith("res://"):
        p = p[6:]
    # absolute paths under asset_root
    if asset_root and os.path.isabs(p):
        ar = os.path.abspath(asset_root).replace("\\", "/")
        if p.startswith(ar + "/") or p == ar:
            p = p[len(ar):].lstrip("/")
    p = p.lstrip("./")
    if p.startswith("/"):  # absolute, not under asset_root: keep as-is (won't match relative assets)
        return p
    # docs often prefix paths with the asset_root folder name ("art-work/props/...")
    if asset_root:
        base = os.path.basename(os.path.abspath(asset_root).rstrip("/"))
        if p == base or p.startswith(base + "/"):
            p = p[len(base):].lstrip("/")
    return p


def _patterns_from(cell, asset_root):
    raw = []
    ticks = TICK.findall(cell)
    if ticks:
        raw.extend(ticks)
    else:
        raw.extend(x.strip() for x in cell.split(",") if x.strip())
    out = []
    for r in raw:
        # drop trailing notes in the same tick ("cafe/*.glb")
        for exp in _brace_expand(r):
            p = _norm_doc_path(exp, asset_root)
            if p and not p.startswith("http") and ("/" in p or "." in p or p.endswith("/") or "*" in p):
                out.append(p)
    return out


def _parse_table_row(line, headers, asset_root):
    cols = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cols) != len(headers):
        return []
    if set(cols) <= set("-: "):
        return []
    row = dict(zip(headers, cols))
    lic = row.get("license") or row.get("licence") or ""
    src = row.get("source") or row.get("what it is") or ""
    files = row.get("file / folder") or row.get("file") or row.get("folder") or row.get("path") or list(row.values())[0]
    recs = []
    for p in _patterns_from(files, asset_root):
        recs.append({"pattern": p, "license": lic, "source": src, "kind": classify_license(lic),
                     "origin": "table"})
    return recs


def _headers(line):
    cols = [re.sub(r"\s+", " ", c.strip()).lower() for c in line.strip().strip("|").split("|")]
    return cols if any("license" in c or "licence" in c for c in cols) else None


_OWN = re.compile(r"our own work|our own (?:procedural |blender |painted |short |generated )?"
                  r"(?:models?|art|code|shader|files|meshes|portrait|work)|"
                  r"original(?:ly)?,?\s+built|are \*\*original\*\*|is \*\*original\*\*|"
                  r"released as \*\*cc0\*\*|\bcc0\b", re.I)
_FORBID = re.compile(r"not licensed for redistribution|reference only|never copy|never publish", re.I)


def _parse_prose(text, asset_root, origin="prose"):
    recs = []
    # bullet / paragraph chunks (blank-line or leading -)
    chunks = re.split(r"\n(?=- |\n)", text)
    for ch in chunks:
        paths = _patterns_from(ch, asset_root)
        # also "All files under `...`"
        for m in re.finditer(r"all files under\s+`([^`]+)`", ch, re.I):
            p = _norm_doc_path(m.group(1), asset_root)
            if p and p not in paths:
                paths.append(p if p.endswith("/") or "*" in p else p.rstrip("/") + "/")
        if not paths:
            continue
        if _FORBID.search(ch) and not _OWN.search(ch):
            kind, lic = "forbidden", ch.strip().split("\n")[0][:200]
        elif _OWN.search(ch):
            kind = "cc0" if re.search(r"\bcc0\b", ch, re.I) and "our own" not in ch.lower()[:80] else "original"
            # "CC0 base + ours" appears in tables more than prose; prose "our own" wins as original
            if re.search(r"\bcc0\b", ch, re.I) and re.search(r"our own|ours \(project\)", ch, re.I):
                kind = "cc0"  # CC0 base + original work still satisfies the policy
            lic = "Ours (project)" if kind == "original" else "CC0"
        else:
            continue
        for p in paths:
            recs.append({"pattern": p, "license": lic if kind != "original" else "Ours (project)",
                         "source": ch.strip().split("\n")[0][:200], "kind": kind, "origin": origin})
    return recs


def parse_markdown(text, asset_root="", source_name="LICENSES.md"):
    recs = []
    lines = text.splitlines()
    i, n = 0, len(lines)
    while i < n:
        hdr = _headers(lines[i]) if lines[i].lstrip().startswith("|") else None
        if hdr:
            i += 1
            if i < n and re.match(r"^\|[\s:|-]+\|$", lines[i].strip()):
                i += 1
            while i < n and lines[i].lstrip().startswith("|"):
                recs.extend(_parse_table_row(lines[i], hdr, asset_root))
                i += 1
            continue
        i += 1
    recs.extend(_parse_prose(text, asset_root, origin=source_name))
    return recs


def default_license_files(asset_root):
    if not asset_root or not os.path.isdir(asset_root):
        return []
    out = []
    for name in ("LICENSES.md", "LICENSE.md", "LICENSE", "props/README.md"):
        p = os.path.join(asset_root, name)
        if os.path.isfile(p):
            out.append(p)
    # any other README.md under asset_root (not vendor/backups)
    for p in glob.glob(os.path.join(asset_root, "**", "README.md"), recursive=True):
        rel = os.path.relpath(p, asset_root).replace(os.sep, "/")
        if rel in {os.path.relpath(x, asset_root).replace(os.sep, "/") for x in out}:
            continue
        if any(part.startswith(".") or part in {"vendor", "backups", "v1_before", "v2_before"}
               for part in rel.split("/")):
            continue
        out.append(p)
    return out


def _match(pattern, asset):
    pat = pattern.replace("\\", "/").rstrip("/")
    ast = asset.replace("\\", "/")
    if pat == ast:
        return 10000 + len(pat)
    # directory prefix: "props/" or "props" covers props/foo.glb
    if ast.startswith(pat + "/") or ast.startswith(pat.rstrip("*")):
        if "*" not in pat and not pat.endswith("/"):
            # "props/quiet" covers props/quiet/foo.glb
            if ast.startswith(pat + "/"):
                return 1000 + len(pat)
        elif "*" not in pat:
            return 1000 + len(pat)
    # glob
    import fnmatch
    if "*" in pat or "?" in pat:
        if fnmatch.fnmatch(ast, pat) or fnmatch.fnmatch(ast, pat.rstrip("/") + "/*"):
            # fewer wildcards / longer literal prefix scores higher
            lit = len(pat.split("*")[0])
            return 500 + lit
    return 0


class LicenseIndex:
    def __init__(self, recs, extra=None):
        self.recs = list(recs)
        for path, info in (extra or {}).items():
            lic = info.get("license", "") if isinstance(info, dict) else str(info)
            src = info.get("source", "") if isinstance(info, dict) else ""
            self.recs.append({"pattern": path.replace("\\", "/"), "license": lic, "source": src,
                              "kind": classify_license(lic), "origin": "world.json"})

    def lookup(self, asset):
        """Best matching record for an asset path, or a synthetic 'unknown' record."""
        best, score = None, 0
        # A forbidden match at equal or any score should be considered: we collect all matches
        # and if any forbidden matches, that wins; else the most specific allowed/other.
        matches = []
        for r in self.recs:
            s = _match(r["pattern"], asset)
            if s:
                matches.append((s, r))
        if not matches:
            return {"pattern": None, "license": None, "source": None, "kind": "unknown", "origin": None,
                    "allowed": False, "asset": asset}
        # If any matching record is not original/CC0 (e.g. mocap on a CC0 mesh), the asset is refused.
        disallowed = [m for m in matches if not KIND_ALLOWED.get(m[1]["kind"], False)]
        chosen = max(disallowed or matches, key=lambda m: m[0])[1]
        out = dict(chosen)
        out["allowed"] = bool(KIND_ALLOWED.get(out["kind"], False))
        out["asset"] = asset
        return out


def load_index(cfg, catalog=None):
    """Build a LicenseIndex from cfg.asset_root + world.json licenses block (+ an external catalog's props)."""
    block = (cfg.raw.get("licenses") or {}) if getattr(cfg, "raw", None) else {}
    asset_root = cfg.asset_root or ""
    files = block.get("files")
    if files is None:
        paths = default_license_files(asset_root)
    else:
        paths = []
        for f in files:
            p = f if os.path.isabs(f) else os.path.join(asset_root, f)
            if not os.path.isfile(p):
                raise BadInput(f"license file {p} not found")
            paths.append(p)
    recs = []
    for p in paths:
        try:
            text = open(p, encoding="utf-8").read()
        except OSError as e:
            raise BadInput(f"cannot read license file {p}: {e}")
        recs.extend(parse_markdown(text, asset_root, source_name=os.path.basename(p)))
    if catalog is not None:
        recs.extend(catalog.index_records(asset_root))
    return LicenseIndex(recs, extra=block.get("extra"))


def check_entities(cfg, snap, index=None, catalog=None):
    """Validation issues for every placed (non-builtin) asset's license."""
    index = index or load_index(cfg, catalog)
    issues, seen = [], {}
    for rid, r in snap["regions"].items():
        for e in r["state"]["entities"].values():
            asset = e["asset"]
            if asset.startswith("builtin:"):
                continue
            if asset not in seen:
                seen[asset] = index.lookup(asset)
            rec = seen[asset]
            if rec["allowed"]:
                continue
            if rec["kind"] == "unknown":
                msg = (f"entity {e['id']}: asset {asset} has unknown licensing (not listed as original or CC0 "
                       f"in LICENSES.md / props READMEs); only original or CC0 assets may be exported")
            else:
                msg = (f"entity {e['id']}: asset {asset} license {rec['license']!r} is not allowed "
                       f"(only original or CC0; this was classified as {rec['kind']})")
            issues.append(C.problem("asset_license", msg, e["id"], "error", rid))
    return issues


def record_for_export(asset, index):
    """Manifest row for one asset (builtin placeholders included)."""
    if asset.startswith("builtin:"):
        return {"path": asset, "license": "placeholder (generated primitive, not a shipped art asset)",
                "source": "world_build builtin kit", "kind": "placeholder", "allowed": True,
                "placeholder": True}
    rec = index.lookup(asset)
    return {"path": asset, "license": rec.get("license") or "unknown", "source": rec.get("source") or "",
            "kind": rec["kind"], "allowed": rec["allowed"], "placeholder": False}
