import posix as os


def _small(raw, n, m):
    t = list(map(int, raw.split()))
    qs = 3 + 3 * m
    adj = [[] for _ in range(n)]
    for i in range(3, qs, 3):
        adj[t[i]].append((t[i + 1], t[i + 2]))
    inf = 1 << 60
    dist = {}
    for s in set(t[qs::2]):
        d = [inf] * n
        d[s] = 0
        q = [s]
        inq = bytearray(n)
        for u in q:
            inq[u] = 0
            for v, w in adj[u]:
                if (nd := d[u] + w) < d[v]:
                    d[v] = nd
                    if not inq[v]:
                        inq[v] = 1
                        q.append(v)
        dist[s] = d
    ans = [
        "-1" if (v := dist[s][dst]) == inf else str(v)
        for s, dst in zip(t[qs::2], t[qs + 1 :: 2])
    ]
    return ("\n".join(ans) + "\n").encode()


def main():
    name = os.listdir("/input")[0]
    fd = os.open("/input/" + name, os.O_RDONLY)
    raw = os.read(fd, 1 << 24)
    os.close(fd)
    nl = raw.find(b"\n")
    n, m, q = map(int, raw[:nl].split())
    if m == 0:
        b = raw[nl + 1 :].split()
        out = b"\n".join([b"0" if s == t else b"-1" for s, t in zip(b[::2], b[1::2])]) + b"\n"
    elif max(n, m, q) <= 256:
        out = _small(raw, n, m)
    else:
        import sys
        sys.path.insert(0, __file__.rpartition("/")[0])
        from _core import solve
        out = solve(raw, n, m, q)
    fd = os.open("/output/" + name[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    while out:
        out = out[os.write(fd, out) :]
    os.close(fd)


if __name__ == "__main__":
    main()
    os._exit(0)
