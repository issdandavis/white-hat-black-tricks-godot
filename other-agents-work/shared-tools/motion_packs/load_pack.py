#!/usr/bin/env python3
"""CLI to build, list, inspect, verify, and 'jack in' Matrix-style motion skill packs (MIT, original)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Support running directly as: python3 load_pack.py ...
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from motion_packs.pack_loader import (
    build_all_packs,
    jack_in,
    load_all_packs,
    load_pack,
    verify_pack,
)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Matrix-style Motion-Capture Skill Pack CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("build", help="Rebuild all skill packs from raw BVH files")
    sub.add_parser("list", help="List available skill packs and clip counts")
    sub.add_parser("verify", help="Verify all skill packs (schema, 20-DOF bounds, licenses)")

    sp_insp = sub.add_parser("inspect", help="Inspect one skill pack in detail")
    sp_insp.add_argument("pack", help="Pack name (locomotion, combat_ufc, tactical_fps, vr_interact)")

    sp_jack = sub.add_parser("jack-in", help="Jack in one or more skill packs ('I know kung fu')")
    sp_jack.add_argument("packs", nargs="+", help="Pack names or 'all'")

    args = ap.parse_args(argv)

    if args.cmd == "build":
        written = build_all_packs()
        for name, path in written.items():
            p = load_pack(name)
            print(f"Built pack '{name}': {p.num_clips} clips -> {path}")
        return 0

    if args.cmd == "list":
        bank = load_all_packs()
        for name, p in bank.packs.items():
            print(f"- {name:14s} | {p.num_clips} clips | {p.description}")
        return 0

    if args.cmd == "verify":
        bank = load_all_packs()
        total_errs = 0
        for name, p in bank.packs.items():
            errs = verify_pack(p)
            status = "OK" if not errs else f"FAIL ({len(errs)})"
            print(f"[{status}] {name}: {p.num_clips} clips | license: {p.license}")
            for e in errs:
                print(f"   ERR: {e}")
            total_errs += len(errs)
        return 0 if total_errs == 0 else 1

    if args.cmd == "inspect":
        p = load_pack(args.pack)
        print(f"Pack: {p.pack_name} (v{p.version})")
        print(f"Description: {p.description}")
        print(f"License: {p.license}")
        print(f"Attribution: {p.attribution}")
        print(f"Clips ({p.num_clips}):")
        for c in p.clips:
            print(
                f"  - {c.clip_id:8s} | {c.duration_s:4.2f}s @ {c.fps:.0f}Hz ({c.q.shape[0]}f) | "
                f"v={c.features['mean_horiz_speed']:.2f}m/s y={c.features['root_y_mean']:.2f}m | {c.description}"
            )
        return 0

    if args.cmd == "jack-in":
        bank = jack_in(args.packs)
        print(f"JACKED IN: {', '.join(bank.pack_names)} ({len(bank.all_clips)} total retargeted 20-DOF clips ready)")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
