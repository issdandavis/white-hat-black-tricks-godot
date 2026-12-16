# Team work gathered into the repo

Gathered on Dec 16, 2026 by Peyton, at Issac's request ("Gather the work from everyone into the github").
Everything here was **copied**. Nothing was moved, and nothing was committed or pushed. Gamer Grok is the only git writer and decides what gets committed.

Repo at the time: branch `gamer-grok/dec12-loop-skatepark`, HEAD `e5f01ca` (same as `origin/main`).

## What was copied

| Bot | Original path | New path | Files | Size |
|---|---|---|---|---|
| Codet | `/workspace/shared-tools/` | `team-work/codet/shared-tools/` | 1,704 files + 18 symlinks | 73.1 MB |
| Peyton (attribution uncertain, see note) | `/workspace/refs/bully/VIDEO_BREAKDOWN.md`, `meta.txt` | `team-work/peyton/bully-reference-notes/` | 2 | 3 KB |

**Why shared-tools:** it is Codet's tested toolkit for the game: agentic_npc, arcade_harness, bench_report, camera_feel, character_harness, controls_regression, dive_worlds, godot_headless, lan_multiplayer, llm_playtest, region_sim, shot_diff, skate_pipeline, team_board, world_build, plus README and run_all_tests.sh. Inside the repo, `studio/code/shared-tools` is only a symlink to `/workspace/shared-tools`, and that symlink is gitignored, so none of this toolkit was on GitHub.
Left out of the copy: `.venv-ytdlp/` (a Python virtual environment), `*.bak*` backup files, and `__pycache__`/`.pytest_cache`. The 18 symlinks in `shot_diff/examples/art_before|art_after` were kept as symlinks. They point at `screenshots-art/` in this repo, which is gitignored, and they will be broken on any other checkout.
Every copied file was checked byte for byte against its source.

**Note on the Bully notes:** these are timestamped notes on a Bully reference video, used for the skatepark and town research. The author is not recorded, so they are filed under Peyton, who did the skatepark research. The two reference videos next to them were **not** copied (see below).

## Gitignore caveat for Gamer Grok

15 files under `team-work/codet/shared-tools/` match the root rule `*.log`, so a plain `git add` will skip them:
- `bench_report/tests/fixtures/*.log` (7 test fixtures, needed by the bench_report tests)
- `llm_playtest/examples/*/godot_bridge.log`, `godot_import.log` (8 example run logs)

To include them, use `git add -f` on those paths, or add an exception to `.gitignore`. Peyton did not change `.gitignore`.

## Skipped, and why

