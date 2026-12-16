"""Frame (screenshot) capture for --vision mode.

Sources, in order: obs.views.<name> PNG paths (request ``views``), obs.screenshot_path (request ``screenshot:true``),
then an optional ``--capture-cmd`` hook (a command template with ``{out}`` that must write a PNG).
The real bridge returns no frames under ``--headless``/``--agent-fast`` (rendering is off), so vision needs
``--render`` (xvfb + software Vulkan) or a windowed game.
"""
from __future__ import annotations

import base64
import os
import shlex
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

PNG_SIG = b"\x89PNG\r\n\x1a\n"


@dataclass
class Frame:
    name: str
    png: bytes

    def block(self) -> Dict[str, Any]:
        return {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(self.png).decode("ascii")}}


class FrameSource:
    def __init__(self, views=("first",), capture_cmd: str = "", max_bytes: int = 3_000_000, view_size=(640, 360)):
        self.views = [v for v in views if v in ("first", "second", "third")]
        self.capture_cmd = capture_cmd
        self.max_bytes = int(max_bytes)
        self.view_size = list(view_size)
        self.captured = 0
        self.skipped = 0
        self.last_reason = ""

    def request_fields(self) -> Dict[str, Any]:
        """Extra fields to put on each bridge request so it renders frames."""
        f: Dict[str, Any] = {"screenshot": True}
        if self.views:
            f["views"] = list(self.views)
            f["view_size"] = self.view_size
        return f

    def _load(self, path: Any) -> Optional[bytes]:
        if not isinstance(path, str) or not path:
            return None
        p = Path(path)
        try:
            if not p.is_file():
                self.last_reason = "frame path not found"
                return None
            if p.stat().st_size > self.max_bytes:
                self.last_reason = f"frame larger than {self.max_bytes} bytes"
                return None
            data = p.read_bytes()
        except OSError as e:
            self.last_reason = f"frame unreadable: {e.strerror}"
            return None
        if not data.startswith(PNG_SIG):
            self.last_reason = "frame is not a PNG"
            return None
        return data

    def from_reply(self, reply: Dict[str, Any]) -> List[Frame]:
        obs = reply.get("obs") or {}
        frames: List[Frame] = []
        views = obs.get("views")
        if isinstance(views, dict):
            for name, v in views.items():
                if name.startswith("_"):
                    continue
                path = v.get("path") if isinstance(v, dict) else v
                data = self._load(path)
                if data:
                    frames.append(Frame(name, data))
        if not frames:
            data = self._load(obs.get("screenshot_path"))
            if data:
                frames.append(Frame("screenshot", data))
        if not frames and self.capture_cmd:
            data = self._run_hook()
            if data:
                frames.append(Frame("capture", data))
        if not frames and not self.last_reason:
            self.last_reason = (views or {}).get("_unavailable") if isinstance(views, dict) else "no screenshot_path in the observation (headless/fast mode?)"
        if frames:
            self.captured += len(frames)
        else:
            self.skipped += 1
        return frames

    def _run_hook(self) -> Optional[bytes]:
        with tempfile.TemporaryDirectory(prefix="llmplay_cap_") as d:
            out = os.path.join(d, "frame.png")
            try:
                cmd = [a.replace("{out}", out) for a in shlex.split(self.capture_cmd)]
                subprocess.run(cmd, timeout=20, check=True, capture_output=True)
            except (OSError, subprocess.SubprocessError, ValueError) as e:
                self.last_reason = f"capture hook failed: {type(e).__name__}"
                return None
            return self._load(out)
