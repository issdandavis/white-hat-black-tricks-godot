"""MCP tool definitions for the in-game IDE (MIT, original). Transport-independent: server.py (built-in stdio
JSON-RPC) and sdk_server.py (official mcp SDK) both call ToolBox.call.
"""
from __future__ import annotations

import json

from ide_client import IdeApiError, IdeClient

S = {"type": "string"}
I = {"type": "integer"}
B = {"type": "boolean"}


def _obj(props: dict, required: list | None = None) -> dict:
    return {"type": "object", "properties": props, "required": required or [], "additionalProperties": False}


PATH = {"type": "string", "description": "in-game path like /home/jules/hello.harbor (virtual, never a real file)"}

# name -> (api method or None for composite, description, input schema)
TOOLS = {
    "ide_get_state": ("get_state", "Get the in-game IDE state: active file, open buffers, run state, cursor, agents.", _obj({})),
    "ide_list_files": ("list_files", "List files in the game's virtual filesystem.", _obj({"prefix": dict(S, description="folder, default /")})),
    "ide_read_file": ("read_file", "Read a file from the game's virtual filesystem.", _obj({"path": PATH}, ["path"])),
    "ide_write_file": ("write_file", "Create or overwrite a file in the game's virtual filesystem (visible in game).",
                       _obj({"path": PATH, "text": S}, ["path", "text"])),
    "ide_open_file": ("open_file", "Open a file in the in-game editor (create=true makes an empty one).",
                      _obj({"path": PATH, "create": B}, ["path"])),
    "ide_save_file": ("save_file", "Save the active (or given) editor buffer to the virtual filesystem.", _obj({"path": PATH})),
    "ide_get_buffer": ("get_buffer", "Get the editor buffer text, version, dirty flag and cursor.", _obj({"path": PATH})),
    "ide_set_buffer": ("set_buffer", "Replace the whole editor buffer text (one undo step).", _obj({"text": S, "path": PATH}, ["text"])),
    "ide_insert_text": ("insert_text", "Type text at the cursor (or at line/col, 0-based), like the player typing.",
                        _obj({"text": S, "line": I, "col": I, "path": PATH}, ["text"])),
    "ide_get_cursor": ("get_cursor", "Get the cursor line/col (0-based) and selection.", _obj({"path": PATH})),
    "ide_set_cursor": ("set_cursor", "Move the cursor to line/col (0-based); select=true extends the selection.",
                       _obj({"line": I, "col": I, "select": B, "path": PATH}, ["line", "col"])),
    "ide_undo": ("undo", "Undo the last edit in the buffer.", _obj({"path": PATH})),
    "ide_redo": ("redo", "Redo the last undone edit.", _obj({"path": PATH})),
    "ide_run": ("run", "Run the active (or given) file in the game's sandboxed language (HarborScript .harbor; .py via CampusOS).",
                _obj({"path": PATH})),
    "ide_stop": ("stop", "Stop the running program.", _obj({})),
    "ide_get_output": ("get_output", "Get console output lines after line number 'since'.", _obj({"since": I})),
    # embodied agents: AI agents are players, so a session needs a character seated at a PC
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
    # embodied body: the session's own character's physics body (joint motors only, no animations)
    "body_observe": ("body_observe", "Sense your character's physics body: joint angles and velocities, IMU (up, forward, gyro), centre of mass, hand/knee/foot/trunk contacts, head height, energy used, and the raw observation vector.",
                     _obj({})),
    "body_act": ("body_act", "Drive your character's joint motors: action = one number per joint in -1..1 (order from body_observe dof_names). mode target = joint angle targets within limits, torque = fraction of max torque. Held until the next body_act; turns the built-in policy off.",
                 _obj({"action": {"type": "array", "items": {"type": "number"}}, "mode": {"type": "string", "enum": ["target", "torque"]}}, ["action"])),
    "body_reset": ("body_reset", "Respawn your character's body in a start pose (stand, supine, prone, quadruped).",
                   _obj({"pose": {"type": "string", "enum": ["stand", "supine", "prone", "quadruped"]}, "seed": I})),
    "body_set_policy": ("body_set_policy", "Turn your body's built-in learned policy on or off (policy: e.g. crawl, roll; see body_list_policies).",
                        _obj({"enabled": B, "policy": S}, ["enabled"])),
    "body_list_policies": ("body_list_policies", "List the learned movement policies the game has loaded.", _obj({})),
    "ide_run_and_wait": (None, "Run, wait until it finishes (or timeout_s), and return the new output and final state.",
                         _obj({"path": PATH, "timeout_s": {"type": "number"}})),
    "ide_wait_events": (None, "Wait up to wait_ms for IDE events (buffer_changed, run_state, output, files_changed, ...) after seq 'since'.",
                        _obj({"events": {"type": "array", "items": S}, "since": I, "wait_ms": I})),
}