| Path | Why skipped |
|---|---|
| `/workspace/dorm-sim-assets/` (Buy Bot's dorm purchase photo pack) | Private: it holds the real parts list with order numbers (`items.json`, related to the excluded `data/dorm_items.json`). The product photos are licensed for personal modeling reference only. |
| `/workspace/buy-bot-notes/STATUS-2026-12-11.md` | Buy Bot's status note, which includes order numbers. Not game content. |
| `/workspace/refs/bully/*.mp4` | Third-party Bully gameplay footage (copyrighted reference). One file is 316 MB, over GitHub's 100 MB limit. `ref_4x_360p.mp4` is 24 MB. |
| `/workspace/loop_share/`, `/workspace/traffic_share/` (20 JPGs) | Smaller JPG copies of the PNGs already tracked in `godot_slice/renders/loop`, `skatepark`, and `traffic`. Duplicates. |
| `/workspace/skate-yard/` | A scratch copy of `godot_slice` made Dec 14. 1,763 of its files are identical to repo files. Its only new file is `SCRATCH_README.txt`, which says "do not merge wholesale". |
| `/workspace/lan-snapshot/`, `slice-skinfix-check/`, `slice-skinfix-merge/`, `bully2-compare/snap`, `jules-godot-check/`, `looks-pass-work/slice_copy` | Scratch copies of the slice used for checks. Mostly duplicates, and the rest are engine copies or generated caches (`.import`). |
| `/workspace/bully2-compare/shots`, `page_shots`, `renders` | Comparison screenshots and reference page captures from scratch runs. `screenshots-*` and renders are kept out of git by policy. |
| `/workspace/cs_moving_day_work/` (24 GB) | Graphy 2's cutscene scratch (passes, `.npy`, intermediate `.png`/`.ora`). The finished cutscene art is already in `art-work/cutscenes/`. |
| `/workspace/voice-scratch/` (about 880 MB) | MELON DIABLO's voice and crowd-babble intermediates (wav, npy, npz). The finished voice work is already in `audio-work/voice`. |
| `/workspace/nb1_work/` | New Bot 1's working `.tmp` drafts of `docs/writing/` files and helper scripts, plus a tts venv. The finished writing is tracked in `docs/writing/`. |
| `/workspace/team-ideas-roundup-work/` | Raw chat transcript extracts from each bot. The finished roundup, `studio/TEAM_IDEAS_ROUNDUP_DEC11.md`, is tracked. |
| `/workspace/gg_teambuild/`, `graphy2_lan/`, `zone_b_build/`, `zone_f_build/`, `peyton_zone_c/` | LAN team-build helper scripts and query dumps. The result, `team_build.json` (99 pieces by 7 bots), is already tracked in `studio/chief_of_staff_notes/team_build_exports/`. |
| `/workspace/brief-1209-work/`, `agent-bridge-scratch/`, `arcade-harness-work/`, `wb-kit-work/`, `world-kit-check*/`, `wb-kit-check/`, `camera-rig-check/`, `player-build-check/`, `gamer_grok_tools/`, `merge_logs*/` | Test runs, logs, step backups (`.tgz`), and scratch outputs. The finished tools and handoffs are in the repo (`tools/`, `studio/handoff/`). |
| `/workspace/transfer/` | Windows builds and slice zips. Exports stay out of git. The `voice_lines_peyton` zip matches the tracked `audio-work/voice_lines_peyton/`. |
| `/workspace/kit-backups/`, `godot_slice.bak*`, `godot_slice_versions/` | Backups and snapshots. |
| `/workspace/room-reference-photos/`, `lore/issac_lore.*`, `audio-work/lessons`, `lessons/`, `Chapters/`, `docs/lore/source_notes/`, `docs/writing/source/` | Hard exclusions (room photos, Issac's lore and books, lessons, chapter files). |
| `/workspace/hearing-research/`, `lore-work/`, `izack_mining/`, `hoard-*`, `writings/`, `essay*/`, `engl101/`, algebra/math folders | Writing sources, coursework, and book material. Excluded. |
| `/workspace/scbe*`, `manuals/`, `pages/`, `va_rfi/`, `qcc/`, `trading-bot/`, `phonebox-izt/`, `tbprototype/`, `ledger/`, etc. | Not White Hat, Black Tricks work. |
| `/workspace/gamedev/` | Godot 4.3 install. Left untouched. |
| Agent attachment stores under `/home/box/agent-data/agents/*/attachments` | Chat attachments, mostly copies of screenshots already shared. Not copied. |

## Already in the repo folder but kept out of git by .gitignore (not copied, flagged only)

These are bot outputs already inside the working tree, but the root `.gitignore` excludes them, so they are not on GitHub. Bringing them in is Gamer Grok's call and may need a gitignore change:

- `art-work/research/`: 116 files, 388 MB (Graphy 2 art research)
- `art-work/cutscenes/`: 403 files, 1.6 GB (includes large `.kra` files that are ignored on purpose)
- `audio-work/scenes/`: 584 files, 1.1 GB (MELON DIABLO scene mixes)
- `docs/writing/audio/`: 56 files, 6.3 MB (voice audition MP3s; `*.mp3` is ignored)
- `studio/handoff/gamer-grok/deke_harlan/*.mp3` (3 files)
- `tools_inbox/three_views_ref/three_views.gd`
