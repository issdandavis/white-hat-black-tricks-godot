"""In-memory virtual filesystem and fictional HarborNet host registry."""
from __future__ import annotations

import ipaddress
import posixpath
import zlib
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

SCHEMA = "campusos.vfs/1"
MAX_PATH = 256
MAX_FILE_BYTES = 64 * 1024
MAX_FILES = 500
MAX_TOTAL_BYTES = 1024 * 1024
HOME = "/home/jules"
# Player-initiated writes are refused under these prefixes (system=True bypasses).
READONLY_PREFIXES = ("/etc", "/usr", "/home/jules/grades", "/var/harbornet")


class VfsError(Exception):
    """Any virtual filesystem failure (always safe to show to the player)."""


def normalize_path(path: str, cwd: str = "/") -> str:
    """Return an absolute, normalized virtual path. '..' can never leave '/'."""
    if not isinstance(path, str) or not path:
        raise VfsError("invalid path")
    if "\x00" in path or "\\" in path or len(path) > MAX_PATH:
        raise VfsError("invalid path")
    if path.startswith("~"):
        path = HOME + path[1:]
    if not path.startswith("/"):
        path = posixpath.join(cwd, path)
    norm = posixpath.normpath(path)
    if norm.startswith("//"):  # posix keeps exactly two leading slashes
        norm = "/" + norm.lstrip("/")
    return norm


class VirtualFS:
    def __init__(self, with_defaults: bool = True) -> None:
        self.dirs: set = {"/"}
        self.files: Dict[str, str] = {}
        if with_defaults:
            self._install_defaults()

    # -- setup ---------------------------------------------------------
    def _install_defaults(self) -> None:
        for d in ("/etc", "/usr", "/var", "/var/harbornet", "/var/log", "/home",
                  HOME, HOME + "/labs", HOME + "/grades", HOME + "/tools"):
            self.dirs.add(d)
        self.files["/etc/motd"] = (
            "Harbor State College CampusOS 0.1\n"
            "Fictional campus network only. Type 'help'.\n")
        self.files["/etc/hosts"] = (
            "# HarborNet (fictional) host table\n"
            "lms.harborstate.edu\nunion.harborstate.edu\nlab04.harborstate.edu\n")

    # -- queries -------------------------------------------------------
    def exists(self, path: str) -> bool:
        p = normalize_path(path)
        return p in self.dirs or p in self.files

    def is_dir(self, path: str) -> bool:
        return normalize_path(path) in self.dirs

    def is_file(self, path: str) -> bool:
        return normalize_path(path) in self.files

    def _total_bytes(self) -> int:
        return sum(len(v.encode("utf-8")) for v in self.files.values())

    # -- operations ----------------------------------------------------
    @staticmethod
    def _check_writable(p: str, system: bool) -> None:
        if system:
            return
        for pre in READONLY_PREFIXES:
            if p == pre or p.startswith(pre + "/"):
                raise VfsError(f"permission denied: {p}")

    def mkdir(self, path: str, *, parents: bool = True, system: bool = False) -> str:
        p = normalize_path(path)
        self._check_writable(p, system)
        if p in self.files:
            raise VfsError(f"not a directory: {p}")
        parts = [x for x in p.split("/") if x]
        cur = ""
        for part in parts:
            cur += "/" + part
            if cur in self.files:
                raise VfsError(f"not a directory: {cur}")
            if cur not in self.dirs:
                if not parents and cur != p:
                    raise VfsError(f"no such directory: {posixpath.dirname(p)}")
                self.dirs.add(cur)
        return p

    def write(self, path: str, content: str, *, system: bool = False,
              make_parents: bool = False) -> str:
        p = normalize_path(path)
        if p == "/":
            raise VfsError("is a directory: /")
        self._check_writable(p, system)
        if not isinstance(content, str):
            raise VfsError("content must be text")
        size = len(content.encode("utf-8"))
        if size > MAX_FILE_BYTES:
            raise VfsError("file too large")
        if p in self.dirs:
            raise VfsError(f"is a directory: {p}")
        parent = posixpath.dirname(p)
        if parent not in self.dirs:
            if make_parents:
                self.mkdir(parent, system=system)
            else:
                raise VfsError(f"no such directory: {parent}")
        if p not in self.files and len(self.files) >= MAX_FILES:
            raise VfsError("disk full (file count)")
        old = len(self.files.get(p, "").encode("utf-8"))
        if self._total_bytes() - old + size > MAX_TOTAL_BYTES:
            raise VfsError("disk full")
        self.files[p] = content
        return p

    def read(self, path: str) -> str:
        p = normalize_path(path)
        if p in self.dirs:
            raise VfsError(f"is a directory: {p}")
        if p not in self.files:
            raise VfsError(f"no such file: {p}")
        return self.files[p]

    def listdir(self, path: str = "/") -> List[str]:
        p = normalize_path(path)
        if p in self.files:
            return [posixpath.basename(p)]
        if p not in self.dirs:
            raise VfsError(f"no such directory: {p}")
        prefix = "/" if p == "/" else p + "/"
        out = set()
        for item in list(self.dirs) + list(self.files):
            if item != p and item.startswith(prefix):
                rest = item[len(prefix):]
                name = rest.split("/", 1)[0]
                out.add(name + ("/" if (prefix + name) in self.dirs else ""))
        return sorted(out)

    def delete(self, path: str, *, recursive: bool = False, system: bool = False) -> None:
        p = normalize_path(path)
        if p == "/":
            raise VfsError("cannot delete root")
        self._check_writable(p, system)
        if p in self.files:
            del self.files[p]
            return
        if p not in self.dirs:
            raise VfsError(f"no such file or directory: {p}")
        prefix = p + "/"
        kids = [x for x in list(self.dirs) + list(self.files) if x.startswith(prefix)]
        if kids and not recursive:
            raise VfsError(f"directory not empty: {p}")
        for k in kids:
            self.files.pop(k, None)
            self.dirs.discard(k)
        self.dirs.discard(p)

    # -- snapshots -----------------------------------------------------
    def snapshot(self) -> dict:
        return {"schema": SCHEMA, "dirs": sorted(self.dirs),
                "files": {k: self.files[k] for k in sorted(self.files)}}

    @classmethod
    def from_snapshot(cls, data: dict) -> "VirtualFS":
        if not isinstance(data, dict) or data.get("schema") != SCHEMA:
            raise VfsError("unsupported snapshot schema")
        dirs, files = data.get("dirs"), data.get("files")
        if not isinstance(dirs, list) or not isinstance(files, dict):
            raise VfsError("malformed snapshot")
        fs = cls(with_defaults=False)
        for d in dirs:
            if not isinstance(d, str) or normalize_path(d) != d:
                raise VfsError("bad directory path in snapshot")
            fs.dirs.add(d)
        if len(files) > MAX_FILES:
            raise VfsError("snapshot has too many files")
        total = 0
        for path, content in files.items():
            if not isinstance(path, str) or normalize_path(path) != path or path == "/":
                raise VfsError("bad file path in snapshot")
            if not isinstance(content, str):
                raise VfsError("bad file content in snapshot")
            n = len(content.encode("utf-8"))
            total += n
            if n > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
                raise VfsError("snapshot too large")
            if posixpath.dirname(path) not in fs.dirs:
                raise VfsError("file without parent directory in snapshot")
            if path in fs.dirs:
                raise VfsError("path is both file and directory")
            fs.files[path] = content
        return fs


