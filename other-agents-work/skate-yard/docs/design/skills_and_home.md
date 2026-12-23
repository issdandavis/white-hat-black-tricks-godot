# Settling in at Harbor State

The opening is about making Jules’s room feel like home and getting to know the people who will come back there. The first tenth is a pacing target. The slice lets players linger or head to class without a completion quota. The later shared campus gym stays separate.

## Try it in the game

1. Start a new game and make the couch choice. On the first morning, put away two things. Look for a harbor postcard by the bedroom door. Finish the remaining boxes at your own pace to add a plant.
2. Talk to Theo on the landing. He’s home before 09:00, from 16:00 to 19:00 and after 21:30. Once there’s a cream soda on the kitchen table, walk up to the table and invite him in. The clock waits for you during the first morning.
3. Settle the latte bet at Mara’s counter. Her cup appears at home. Catch her break between 17:30 and 18:00 and invite her for coffee if she’s on speaking terms with you. Each guest can visit once per game day. Interact to say goodbye or stay until their next shift.
4. On day two, returning Wren’s ID leaves a signed note by the door. Other choices keep that invitation private.
5. Open **Pause** with **Esc**, **Start** or the touch **Menu** button. Today shows needs and the current goal. Home tracks keepsakes and friends. School shows the latest marked paper for each class. Records holds personal bests, reputation and last night’s recap. Notices keeps the latest 24 messages. Use left and right to scroll longer entries, or swipe. Settings includes save, load, map, help, traffic and graphics.
6. In town, use **J** or **Planner** to bring the goal back. **F1** toggles debug help. For skating, use **Q / B** to ride, **Space / A** to ollie and **Ctrl / L3** to hold a manual. On touch, Manual replaces Punch while riding. Approach a rail along its length, then pop off or ride it out.

## What carries over

| Shared skill | Examples that train it |
| --- | --- |
| Athletics | Moving the couch, landing an ollie, holding a manual |
| Coordination | Cabinet rounds, manuals, ollies, grinds, spins |
| Precision | MATH 98, Python lab, arcade, grinds, clearing Dives |
| Intelligence | Studying, Python, MATH 98, Code Workshop |
| Creativity | Composition, original workshop edits, building, spins |
| Social | Conversation, returning the ID, the hearing |
| Handiness | Unpacking, moving furniture, local building, Code Workshop |
| Discipline | Study, unpacking, classes, returning the ID, clearing Dives |

Five practice points earn a rank up to rank ten. Repeatable activities count once per game day for each trick, person, class, cabinet or Dive. Repeatable gains stop at eight points per skill that day. One-time story rewards have their own save keys. At a milestone a chime and one short notice announce the change. Practicing a familiar activity restores Fun equal to its highest applicable starting rank. Each Coordination rank adds 0.15 seconds to a manual, from 5 to 6.5 seconds. Class marks still come from the answers.

The skateboard uses Godot’s existing character controller. It follows the surface tangent, retains momentum when leaving ramps, measures landing impact against the surface normal and uses speed along the rail for catches and grinds. Successful runs can improve saved bests even after the daily skill award. No external sports runtime or assets are required.

Progress lives in the existing version 4 save. Older athletic points carry over. A future sport can report a verified result to `MacroSkills.record` with an award mapping and stable activity ID. Keep input, scoring and physical simulation in that sport’s controller.

## Regression checks

From the game directory with Godot 4.7.2 on the path, run `bash tests/run_checks.sh`. It imports the project, runs the town and intro checks, exercises the activity and pause tests, checks slopes and skating with the character rig, and audits world scale. For touch and pacing, run the following as well.

```sh
godot --headless --fixed-fps 60 -s res://tools/agent_client/touch_controls_check.gd -- --day1 --touch-ui --default-input
godot --headless --fixed-fps 60 -s res://tools/agent_client/touch_controls_check.gd -- --day1 --default-input
godot --headless --fixed-fps 60 -s res://tools/agent_client/pacing_p1_check.gd -- --day1 --default-input
```

A rendered playtest should check tablet legibility, sound levels, both seats at the kitchen table, and board contact on a bank. See the [graphics review](../../../docs/research/HARBOR_END_GRAPHICS_DEC11.md).
