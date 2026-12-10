import gc, sys
gc.disable()
sys.dont_write_bytecode = True


class _J:
    strict = False
    object_hook = object_pairs_hook = parse_constant = None
    parse_float, parse_int = float, int


def _pslow(raw, n, m):
    t = list(map(int, raw.split()))
    q0 = 3 + 3 * m
    adj = [[] for _ in range(n)]
    ws = t[5:q0:3]
    for u, v, w in zip(t[3:q0:3], t[4:q0:3], ws):
        adj[u].append((w << 15) + v - u)
    return adj, t[q0::2], t[q0 + 1 :: 2], (max(ws) if ws else 0)


def _solve_few(n, adj, qs, qt, srcs):
    from _heapq import heappop, heappush, heappushpop
    INF = 1 << 75
    pop, push, pp, _len = heappop, heappush, heappushpop, len
    step = n >> 7 or 1
    low = tot = 0
    for a in adj[::step]:
        tot += 1
        if _len(a) <= 1:
            low += 1
    use_deg1 = low * 16 >= tot
    d_by_s = [None] * n
    prev = []
    for s in srcs:
        d = [INF] * n
        d[s] = s
        if not adj[s]:
            d_by_s[s] = d
            continue
        heap = None
        if prev:
            d0 = None
            best = INF
            for pd in prev:
                pds = pd[s]
                if pds < best:
                    best, d0 = pds, pd
            if d0 is not None:
                d0s = best - s
                for e in adj[s]:
                    t = best + e
                    if t == d0[t & 32767]:
                        st = [s]
                        spop, sa = st.pop, st.append
                        be = []
                        ba = be.append
                        while st:
                            u = spop()
                            d0u = d0[u]
                            for e2 in adj[u]:
                                t2 = d0u + e2
                                v = t2 & 32767
                                if t2 == d0[v]:
                                    if d[v] == INF:
                                        d[v] = t2 - d0s
                                        sa(v)
                                elif d[v] == INF:
                                    ba(t2)
                        heap = []
                        for t2 in be:
                            nx = t2 - d0s
                            v = nx & 32767
                            if nx < d[v]:
                                d[v] = nx
                                if adj[v]:
                                    push(heap, nx)
                        break
        if heap is None:
            heap = [s]
        if not heap:
            d_by_s[s] = d
            prev.append(d)
            continue
        x = pop(heap)
        if use_deg1:
            while True:
                u = x & 32767
                if x == d[u]:
                    p = None
                    for e in adj[u]:
                        nx = x + e
                        v = nx & 32767
                        if nx < d[v]:
                            d[v] = nx
                            while _len(av := adj[v]) == 1:
                                nx += av[0]
                                v = nx & 32767
                                if nx >= d[v]:
                                    break
                                d[v] = nx
                            else:
                                if av:
                                    if p is None:
                                        p = nx
                                    else:
                                        push(heap, nx)
                    if p is not None:
                        x = pp(heap, p)
                        continue
                if not heap:
                    break
                x = pop(heap)
        else:
            while True:
                u = x & 32767
                if x == d[u]:
                    p = None
                    for e in adj[u]:
                        nx = x + e
                        v = nx & 32767
                        if nx < d[v]:
                            d[v] = nx
                            if p is None:
                                p = nx
                            else:
                                push(heap, nx)
                    if p is not None:
                        x = pp(heap, p)
                        continue
                if not heap:
                    break
                x = pop(heap)
        d_by_s[s] = d
        prev.append(d)
    if len(qs) >= len(srcs) * n:
        sb = [None] * n
        for s in srcs:
            sb[s] = ["-1" if v == INF else str(v >> 15) for v in d_by_s[s]]
        return ("\n".join(map(list.__getitem__, map(sb.__getitem__, qs), qt)) + "\n").encode()
    return ("\n".join(["-1" if v == INF else str(v >> 15) for v in map(list.__getitem__, map(d_by_s.__getitem__, qs), qt)]) + "\n").encode()


def solve(raw, n, m, q):
    if q >= 512:
        tl = raw[-2048:].splitlines()[1:]
        if len(tl) >= 64 and len(set(tl)) <= 48:
            from _pairs import solve as sp
            if (out := sp(raw, n, m)) is not None:
                return out
    if len(raw) < 4096:
        adj, qs, qt, mw = _pslow(raw, n, m)
    else:
        import _json
        scan = _json.make_scanner(_J())
        tr = bytes.maketrans(b" \n\t\r", b",,, ")
        pos, end = raw.find(b"\n") + 1, len(raw)
        adj = [[] for _ in range(n)]
        rem, qs, qt, mw = m, [], [], 0
        while pos < end:
            nxt = raw.find(b"\n", pos + 32768)
            if nxt == -1:
                ck, pos = raw[pos:].strip(), end
            else:
                ck, pos = raw[pos:nxt], nxt + 1
                if not ck or ck[0] <= 32 or ck[-1] <= 32:
                    ck = ck.strip()
            if not ck:
                continue
            s = "[" + ck.translate(tr).decode("ascii") + "]"
            try:
                t, se = scan(s, 0)
                if se != len(s):
                    t = list(map(int, ck.split()))
            except (ValueError, StopIteration):
                t = list(map(int, ck.split()))
            if rem:
                nt = len(t)
                ee = rem * 3 if nt > rem * 3 else nt
                if ee % 3:
                    adj, qs, qt, mw = _pslow(raw, n, m)
                    break
                ws = t[2:ee:3]
                if mw <= 127:
                    c = max(ws)
                    if c > mw:
                        mw = c
                for u, v, w in zip(t[0:ee:3], t[1:ee:3], ws):
                    adj[u].append((w << 15) + v - u)
                rem -= ee // 3
                if ee < nt:
                    qs.extend(t[ee::2])
                    qt.extend(t[ee + 1 :: 2])
            else:
                qs.extend(t[0::2])
                qt.extend(t[1::2])
    srcs = list(dict.fromkeys(qs))
    if len(srcs) > 8 or (q <= (n >> 3) and mw > 127):
        from _many import solve as sm
        return sm(n, adj, qs, qt, srcs)
    if mw <= 127:
        from _dial import solve as sd
        return sd(n, adj, qs, qt, srcs, mw)
    return _solve_few(n, adj, qs, qt, srcs)
