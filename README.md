# shortest-path-blitz-makefun

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/mugnimaestra/shortest-path-blitz-makefun/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/mugnimaestra/shortest-path-blitz-makefun/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact Python 3.13 single-source shortest path solver for directed graphs with non-negative integer edge weights.

## Run it

```sh
python3.13 main.py
```

`main.py` reads the case and answers `M = 0` itself. It then imports only the solver tier the case
needs, so a run compiles only that tier:

- `_pairs.py`: few distinct query pairs repeated many times (bidirectional Dijkstra per pair).
- `_dial.py`: at most 8 sources and every weight at most 127 (128-bucket Dial).
- `_few.py`: at most 8 sources, any weights (Dijkstra that reuses an earlier source's tight edges).
- `_many.py`: more than 8 sources (Dijkstra per source that stops at its last target).

---

<sub>Entered on [make.fun](https://make.fun/?ref=hqdncz9k&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
