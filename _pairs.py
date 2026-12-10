from _collections import deque
from _heapq import heappop, heappush
from _operator import lshift, or_
from itertools import repeat


class _JsonCtx:
    strict = False
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None


def _bidir_pair(adj, rev, s, t, df, db, inf):
    if s == t:
        return 0
    if not adj[s] or not rev[t]:
        return -1
    tf = [s]
    tb = [t]
    tf_app = tf.append
    tb_app = tb.append
    df[s] = s
    db[t] = t
    hf = [s]
    hb = [t]
    best_sh = inf
    pop = heappop
    push = heappush
    _len = len

    while hf and hb:
        if (hf[0] & ~32767) + (hb[0] & ~32767) >= best_sh:
            break
        if _len(hf) <= _len(hb):
            x = pop(hf)
            u = x & 32767
            if x != df[u]:
                continue
            du = x - u
            if du >= best_sh:
                break
            for e in adj[u]:
                nx = du + e
                v = e & 32767
                dv = df[v]
                if nx < dv:
                    if dv == inf:
                        tf_app(v)
                    df[v] = nx
                    push(hf, nx)
                    bv = db[v]
                    if bv != inf:
                        cand = (nx - v) + (bv - v)
                        if cand < best_sh:
                            best_sh = cand
        else:
            x = pop(hb)
            u = x & 32767
            if x != db[u]:
                continue
            du = x - u
            if du >= best_sh:
                break
            for e in rev[u]:
                nx = du + e
                v = e & 32767
                dv = db[v]
                if nx < dv:
                    if dv == inf:
                        tb_app(v)
                    db[v] = nx
                    push(hb, nx)
                    fv = df[v]
                    if fv != inf:
                        cand = (nx - v) + (fv - v)
                        if cand < best_sh:
                            best_sh = cand
    for v in tf:
        df[v] = inf
    for v in tb:
        db[v] = inf
    return -1 if best_sh == inf else best_sh >> 15


def solve(raw, n, m):
    import _json

    INF = 1 << 75
    lines = raw.splitlines()
    q_lines = lines[1 + m : 1 + m + int(lines[0].split()[2])]
    uniq_lines = set(q_lines)
    if len(uniq_lines) > 64:
        return None
    trans = bytes.maketrans(b" \t\r", b",  ")
    eb = b",".join(lines[1 : 1 + m])
    s = "[" + eb.translate(trans).decode("ascii") + "]"
    try:
        edge_toks, end = _json.make_scanner(_JsonCtx())(s, 0)
        if end != len(s):
            edge_toks = list(map(int, b" ".join(lines[1 : 1 + m]).split()))
    except (ValueError, StopIteration):
        edge_toks = list(map(int, b" ".join(lines[1 : 1 + m]).split()))
    adj = [[] for _ in range(n)]
    rev = [[] for _ in range(n)]
    us_l = edge_toks[0::3]
    vs_l = edge_toks[1::3]
    w_sh = list(map(lshift, edge_toks[2::3], repeat(15)))
    deque(map(list.append, map(adj.__getitem__, us_l), map(or_, w_sh, vs_l)), 0)
    deque(map(list.append, map(rev.__getitem__, vs_l), map(or_, w_sh, us_l)), 0)
    df = [INF] * n
    db = [INF] * n
    cache = {}
    for line in uniq_lines:
        sb, tb = line.split()
        ans_i = _bidir_pair(adj, rev, int(sb), int(tb), df, db, INF)
        cache[line] = str(ans_i).encode()
    return b"\n".join(map(cache.__getitem__, q_lines)) + b"\n"
