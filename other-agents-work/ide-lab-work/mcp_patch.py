p='tools.py'; s=open(p).read()
anchor = '    "ide_run_and_wait": (None,'
assert anchor in s
new_tools = '''    # embodied agents: AI agents are players, so a session needs a character seated at a PC
    "ide_spawn_character": ("spawn_character", "Spawn an in-game agent character and bind this MCP client to it. Returns the session. Then list stations and sit.",
                            _obj({"name": S})),
    "ide_claim_character": ("claim_character", "Bind this MCP client to an existing, unowned agent character.", _obj({"character": S}, ["character"])),
    "ide_leave_session": ("leave_session", "Stand up (if seated) and release this client's character and session.", _obj({})),
    "ide_list_stations": ("list_stations", "List the PC stations (desk / VR) and who is sitting at each.", _obj({})),
    "ide_session_status": ("session_status", "Show this client's session, character, station and whether it is seated.", _obj({})),
    "ide_sit": ("sit", "Walk to and sit at a free PC station (station id from ide_list_stations; omit to take any free one).", _obj({"station": S})),
    "ide_stand": ("stand", "Stand up from the PC. IDE and lab calls then fail with not_seated until you sit again.", _obj({})),
    # lab mode
    "ide_lab_list": ("lab_list", "List the story labs available in the IDE (id, title, languages, passed).", _obj({})),
    "ide_lab_start": ("lab_start", "Start a lab on this station: shows the brief, seeds starter files, opens the solution file.",
                      _obj({"lab": S, "language": {"type": "string", "enum": ["python", "harbor"]}}, ["lab"])),
    "ide_lab_status": ("lab_status", "Current lab on this station: brief, language, last check result, passed labs.", _obj({})),
    "ide_lab_submit": ("lab_submit", "Run the lab's checks on the open solution (Python via CampusOS, HarborScript in the VM). Result arrives as lab_passed / lab_failed.",
                       _obj({})),
    "ide_lab_hint": ("lab_hint", "Next free hint for the active lab.", _obj({})),
    "ide_lab_language": ("lab_language", "Switch the active lab between python and harbor.", _obj({"language": {"type": "string", "enum": ["python", "harbor"]}}, ["language"])),
    "ide_lab_close": ("lab_close", "Close the lab side panel on this station.", _obj({})),
    "ide_terminal": ("terminal", "Type a command in the IDE terminal pane (labs, lab start <id>, mail, hint, submit, ping <host>, transit, help).",
                     _obj({"command": S}, ["command"])),
'''
s = s.replace(anchor, new_tools + anchor, 1)
s = s.replace('''        self._sub: tuple | None = None
''', '''        self._sub: tuple | None = None
        self.session: str | None = None      # embodied session (spawn_character / claim_character)
''', 1)
old = '''            if name == "ide_run_and_wait":
                return self._run_and_wait(args), False'''
assert old in s
s = s.replace(old, '''            if method in PRESENCE_METHODS and "session" not in args and self.session and method not in ("spawn_character", "claim_character"):
                args["session"] = self.session
            if method not in PRESENCE_METHODS and self.session and "session" not in args:
                args["session"] = self.session
            if name == "ide_run_and_wait":
                res = self._run_and_wait(args)
                return res, False''', 1)
s = s.replace('''        params = {"path": args["path"]} if "path" in args else {}
        started = self.client.call("run", params)''', '''        params = {"path": args["path"]} if "path" in args else {}
        if "session" in args:
            params["session"] = args["session"]
        started = self.client.call("run", params)''', 1)
s = s.replace('''        st = self.client.wait_until_idle(float(args.get("timeout_s", 15.0)))''', '''        st = self.client.wait_until_idle(float(args.get("timeout_s", 15.0)))''', 1)
# capture session after spawn/claim
old2 = '''            return self.client.call(method, args), False'''
assert old2 in s
s = s.replace(old2, '''            res = self.client.call(method, args)
            if method in ("spawn_character", "claim_character") and isinstance(res, dict) and res.get("session"):
                self.session = res["session"]
            if method == "leave_session":
                self.session = None
            return res, False''', 1)
s = s.replace('''def list_tools()''', '''PRESENCE_METHODS = {"spawn_character", "claim_character", "leave_session", "list_stations", "session_status", "sit", "stand"}


def list_tools()''', 1)
open(p,'w').write(s)
print('ok')
