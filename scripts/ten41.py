"""Replay n=41, h=10. The cap on recursion calls is zero (disabled)."""

import argparse, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if not __debug__:
    raise RuntimeError("Assertions required")

opt = argparse.ArgumentParser()
opt.add_argument("--workers", type=int, default=4)
opt.add_argument("--summary", action="store_true")
a = opt.parse_args()
r = Path("receipts/h10")
parts = 64
assert set(r.iterdir()) == {r / f"{i}.log" for i in range(parts)}


def run(i):
    raw = (r / f"{i}.log").read_text()
    if not a.summary:
        real = subprocess.check_output(
            [str(exe), "10", "11", "0", str(i), str(parts)], text=True
        )
        assert real == raw, i
    header, counts = raw.splitlines()
    tag, part, assignments, states = header.split()
    d = list(map(int, counts.split()))
    assert tag == "DONE" and int(part) == i and int(assignments) == 199937
    assert len(d) == 41 and min(d) >= 0 and sum(d) == int(states)
    assert d[0] == len(range(i, int(assignments), parts))
    return d


with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "low"
    if not a.summary:
        subprocess.run(
            [
                os.getenv("CXX", "g++"),
                "-O3",
                "-std=c++17",
                "-pthread",
                "-Wall",
                "-Wextra",
                "-Werror",
                "scripts/narrow.cpp",
                "-o",
                str(exe),
            ],
            check=True,
        )
    with ThreadPoolExecutor(a.workers) as pool:
        rows = list(pool.map(run, range(parts)))
    profile = list(map(sum, zip(*rows)))
    assert profile[0] == 199937 and sum(profile) == 875932096
    print("n=41 h=10 s=11", *profile)
    print("PASS", parts, "parts", profile[0], "assignments", sum(profile), "calls")
