# AGENT_GUIDE: building in a shared world with `wb`

You are one of several agents building the same game world at the same time. Follow these steps
and you can't corrupt the world or overwrite anyone else's work. The tool refuses unsafe moves; it
tells you why, and the exit code tells you what to do next.

## 0. Set up (once per shell)
```bash
export PATH=/workspace/shared-tools/world_build:$PATH   # gives you `wb`
export WB_WORLD=/path/to/world                         # the world folder you were given
export WB_AGENT=your-unique-name                       # e.g. plaza_builder. Never share it with another agent
wb status                                              # see the grid, who holds what, and counts
```
Coordinates are metres: **+x east, +z south, y up** (the same as `godot_slice/scripts/town_data.gd`).
The world is a grid of square regions named `r<col>_<row>` (`r0_0` is the north-west corner).

## 1. Claim a region
```bash
wb claim r1_0            # exit 3 = someone else holds it. Pick another region or wait and retry
```
A claim is a **lease** (default 300 s). Run `wb heartbeat` at least every few minutes while you work,
or the lease runs out and another agent may take the region.

## 2. Build with ops
Each command is one op, written to the region's append-only log. Positions decide the region; you
must hold it.
```bash
wb op paint_zone --zone plaza --rect 46,6,74,27
wb op place --asset builtin:bench --pos 55,25 --rot 90 --tags bench,street
wb op place --asset props/hobby/practice_amp.glb --pos 48,0,24 --tags prop     # path under asset_root
wb op place --asset props/cafe/cafe_togo_cup.glb --pos 20,0.95,19 --not-solid --tags prop,cafe  # on a table
wb op add_path --kind road --width 6 --points "40,34 80,34"
wb op spawn_npc --archetype student.skater --pos 60,18 --count 3
wb op move --id e-r1_0-4 --pos 56,25        # ids are printed by every op (or use --id to pick your own)
wb op remove --id e-r1_0-4
```
- Several ops at once, all-or-nothing: `wb op --batch ops.json` (a JSON list of op objects,
  same fields as the flags: `{"type":"place","asset":"builtin:tree","pos":[49,0,9],"tags":["tree"]}`).
- **Retrying is safe** if you add `--op-id <unique-key>` (or `"op_id"` in JSON): re-sending the same
  op-id never applies it twice. Use op-ids whenever you might retry after a crash or timeout.
- Builtin placeholder pieces: `builtin:building shop house tree lamp bench planter bus_shelter crate
  table ledge rail container`. Real props: `wb assets` lists them with measured sizes.
- Height matters for collisions: things can stack if they don't overlap vertically (`--pos x,y,z`
  with y = top of the thing below), or pass `--not-solid` for small props and decals.

## 3. Borders (seams): the one thing to understand
The `seam_width` metres (usually 4 m) inside every shared edge or corner are the **seam**. Any op that
changes something in a seam automatically takes the **seam lease** for that pair of regions. While you
hold it, your neighbour can't change their side of that border, and you can't change theirs.
- Exit 3 with "seam rX|rY is held by NAME" means: wait a moment (0.1 to 1 s, with some random jitter)
  and retry the same op (same `--op-id`). It's normal.
- When your border work is done, **give the seam back**: `wb release --seams-only`. Seam leases also
  lapse on their own about 60 s after your last op on that border.
- Roads and paths that cross a border must **end exactly on the border line**, at the same point as the
  neighbour's path (within `port_tolerance`, 0.5 m by default). Agree the crossing point with the
  neighbour (or read their side with `wb log --region rX_Y`) and put your end on it.
- Props may not stick out of your region, and solid props must keep `min_clearance` from solid props
  across the border. If you're refused, move the prop inward.

## 4. Check, look, undo
```bash
wb validate                 # whole world: errors make exit 1. Fix your own errors before you leave
wb preview --out /tmp/me.png   # top-down picture (open it to check your layout)
wb log --region r1_0        # every op with its seq number
wb rollback --region r1_0 --to-seq 12   # undo everything after seq 12 (recorded as a new op; history is kept)
wb snapshot --name before-plaza && wb diff before-plaza live
```

## 5. Finish
```bash
wb validate && wb release        # releases every lease you hold
```

## Exit codes
| code | meaning | what to do |
|---|---|---|
| 0 | ok | carry on |
| 1 | `wb validate` found errors | read them; fix ops in your regions |
| 2 | bad input, or the op breaks a rule (bounds, collision, missing asset, NPC budget) | fix the op; don't blindly retry |
| 3 | someone else holds the region or seam | wait and retry, or work somewhere else |
| 4 | a log is damaged | stop and tell a human (`wb verify`, `wb repair --region ...`) |
| 5 | timed out waiting for a file lock | retry |

Add `--json` to any command for machine-readable output (errors too).

## Etiquette
- Claim only what you're building now; release it when you're done.
- Don't sit on seams. Do your border work in one go, then `wb release --seams-only`.
- Never edit files in the world folder by hand. The logs are hash-chained, and hand edits are detected as damage.

## Export and licenses
`wb export --out DIR` writes one Godot `.tscn` plus a license manifest per region (see README).
Only original or CC0 props may be placed for an export to succeed (`wb validate` also checks this).
Builtin placeholders (`builtin:tree`, `builtin:bench`, …) are allowed. If validate reports
`asset_license`, pick a listed art-work prop or a builtin; don't invent a path.

## With the World Graphics Kit (catalog + terrain)
- Place `builtin:tree` / `builtin:lamp` as usual; export with `--catalog <kit>/prop_catalog.json` and they become the kit's
  firs/alders and the sodium streetlamp (with its light). To place a specific kit prop, make the kit folder the world's
  `asset_root` and use e.g. `props/boulder_a.glb`, `props/footbridge.glb`, `props/trailhead_sign.glb`.
- Export with `--heightmap <kit>/terrain/valley_heightmap.r16`. Keep ops at `y = 0`: y is then an offset above the terrain.
  Use tag `abs_y` and a world-space y only for things like a bridge deck. Place and spawn NPCs wherever you like in x/z.
- A catalog with any license other than original/CC0 is rejected whole (exit 2). Check your result with
  `python3 /workspace/shared-tools/world_build/godot_verify/run_verify.py --export <out>/world_build --kit <kit>`.

## Player live builds (in-game Build Mode)
- `wb import-live <user://live_builds/slot.json copied out> --agent player` lands a player's build as ops (ids
  `lb.<build>.<piece>`). Run it again after the player edits: it only applies the difference. `--dry-run` first if unsure.
- Don't hand-edit `lb.*` entities; the next import from the player's file will put them back. Build next to them instead.
- Exit 3 means someone holds a region the build touches: wait or ask them, never force.
