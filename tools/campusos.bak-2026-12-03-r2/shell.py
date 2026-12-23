"""The CampusOS teaching shell (ls, cat, pwd, cd, mkdir, rm, edit, run, submit,
ping, scan, lab, help). Pure virtual: only the VFS, HarborNet and the runner."""
from __future__ import annotations

import shlex
from typing import Callable, Optional

from .labs import LabEngine
from .sandbox import RunnerBackend, BackendUnavailable
from .vfs import ExternalHostError, HarborNet, HOME, VfsError, VirtualFS, normalize_path

MAX_LINE = 1000

HELP = """CampusOS commands:
  ls [path]        cat <file>       pwd            cd <dir>       mkdir <dir>
  rm <path>        edit <file>      (content supplied by the editor UI)
  run <file.py>    run a script in the sandbox
  lab list | lab start <id>         submit <lab_id>
  ping <host>      scan <host>      HarborNet (*.harborstate.edu) only
"""


class Shell:
    def __init__(self, vfs: VirtualFS, net: HarborNet, labs: LabEngine, runner: RunnerBackend,
                 on_net: Optional[Callable[[str, str], None]] = None):
        self.vfs, self.net, self.labs, self.runner = vfs, net, labs, runner
        self.on_net = on_net or (lambda kind, host: None)
        self.cwd = HOME

    def exec(self, line: str, content: Optional[str] = None) -> dict:
        if not isinstance(line, str) or len(line) > MAX_LINE:
            return self._r(False, "error: bad command line")
        try:
            argv = shlex.split(line)
        except ValueError:
            return self._r(False, "error: unbalanced quotes")
        if not argv:
            return self._r(True, "")
        cmd, args = argv[0], argv[1:]
        fn = getattr(self, "cmd_" + cmd, None) if cmd.isidentifier() else None
        if fn is None or cmd.startswith("_"):
            return self._r(False, f"{cmd[:40]}: command not found (try 'help')")
        try:
            if cmd == "edit":
                return fn(args, content)
            return fn(args)
        except VfsError as e:
            return self._r(False, f"{cmd}: {e}")
        except ExternalHostError as e:
            return self._r(False, f"{cmd}: {e}")
        except BackendUnavailable as e:
            return self._r(False, f"{cmd}: {e}")

    @staticmethod
    def _r(ok: bool, out: str, **extra) -> dict:
        return {"ok": ok, "output": out, **extra}

    def _p(self, p: str) -> str:
        return normalize_path(p, self.cwd)

    def cmd_help(self, a): return self._r(True, HELP)
    def cmd_pwd(self, a): return self._r(True, self.cwd)

    def cmd_ls(self, a):
        return self._r(True, "\n".join(self.vfs.listdir(self._p(a[0]) if a else self.cwd)))

    def cmd_cat(self, a):
        if len(a) != 1: return self._r(False, "usage: cat <file>")
        return self._r(True, self.vfs.read(self._p(a[0])))

    def cmd_cd(self, a):
        p = self._p(a[0]) if a else HOME
        if not self.vfs.is_dir(p): return self._r(False, f"cd: no such directory: {p}")
        self.cwd = p
        return self._r(True, p)

    def cmd_mkdir(self, a):
        if len(a) != 1: return self._r(False, "usage: mkdir <dir>")
        return self._r(True, self.vfs.mkdir(self._p(a[0])))

    def cmd_rm(self, a):
        if len(a) != 1: return self._r(False, "usage: rm <path>")
        self.vfs.delete(self._p(a[0]))
        return self._r(True, "")

    def cmd_edit(self, a, content):
        if len(a) != 1: return self._r(False, "usage: edit <file>")
        if content is None:
            return self._r(False, "edit: no content supplied (the editor UI sends it)")
        return self._r(True, f"saved {self.vfs.write(self._p(a[0]), content)}")

    def cmd_run(self, a):
        if len(a) != 1: return self._r(False, "usage: run <file.py>")
        src = self.vfs.read(self._p(a[0]))
        res = self.runner.run(src)
        out = res.stdout
        if res.error:
            loc = f" (line {res.error['line']})" if res.error.get("line") else ""
            out += f"[{res.error['kind']}] {res.error['message']}{loc}\n"
        return self._r(res.ok, out, steps=res.steps, backend=res.backend)

    def cmd_submit(self, a):
        if len(a) != 1: return self._r(False, "usage: submit <lab_id>")
        try:
            g = self.labs.grade(self.vfs, a[0])
        except KeyError as e:
            return self._r(False, f"submit: {e.args[0]}")
        if not g.get("ok"):
            return self._r(False, g["error"])
        msg = (f"{g['grade']} ({g['percent']}%) - {'PASSED' if g['passed'] else 'not yet'}; "
               f"{g['failed_tests']} hidden test(s) failed")
        if g.get("runner_error"):
            msg += f"\n[{g['runner_error']['kind']}] {g['runner_error']['message']}"
        return self._r(True, msg, grade=g["grade"], percent=g["percent"], passed=g["passed"])

    def cmd_lab(self, a):
        if a[:1] == ["list"]:
            return self._r(True, "\n".join(f"{l.id}  {l.course}: {l.title}" for l in self.labs.labs.values()))
        if len(a) == 2 and a[0] == "start":
            try:
                files = self.labs.start(self.vfs, a[1])
            except KeyError as e:
                return self._r(False, f"lab: {e.args[0]}")
            return self._r(True, "\n".join(files))
        return self._r(False, "usage: lab list | lab start <id>")

    def cmd_ping(self, a):
        if len(a) != 1: return self._r(False, "usage: ping <host>")
        r = self.net.ping(a[0])
        self.on_net("ping", r["host"])
        if not r["up"]:
            return self._r(True, f"{r['host']} ({r['address']}): no reply", up=False)
        return self._r(True, f"{r['host']} ({r['address']}): reply in {r['ms']} ms", up=True, ms=r["ms"])

    def cmd_scan(self, a):
        if len(a) != 1: return self._r(False, "usage: scan <host>")
        h = self.net.resolve(a[0])
        self.on_net("port_scan", h.name)
        return self._r(True, f"{h.name}: services {', '.join(h.services) or 'none'}" + ("" if h.up else " (host down)"))
