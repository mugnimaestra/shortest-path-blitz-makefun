import posix


def _write(name: str, data: bytes) -> None:
    fd = posix.open("/output/" + name, posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 0o644)
    while data:
        data = data[posix.write(fd, data) :]
    posix.close(fd)


def _dial_128(n: int, adj: list[list[int]], s: int) -> list[int]:
    inf = 268435456  # 1 << 28 > 25000 * 127; stays 1-limb int
    d_arr = [inf] * n
    d_arr[s] = 0
    if not adj[s]:
        return d_arr
    buckets: list[list[int]] = [[] for _ in range(128)]
    bits = [1 << i for i in range(128)]
    buckets[0].append(s)
    bm = 1
    cur_d = 0
    while True:
        idx = cur_d & 127
        b = buckets[idx]
        b_pop = b.pop
        b_append = b.append
        while b:
            u = b_pop()
            if d_arr[u] != cur_d:
                continue
            for e in adj[u]:
                if e < 32768:
                    if cur_d < d_arr[e]:
                        d_arr[e] = cur_d
                        if adj[e]:
                            b_append(e)
                else:
                    v = e & 32767
                    nd = cur_d + (e >> 15)
                    if nd < d_arr[v]:
                        d_arr[v] = nd
                        if adj[v]:
                            ni = nd & 127
                            buckets[ni].append(v)
                            bm |= bits[ni]
        bm ^= bits[idx]
        if not bm:
            break
        hi = bm >> (idx + 1)
        if hi:
            cur_d += (hi & -hi).bit_length()
        else:
            cur_d += (127 - idx) + (bm & -bm).bit_length()
    return d_arr


def _bidir_pair(
    adj: list[list[int]],
    rev: list[list[int]],
    s: int,
    t: int,
    df: list[int],
    db: list[int],
    inf: int,
) -> int:
    if s == t:
        return 0
    if not adj[s] or not rev[t]:
        return -1
    tf = [s]
    tb = [t]
    df[s] = s
    db[t] = t
    hf = [s]
    hb = [t]
    best = inf
    from _heapq import heappop as pop, heappush as push

    while hf and hb:
        if (hf[0] >> 15) + (hb[0] >> 15) >= best:
            break
        if len(hf) <= len(hb):
            x = pop(hf)
            u = x & 32767
            if x != df[u]:
                continue
            du = x - u
            if (du >> 15) >= best:
                break
            for e in adj[u]:
                nx = du + e
                v = e & 32767
                dv = df[v]
                if nx < dv:
                    if dv == inf:
                        tf.append(v)
                    df[v] = nx
                    push(hf, nx)
                    bv = db[v]
                    if bv != inf:
                        cand = (nx >> 15) + (bv >> 15)
                        if cand < best:
                            best = cand
        else:
            x = pop(hb)
            u = x & 32767
            if x != db[u]:
                continue
            du = x - u
            if (du >> 15) >= best:
                break
            for e in rev[u]:
                nx = du + e
                v = e & 32767
                dv = db[v]
                if nx < dv:
                    if dv == inf:
                        tb.append(v)
                    db[v] = nx
                    push(hb, nx)
                    fv = df[v]
                    if fv != inf:
                        cand = (nx >> 15) + (fv >> 15)
                        if cand < best:
                            best = cand
    for v in tf:
        df[v] = inf
    for v in tb:
        db[v] = inf
    return -1 if best == inf else best


