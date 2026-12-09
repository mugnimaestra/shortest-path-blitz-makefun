from _heapq import heappop, heappush


def solve(n: int, adj: list[list[int]], qs: list[int], qt: list[int], srcs: list[int]) -> bytes:
    INF = 1 << 75
    pop = heappop
    push = heappush
    q = len(qs)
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
                        if adj[v] or v == tgt:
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
                        if adj[v] or v in tgts:
                            push(heap, nx)
            for idx in qidxs:
                dv = d_arr[qt[idx]]
                ans[idx] = "-1" if dv == INF else str(dv >> 15)
        for v in touched:
            d_arr[v] = INF
    return ("\n".join(ans) + "\n").encode()
