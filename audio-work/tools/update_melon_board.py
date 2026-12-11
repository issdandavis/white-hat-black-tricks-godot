"""Replace only the table row that starts with '| MELON DIABLO |' in docs/TEAM_BOARD.md.
Usage: python3 update_melon_board.py
Does not touch any other line.
"""
from pathlib import Path

BOARD = Path(__file__).resolve().parents[2] / "docs" / "TEAM_BOARD.md"
ROW = (
    "| MELON DIABLO | Music, sound effects, ambience, voice | `audio-work/` (staging) | "
    "Done (Dec 5, about 4:40 AM PT): the rest of the first-playable brief sounds — cardboard boxes, "
    "the Hearing (comedic thunderclap, toupee lift, radiator clank), hologram evidence cards, trivia dings, "
    "Gus's voyage sting, the soda offering, and Theo's Excalibur sofa. Preview: `audio-work/previews/brief_sfx_preview.mp3`. "
    "Also done: day and night walking-around themes that share one hook, people's voices (crowd beds, babble, 18 Kokoro spoken samples), "
    "the block jaunt, last-bus, laundromat and cafe beds, footsteps, doors, gestures, fight, lab, and couch sounds. "
    "Licenses in `audio-work/LICENSES.md` | "
    "Night-street sounds still to add under the crowd bed (gap 9); instrumental radio stations; things you can open or use (gap 7); "
    "baguette pickup. Playful redo of the computer music and \"caught\" sounds. |\n"
)

def main():
    text = BOARD.read_text()
    lines = text.splitlines(True)
    hits = [i for i, ln in enumerate(lines) if ln.startswith("| MELON DIABLO |")]
    if len(hits) != 1:
        raise SystemExit(f"expected exactly one '| MELON DIABLO |' row, found {len(hits)}")
    i = hits[0]
    if not ROW.endswith("\n"):
        raise SystemExit("row must end with a newline")
    # keep the original line-ending style if the file uses \n only (it does)
    lines[i] = ROW
    BOARD.write_text("".join(lines))
    print(f"updated {BOARD} line {i+1}")

if __name__ == "__main__":
    main()
