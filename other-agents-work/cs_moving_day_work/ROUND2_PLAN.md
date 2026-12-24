# Round 2 plan (Dec 5, 12:55 PM PT) — progress log; tick as done
Krita: /workspace/gamedev/bin/krita (6.0.5, extracted AppImage) works headless via `xvfb-run -a krita --export --export-filename out.png in.ora`. [ok]
- [x] md_krita.py (Krita composite matches PIL within 0.6/255; .kra export ok)
- [x] set fixes (landing seam, back row, default Cube removed, place() yaw bug fixed)
- [ ] p6 redo: bigger faces
- [ ] shots p2 p3a p3b p4 p5 p7 ; paint ; strip 8 panels
- [ ] last_bus_stop beat: bg (night), A wide stop Mara+Jules, B bus pulls in, C rider counter insert, D through window quiet hold
- [ ] NOTES updates, LICENSES, TEAM_BOARD row
- 13:15 PT: dev shots approved (p2,p3a,p3b,p4,p5,p6 wide re-render + p6m/p6j face insets, p7, lb_bg, lb1-4). Final batch running: round2_renders.sh (resumable; skips shots with .r2done). Log round2.log.
- p6 plan changed: faces-in-panel = two real-size face insets (p6m Mara shouting, p6j Jules straining) cut into the panel (storyboard: "two or three quick images cut as one panel with insets"); the chibi/toad stay as the one comedy insert.
- Next: md_strip8.py (8-panel strip + 1920 lettered), md_strip_lb.py (last-bus), paint + krita each shot, NOTES.
- 13:42 PT moving_day strip/p6 checked OK (strip 800x6088). Remaining: last_bus_stop (lb4 render+finish, md_strip_lb.py, raw/, LICENSES done, TEAM_BOARD final)