# ---------------------------------------------------------------------------
# HarborNet: a closed, fictional host registry. Nothing is ever resolved.
# ---------------------------------------------------------------------------
class ExternalHostError(ValueError):
    """Raised for any hostname/IP that is not in the fictional HarborNet."""


@dataclass(frozen=True)
class Host:
    name: str
    address: str            # fictional 10.44.x.y
    description: str
    services: tuple = ()
    up: bool = True


DEFAULT_HOSTS = (
    Host("lms.harborstate.edu", "10.44.1.10", "Learning management system", ("https",)),
    Host("union.harborstate.edu", "10.44.2.20", "Student Union kiosk network", ("https", "pos")),
    Host("lab04.harborstate.edu", "10.44.4.40", "CS teaching lab 04", ("ssh", "https")),
    Host("annex.harborstate.edu", "10.44.9.90", "Annex server room (offline)", ("ssh",), up=False),
)


class HarborNet:
    SUFFIX = ".harborstate.edu"

    def __init__(self, hosts: Iterable[Host] = DEFAULT_HOSTS) -> None:
        self._hosts: Dict[str, Host] = {h.name: h for h in hosts}

    def hosts(self) -> List[Host]:
        return [self._hosts[k] for k in sorted(self._hosts)]

    def resolve(self, name: str) -> Host:
        """Look a name up in the closed registry; never touches DNS or sockets."""
        if not isinstance(name, str):
            raise ExternalHostError("not a HarborNet host")
        n = name.strip().lower().rstrip(".")
        if not n or len(n) > 253 or any(c.isspace() or ord(c) > 126 for c in n):
            raise ExternalHostError("not a HarborNet host")
        try:
            ipaddress.ip_address(n)
            raise ExternalHostError("raw IP addresses are not routable on HarborNet")
        except ValueError as exc:
            if isinstance(exc, ExternalHostError):
                raise
        if not n.endswith(self.SUFFIX) or n not in self._hosts:
            raise ExternalHostError(f"{n}: not a HarborNet host (external hosts are blocked)")
        return self._hosts[n]

    def ping(self, name: str) -> dict:
        host = self.resolve(name)
        if not host.up:
            return {"host": host.name, "address": host.address, "up": False, "ms": None}
        ms = 2 + zlib.crc32(host.name.encode()) % 17
        return {"host": host.name, "address": host.address, "up": True, "ms": ms}
