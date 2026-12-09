#!/usr/bin/env python3
"""Fastest Python maze solver — make.fun bounty entry.

Reads a batch of 2D grid mazes and writes one line per maze: the minimum
number of 4-directional steps from 'S' to 'E', or -1 if unreachable.

Input format
------------
Line 1: integer T (1..64). Each maze begins with 'R C' (2<=R,C<=120),
then R lines of C chars: '.' open, '#' wall, 'S' start, 'E' exit.

Invocation
----------
* stdin mode (sample check):  python3 main.py < batch.in
  reads the batch from stdin, writes answers to stdout.
* file mode (grader): python3 main.py with case files under
  $MAKEFUN_INPUT_DIR (default /input) as <id>.in; writes <id>.out
  files to $MAKEFUN_OUTPUT_DIR (default /output), one answer per line.

Speed: level-by-level BFS over a flat bytes grid, a bytearray for visited
flags, no per-cell objects, early exit the moment 'E' is reached.
"""

import os
import sys

WALL = 35  # ord('#')
START = 83  # ord('S')
EXIT = 69  # ord('E')


def solve_one(grid, n, cols, start, goal):
    """Shortest path length on flat grid bytes, or -1."""
    if start < 0 or goal < 0:
        return -1
    if start == goal:
        return 0
    visited = bytearray(n)
    visited[start] = 1
    rows = n // cols
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for idx in frontier:
            r, c = divmod(idx, cols)
            # up
            if r:
                nb = idx - cols
                if not visited[nb] and grid[nb] != WALL:
                    if nb == goal:
                        return dist
                    visited[nb] = 1
                    append(nb)
            # down
            if r + 1 < rows:
                nb = idx + cols
                if not visited[nb] and grid[nb] != WALL:
                    if nb == goal:
                        return dist
                    visited[nb] = 1
                    append(nb)
            # left
            if c:
                nb = idx - 1
                if not visited[nb] and grid[nb] != WALL:
                    if nb == goal:
                        return dist
                    visited[nb] = 1
                    append(nb)
            # right
            if c + 1 < cols:
                nb = idx + 1
                if not visited[nb] and grid[nb] != WALL:
                    if nb == goal:
                        return dist
                    visited[nb] = 1
                    append(nb)
        frontier = nxt
    return -1


def solve_batch(data):
    """Parse one batch (bytes) and return the answer lines (bytes)."""
    toks = data.split()
    if not toks:
        return b""
    it = iter(toks)
    t = int(next(it))
    out = []
    for _ in range(t):
        rows = int(next(it))
        cols = int(next(it))
        grid = b"".join(next(it) for _ in range(rows))
        n = rows * cols
        start = grid.find(b"S")
        goal = grid.find(b"E")
        out.append(str(solve_one(grid, n, cols, start, goal)).encode())
    return b"\n".join(out) + (b"\n" if out else b"")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        names = []
    cases = [nm for nm in names if nm.endswith(".in")]
    if cases:
        for nm in cases:
            with open(os.path.join(in_dir, nm), "rb") as fh:
                data = fh.read()
            result = solve_batch(data)
            out_path = os.path.join(out_dir, nm[:-3] + ".out")
            with open(out_path, "wb") as fh:
                fh.write(result)
            try:
                os.chmod(out_path, 0o644)
            except OSError:
                pass
    else:
        sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
