def _dial_run(n, adj, s, nb):
    inf = 268435456  # 1 << 28 > 25000 * 127; stays 1-limb int
    d_arr = [inf] * n
    d_arr[s] = 0
    if not adj[s]:
        return d_arr
    mask = nb - 1
    buckets = [[] for _ in range(nb)]
    b_app = [b.append for b in buckets]
    bits = [1 << i for i in range(nb)]
    buckets[0].append(s)
    bm = 1
    cur_d = 0
    while True:
        idx = cur_d & mask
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
                        b_append(e)
                else:
                    v = e & 32767
                    nd = cur_d + (e >> 15)
                    if nd < d_arr[v]:
                        d_arr[v] = nd
                        ni = nd & mask
                        b_app[ni](v)
                        bm |= bits[ni]
        bm ^= bits[idx]
        if not bm:
            break
        hi = bm >> (idx + 1)
        if hi:
            cur_d += (hi & -hi).bit_length()
        else:
            cur_d += (mask - idx) + (bm & -bm).bit_length()
    return d_arr


def solve(n, adj, qs, qt, srcs, max_w=127):
    nb = 64 if max_w <= 63 else 128
    d_by_s = [None] * n
    for s in srcs:
        d_by_s[s] = _dial_run(n, adj, s, nb)
    vals = map(list.__getitem__, map(d_by_s.__getitem__, qs), qt)
    return ("\n".join(["-1" if d == 268435456 else str(d) for d in vals]) + "\n").encode()
