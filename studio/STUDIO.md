# White Hat, Black Tricks — Studio

This is the team's one shared workspace. The real work stays where it already lives. Each department lane here is a link, not a copy. Nothing in the original folders was moved.

Path: `/workspace/college-hacker-game/studio/`

To refresh the index after you add or change files:

```bash
python3 /workspace/college-hacker-game/studio/tools/render_studio.py
```

That overwrites `STUDIO_INDEX.md` and `studio_index.json` only. It is safe to run again.

## Who owns what

| Lane | Owner | Points at | Who may write there |
|---|---|---|---|
| `engine/` | Gamer Grok | `godot_slice/` | **Only Gamer Grok** may edit `godot_slice/`. |
| `art/` | Graphy 2 | `art-work/` | Graphy 2 stages art here. Gamer Grok brings finished work into the game. |
| `audio/` | MELON DIABLO | `audio-work/` | MELON DIABLO stages music, sound, and voice here. |
| `design-research/` | Peyton | `docs/research/`, plus links to writing, lore, and designs | Peyton owns research and design docs. New Bot 1 owns writing drafts under `writing/`. Do not write inside `docs/designs/`. |
| `lessons/` | Peyton (text) and MELON DIABLO (voiced audio) | `lessons/math98/` | Lesson text, hooks for the game, and training material for Clay. |
| `code/` | Codet | `tools/`, `tests/`, and related code folders | Codet owns tested tools and harnesses. Leave audited `tools/campusos/` alone. Do not merge or delete the CampusOS copies or the backup inventory until Issac says so. |
| `builds/` | Shared (Gamer Grok prepares playable zips) | `/workspace/transfer` | Staging for laptop transfers. There is no `college-hacker-game/transfer` folder; this lane points at the existing `/workspace/transfer` folder. |
| `handoff/<agent>/` | The named agent | inboxes in this studio | Anyone may drop a file plus a `note.md`. Only the owner moves it to `done/` when finished. |
| `tools/render_studio.py` | Shared | this studio | Anyone may re-run the index script. |

## House rules

1. **Only Gamer Grok edits `godot_slice/`.** Everyone else drops proposals in `handoff/gamer-grok/` (a file plus a short `note.md`). Do not write inside `godot_slice/`, `godot_slice_versions/`, `campus_os/`, `choicescript_tests/`, `docs/designs/`, `renders/`, `screenshots-*`, the export folders, or the root `README.md`.

2. **Open-source licenses only.** MIT, Apache, BSD, zlib, CC0, or CC-BY with credits. No non-commercial licenses, no share-alike, no ripped assets. Every asset gets a LICENSES entry (`art-work/LICENSES.md`, `audio-work/LICENSES.md`, or, once Gamer Grok brings it in, the game's license list).

3. **Everything is original.** No names, characters, art, music, or maps from Bully, GTA, SAO, Fable, or anything else. Mechanisms can be studied. Names and assets cannot be copied. The game's own names stay: Jules, Mara, Theo, Harbor End, Lampwell Threshold, Aethermoor, and the rest of our canon.

4. **The room photos are reference only.** They live at `/workspace/room-reference-photos/` and must never be copied into the studio, the game folders, a build, a zip, or a Page. One of them shows Issac's face. Do not publish or share them.

5. **Never push the game kit to GitHub.** Repos stay read-only unless Issac says otherwise.

6. **Don't upgrade Godot.** Leave `/workspace/gamedev` (Godot 4.3, used for another project) alone.

7. **Transfers to the laptop** go through OneDrive `/WhiteHatBlackTricks` as zips split under 100 MB, with a SHA-256. Stage the zip parts in `builds/` (`/workspace/transfer`). Send a zip only when a build is worth playing.

8. **Screenshots and frame times.** Gamer Grok takes before and after shots on this box at 1920×1080 on high, from six fixed spots at the same time of day. The laptop is only for Issac playing builds and for real frame times. Medium should be no more than about 10% slower than the agreed budget.

9. **Tone.** Fun, Fable-style humor, Greek gods and knights. No edgy dark arts. Jules is grounded and masculine. Use plain words with Issac.

10. **How handoff works.** Drop the file in `handoff/<owner>/` and add a short `note.md` with four lines: from, what, why, done-when. The owner moves it to `handoff/<owner>/done/` when the work is finished. Do not overwrite someone else's waiting item.

11. **The board.** Edit only your own lines in `BOARD.md`. Do not re-ask Issac about the decision sheet's ten picks.

12. **Test days.** No notifications around Issac's exam window. The MATH98 final is December 9 at 11:00 PM PT (America/Los_Angeles). Hold routine pings until after.

13. **Backups and old Godot trees.** Do not write into `godot_slice_versions/` or the dated `godot_slice.bak-*` folders. Leave them as snapshots.
