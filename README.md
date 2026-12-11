# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Tuapaaas/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Tuapaaas/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Exact shortest-path solver for up to 64 mazes per test (each up to
120×120), Python 3.13, standard library only, no network. `main.py`
reads the only `.in` file in `/input` and writes the answers, one per
line (minimum 4-directional steps from `S` to `E`, or `-1`), to the
matching `.out` file in `/output`.

## Algorithm

Bit-parallel BFS with a scalar fallback for narrow frontiers:

- Each maze is packed into a single Python `int`, one bit per cell.
  The raw grid bytes go through `bytes.translate` (`.`/`S`/`E` → `1`,
  everything else → `0`) and `int(..., 2)`, so packing happens in C.
  The newline ending each row becomes a wall bit, giving a row stride
  of `C+1`; left/right shifts therefore can never wrap into the next
  row, and no separate edge masking is needed.
- A whole BFS layer is then a few C-speed big-int operations:
  `frontier = ((f<<1)|(f>>1)|(f<<stride)|(f>>stride)) & avail`,
  where `avail` is the set of open, unvisited cells. This explores
  wide frontiers (open grids, random mazes) far faster than a
  per-cell deque BFS.
- The one case bitsets lose is a long narrow corridor: thousands of
  layers with a frontier of one cell, each layer still costing
  O(area) big-int work. Every 128 layers the solver checks the
  frontier width; if it is narrow relative to the maze area, it hands
  over to a scalar BFS that continues from the same visited set
  (the visited mask is expanded into a `bytearray` seen-array, walls
  pre-marked, so the scalar loop is a tight neighbour scan).

The solver is deterministic and exact: BFS layering guarantees the
first time the frontier contains `E`, the layer count is the minimum
number of steps.

## How to run

Grading mode (default): place one `<id>.in` file in `/input`, run

```
python3 main.py
```

and read `/output/<id>.out`. For local testing, `MAZE_INPUT` and
`MAZE_OUTPUT` environment variables override the input/output paths.

## Local test results

- All 3 kit examples (`ex1-brief`, `ex2-edges`, `p1-practice`) match
  the reference outputs exactly.
- Cross-checked against a plain deque BFS on 446 random/structured
  mazes (sizes 2×2 up to 120×120, wall densities 0–60%, including
  unreachable exits and serpentine corridors that trigger the scalar
  handover): all answers identical.
- Timing on synthetic worst cases near the 250,000-cell cap
  (best of 5, local Python 3.12): 17× serpentine 120×120 ≈ 61 ms,
  17× random (p=0.25) 120×120 ≈ 14 ms, 17× open 120×120 ≈ 13 ms,
  64× random 62×62 ≈ 8 ms — all well under the 0.75 s per-test cap
  including interpreter startup (~28 ms end-to-end on the examples).

Referral: [make.fun](https://make.fun/?referral_code=apaan-tu)
