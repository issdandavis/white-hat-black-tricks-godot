p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
a=[k for k,l in enumerate(L) if l.strip()=='var q := s[i]'][0]
b=[k for k in range(a, a+40) if L[k].strip()=='return out' and L[k-1].strip()=='ok = false'][0]
print(a,b)
new = r'''		var q := s[i]
		var bs := String.chr(92)
		var triple := i + 2 < s.length() and s[i + 1] == q and s[i + 2] == q
		i += 3 if triple else 1
		var out := ""
		while i < s.length():
			var c := s[i]
			if c == bs:
				var n := s[i + 1] if i + 1 < s.length() else ""
				out += {"n": "\n", "t": "\t", "r": "\r"}.get(n, n)
				i += 2
				continue
			if triple and i + 2 < s.length() and s[i + 1] == q and s[i + 2] == q and c == q:
				i += 3
				return out
			if not triple and c == q:
				i += 1
				return out
			out += c
			i += 1
		ok = false
		return out'''.split('\n')
L[a:b+1] = new
open(p,'w').write('\n'.join(L))
