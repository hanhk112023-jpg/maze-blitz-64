#!/usr/bin/env python3
"""Correctness + speed tests for main.py (not part of the graded entry).

- Random mazes checked against an independent reference BFS.
- Edge cases: 2x2, adjacent S/E, unreachable, fully walled.
- Worst case: 64 mazes of 120x120, timed; must stay well under 0.75 s.
- File mode: /input/<id>.in -> /output/<id>.out via env vars.
- Determinism: two runs, byte-identical output.
"""
import os
import random
import subprocess
import sys
import tempfile
import time
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))


def ref_solve(grid, rows, cols):
    s = e = None
    for i, ch in enumerate(grid):
        if ch == "S":
            s = i
        elif ch == "E":
            e = i
    if s is None or e is None:
        return -1
    dist = {s: 0}
    q = deque([s])
    while q:
        i = q.popleft()
        if i == e:
            return dist[i]
        r, c = divmod(i, cols)
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                j = nr * cols + nc
                if grid[j] != "#" and j not in dist:
                    dist[j] = dist[i] + 1
                    q.append(j)
    return -1


def run_main(data, env=None):
    e = dict(os.environ)
    if env:
        e.update(env)
    p = subprocess.run(
        [sys.executable, os.path.join(HERE, "main.py")],
        input=data, capture_output=True, env=e,
    )
    assert p.returncode == 0, p.stderr
    return p.stdout


def gen_maze(rng, rows, cols, wall_p):
    cells = []
    for _ in range(rows * cols):
        cells.append("#" if rng.random() < wall_p else ".")
    s, e = rng.sample(range(rows * cols), 2)
    cells[s] = "S"
    cells[e] = "E"
    return ["".join(cells[i * cols:(i + 1) * cols]) for i in range(rows)]


def main():
    rng = random.Random(20261209)
    # --- random correctness vs reference ---
    batches = []
    for _ in range(30):
        t = rng.randint(1, 8)
        mazes = []
        for _ in range(t):
            rows = rng.randint(2, 30)
            cols = rng.randint(2, 30)
            mazes.append((rows, cols, gen_maze(rng, rows, cols, rng.random() * 0.5)))
        batches.append(mazes)
    # edge cases
    batches.append([
        (2, 2, ["SE", ".."]),
        (2, 2, ["S#", "#E"]),
        (1 + 1, 3, ["S#E", "..."]),  # 2x3, S blocked on top row
        (2, 120, ["S" + "." * 118 + "E", "." * 120]),
        (120, 2, ["S."] + [".."] * 118 + ["E."]),
    ])
    total = 0
    for mazes in batches:
        lines = [str(len(mazes))]
        expected = []
        for rows, cols, grid in mazes:
            lines.append(f"{rows} {cols}")
            lines.extend(grid)
            expected.append(str(ref_solve("".join(grid), rows, cols)))
        got = run_main(("\n".join(lines) + "\n").encode()).decode().split()
        assert got == expected, f"{got} != {expected}"
        total += len(mazes)
    print(f"correctness OK: {total} mazes vs reference BFS")

    # --- worst case: 64 x 120x120 ---
    lines = ["64"]
    for k in range(64):
        if k % 2 == 0:
            grid = [["."] * 120 for _ in range(120)]  # fully open
        else:
            grid = [["#" if rng.random() < 0.4 else "." for _ in range(120)]
                    for _ in range(120)]
        grid[0][0] = "S"
        grid[119][119] = "E"
        lines.append("120 120")
        lines.extend("".join(r) for r in grid)
    data = ("\n".join(lines) + "\n").encode()
    times = []
    outs = []
    for _ in range(5):
        t0 = time.perf_counter()
        out = run_main(data)
        times.append(time.perf_counter() - t0)
        outs.append(out)
    assert len(set(outs)) == 1, "non-deterministic output"
    print(f"worst case 64x120x120: {len(data)} bytes in, "
          f"times={[round(t, 3) for t in times]} s, "
          f"median={sorted(times)[2]:.3f} s (budget 0.75 s)")
    assert sorted(times)[2] < 0.75
    print("first answers:", outs[0].decode().split()[:6])

    # --- file mode ---
    with tempfile.TemporaryDirectory() as td:
        in_d, out_d = os.path.join(td, "in"), os.path.join(td, "out")
        os.makedirs(in_d)
        os.makedirs(out_d)
        open(os.path.join(in_d, "case1.in"), "w").write(
            "2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n")
        env = {"MAKEFUN_INPUT_DIR": in_d, "MAKEFUN_OUTPUT_DIR": out_d}
        p = subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                           capture_output=True, env={**os.environ, **env})
        assert p.returncode == 0, p.stderr
        got = open(os.path.join(out_d, "case1.out")).read()
        assert got == "8\n-1\n", repr(got)
        assert oct(os.stat(os.path.join(out_d, "case1.out")).st_mode & 0o777) == "0o644"
    print("file mode OK: /input/case1.in -> /output/case1.out, mode 0644")

    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
