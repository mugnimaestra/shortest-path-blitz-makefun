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


def solve(n: int, adj: list[list[int]], qs: list[int], qt: list[int], srcs: list[int]) -> bytes:
    d_by_s: list[list[int] | None] = [None] * n
    for s in srcs:
        d_by_s[s] = _dial_128(n, adj, s)
    vals = map(list.__getitem__, map(d_by_s.__getitem__, qs), qt)
    return ("\n".join(["-1" if d == 268435456 else str(d) for d in vals]) + "\n").encode()
