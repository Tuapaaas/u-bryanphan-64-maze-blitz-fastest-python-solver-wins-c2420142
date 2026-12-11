#!/usr/bin/env python3
"""64-Maze Blitz: fastest exact solver.

Bit-parallel BFS: each maze becomes one Python int, one bit per cell.
The newline at the end of every row becomes a wall bit, so the row
stride is C+1 and left/right shifts can never wrap into the next row.
A whole BFS layer is then a handful of C-speed big-int shifts/ands,
which beats a per-cell deque BFS by a wide margin on large mazes.
The one case bitsets lose is a long narrow corridor (thousands of
layers, frontier of one cell), so a narrow frontier hands over to a
scalar BFS that continues from the same visited set.

Grading I/O: read the only .in file in /input, write /output/<id>.out.
MAZE_INPUT / MAZE_OUTPUT env vars override the paths for local testing.
"""

import os

# Translate table: '.'/'S'/'E' -> '1' (open), everything else -> '0'.
# Feeding the translated bytes to int(..., 2) packs the maze into an
# int in C.  Bit order is reversed vs. file order, which is fine:
# neighbours stay neighbours under both +-1 and +-stride shifts.
_TABLE = bytes(49 if b in (46, 83, 69) else 48 for b in range(256))
# For the scalar fallback: wall/newline -> 1 (blocked), open -> 0.
_BLOCK = bytes(1 if b in (35, 10) else 0 for b in range(256))
# Expand one packed byte into 8 bytes of 0/1, LSB first.
_EXPAND = [bytes((b >> i) & 1 for i in range(8)) for b in range(256)]


def solve(data):
    """Return the list of answers (as strings) for one input file."""
    table = _TABLE
    nl = data.find(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    answers = []
    append = answers.append
    for _ in range(t):
        nl = data.find(b"\n", pos)
        sp = data.find(b" ", pos, nl)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        pos = nl + 1
        stride = cols + 1  # +1 for the newline wall bit
        end = pos + rows * stride
        grid = data[pos:end]
        pos = end
        nbits = len(grid)
        start_pos = nbits - 1 - grid.find(83)   # 'S', in bit coordinates
        target_pos = nbits - 1 - grid.find(69)  # 'E'
        open_mask = int(grid.translate(table), 2)
        append(str(_bfs(open_mask, 1 << start_pos, 1 << target_pos,
                        stride, grid, target_pos)))
    return answers


def _bfs(open_mask, frontier, target, stride, grid, target_pos):
    """Layer-by-layer bitset BFS; returns distance or -1.

    Bitset layers cost O(area) in C regardless of frontier width, so
    a long narrow corridor (frontier of 1 for thousands of layers) is
    cheaper per-cell in Python.  Every 128 layers, if the frontier is
    narrow relative to the maze area, hand over to scalar BFS.
    """
    avail = open_mask ^ frontier  # open cells not yet visited
    dist = 0
    narrow = len(grid) // 2500 or 1
    countdown = 128
    while frontier:
        if frontier & target:
            return dist
        frontier = (
            (frontier << 1)
            | (frontier >> 1)
            | (frontier << stride)
            | (frontier >> stride)
        ) & avail
        avail ^= frontier
        dist += 1
        countdown -= 1
        if not countdown:
            countdown = 128
            if frontier and frontier.bit_count() <= narrow:
                visited = open_mask ^ avail
                return _scalar(grid, visited, frontier, target_pos,
                               stride, dist)
    return -1


def _scalar(grid, visited, frontier, target_pos, stride, dist):
    """Continue BFS cell-by-cell from a narrow bitset frontier.

    Works in bit coordinates (reversed file order), where index j is
    bit j of the masks, so the visited mask expands straight into the
    seen array.  Walls and visited cells are pre-marked; a wall border
    of one stride on each end keeps neighbour indices in range.
    """
    nbits = len(grid)
    packed = visited.to_bytes((nbits + 7) // 8, "little")
    expanded = b"".join(_EXPAND[b] for b in packed)[:nbits]
    walls = grid[::-1].translate(_BLOCK)
    seen = bytearray(b"\x01" * stride)
    seen += (int.from_bytes(walls, "little")
             | int.from_bytes(expanded, "little")).to_bytes(nbits, "little")
    seen += b"\x01" * stride
    cells = []
    f = frontier
    while f:
        lsb = f & -f
        cells.append(lsb.bit_length() - 1 + stride)
        f ^= lsb
    target = target_pos + stride
    while cells:
        if target in cells:
            return dist
        nxt = []
        append = nxt.append
        for cur in cells:
            nb = cur - 1
            if not seen[nb]:
                seen[nb] = 1
                append(nb)
            nb = cur + 1
            if not seen[nb]:
                seen[nb] = 1
                append(nb)
            nb = cur - stride
            if not seen[nb]:
                seen[nb] = 1
                append(nb)
            nb = cur + stride
            if not seen[nb]:
                seen[nb] = 1
                append(nb)
        cells = nxt
        dist += 1
    return -1


def main():
    in_path = os.environ.get("MAZE_INPUT")
    out_path = os.environ.get("MAZE_OUTPUT")
    if not in_path:
        name = next(n for n in os.listdir("/input") if n.endswith(".in"))
        in_path = "/input/" + name
        out_path = "/output/" + name[:-3] + ".out"
    with open(in_path, "rb") as fh:
        data = fh.read()
    result = "\n".join(solve(data)) + "\n"
    with open(out_path, "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
