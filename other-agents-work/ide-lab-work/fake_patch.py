p='tests/fake_api.py'; s=open(p).read()
s=s.replace('''        self.calls = []
        self.lock = threading.Lock()
''', '''        self.calls = []
        self.lock = threading.Lock()
        # embodied agents (mirrors IdePresence): sessions -> character -> station
        self.embodied = False
        self.stations = {"desk": "", "desk2": ""}
        self.sessions = {}
        self.characters = {}
        self.labs_started = []
        self._n = 0
''', 1)
s=s.replace('''    def dispatch(self, method, p, client):
        self.calls.append((method, p, client))
''', '''    def presence(self, method, p, client):
        sid = p.get("session", "")
        if method == "spawn_character":
            self._n += 1
            cid, sid = "agent%d" % self._n, "sess%d" % self._n
            self.characters[cid] = {"station": "", "name": p.get("name", client)}
            self.sessions[sid] = cid
            return {"ok": True, "session": sid, "character": cid, "seated": False}
        if method == "list_stations":
            return {"ok": True, "stations": [{"id": k, "free": v == "", "occupant": v} for k, v in self.stations.items()]}
        if sid not in self.sessions:
            return {"ok": False, "error": "no_session", "detail": "call spawn_character first"}
        cid = self.sessions[sid]
        ch = self.characters[cid]
        if method == "sit":
            st = p.get("station") or next((k for k, v in self.stations.items() if v == ""), "")
            if not st:
                return {"ok": False, "error": "no_free_station"}
            if self.stations.get(st, None) is None:
                return {"ok": False, "error": "unknown_station"}
            if self.stations[st] not in ("", cid):
                return {"ok": False, "error": "station_occupied"}
            if ch["station"] and ch["station"] != st:
                self.stations[ch["station"]] = ""
            self.stations[st] = cid
            ch["station"] = st
            return {"ok": True, "station": st, "character": cid, "seated": True}
        if method == "stand":
            if ch["station"]:
                self.stations[ch["station"]] = ""
            ch["station"] = ""
            return {"ok": True, "seated": False}
        if method == "session_status":
            return {"ok": True, "session": sid, "character": cid, "station": ch["station"], "seated": bool(ch["station"])}
        if method == "leave_session":
            self.presence("stand", p, client)
            del self.sessions[sid]
            return {"ok": True, "left": sid}
        return None

    def dispatch(self, method, p, client):
        self.calls.append((method, p, client))
        if self.embodied:
            if method in ("spawn_character", "claim_character", "leave_session", "list_stations", "session_status", "sit", "stand"):
                return self.presence(method, p, client)
            sid = p.get("session", "")
            if sid not in self.sessions:
                return {"ok": False, "error": "no_session", "detail": "call spawn_character first"}
            if not self.characters[self.sessions[sid]]["station"]:
                return {"ok": False, "error": "not_seated", "detail": "sit at a PC first"}
            if method == "lab_list":
                return {"ok": True, "labs": [{"id": "last_bus"}, {"id": "intro_python_01"}, {"id": "harbornet_diag_00"}]}
            if method == "lab_start":
                self.labs_started.append(p.get("lab"))
                self.ev("lab_started", {"lab": p.get("lab")})
                return {"ok": True, "lab": p.get("lab")}
            if method == "lab_status":
                return {"ok": True, "active": self.labs_started[-1] if self.labs_started else ""}
            if method in ("lab_submit", "lab_hint", "lab_language", "lab_close", "terminal"):
                return {"ok": True, "method": method}
''', 1)
open(p,'w').write(s)
print('ok')
