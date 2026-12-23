p='tools.py'; s=open(p).read()
s=s.replace('r = self.client.call("subscribe", {"events": events})', 'r = self.client.call("subscribe", dict({"session": self.session} if self.session else {}, events=events))',1)
s=s.replace('return self.client.call("poll_events", {"subscription": self._sub[0], "since": int(args.get("since", 0)),\n                                                    "wait_ms": wait}', 'return self.client.call("poll_events", dict({"session": self.session} if self.session else {}, subscription=self._sub[0],\n                                                    since=int(args.get("since", 0)), wait_ms=wait)}',1)
open(p,'w').write(s)
