# US 101 corridor follow-up: resume notes (Dec 11, 2026, 1:50 PM PST)

## Done
- OSM cache complete (all hwy_*, extra_*, spur_* in data/osm_us101/, LICENSE_OSM.md written). Do not re-fetch.
- profiles/olympic_101.json rebuilt from the full cache (provisional copy kept as profiles/olympic_101.provisional.json).
- Analysis stats: studio/design-research/us101_road_patterns/us101_stats.json.
- Charts/maps: /workspace/college-hacker-game/studio/design-research/us101_road_patterns/ (us101_corridor_map.png,
  us101_town_closeups.png, us101_side_road_spacing.png, us101_side_road_kinds.png, us101_town_patterns.png,
  seed7_before_after_roads.png, seed7_before_after_overview.png).
- Doc written: studio/design-research/US101_ROAD_PATTERNS_DEC11.md (ODbL attribution included).
- Seed-7 after render: examples/seed7_olympic_101 (PASS, digest 37f008900ac445f9, 33 branch roads); before = examples/seed7
  (default digest still 5251315184b4b407, verified).
- Offline fixture: tests/fixtures/osm_mini (2.5 MB; rebuild with python3 tests/make_osm_fixture.py).
- tests/test_corridor.py: 22 tests, all passed on the last full run of that file (before the final tolerance edit; the
  edited tolerance test passed alone). Earlier suites: 75 existing tests passed before these edits.
- README.md (region_sim) and handoff note.md updated, backups *.bak-2026-12-11-osm kept. Test count in README says 97 (75+22).
- Shared /workspace/shared-tools/README.md row edit: last command was aborted at spawn; check with
  `grep -c "corridor-profile olympic_101" /workspace/shared-tools/README.md` (1 = applied, 0 = redo; backup README.md.bak-2026-12-11-osm).

## Left
1. Run full region_sim tests: `cd /workspace/shared-tools/region_sim && python3 -m pytest -q -p no:cacheprovider` (expect 97 passed, ~2 min).
2. Run `/workspace/shared-tools/run_all_tests.sh` (NOT run yet).
3. Optional: brightened branch colours in render.py were applied after the first example render was made? (they were
   applied before it; no re-render needed). Godot demo does not draw branches[] and was not re-run.
4. If the shared README row is missing, redo it (see above).

## Known failing tests
None known. The only failure seen earlier (profile license field) was fixed by the rebuilt profile.
