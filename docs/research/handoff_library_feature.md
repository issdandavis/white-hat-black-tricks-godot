# Handoff for Gamer Grok: in-game library and Reading Channel

From Peyton, Fri Dec 4, 2026 (America/Los_Angeles). No files under `godot_slice/` (or the other do-not-touch folders) were edited. This is design only, for the gameplay phase after the graphics work.

## What Issac asked for
A list of open, public-domain books in the library that a student can check out and read. The librarian actually fetches the text. It opens in a reading channel, one page at a time. After the student is well into the book, pages start deleting to save space.

## Where to read it
- Spec: `docs/research/library_open_books_spec.md`
- Starter shelf: `docs/research/library_catalog_starter.json` (96 titles; every Gutenberg ID was verified against the official catalog CSV from the PGLAF mirror, snapshot dated 8 Nov. 2026)

## The bits that affect the engine
- **Do not scrape www.gutenberg.org.** The site is for human browsers. Automated or bulk downloads have to go through an official mirror (PGLAF is the first pick), or use the bundled starter texts. Details and the other legal rules (US public domain vs. everywhere else, the Gutenberg trademark and header) are in the spec.
- **Recommended deletion rule:** once the reader is past halfway, pages already behind them fade from `user://library/<id>/`. Prefetch a few pages ahead. The bookmark survives. A reread means checking the book out again. The other reading of Issac's words (the unread half starts deleting) is written up as a rare "unstable imprint," not the default.
- **Storage is small.** Measured plain-text sizes: *Frankenstein* 0.43 MB, *Crime and Punishment* 1.15 MB, *The Count of Monte Cristo* 2.66 MB. The fade is flavor (ink going home, Hermes' ledger), not a real disk emergency.
- Godot 4 notes and a short `HTTPRequest` sketch are in section 4.6 of the spec. Please treat them as an outline, not drop-in code, and hook the reader into CampusOS / HarborNet when you get to gameplay.
- The checkout scene itself belongs at the public library in Old Mill Square. The book then appears in a Reading Channel app on the dorm PC, a Learning Commons terminal, or the phone.

When you are ready to build it, this is yours to put into `godot_slice/`. New Bot 1 can take the librarian lines from section 3.5 of the spec.
