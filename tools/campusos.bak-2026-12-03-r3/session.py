"""A CampusOS session: all mutable game-side state behind one command surface."""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from .defender import Defender
from .habits import NPC, make_mara
from .labs import LabEngine
from .reputation import ReputationLedger
from .sandbox import RunnerBackend, default_runner
from .shell import Shell
from .vfs import HarborNet, VfsError, VirtualFS

SNAPSHOT_SCHEMA = "campusos.session/1"
MAX_SNAPSHOT_CHARS = 2_000_000


class CommandError(Exception):
    pass


class Session:
    def __init__(self, runner: Optional[RunnerBackend] = None):
        self.runner = runner or default_runner()
        self.net = HarborNet()
        self.vfs = VirtualFS()
        self.seq = 0
        self._pending: List[dict] = []
        self.labs = LabEngine(self.runner, self.emit)
        self.ledger = ReputationLedger()
        self.npcs: Dict[str, NPC] = {"mara": make_mara()}
        self.defender = Defender(self.net)
        self.shell = self._new_shell()

    def _new_shell(self) -> Shell:
        return Shell(self.vfs, self.net, self.labs, self.runner, on_net=self._on_net)

    # -- events --------------------------------------------------------
    def emit(self, etype: str, data: dict) -> dict:
        self.seq += 1
        ev = {"type": etype, "seq": self.seq, **data}
        self._pending.append(ev)
        return ev

    def _drain(self) -> List[dict]:
        out, self._pending = self._pending, []
        return out

    def _on_net(self, kind: str, host: str) -> None:
        for a in self.defender.ingest({"kind": kind, "src": "jules_pc", "host": host}):
            a = dict(a); t = a.pop("type")
            self.emit(t, a)

    # -- commands (each returns (result, events)) ----------------------
    def handle(self, cmd: str, args: Optional[dict] = None) -> dict:
        args = args or {}
        if not isinstance(args, dict):
            raise CommandError("args must be an object")
        fn = getattr(self, "c_" + cmd, None) if isinstance(cmd, str) and cmd.isidentifier() else None
        if fn is None:
            raise CommandError(f"unknown command '{str(cmd)[:40]}'")
        self._drain()
        try:
            result = fn(args)
        except CommandError:
            raise
        except (ValueError, KeyError, TypeError, VfsError) as e:
            raise CommandError(str(e.args[0]) if e.args else type(e).__name__)
        return {"result": result, "events": self._drain()}

    def c_hello(self, a): return {"service": "campusos", "version": "0.1.0", "backend": self.runner.name,
                                  "factions": [s["faction"] for s in self.ledger.summary()]}

    def c_exec_shell(self, a):
        return self.shell.exec(a.get("line", ""), a.get("content"))

    def c_run_lab(self, a):
        lab_id = a.get("lab_id")
        if a.get("start"):
            return {"files": self.labs.start(self.vfs, lab_id)}
        return self.labs.grade(self.vfs, lab_id)

    def c_snapshot_save(self, a):
        return self.snapshot()

    def c_snapshot_load(self, a):
        self.load_snapshot(a.get("snapshot"))
        return {"loaded": True}

    def c_record_action(self, a):
        s = self.ledger.record(a.get("faction"), a.get("direction"), a.get("visibility", "private"),
                               a.get("magnitude", 1.0))
        self.emit("reputation_changed", {"standing": s})
        return {"standing": s, "informant_payoff": self.ledger.informant_payoff()}

    def c_reputation(self, a):
        return {"standings": self.ledger.summary(), "informant_payoff": self.ledger.informant_payoff()}

    def c_npc_interact(self, a):
        npc = self.npcs.get(a.get("npc"))
        if npc is None:
            raise CommandError("unknown npc")
        t = a.get("t")
        if not isinstance(t, int) or isinstance(t, bool) or t < 0:
            raise CommandError("t must be a non-negative integer (in-game minutes)")
        loc = a.get("jules_location")
        if not isinstance(loc, str):
            raise CommandError("jules_location required")
        r = npc.interact(t, loc, a.get("kind", ""), a.get("tone", "kind"), bool(a.get("pushy", False)))
        for e in r.pop("events"):
            d = dict(e); self.emit(d.pop("type"), d)
        for eff in r.get("reputation_effects", []):
            self.ledger.record(eff["faction"], eff["direction"], eff["visibility"], eff["magnitude"])
        return r

    def c_npc_position(self, a):
        npc = self.npcs.get(a.get("npc"))
        if npc is None:
            raise CommandError("unknown npc")
        t = a.get("t")
        if not isinstance(t, int) or isinstance(t, bool) or t < 0:
            raise CommandError("t must be a non-negative integer")
        return {"npc": npc.id, "location": npc.position_at(t)}

    def c_defender_ingest(self, a):
        evs = a.get("events") if "events" in a else [a.get("event")]
        if not isinstance(evs, list) or len(evs) > 100:
            raise CommandError("events must be a list of at most 100")
        alerts = []
        for e in evs:
            for al in self.defender.ingest(e):
                al = dict(al); self.emit(al.pop("type"), al); alerts.append(al)
        return {"alerts": len(alerts)}

    def c_defender_train(self, a):
        return self.defender.learn(a.get("name"), a.get("sequence"))

    # -- snapshots (UE SaveGame-shaped JSON) ---------------------------
    def snapshot(self) -> dict:
        return {"schema": SNAPSHOT_SCHEMA, "vfs": self.vfs.snapshot(), "cwd": self.shell.cwd,
                "labs": self.labs.state(), "reputation": self.ledger.to_dict(),
                "npcs": {k: v.to_dict() for k, v in self.npcs.items()},
                "defender": self.defender.to_dict()}

    def load_snapshot(self, snap: Any) -> None:
        if not isinstance(snap, dict) or snap.get("schema") != SNAPSHOT_SCHEMA:
            raise CommandError("unsupported snapshot schema")
        if len(json.dumps(snap)) > MAX_SNAPSHOT_CHARS:
            raise CommandError("snapshot too large")
        # Build everything first so a bad snapshot can't half-apply.
        vfs = VirtualFS.from_snapshot(snap["vfs"])
        ledger = ReputationLedger.from_dict(snap["reputation"])
        npcs = {k: make_mara() for k in ("mara",)}
        for k, d in snap["npcs"].items():
            if k not in npcs:
                raise CommandError("unknown npc in snapshot")
            npcs[k].load(d)
        defender = Defender(self.net, seed=False)
        defender.load(snap["defender"])
        labs = LabEngine(self.runner, self.emit)
        labs.load_state(snap["labs"])
        self.vfs, self.ledger, self.npcs, self.defender, self.labs = vfs, ledger, npcs, defender, labs
        self.shell = self._new_shell()
        cwd = snap.get("cwd")
        if isinstance(cwd, str) and self.vfs.is_dir(cwd):
            self.shell.cwd = cwd
