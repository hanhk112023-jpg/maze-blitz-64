#!/usr/bin/env python3
"""Run the public sample from the bounty and check the expected output."""
import subprocess
import sys

SAMPLE_IN = (
    "2\n"
    "4 5\n"
    "S.#..\n"
    "..#..\n"
    ".#..E\n"
    ".....\n"
    "3 3\n"
    "S#E\n"
    "###\n"
    "...\n"
)
EXPECTED = "8\n-1\n"

if __name__ == "__main__":
    proc = subprocess.run(
        [sys.executable, "main.py"], input=SAMPLE_IN.encode(),
        capture_output=True,
    )
    got = proc.stdout.decode()
    assert proc.returncode == 0, f"exit {proc.returncode}: {proc.stderr!r}"
    assert got == EXPECTED, f"got {got!r}, expected {EXPECTED!r}"
    print("sample OK:", repr(got))
