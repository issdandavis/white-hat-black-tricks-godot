"""Leases (who may write where), stored as one JSON file per key under <world>/leases/.

Keys: "region:r1_0" (claimed explicitly) and "seam:r0_0|r1_0" (taken automatically when an op changes
something inside the seam band between two regions, or claimed explicitly). All reads/writes of lease
files happen under one global flock (<world>/leases/.lock), so claim races have exactly one winner.
A lease is live until `expires` (epoch seconds); heartbeats push `expires` forward; anyone may take
over an expired lease.
"""
import json
import os
import secrets
import time

from .errors import BadInput, LeaseConflict, SeamConflict
from .locks import atomic_write_json, file_lock


def _fname(key):
    return key.replace(":", "__").replace("|", "--") + ".json"


class Leases:
    def __init__(self, world_dir, now=time.time, lock_timeout=30.0):
        self.dir = os.path.join(world_dir, "leases")
        self.lock_path = os.path.join(self.dir, ".lock")
        self.now = now
        self.lock_timeout = lock_timeout

    def lock(self):
        return file_lock(self.lock_path, timeout=self.lock_timeout)

    def _path(self, key):
        return os.path.join(self.dir, _fname(key))

    def _read(self, key):
        try:
            with open(self._path(key), encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return None
        except json.JSONDecodeError:
            return None  # a half-written file can't happen (atomic replace); treat junk as free

    def _all(self):
        out = []
        if not os.path.isdir(self.dir):
            return out
        for n in sorted(os.listdir(self.dir)):
            if n.endswith(".json") and not n.startswith("."):
                try:
                    with open(os.path.join(self.dir, n), encoding="utf-8") as f:
                        out.append(json.load(f))
                except (OSError, json.JSONDecodeError):
                    continue
        return out

    def live(self, lease):
        return lease is not None and lease["expires"] > self.now()

    # ---- unlocked helpers (caller holds self.lock()) -------------------------------------------
    def holder_unlocked(self, key):
        lz = self._read(key)
        return lz if self.live(lz) else None

    def take_unlocked(self, key, agent, ttl=None, expires=None, note=None):
        cur = self._read(key)
        now = self.now()
        if self.live(cur) and cur["agent"] != agent:
            cls = SeamConflict if key.startswith("seam:") else LeaseConflict
            what = "seam" if key.startswith("seam:") else "region"
            raise cls(f"{what} {key.split(':', 1)[1]} is held by {cur['agent']} for another "
                      f"{cur['expires'] - now:.0f}s", key=key, holder=cur["agent"],
                      expires_in=round(cur["expires"] - now, 1))
        renew = self.live(cur) and cur["agent"] == agent
        exp = expires if expires is not None else now + float(ttl)
        lease = {
            "key": key, "agent": agent,
            "token": cur["token"] if renew else secrets.token_hex(8),
            "acquired": cur["acquired"] if renew else now,
            "expires": max(exp, cur["expires"]) if renew else exp,
            "heartbeat": now,
        }
        if note:
            lease["note"] = note
        atomic_write_json(self._path(key), lease)
        return lease

    def drop_unlocked(self, key, agent=None, force=False):
        cur = self._read(key)
        if cur is None:
            return False
        if not force and agent is not None and cur["agent"] != agent and self.live(cur):
            raise LeaseConflict(f"{key} is held by {cur['agent']}, not {agent}", key=key, holder=cur["agent"])
        try:
            os.unlink(self._path(key))
        except FileNotFoundError:
            return False
        return True

    # ---- locked API ------------------------------------------------------------------------------
    def claim(self, key, agent, ttl):
        if ttl <= 0:
            raise BadInput("ttl must be > 0 seconds")
        with self.lock():
            return self.take_unlocked(key, agent, ttl=ttl)

    def holder(self, key):
        with self.lock():
            return self.holder_unlocked(key)

    def heartbeat(self, agent, ttl, prefixes=("region:", "seam:")):
        """Extend every live lease the agent holds by ttl from now. Returns the refreshed leases."""
        if ttl <= 0:
            raise BadInput("ttl must be > 0 seconds")
        out = []
        with self.lock():
            now = self.now()
            for lz in self._all():
                if lz["agent"] == agent and self.live(lz) and lz["key"].startswith(tuple(prefixes)):
                    lz["expires"] = max(lz["expires"], now + ttl)
                    lz["heartbeat"] = now
                    atomic_write_json(self._path(lz["key"]), lz)
                    out.append(lz)
        return out

    def release(self, agent, keys):
        done = []
        with self.lock():
            for k in keys:
                cur = self._read(k)
                if cur and cur["agent"] == agent:
                    self.drop_unlocked(k, agent)
                    done.append(k)
        return done

    def list(self, include_expired=True):
        with self.lock():
            out = []
            now = self.now()
            for lz in self._all():
                lz = dict(lz)
                lz["live"] = lz["expires"] > now
                lz["expires_in"] = round(lz["expires"] - now, 1)
                if include_expired or lz["live"]:
                    out.append(lz)
            return out
