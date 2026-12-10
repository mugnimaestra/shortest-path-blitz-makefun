import posix as os


def _s(raw, n, m):
 t = list(map(int, raw.split()))
 q0 = 3 + 3 * m
 g = [[] for _ in range(n)]
 it = iter(t[3:q0])
 for u, v, w in zip(it, it, it): g[u].append((v, w))
 ds = {}
 for s in set(t[q0::2]):
  d, q, iq = {s: 0}, [s], {s}
  for u in q:
   iq.discard(u); du = d[u]
   for v, w in g[u]:
    nd = du + w
    if v not in d or nd < d[v]:
     d[v] = nd
     if v not in iq: iq.add(v); q.append(v)
  ds[s] = d
 return ("\n".join(str(ds[s].get(x, -1)) for s, x in zip(t[q0::2], t[q0+1::2])) + "\n").encode()


def main():
 nm = os.listdir("/input")[0]
 f = os.open("/input/" + nm, 0); raw = os.read(f, 1 << 24); os.close(f)
 nl = raw.find(b"\n"); n, m, q = map(int, raw[:nl].split())
 if m == 0:
  b = raw[nl+1:].split()
  out = b"\n".join([b"0" if s == t else b"-1" for s, t in zip(b[::2], b[1::2])]) + b"\n"
 elif max(n, m, q) <= 256:
  out = _s(raw, n, m)
 else:
  bd = __file__.rpartition("/")[0]
  f = os.open(bd + "/_core.py", 0); src = os.read(f, 1 << 16); os.close(f)
  ns = {"_os": os, "_bd": bd}; exec(src, ns); out = ns["solve"](raw, n, m, q)
 f = os.open("/output/" + nm[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 420)
 while out: out = out[os.write(f, out):]
 os.close(f)


if __name__ == "__main__": main(); os._exit(0)
