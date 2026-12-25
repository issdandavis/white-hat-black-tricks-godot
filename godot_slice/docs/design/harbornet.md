# HarborNet and the Front Street Sprint

Start a solo game and open **Pause → HarborNet**. The apartment PC also accepts `net`. Type `today` there for the same goal, budget-aware suggestion and notice shown on the Today screen. The student sites and puzzles run entirely inside the game. The Python bridge is optional.

## Tryouts

1. Read Theo’s post on Wire. Check Motor Club for Theo’s time.
2. Open Relay. Each pad moves its pulse and the one to its right down one row. The last row wraps to the first. Align all three pulses on the center line. From the reset position, press A+B, B+C, C, C.
3. Launch the practice car from Motor Club. W accelerates, S brakes then reverses, and A and D steer. Space pulls the handbrake. Use R to restart or Esc to return to the club. The steering and pedals also use the game’s movement bindings.
4. Pass through four gates. Start slowing down before gate two, then turn right onto Dock Road. A curb strike costs two seconds and returns you to the previous gate.
5. Leave practice and check the board outside the Learning Commons. Relay completion and the best finish persist when the player saves. The trial freezes story time, uses a separate car and never changes the road licence.

## Repeat the test

Run from godot_slice with Godot 4.7.2 after importing the project.

```sh
godot --headless --path . --import
bash tests/run_checks.sh
godot --verbose --headless --fixed-fps 15 --quit-after 1500 -s res://tools/harbornet_play.gd -- --default-input --day1
```

The replay uses a temporary save, starts Jules near the Commons with low fullness, then sends keyboard input to walk, navigate, solve and drive. The 15 fps input cadence is fixed while vehicle physics runs at 60 Hz. The test also overshoots a turn, resets, reverses, stops, checks the PC shortcut, reloads progress and verifies that unloading releases both town objects. The only staged placement is the initial campus setup.

For rendered PNG frames in user://club-capture, run the following in a graphical session. This version skips the extra deliberate crash and retry after the successful run. The display can run slower than the encoded playback.

```sh
godot --rendering-method gl_compatibility --resolution 1152x648 --fixed-fps 15 -s res://tools/harbornet_play.gd -- --default-input --day1 --quality=medium --detailed-cast --traffic=low --capture
```

The desktop compatibility renderer supports the optional detailed cast at medium or high. Web and low quality retain the lightweight cast. The sky uses a single pass on Compatibility. Forward+ retains the existing half-resolution sky.
