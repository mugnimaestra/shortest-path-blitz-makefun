import gc
import sys

gc.disable()
sys.dont_write_bytecode = True


class _JsonCtx:
    strict = False
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None


def _solve_few(n, adj, qs, qt, srcs):
    from _heapq import heappop, heappush

    INF = 1 << 75
    pop = heappop
    push = heappush
    _len = len

    step = n >> 7 or 1
    low = 0
    tot = 0
    for a in adj[::step]:
        tot += 1
        if _len(a) <= 1:
            low += 1
    use_deg1 = low * 16 >= tot

    d_by_s = [None] * n
    prev_dists = []
    for s in srcs:
        d_arr = [INF] * n
        d_arr[s] = s
        if not adj[s]:
            d_by_s[s] = d_arr
            continue

        heap = None
        if prev_dists:
            d0 = None
            best_d0s = INF
            for pd in prev_dists:
                pds = pd[s]
                if pds < best_d0s:
                    best_d0s = pds
                    d0 = pd

            if d0 is not None:
                d0s = best_d0s - s
                for e in adj[s]:
                    if d0s + e == d0[e & 32767]:
                        stack = [s]
                        spop = stack.pop
                        sa = stack.append
                        b_edges = []
                        ba = b_edges.append
                        while stack:
                            u = spop()
                            d0u = d0[u] - u
                            for e2 in adj[u]:
                                t = d0u + e2
                                v = e2 & 32767
                                if t == d0[v]:
                                    if d_arr[v] == INF:
                                        d_arr[v] = t - d0s
                                        sa(v)
                                elif d_arr[v] == INF:
                                    ba(t)
                        heap = []
                        for t in b_edges:
                            nx = t - d0s
                            v = t & 32767
                            if nx < d_arr[v]:
                                d_arr[v] = nx
                                if adj[v]:
                                    push(heap, nx)
                        break
        if heap is None:
            heap = [s]

        if use_deg1:
            while heap:
                x = pop(heap)
                u = x & 32767
                if x != d_arr[u]:
                    continue
                du = x - u
                for e in adj[u]:
                    nx = du + e
                    v = e & 32767
                    if nx < d_arr[v]:
                        d_arr[v] = nx
                        av = adj[v]
                        lv = _len(av)
                        if lv > 1:
                            push(heap, nx)
                        elif lv:
                            while True:
                                e2 = av[0]
                                nx = nx - v + e2
                                v = e2 & 32767
                                if nx >= d_arr[v]:
                                    break
                                d_arr[v] = nx
                                av = adj[v]
                                lv = _len(av)
                                if lv != 1:
                                    if lv:
                                        push(heap, nx)
                                    break
        else:
            while heap:
                x = pop(heap)
                u = x & 32767
                if x != d_arr[u]:
                    continue
                du = x - u
                for e in adj[u]:
                    nx = du + e
                    v = e & 32767
                    if nx < d_arr[v]:
                        d_arr[v] = nx
                        push(heap, nx)

        d_by_s[s] = d_arr
        prev_dists.append(d_arr)

    if len(qs) >= len(srcs) * n:
        s_by_s = [None] * n
        for s in srcs:
            s_by_s[s] = ["-1" if d == INF else str(d >> 15) for d in d_by_s[s]]
        return ("\n".join(map(list.__getitem__, map(s_by_s.__getitem__, qs), qt)) + "\n").encode()
    vals = map(list.__getitem__, map(d_by_s.__getitem__, qs), qt)
    return ("\n".join(["-1" if d == INF else str(d >> 15) for d in vals]) + "\n").encode()


def solve(raw, n, m, q):
    if q >= 512:
        tail_lines = raw[-2048:].splitlines()[1:]
        if len(tail_lines) >= 64 and len(set(tail_lines)) <= 48:
            from _pairs import solve as solve_pairs

            out = solve_pairs(raw, n, m)
            if out is not None:
                return out

    if len(raw) < 4096:
        toks = list(map(int, raw.split()))
    else:
        import _json

        trans = bytes.maketrans(b" \n\t\r", b",,, ")
        if raw[-1] == 10 and raw[-2] > 32:
            s = "[" + raw[:-1].translate(trans).decode("ascii") + "]"
        else:
            s = "[" + raw.strip().translate(trans).decode("ascii") + "]"
        try:
            toks, end = _json.make_scanner(_JsonCtx())(s, 0)
            if end != len(s):
                toks = list(map(int, raw.split()))
        except (ValueError, StopIteration):
            toks = list(map(int, raw.split()))

    q_start = 3 + 3 * m
    adj = [[] for _ in range(n)]
    ws = toks[5:q_start:3]
    for u, v, w in zip(toks[3:q_start:3], toks[4:q_start:3], ws):
        adj[u].append((w << 15) | v)
    qs = toks[q_start::2]
    qt = toks[q_start + 1 :: 2]
    srcs = list(dict.fromkeys(qs))

    if len(srcs) > 8:
        from _many import solve as solve_many

        return solve_many(n, adj, qs, qt, srcs)
    if max(ws[:64]) <= 127 and (max_w := max(ws)) <= 127:
        from _dial import solve as solve_dial

        return solve_dial(n, adj, qs, qt, srcs, max_w)
    return _solve_few(n, adj, qs, qt, srcs)
