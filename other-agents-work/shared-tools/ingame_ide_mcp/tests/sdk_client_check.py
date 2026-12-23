"""Run with the venv python: drives server.py through the OFFICIAL mcp client SDK (stdio) against a session file.
Usage: sdk_client_check.py SESSION_PATH MODE   (MODE = builtin | sdk). Prints one JSON line with results."""
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server.py")


async def main(session, mode):
    args = [SERVER] + (["--builtin"] if mode == "builtin" else [])
    params = StdioServerParameters(command=sys.executable, args=args,
                                   env={"INGAME_IDE_SESSION": session, "INGAME_IDE_CLIENT": "sdk-" + mode})
    async with stdio_client(params) as streams:
        read, write = streams[0], streams[1]
        async with ClientSession(read, write) as s:
            init = await s.initialize()
            tools = await s.list_tools()
            w = await s.call_tool("ide_write_file", {"path": "/home/jules/sdk.harbor", "text": "print(7)"})
            r = await s.call_tool("ide_read_file", {"path": "/home/jules/sdk.harbor"})
            bad = await s.call_tool("ide_read_file", {"path": "/missing"})
            text = r.content[0].text
            print(json.dumps({"server": init.server_info.name if hasattr(init, "server_info") else init.serverInfo.name,
                              "tools": sorted(t.name for t in tools.tools), "write_error": bool(getattr(w, "is_error", getattr(w, "isError", False))),
                              "read_text": text, "bad_is_error": bool(getattr(bad, "is_error", getattr(bad, "isError", False)))}))


asyncio.run(main(sys.argv[1], sys.argv[2]))
