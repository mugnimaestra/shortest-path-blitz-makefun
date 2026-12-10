from _heapq import heappop, heappush, heappushpop


def solve(n, adj, qs, qt, srcs):
    pop, push, pushpop = heappop, heappush, heappushpop
    ans = ["0"] * len(qs)
    by_s = {}
    for i, (s, t) in enumerate(zip(qs, qt)):
        if s != t:
            lst = by_s.get(s)
            if lst is None:
                by_s[s] = [i]
            else:
                lst.append(i)

    d = [None] * n
    touched = []
    ta = touched.append
    for s, qidxs in by_s.items():
        if not adj[s]:
            for idx in qidxs:
                ans[idx] = "-1"
            continue
        touched.clear()
        d[s] = s
        ta(s)
        heap = []
        x = s
        if len(qidxs) == 1:
            tgt = qt[qidxs[0]]
            while True:
                u = x & 32767
                if x == d[u]:
                    if u == tgt:
                        break
                    pend = None
                    for e in adj[u]:
                        nx = x + e
                        v = nx & 32767
                        dv = d[v]
                        if dv is None or nx < dv:
                            if dv is None:
                                ta(v)
                            d[v] = nx
                            if adj[v] or v == tgt:
                                if pend is None:
                                    pend = nx
                                elif nx < pend:
                                    push(heap, pend)
                                    pend = nx
                                else:
                                    push(heap, nx)
                    if pend is not None:
                        x = pushpop(heap, pend)
                        continue
                if not heap:
                    break
                x = pop(heap)
            dv = d[tgt]
            ans[qidxs[0]] = "-1" if dv is None else str(dv >> 15)
        else:
            tgts = {qt[idx] for idx in qidxs}
            rem = len(tgts)
            while True:
                u = x & 32767
                if x == d[u]:
                    if u in tgts:
                        rem -= 1
                        if rem == 0:
                            break
                    pend = None
                    for e in adj[u]:
                        nx = x + e
                        v = nx & 32767
                        dv = d[v]
                        if dv is None or nx < dv:
                            if dv is None:
                                ta(v)
                            d[v] = nx
                            if adj[v] or v in tgts:
                                if pend is None:
                                    pend = nx
                                elif nx < pend:
                                    push(heap, pend)
                                    pend = nx
                                else:
                                    push(heap, nx)
                    if pend is not None:
                        x = pushpop(heap, pend)
                        continue
                if not heap:
                    break
                x = pop(heap)
            for idx in qidxs:
                dv = d[qt[idx]]
                ans[idx] = "-1" if dv is None else str(dv >> 15)
        for v in touched:
            d[v] = None
    return ("\n".join(ans) + "\n").encode()
