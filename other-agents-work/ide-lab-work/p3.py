p='ide_api_server.gd'; s=open(p).read()
def rep(a,b):
    global s
    assert a in s, a
    s=s.replace(a,b,1)
rep('"subscribe", "unsubscribe", "poll_events"]', '"subscribe", "unsubscribe", "poll_events",\n\t"lab_list", "lab_start", "lab_status", "lab_submit", "lab_hint", "lab_language", "lab_close", "terminal"]\n## Embodied agents: these manage the session\'s character and seat; every other method needs a seated character.\nconst PRESENCE_METHODS := ["spawn_character", "claim_character", "leave_session", "list_stations", "session_status", "sit", "stand"]')
rep('var core: IdeCore\n', 'var core: IdeCore\nvar presence: IdePresence = null   # set by IngameIde.start_api: agents must be seated characters\n')
rep('''func dispatch(method: String, params: Dictionary, client := "agent", conn: Dictionary = {}) -> Dictionary:
	calls += 1
	if not method in METHODS:''', '''func dispatch(method: String, params: Dictionary, client := "agent", conn: Dictionary = {}) -> Dictionary:
	calls += 1
	var target := core
	if presence != null:
		if method in PRESENCE_METHODS:
			var pr = presence.call(method, params, client)
			return pr
		if not method in METHODS:
			return {"ok": false, "error": "unknown_method", "detail": method}
		var sc := presence._seated_core(str(params.get("session", "")))
		if not sc["ok"]:
			return {"ok": false, "error": sc["error"], "detail": sc["detail"]}
		target = sc["core"]
		if not client.begins_with(str(presence.characters[sc["character"]]["name"])):
			client = "%s (%s)" % [presence.characters[sc["character"]]["name"], client]
	if not method in METHODS:''')
rep('''			_subs[id] = {"events": ev, "client": client}''', '''			_subs[id] = {"events": ev, "client": client, "core": target}''')
rep('''			var evs := core.events_since(since, _subs[id]["events"])
			var wait''', '''			var evs: Array = (_subs[id].get("core", core) as IdeCore).events_since(since, _subs[id]["events"])
			var wait''')
rep('''	var evs := core.events_since(int(w["since"]), _subs[w["sub"]]["events"])
	if not evs.is_empty() or now >= int(w["deadline"]):
		_reply_rpc(c, w["id"], {"ok": true, "events": evs, "seq": core.last_seq()})''', '''	var wc: IdeCore = _subs[w["sub"]].get("core", core)
	var evs := wc.events_since(int(w["since"]), _subs[w["sub"]]["events"])
	if not evs.is_empty() or now >= int(w["deadline"]):
		_reply_rpc(c, w["id"], {"ok": true, "events": evs, "seq": wc.last_seq()})''')
rep('''	return core.execute(method, params, "api", client)''', '''	return target.execute(method, params, "api", client)''')
open(p,'w').write(s)
print('ok')
