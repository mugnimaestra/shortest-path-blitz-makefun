import posix
import sys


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

    # Each solver tier is its own module, so a run compiles only the tier it uses.
    sys.dont_write_bytecode = True  # the entry dir is read-only when graded
    sys.path.insert(0, __file__.rpartition("/")[0])  # -P keeps the entry dir off sys.path

    # O(1) probe on query tail to catch repeated-pair workloads without converting all Q tokens
    if q >= 512:
        tail_lines = raw[-2048:].splitlines()[1:]
        if len(tail_lines) >= 64 and len(set(tail_lines)) <= 48:
            from _pairs import solve as solve_pairs

            out = solve_pairs(raw, n, m)
            if out is not None:
                _write(out_name, out)
                return

    from _collections import deque
    from _operator import lshift, or_
    from itertools import repeat

    toks = list(map(int, raw.split()))
    q_start = 3 + 3 * m
    adj = list(map(list, repeat((), n)))
    ws = toks[5:q_start:3]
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

    if len(srcs) > 8:
        from _many import solve
    elif max(ws[:64]) <= 127 and max(ws) <= 127:  # the 64-weight probe skips the full max on big weights
        from _dial import solve
    else:
        from _few import solve
    _write(out_name, solve(n, adj, qs, qt, srcs))


if __name__ == "__main__":
    main()
    posix._exit(0)  # skip interpreter teardown; the output is already written unbuffered
