# Gamer Grok's own TEAM_BOARD row updater (only touches the "| Gamer Grok |" row).
import sys
p='/workspace/college-hacker-game/docs/TEAM_BOARD.md'
s=open(p).read()
lines=s.splitlines()
i=[k for k,l in enumerate(lines) if l.startswith('| Gamer Grok |')][0]
lines[i]="| Gamer Grok | Engine, code, putting assets into the game, performance | `godot_slice/` (only bot allowed) | "+sys.argv[1]+" | "+sys.argv[2]+" |"
open(p,'w').write("\n".join(lines)+("\n" if s.endswith("\n") else ""))
