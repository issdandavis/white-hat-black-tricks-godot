p='ingame_ide.gd'; s=open(p).read()
if 'api.presence = presence' not in s:
    s=s.replace('	return api.start(core, opts)','	api.presence = presence\n	return api.start(core, opts)',1)
open(p,'w').write(s)
p='ide_api_server.gd'; s=open(p).read()
s=s.replace('return {"ok": true, "subscription": id, "seq": core.last_seq()}','return {"ok": true, "subscription": id, "seq": target.last_seq()}',1)
s=s.replace('return {"ok": true, "events": evs, "seq": core.last_seq()}','return {"ok": true, "events": evs, "seq": (_subs[id].get("core", core) as IdeCore).last_seq()}',1)
open(p,'w').write(s)
print('ok')