def solve() -> None:
    files = posix.listdir("/input")
    in_name = files[0]
    for f in files:
        if f.endswith(".in"):
            in_name = f
            break
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"

    fd = posix.open("/input/" + in_name, posix.O_RDONLY)
    raw = b""
    while chunk := posix.read(fd, 1 << 22):
        raw += chunk
    posix.close(fd)

    nl = raw.find(b"\n")
    h_toks = raw[:nl].split()
    n = int(h_toks[0])
    m = int(h_toks[1])
    q = int(h_toks[2])

    if m == 0:
        toks_b = raw[nl + 1 :].split()
        out_b = b"\n".join([b"0" if s == t else b"-1" for s, t in zip(toks_b[::2], toks_b[1::2])]) + b"\n"
        _write(out_name, out_b)
        return

    from _collections import deque
    from _heapq import heappop as pop, heappush as push
    from _operator import lshift, or_
    from itertools import repeat

    INF = 1 << 75

    # O(1) probe on query tail to catch repeated-pair workloads without converting all Q tokens
    if q >= 512:
        tail_lines = raw[-2048:].splitlines()[1:]
        if len(tail_lines) >= 64 and len(set(tail_lines)) <= 48:
            lines = raw.splitlines()
            q_lines = lines[1 + m :]
            uniq_lines = set(q_lines)
            if len(uniq_lines) <= 64:
                edge_toks = list(map(int, b" ".join(lines[1 : 1 + m]).split()))
                adj: list[list[int]] = list(map(list, repeat((), n)))
                rev: list[list[int]] = list(map(list, repeat((), n)))
                us_l = edge_toks[0::3]
                vs_l = edge_toks[1::3]
                w_sh = list(map(lshift, edge_toks[2::3], repeat(15)))
                deque(map(list.append, map(adj.__getitem__, us_l), map(or_, w_sh, vs_l)), 0)
                deque(map(list.append, map(rev.__getitem__, vs_l), map(or_, w_sh, us_l)), 0)
                df = [INF] * n
                db = [INF] * n
                cache: dict[bytes, bytes] = {}
                for line in uniq_lines:
                    sb, tb = line.split()
                    ans_i = _bidir_pair(adj, rev, int(sb), int(tb), df, db, INF)
                    cache[line] = str(ans_i).encode()
                out_b = b"\n".join(map(cache.__getitem__, q_lines)) + b"\n"
                _write(out_name, out_b)
                return

    toks = list(map(int, raw.split()))
    q_start = 3 + 3 * m
    adj = list(map(list, repeat((), n)))
    ws = toks[5:q_start:3]
    small_w = max(ws[:64]) <= 127 and max(ws) <= 127
    deque(
        map(
            list.append,
            map(adj.__getitem__, toks[3:q_start:3]),
            map(or_, map(lshift, ws, repeat(15)), toks[4:q_start:3]),
        ),
        0,
    )

    qs = toks[q_start::2]
    qt = toks[q_start + 1 :: 2]
    srcs = list(dict.fromkeys(qs))

    if len(srcs) <= 8:
        d_by_s: list[list[int] | None] = [None] * n
        if small_w:
            for s in srcs:
                d_by_s[s] = _dial_128(n, adj, s)
            vals = map(list.__getitem__, map(d_by_s.__getitem__, qs), qt)
            out = "\n".join(["-1" if d == 268435456 else str(d) for d in vals]) + "\n"
        else:
            prev_dists: list[list[int]] = []
            for s in srcs:
                if not adj[s]:
                    d_arr = [INF] * n
                    d_arr[s] = s
                    d_by_s[s] = d_arr
                    continue

                d0 = None
                best_d0s = INF
                for pd in prev_dists:
                    pds = pd[s]
                    if pds < best_d0s:
                        best_d0s = pds
                        d0 = pd

                d_arr = [INF] * n
                d_arr[s] = s
                use_bellman = False
                if d0 is not None:
                    d0s = best_d0s - s
                    for e in adj[s]:
                        if d0s + e == d0[e & 32767]:
                            use_bellman = True
                            break

                if use_bellman and d0 is not None:
                    offset = best_d0s - s
                    in_tight = bytearray(n)
                    in_tight[s] = 1
                    stack = [s]
                    sa = stack.append
                    b_edges: list[int] = []
                    ba = b_edges.append
                    while stack:
                        u = stack.pop()
                        d0u = d0[u] - u
                        for e in adj[u]:
                            t = d0u + e
                            v = e & 32767
                            if t == d0[v]:
                                if not in_tight[v]:
                                    in_tight[v] = 1
                                    d_arr[v] = t - offset
                                    sa(v)
                            else:
                                ba(t)
                    heap: list[int] = []
                    for t in b_edges:
                        v = t & 32767
                        if not in_tight[v]:
                            nx = t - offset
                            if nx < d_arr[v]:
                                d_arr[v] = nx
                                if adj[v]:
                                    push(heap, nx)
                else:
                    heap = [s]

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
                            if adj[v]:
                                push(heap, nx)

                d_by_s[s] = d_arr
                prev_dists.append(d_arr)

            vals = map(list.__getitem__, map(d_by_s.__getitem__, qs), qt)
            out = "\n".join(["-1" if d == INF else str(d >> 15) for d in vals]) + "\n"

        _write(out_name, out.encode())
        return

    # Many-sources path (e.g. small disconnected components / 200+ sources)
    ans = ["0"] * q
    by_s: dict[int, list[int]] = {}
    for i, (s, t) in enumerate(zip(qs, qt)):
        if s != t:
            lst = by_s.get(s)
            if lst is None:
                by_s[s] = [i]
            else:
                lst.append(i)

    d_arr = [INF] * n
    touched: list[int] = []
    t_append = touched.append
    for s, qidxs in by_s.items():
        if not adj[s]:
            for idx in qidxs:
                ans[idx] = "-1"
            continue
        touched.clear()
        d_arr[s] = s
        t_append(s)
        heap = [s]
        if len(qidxs) == 1:
            tgt = qt[qidxs[0]]
            while heap:
                x = pop(heap)
                u = x & 32767
                if x != d_arr[u]:
                    continue
                if u == tgt:
                    break
                du = x - u
                for e in adj[u]:
                    nx = du + e
                    v = e & 32767
                    dv = d_arr[v]
                    if nx < dv:
                        if dv == INF:
                            t_append(v)
                        d_arr[v] = nx
                        push(heap, nx)
            dv = d_arr[tgt]
            ans[qidxs[0]] = "-1" if dv == INF else str(dv >> 15)
        else:
            tgts = {qt[idx] for idx in qidxs}
            rem = len(tgts)
            while heap:
                x = pop(heap)
                u = x & 32767
                if x != d_arr[u]:
                    continue
                if u in tgts:
                    rem -= 1
                    if rem == 0:
                        break
                du = x - u
                for e in adj[u]:
                    nx = du + e
                    v = e & 32767
                    dv = d_arr[v]
                    if nx < dv:
                        if dv == INF:
                            t_append(v)
                        d_arr[v] = nx
                        push(heap, nx)
            for idx in qidxs:
                dv = d_arr[qt[idx]]
                ans[idx] = "-1" if dv == INF else str(dv >> 15)
        for v in touched:
            d_arr[v] = INF

    _write(out_name, ("\n".join(ans) + "\n").encode())

