from _collections import deque
from _heapq import heappop, heappush
from _operator import lshift, or_
from itertools import repeat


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
    pop = heappop
    push = heappush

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


def solve(raw: bytes, n: int, m: int) -> bytes | None:
    INF = 1 << 75
    lines = raw.splitlines()
    q_lines = lines[1 + m : 1 + m + int(lines[0].split()[2])]
    uniq_lines = set(q_lines)
    if len(uniq_lines) > 64:
        return None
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
    return out_b
