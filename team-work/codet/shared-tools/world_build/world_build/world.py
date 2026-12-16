"""World: the facade every agent (and the CLI) uses.

Concurrency model (see README "How parallel agents avoid conflicts"):
  * region lease  -> only the holder may append ops to that region's log
  * region flock  -> appends to one log are serialised across processes (one os.write + fsync per batch)
  * seam lease    -> any op that changes something inside the seam band (seam_width metres from a shared
                     edge/corner) must also hold the seam lease for that pair of regions; it is taken
                     automatically on first touch and lasts as long as the agent's region lease
  * lock order    -> region flock, then the global leases flock; never the other way round. Neighbour
                     logs are read lock-free (append-only + torn-tail tolerant), so no deadlocks.
"""
import copy
import json
import os
import re
import time

from . import checks as C
from . import model as M
from . import oplog as L
from . import ops as O
from .errors import BadInput, IntegrityError, NotLeaseHolder, OpRejected
from .leases import Leases
from .locks import atomic_write_json, file_lock, multi_lock

MAX_BATCH = 500
SNAP_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.\-]{0,63}$")
_verified = {}      # path -> (count, head_hash)
_state_cache = {}   # path -> (head_hash, state)


def init_world(world_dir, name="world", cols=3, rows=2, region_size=32.0, origin=(0.0, 0.0), seam_width=4.0,
               min_clearance=0.25, port_tolerance=0.5, npc_per_region=8, npc_total=64, default_ttl=300, seam_ttl=60,
               asset_root="", zone_types=None, path_kinds=None, assets=None, godot=None, extra=None):
    """Create a new world directory. Refuses to touch an existing world."""
    if os.path.exists(os.path.join(world_dir, "world.json")):
        raise BadInput(f"a world already exists at {world_dir}; pick a new directory")
    data = {
        "schema": M.SCHEMA, "name": name, "cols": cols, "rows": rows, "region_size": region_size,
        "origin": list(origin), "seam_width": seam_width, "min_clearance": min_clearance,
        "port_tolerance": port_tolerance, "default_ttl": default_ttl, "seam_ttl": seam_ttl,
        "npc_budget": {"per_region": npc_per_region, "total": npc_total},
        "asset_root": asset_root, "zone_types": zone_types or dict(M.DEFAULT_ZONE_TYPES),
        "path_kinds": path_kinds or list(M.DEFAULT_PATH_KINDS), "assets": assets or {},
        "godot": godot or {"asset_res_prefix": "res://world_build/assets/"},
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    if extra:
        data.update(extra)
    cfg = M.WorldConfig(data, root=world_dir)  # validates before anything is written
    if asset_root and not os.path.isdir(asset_root):
        raise BadInput(f"asset_root {asset_root!r} is not a directory")
    for sub in ("regions", "leases", "snapshots", "rules", "exports"):
        os.makedirs(os.path.join(world_dir, sub), exist_ok=True)
    for rid in cfg.region_ids():
        os.makedirs(os.path.join(world_dir, "regions", rid), exist_ok=True)
    atomic_write_json(os.path.join(world_dir, "world.json"), data)
    return World(world_dir)


class World:
    def __init__(self, world_dir, now=time.time, lock_timeout=30.0):
        self.dir = os.path.abspath(world_dir)
        self.cfg = M.load_config(self.dir)
        self.now = now
        self.lock_timeout = lock_timeout
        self.leases = Leases(self.dir, now=now, lock_timeout=lock_timeout)

    # ---- paths ------------------------------------------------------------------------------------
    def log_path(self, rid):
        return os.path.join(self.dir, "regions", rid, "ops.jsonl")

    def lock_path(self, rid):
        return os.path.join(self.dir, "regions", rid, ".lock")

    # ---- reading ----------------------------------------------------------------------------------
    def records(self, rid, tolerate_torn_tail=False):
        self.cfg.check_region(rid)
        return L.read_records(self.log_path(rid), tolerate_torn_tail=tolerate_torn_tail)

    def _verify_incremental(self, rid, recs):
        path = self.log_path(rid)
        cnt, hh = _verified.get(path, (0, L.GENESIS))
        if cnt > len(recs) or (cnt and recs[cnt - 1]["hash"] != hh):
            cnt, hh = 0, L.GENESIS
        tail = recs[cnt:]
        if tail:
            prev_seq = recs[cnt - 1]["seq"] if cnt else 0
            # verify the tail as a chain that starts after (prev_seq, hh)
            p, s = hh, prev_seq
            for i, r in enumerate(tail, cnt + 1):
                if r.get("seq") != s + 1 or r.get("prev") != p or L.record_hash(r) != r.get("hash"):
                    L.verify_records(recs, path)  # raises a precise IntegrityError
                    raise IntegrityError(f"{path}:{i}: integrity check failed", path=path)
                p, s = r["hash"], r["seq"]
            _verified[path] = (len(recs), p)
        return L.head(recs)

    def _state_from(self, rid, recs):
        path = self.log_path(rid)
        hseq, hh = L.head(recs)
        hit = _state_cache.get(path)
        if hit and hit[0] == hh:
            return copy.deepcopy(hit[1])
        st = None
        if hit:
            k = next((i for i, r in enumerate(recs) if r["hash"] == hit[0]), None)
            if k is not None and not any(r["type"] == "rollback" for r in recs[k + 1:]):
                st = copy.deepcopy(hit[1])
                for r in recs[k + 1:]:
                    O.apply_op(st, r["type"], r["args"], r["seq"], r["agent"])
        if st is None:
            st = O.replay(recs)
        _state_cache[path] = (hh, copy.deepcopy(st))
        return st

    def region_state(self, rid, upto=None, locked=True):
        """Effective state of one region (optionally as of seq `upto`)."""
        self.cfg.check_region(rid)
        if locked:
            with file_lock(self.lock_path(rid), shared=True, timeout=self.lock_timeout):
                recs = self.records(rid)
                self._verify_incremental(rid, recs)
        else:
            recs = self.records(rid, tolerate_torn_tail=True)
        if upto is not None:
            return O.replay(recs, upto=upto)
        return self._state_from(rid, recs)

    def neighbor_state(self, rid):
        """Lock-free read used during admission (avoids lock-order deadlocks between neighbours)."""
        recs = L.read_records(self.log_path(rid), tolerate_torn_tail=True)
        return self._state_from(rid, recs)

    # ---- leases -----------------------------------------------------------------------------------
    def claim(self, agent, rid, ttl=None):
        M.check_agent(agent)
        self.cfg.check_region(rid)
        return self.leases.claim(f"region:{rid}", agent, float(ttl or self.cfg.default_ttl))

    def claim_seam(self, agent, a, b, ttl=None):
        M.check_agent(agent)
        self.cfg.check_region(a)
        self.cfg.check_region(b)
        if b not in self.cfg.neighbors(a).values():
            raise BadInput(f"{a} and {b} are not neighbours, so they share no seam")
        key = M.seam_key(a, b)
        with self.leases.lock():
            held = [r for r in (a, b) if (h := self.leases.holder_unlocked(f"region:{r}")) and h["agent"] == agent]
            if not held:
                raise NotLeaseHolder(f"claim {a} or {b} first; a seam lease needs one of its two regions")
            return self.leases.take_unlocked(key, agent, ttl=float(ttl or self.cfg.default_ttl))

    def heartbeat(self, agent, ttl=None, include_seams=False):
        """Extend the agent's region leases (seams only if include_seams: auto seams are meant to lapse)."""
        M.check_agent(agent)
        return self.leases.heartbeat(agent, float(ttl or self.cfg.default_ttl),
                                     prefixes=("region:", "seam:") if include_seams else ("region:",))

    def release(self, agent, rid=None, seams_only=False):
        """Release a region (and the agent's seams touching it), only seams, or everything the agent holds."""
        M.check_agent(agent)
        mine = [lz["key"] for lz in self.leases.list() if lz["agent"] == agent]
        if rid:
            self.cfg.check_region(rid)
            seams = [k for k in mine if k.startswith("seam:") and rid in k[5:].split("|")]
            keys = seams if seams_only else seams + [k for k in mine if k == f"region:{rid}"]
        else:
            keys = [k for k in mine if k.startswith("seam:")] if seams_only else mine
        return self.leases.release(agent, keys)

    # ---- writing ----------------------------------------------------------------------------------
    def _resolve_region(self, items, region):
        if region:
            return self.cfg.check_region(region)
        for t, a, _ in items:
            pt = O.anchor_point(t, a)
            if pt is not None:
                return self.cfg.region_at(*pt)
        ids = [a["id"] for t, a, _ in items if a.get("id")]
        if ids:
            return self.find_region_of(ids[0])
        raise BadInput("cannot tell which region this op is for; pass --region")

    def find_region_of(self, item_id):
        hits = []
        for rid in self.cfg.region_ids():
            st = self.neighbor_state(rid)
            if item_id in st["entities"] or item_id in st["paths"] or item_id in st["npcs"] or \
                    any(z["id"] == item_id for z in st["zones"]):
                hits.append(rid)
        if not hits:
            raise BadInput(f"no entity/path/npc/zone with id {item_id!r} in any region")
        if len(hits) > 1:
            raise BadInput(f"id {item_id!r} exists in several regions ({', '.join(hits)}); pass --region")
        return hits[0]

    def _simulate(self, rid, recs, state, items, agent):
        """Dry-run the batch on a copy of the state. Returns (new_items, results, seams)."""
        existing = {r["op_id"]: r for r in recs if r.get("op_id")}
        working = copy.deepcopy(state)
        seq = L.head(recs)[0]
        new_items, results, seams, seen = [], [], set(), set()
        nb_cache = {}

        def nb_states(box):
            out = {}
            for d in self.cfg.seam_dirs_touched(rid, box):
                n = self.cfg.neighbor(rid, d)
                if n not in nb_cache:
                    nb_cache[n] = self.neighbor_state(n)
                out[n] = nb_cache[n]
            return out

        for idx, (t, a, op_id) in enumerate(items):
            if op_id is not None:
                if op_id in seen:
                    raise BadInput(f"op {idx}: op_id {op_id!r} appears twice in this batch")
                seen.add(op_id)
                if op_id in existing:
                    r = existing[op_id]
                    results.append({"index": idx, "duplicate": True, "seq": r["seq"], "op_id": op_id,
                                    "type": r["type"], "id": r["args"].get("id")})
                    continue
            seq += 1
            a = dict(a)
            if "id" in a and a["id"] is None:
                a["id"] = f"{O.ID_PREFIX[t]}-{rid}-{seq}"
            before = None
            if t == "rollback":
                if len(items) != 1:
                    raise BadInput("a rollback op must be submitted on its own")
                if a["to_seq"] >= seq:
                    raise BadInput(f"to_seq {a['to_seq']} must be lower than the region's head seq {seq - 1}")
                before = working
                working = O.replay(recs, upto=a["to_seq"])
                changed = O.changed_items(before, working)
            else:
                snap = _touched_before(working, t, a)
                try:
                    O.apply_op(working, t, a, seq, agent)
                except OpRejected as e:
                    raise OpRejected(f"op {idx} ({t}): {e.message}", index=idx, id=a.get("id"))
                changed = [(k, i, old, _lookup(working, k, i)) for (k, i, old) in snap]
            probs = []
            for kind, iid, old, new in changed:
                for it in (old, new):
                    if it is not None:
                        seams.update(self.cfg.seam_keys(rid, C.item_box(kind, it)))
                if new is not None and t != "rollback":
                    probs += [p for p in C.check_item(self.cfg, rid, working, kind, new,
                                                      nb_states(C.item_box(kind, new)))
                              if p["severity"] == "error"]
            if probs:
                raise OpRejected(f"op {idx} ({t}) rejected: " + "; ".join(p["message"] for p in probs),
                                 index=idx, problems=probs)
            new_items.append((t, a, op_id))
            results.append({"index": idx, "seq": seq, "op_id": op_id, "type": t, "id": a.get("id")})
        return new_items, results, seams

    def submit(self, agent, ops, region=None):
        """Validate and append a batch of ops to ONE region, all-or-nothing. Returns a result dict."""
        M.check_agent(agent)
        if isinstance(ops, dict):
            ops = [ops]
        if not isinstance(ops, list) or not ops:
            raise BadInput("ops must be a non-empty list of op objects")
        if len(ops) > MAX_BATCH:
            raise BadInput(f"at most {MAX_BATCH} ops per batch (got {len(ops)})")
        items = []
        for i, op in enumerate(ops):
            try:
                items.append(O.normalize_op(self.cfg, op))
            except BadInput as e:
                raise BadInput(f"op {i}: {e.message}", index=i)
        rid = self._resolve_region(items, region)
        with file_lock(self.lock_path(rid), timeout=self.lock_timeout):
            recs = self.records(rid)
            self._verify_incremental(rid, recs)
            state = self._state_from(rid, recs)
            new_items, results, seams = self._simulate(rid, recs, state, items, agent)
            with self.leases.lock():
                lz = self.leases.holder_unlocked(f"region:{rid}")
                if not lz or lz["agent"] != agent:
                    who = f"held by {lz['agent']}" if lz else "not claimed (or the lease expired)"
                    raise NotLeaseHolder(f"{agent} does not hold region {rid} ({who}); run `wb claim {rid}` first",
                                         region=rid, holder=lz["agent"] if lz else None)
                seam_exp = min(lz["expires"], self.now() + self.cfg.seam_ttl)
                for key in sorted(seams):
                    self.leases.take_unlocked(key, agent, expires=seam_exp)
            if seams and new_items:
                # neighbours may have changed their side of the seam before we got it: check again
                new_items, results, seams = self._simulate(rid, recs, state, items, agent)
            new = L.build_records(recs, new_items, agent, now=self.now())
            L.append_records(self.log_path(rid), new)
            head = new[-1]["seq"] if new else L.head(recs)[0]
        return {"region": rid, "agent": agent, "results": results, "seams": sorted(seams), "head_seq": head}

    def rollback(self, agent, rid, to_seq):
        return self.submit(agent, [{"type": "rollback", "to_seq": to_seq}], region=rid)

    def repair(self, rid):
        self.cfg.check_region(rid)
        with file_lock(self.lock_path(rid), timeout=self.lock_timeout):
            bak = L.repair_torn_tail(self.log_path(rid))
            _verified.pop(self.log_path(rid), None)
            recs = self.records(rid)
            L.verify_records(recs, self.log_path(rid))
            return bak

    # ---- whole world --------------------------------------------------------------------------------
    def verify(self):
        out = {}
        for rid in self.cfg.region_ids():
            try:
                with file_lock(self.lock_path(rid), shared=True, timeout=self.lock_timeout):
                    seq, h = L.verify_records(self.records(rid), self.log_path(rid))
                out[rid] = {"ok": True, "head_seq": seq, "head_hash": h}
            except IntegrityError as e:
                out[rid] = {"ok": False, "error": e.message}
        return out

    def snapshot(self, name=None, write=True, force=False):
        """Consistent snapshot: shared locks on every region (sorted order), then read + verify + replay."""
        rids = self.cfg.region_ids()
        regions = {}
        with multi_lock([self.lock_path(r) for r in rids], shared=True, timeout=self.lock_timeout):
            for rid in rids:
                recs = self.records(rid)
                seq, h = L.verify_records(recs, self.log_path(rid))
                regions[rid] = {"head_seq": seq, "head_hash": h, "bounds": list(self.cfg.bounds(rid)),
                                "state": self._state_from(rid, recs)}
        snap = {"schema": "world_build/snapshot/1", "world": self.cfg.raw, "name": name,
                "created": time.time(), "regions": regions}
        if write:
            name = name or time.strftime("snap-%Y%m%d-%H%M%S")
            if not SNAP_RE.match(name):
                raise BadInput(f"bad snapshot name {name!r}")
            snap["name"] = name
            p = os.path.join(self.dir, "snapshots", f"{name}.json")
            if os.path.exists(p) and not force:
                raise BadInput(f"snapshot {name} already exists; choose another name or pass --force")
            atomic_write_json(p, snap)
            snap["path"] = p
        return snap

    def load_snapshot(self, ref):
        p = ref if os.path.isfile(ref) else os.path.join(self.dir, "snapshots", f"{ref}.json")
        if not os.path.isfile(p):
            raise BadInput(f"no snapshot {ref!r} (looked for {p})")
        with open(p, encoding="utf-8") as f:
            snap = json.load(f)
        if snap.get("schema") != "world_build/snapshot/1":
            raise BadInput(f"{p} is not a world_build snapshot")
        return snap

    def status(self):
        leases = self.leases.list()
        regions = {}
        for rid in self.cfg.region_ids():
            recs = L.read_records(self.log_path(rid), tolerate_torn_tail=True)
            st = self._state_from(rid, recs)
            hold = next((lz for lz in leases if lz["key"] == f"region:{rid}" and lz["live"]), None)
            regions[rid] = {"holder": hold["agent"] if hold else None,
                            "expires_in": hold["expires_in"] if hold else None,
                            "head_seq": L.head(recs)[0], "entities": len(st["entities"]),
                            "paths": len(st["paths"]), "npcs": C.npc_total(st), "zones": len(st["zones"])}
        seams = [{"seam": lz["key"][5:], "holder": lz["agent"], "expires_in": lz["expires_in"]}
                 for lz in leases if lz["key"].startswith("seam:") and lz["live"]]
        return {"world": self.cfg.name, "dir": self.dir, "grid": [self.cfg.cols, self.cfg.rows],
                "region_size": self.cfg.region_size, "regions": regions, "seams": seams,
                "expired_leases": [lz["key"] for lz in leases if not lz["live"]]}


def _lookup(state, kind, iid):
    if kind == "zones":
        return next((z for z in state["zones"] if z["id"] == iid), None)
    return state[kind].get(iid)


def _touched_before(state, t, a):
    """[(kind, id, old_item_copy_or_None)] the op will touch, captured before applying it."""
    kind = {"place": "entities", "move": "entities", "remove": "entities", "add_path": "paths",
            "remove_path": "paths", "spawn_npc": "npcs", "remove_npc": "npcs", "paint_zone": "zones",
            "remove_zone": "zones"}[t]
    old = _lookup(state, kind, a["id"])
    return [(kind, a["id"], copy.deepcopy(old))]
