"""Official-SDK transport for ingame_ide_mcp (mcp>=2, MCPServer). Same tools as the built-in server (tools.py)."""
from __future__ import annotations

from tools import TOOLS, ToolBox

try:
    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
except Exception:          # SDK missing or a different major version
    MCPServer = None
    ToolError = RuntimeError


def available() -> bool:
    return MCPServer is not None


def build(box: ToolBox):
    srv = MCPServer("ingame-ide", instructions="Code inside the game's in-game IDE (virtual files, HarborScript).")

    def reg(name, fn):
        srv.tool(name=name, description=TOOLS[name][1])(fn)

    def c(name, **kw):
        result, is_err = box.call(name, kw)
        if is_err:
            raise ToolError("%s: %s" % (result.get("error"), result.get("detail", "")))
        return result

    def ide_get_state() -> dict: return c("ide_get_state")
    def ide_list_files(prefix: str | None = None) -> dict: return c("ide_list_files", prefix=prefix)
    def ide_read_file(path: str) -> dict: return c("ide_read_file", path=path)
    def ide_write_file(path: str, text: str) -> dict: return c("ide_write_file", path=path, text=text)
    def ide_open_file(path: str, create: bool | None = None) -> dict: return c("ide_open_file", path=path, create=create)
    def ide_save_file(path: str | None = None) -> dict: return c("ide_save_file", path=path)
    def ide_get_buffer(path: str | None = None) -> dict: return c("ide_get_buffer", path=path)
    def ide_set_buffer(text: str, path: str | None = None) -> dict: return c("ide_set_buffer", text=text, path=path)
    def ide_insert_text(text: str, line: int | None = None, col: int | None = None, path: str | None = None) -> dict:
        return c("ide_insert_text", text=text, line=line, col=col, path=path)
    def ide_get_cursor(path: str | None = None) -> dict: return c("ide_get_cursor", path=path)
    def ide_set_cursor(line: int, col: int, select: bool | None = None, path: str | None = None) -> dict:
        return c("ide_set_cursor", line=line, col=col, select=select, path=path)
    def ide_undo(path: str | None = None) -> dict: return c("ide_undo", path=path)
    def ide_redo(path: str | None = None) -> dict: return c("ide_redo", path=path)
    def ide_run(path: str | None = None) -> dict: return c("ide_run", path=path)
    def ide_stop() -> dict: return c("ide_stop")
    def ide_get_output(since: int | None = None) -> dict: return c("ide_get_output", since=since)
    def ide_run_and_wait(path: str | None = None, timeout_s: float | None = None) -> dict:
        return c("ide_run_and_wait", path=path, timeout_s=timeout_s)
    def ide_wait_events(events: list[str] | None = None, since: int | None = None, wait_ms: int | None = None) -> dict:
        return c("ide_wait_events", events=events, since=since, wait_ms=wait_ms)

    def ide_spawn_character(name: str | None = None) -> dict: return c("ide_spawn_character", name=name)
    def ide_claim_character(character: str) -> dict: return c("ide_claim_character", character=character)
    def ide_leave_session() -> dict: return c("ide_leave_session")
    def ide_list_stations() -> dict: return c("ide_list_stations")
    def ide_session_status() -> dict: return c("ide_session_status")
    def ide_sit(station: str | None = None) -> dict: return c("ide_sit", station=station)
    def ide_stand() -> dict: return c("ide_stand")
    def ide_lab_list() -> dict: return c("ide_lab_list")
    def ide_lab_start(lab: str, language: str | None = None) -> dict: return c("ide_lab_start", lab=lab, language=language)
    def ide_lab_status() -> dict: return c("ide_lab_status")
    def ide_lab_submit() -> dict: return c("ide_lab_submit")
    def ide_lab_hint() -> dict: return c("ide_lab_hint")
    def ide_lab_language(language: str) -> dict: return c("ide_lab_language", language=language)
    def ide_lab_close() -> dict: return c("ide_lab_close")
    def ide_terminal(command: str) -> dict: return c("ide_terminal", command=command)

    def body_observe() -> dict: return c("body_observe")
    def body_act(action: list[float], mode: str | None = None) -> dict: return c("body_act", action=action, mode=mode)
    def body_reset(pose: str | None = None, seed: int | None = None) -> dict: return c("body_reset", pose=pose, seed=seed)
    def body_set_policy(enabled: bool, policy: str | None = None) -> dict: return c("body_set_policy", enabled=enabled, policy=policy)
    def body_list_policies() -> dict: return c("body_list_policies")

    fns = (ide_get_state, ide_list_files, ide_read_file, ide_write_file, ide_open_file, ide_save_file, ide_get_buffer,
               ide_set_buffer, ide_insert_text, ide_get_cursor, ide_set_cursor, ide_undo, ide_redo, ide_run, ide_stop,
               ide_get_output, ide_run_and_wait, ide_wait_events,
               ide_spawn_character, ide_claim_character, ide_leave_session, ide_list_stations, ide_session_status,
               ide_sit, ide_stand, ide_lab_list, ide_lab_start, ide_lab_status, ide_lab_submit, ide_lab_hint,
               ide_lab_language, ide_lab_close, ide_terminal,
               body_observe, body_act, body_reset, body_set_policy, body_list_policies)
    if {f.__name__ for f in fns} != set(TOOLS):
        raise RuntimeError("sdk_server tool list drifted from tools.TOOLS")
    for fn in fns:
        reg(fn.__name__, fn)
    return srv


def serve(box: ToolBox) -> int:
    build(box).run("stdio")
    return 0
