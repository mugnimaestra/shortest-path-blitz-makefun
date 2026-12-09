import gc
import posix
import sys

gc.disable()


def _solve_few(n: int, adj: list[list[int]], qs: list[int], qt: list[int], srcs: list[int]) -> bytes:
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

    d_by_s: list[list[int] | None] = [None] * n
    prev_dists: list[list[int]] = []
    for s in srcs:
        d_arr = [INF] * n
        d_arr[s] = s
        if not adj[s]:
            d_by_s[s] = d_arr
            continue

        d0 = None
        best_d0s = INF
        for pd in prev_dists:
            pds = pd[s]
            if pds < best_d0s:
                best_d0s = pds
                d0 = pd

        heap: list[int] | None = None
        if d0 is not None:
            d0s = best_d0s - s
            for e in adj[s]:
                if d0s + e == d0[e & 32767]:
                    in_tight = bytearray(n)
                    in_tight[s] = 1
                    stack = [s]
                    sa = stack.append
                    b_edges: list[int] = []
                    ba = b_edges.append
                    while stack:
                        u = stack.pop()
                        d0u = d0[u] - u
                        for e2 in adj[u]:
                            t = d0u + e2
                            v = e2 & 32767
                            if t == d0[v]:
                                if not in_tight[v]:
                                    in_tight[v] = 1
                                    d_arr[v] = t - d0s
                                    sa(v)
                            else:
                                ba(t)
                    heap = []
                    for t in b_edges:
                        v = t & 32767
                        if not in_tight[v]:
                            nx = t - d0s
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

    vals = map(list.__getitem__, map(d_by_s.__getitem__, qs), qt)
    return ("\n".join(["-1" if d == INF else str(d >> 15) for d in vals]) + "\n").encode()


def _write(name: str, data: bytes) -> None:
    fd = posix.open("/output/" + name, posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 0o644)
    while data:
        data = data[posix.write(fd, data) :]
    posix.close(fd)


def main() -> None:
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
        _write(out_name, b"\n".join([b"0" if s == t else b"-1" for s, t in zip(toks_b[::2], toks_b[1::2])]) + b"\n")
        return

    sys.dont_write_bytecode = True
    sys.path.insert(0, __file__.rpartition("/")[0])

    if q >= 512:
        tail_lines = raw[-2048:].splitlines()[1:]
        if len(tail_lines) >= 64 and len(set(tail_lines)) <= 48:
            from _pairs import solve as solve_pairs

            out = solve_pairs(raw, n, m)
            if out is not None:
                _write(out_name, out)
                return

    import _json
    from itertools import islice

    class _JsonCtx:
        strict = False
        object_hook = None
        object_pairs_hook = None
        parse_float = float
        parse_int = int
        parse_constant = None

    s = "[" + raw.strip().translate(bytes.maketrans(b" \n\t\r", b",,, ")).decode("ascii") + "]"
    try:
        toks, end = _json.make_scanner(_JsonCtx())(s, 0)
        if end != len(s):
            toks = list(map(int, raw.split()))
    except (ValueError, StopIteration):
        toks = list(map(int, raw.split()))
    q_start = 3 + 3 * m
    adj: list[list[int]] = [[] for _ in range(n)]
    ws = toks[5:q_start:3]
    for u, v, w in zip(islice(toks, 3, q_start, 3), islice(toks, 4, q_start, 3), ws):
        adj[u].append((w << 15) | v)
    qs = toks[q_start::2]
    qt = toks[q_start + 1 :: 2]
    srcs = list(dict.fromkeys(qs))

    if len(srcs) > 8:
        from _many import solve

        _write(out_name, solve(n, adj, qs, qt, srcs))
    elif max(ws[:64]) <= 127 and max(ws) <= 127:
        from _dial import solve

        _write(out_name, solve(n, adj, qs, qt, srcs))
    else:
        _write(out_name, _solve_few(n, adj, qs, qt, srcs))


if __name__ == "__main__":
    main()
    posix._exit(0)