PRESENCE_METHODS = {"spawn_character", "claim_character", "leave_session", "list_stations", "session_status", "sit", "stand"}


def list_tools() -> list[dict]:
    return [{"name": n, "description": d, "inputSchema": s} for n, (_m, d, s) in TOOLS.items()]


def _check_args(schema: dict, args: dict) -> str | None:
    props = schema["properties"]
    for k in schema.get("required", []):
        if k not in args:
            return "missing argument: %s" % k
    for k, v in args.items():
        if k not in props:
            return "unknown argument: %s" % k
        t = props[k].get("type")
        ok = {"string": isinstance(v, str), "integer": isinstance(v, int) and not isinstance(v, bool),
              "boolean": isinstance(v, bool), "number": isinstance(v, (int, float)) and not isinstance(v, bool),
              "array": isinstance(v, list) and all(
                  {"number": isinstance(x, (int, float)) and not isinstance(x, bool), "string": isinstance(x, str)}.get(
                      props[k].get("items", {}).get("type"), True) for x in v)}.get(t, True)
        if not ok:
            return "argument %s must be %s" % (k, t)
    return None


class ToolBox:
    """Holds the API client and the event subscription used by ide_wait_events."""

    def __init__(self, client: IdeClient | None = None):
        self.client = client or IdeClient()
        self._sub: tuple | None = None
        self.session: str | None = None      # embodied session (spawn_character / claim_character)

    def call(self, name: str, args: dict | None) -> tuple[dict, bool]:
        """Returns (result, is_error). Never raises for API problems; they become error results."""
        args = {k: v for k, v in dict(args or {}).items() if v is not None}
        if name not in TOOLS:
            return {"error": "unknown_tool", "detail": name}, True
        method, _d, schema = TOOLS[name]
        bad = _check_args(schema, args)
        if bad:
            return {"error": "bad_arguments", "detail": bad}, True
        try:
            if method in PRESENCE_METHODS and "session" not in args and self.session and method not in ("spawn_character", "claim_character"):
                args["session"] = self.session
            if method not in PRESENCE_METHODS and self.session and "session" not in args:
                args["session"] = self.session
            if name == "ide_run_and_wait":
                res = self._run_and_wait(args)
                return res, False
            if name == "ide_wait_events":
                return self._wait_events(args), False
            res = self.client.call(method, args)
            if method in ("spawn_character", "claim_character") and isinstance(res, dict) and res.get("session"):
                self.session = res["session"]
            if method == "leave_session":
                self.session = None
            return res, False
        except IdeApiError as e:
            return {"error": e.code, "detail": str(e)}, True

    def _run_and_wait(self, args: dict) -> dict:
        sp = {"session": args["session"]} if "session" in args else {}
        before = self.client.call("get_output", dict(sp, since=0)).get("next", 0)
        params = {"path": args["path"]} if "path" in args else {}
        if "session" in args:
            params["session"] = args["session"]
        started = self.client.call("run", params)
        st = self.client.wait_until_idle(float(args.get("timeout_s", 15.0)), session=args.get("session"))
        out = self.client.call("get_output", dict(sp, since=before))
        return {"started": started, "run": st.get("run", {}), "output": out.get("lines", [])}

    def _wait_events(self, args: dict, _again: bool = True) -> dict:
        events = list(args.get("events", []))
        if self._sub is None or self._sub[1] != events:
            r = self.client.call("subscribe", dict({"session": self.session} if self.session else {}, events=events))
            self._sub = (r["subscription"], events)
        wait = max(0, min(int(args.get("wait_ms", 5000)), 25000))
        try:
            return self.client.call("poll_events", dict({"session": self.session} if self.session else {}, subscription=self._sub[0],
                                                    since=int(args.get("since", 0)), wait_ms=wait), timeout=wait / 1000.0 + 10)
        except IdeApiError as e:
            if e.code == "no_subscription" and _again:
                self._sub = None
                return self._wait_events(args, False)
            raise


def as_text(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False, sort_keys=True)
