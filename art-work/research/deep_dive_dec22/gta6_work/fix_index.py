
from pathlib import Path
p=Path("07_bully_and_bully_2_leak.md"); s=p.read_text()
anchor="*Bully 2* was prototyped at Rockstar New England around 2008–2009 and cancelled as staff shifted to *Max Payne 3*, *Red Dead Redemption*, and *GTA V*."
assert anchor in s
if "Rechecked Dec 22" not in s:
    s=s.replace(anchor, anchor+" Rechecked Dec 22, 2026: still cancelled, with no announcement of a revival; coverage from June 2026 still describes it as cancelled and cites Dan Houser's September 2025 \"bandwidth\" explanation ([GTA Zone, Jun 22, 2026](https://gta-zone.com/news/why-bully-2-was-cancelled/)).",1)
p.write_text(s)

p=Path("INDEX.md"); s=p.read_text()
old=[l for l in s.splitlines() if l.startswith("| 04 |")][0]
new="| 04 | GTA IV, GTA V & GTA VI (released Nov 19, 2026) | `04_gta_iv_v_vi.md` | **93.3 min** (30.0m IV + 21.8m V + 41.5m VI retail PS5 gameplay; plus 30m of the linked Hollow VI video seen via storyboard frames) | `04a_gta_iv_sheet.jpg`, `04b_gta_v_sheet.jpg`, `04c_gta_vi_sheet.jpg` | Complete (corrected Dec 22: VI is out and covered from real gameplay) | Borrow micro-scale street furniture density, seamless live-character cutscenes, bottom-right phone UI, and Jason/Lucia-style companion pairs that stay together in free roam. |"
s=s.replace(old,new)
old=[l for l in s.splitlines() if l.startswith("| 01 |")][0]
s=s.replace(old, old.replace("| Complete |","| Complete (pre-release demos; Fable dated Feb 23, 2027) |"))
t_old="**Total gameplay footage examined:** **816.8 minutes (~13.6 hours)** across **27 labeled contact sheets**."
assert t_old in s
s=s.replace(t_old, "**Total gameplay footage examined:** **858.3 minutes (~14.3 hours)** across **28 labeled contact sheets** (includes 41.5 min of retail GTA VI gameplay; the 30 min of the linked Hollow GTA VI video was seen only through storyboard frames and is not counted).")
s=s.rstrip()+"""

## Status Recheck & Gaps (Dec 22, 2026)
- **GTA VI: corrected.** It launched worldwide Nov 19, 2026 on PS5 and Xbox Series X|S ([Rockstar Newswire](https://www.rockstargames.com/newswire/article/39akk424a9oo53/grand-theft-auto-vi-now-available)). Earlier text wrongly called it unreleased and used trailers. Now covered from 41.5 min of retail PS5 gameplay (`sheets/04c_gta_vi_sheet.jpg`). No PC version is announced as of Dec 22, 2026.
- **Issac's linked GTA VI video** (*GTA 6 OPEN WORLD GAMEPLAY..* by Hollow, https://youtu.be/AbMP2JHRinA): the video file could not be downloaded because YouTube returned its bot check to yt-dlp and there is no archive.org copy. 30 min of it (00:00–30:00) was examined through its low-resolution storyboard preview frames.
- **New Fable: unchanged, still not out.** Delayed to February 2027 and dated **Feb 23, 2027** ([Gematsu](https://www.gematsu.com/2026/06/fable-launches-february-23-2027); [Pure Xbox, Dec 11, 2026](https://www.purexbox.com/news/2026/12/four-xbox-published-games-have-been-announced-to-date-for-2027)). Group 01 footage is pre-release demo gameplay.
- **Project Zomboid Build 43: unchanged, still in development.** Latest official release is Build 42.23 on Dec 14, 2026 ([blog](https://projectzomboid.com/blog/news/2026/12/build-42-23-released/)).
- **Bully 2: unchanged, still cancelled.** No revival announced ([GTA Zone, Jun 22, 2026](https://gta-zone.com/news/why-bully-2-was-cancelled/)).
- **Remaining coverage gaps:** GTA V segment is 21.8 min (stream cap); Sims 2 machinima is 6.9 min.
"""
p.write_text(s+"\n")
