from _heapq import heappop, heappush


def solve(n: int, adj: list[list[int]], qs: list[int], qt: list[int], srcs: list[int]) -> bytes:
    INF = 1 << 75
    pop = heappop
    push = heappush
    d_by_s: list[list[int] | None] = [None] * n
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
    return out.encode()
