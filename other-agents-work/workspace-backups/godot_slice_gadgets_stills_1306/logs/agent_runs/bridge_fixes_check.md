# bridge_fixes_check

- PASS interact pc ok: {'then': 'settled', 'used': 'pc'}
- PASS busy message names the exits: "the PC terminal is open: use close_terminal (or low {buttons:{ui_cancel:true}}) to leave, or terminal {command} to type a CampusOS command (try 'help')"
- PASS terminal 'help' prints the command list (756 chars)
- PASS terminal 'submit' refused (story-changing)
- PASS close_terminal closes it: {'closed': True, 'terminal_open': False}
- PASS normal go_to works after close_terminal
- PASS close_terminal when closed is a harmless no-op
- PASS re-open the PC: {'then': 'settled', 'used': 'pc'}
- PASS low ui_cancel closes the terminal: {'frames': 3, 'pos': [-4.531, 3.553, -11.699], 'speed': 0.0, 'terminal_open': False}
- PASS normal go_to works after low ui_cancel
- PASS terminal with the PC closed says not_open
- PASS inspect busy message says how to put it down: 'an object is being inspected: put it down with low {buttons:{interact:true}} (or ui_cancel)'
- PASS low interact put the notebook down; go_to works again
- PASS reached tour step (tour 07:30)
- PASS go_to ione #1: arrived and Ione spoke at stop 1 (distance 1.67 m, walked 60.5 m)
- PASS go_to ione #2: arrived and Ione spoke at stop 2 (distance 2.22 m, walked 17.1 m)
- PASS tour finished in <= 3-4 go_to calls: now step class at 08:15 (stalls would stay on 'tour')

ALL PASS
