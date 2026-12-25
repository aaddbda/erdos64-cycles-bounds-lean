"""Check both deletion orders and the completions of n = 3h + 10.

The stored counts describe deterministic search trees, not isomorphism classes.
Use --summary for a rapid consistency pass on the logs alone.
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os, tempfile, subprocess, argparse

if not __debug__:
    raise RuntimeError("Enable assertions")
p = argparse.ArgumentParser()
p.add_argument("--workers", type=int, default=4)
p.add_argument("--summary", action="store_true")
args = p.parse_args()
r = Path("receipts")
# Counts of shards. All residue classes are required for every h.
split = {
    8: 8,
    9: 8,
    10: 8,
    11: 7,
    12: 5,
    13: 3,
    14: 2,
    15: 1,
    16: 1,
    17: 1,
    18: 1,
    19: 1,
    20: 1,
}


def check(log, exe, params):
    saved = log.read_text()
    if not args.summary:
        real = subprocess.check_output([str(tmp / exe), *map(str, params)], text=True)
        assert real == saved, (log, real[:200])
    return saved.splitlines()


def verify(args):
    h, s, i, m = args
    file = r / "extra" / f"{h}_{s}_{i}_{m}.txt"
    rows = check(file, "wide" if h >= 18 else "narrow", [h, s, 0, i, m])
    assert len(rows) == 2
    cmd, num, tot, states = rows[0].split()
    assert cmd == "DONE" and int(num) == i
    d = list(map(int, rows[1].split()))
    assert len(d) == 3 * h + s and sum(d) == int(states) and all(x >= 0 for x in d)
    return h, s, int(tot), d[0], int(states)


with tempfile.TemporaryDirectory() as path:
    tmp = Path(path)
    if not args.summary:
        for exe in ("refined", "reverse", "wide", "narrow"):
            subprocess.run(
                [
                    os.getenv("CXX", "g++"),
                    "-O3",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    "-std=c++17",
                    "-pthread",
                    "scripts/" + exe + ".cpp",
                    "-o",
                    str(tmp / exe),
                ],
                check=True,
            )
    for name, n in [("refined", 25), ("reverse", 24)]:
        rows = check(r / (name + "11.log"), name, [n, 11])
        assert len(rows) == n
        for v, line in enumerate(rows, 1):
            nums = list(map(int, line.split()))
            assert nums[0] == v and len(nums) == 11
            if v >= 21:
                assert not any(nums[1:10])
            if v >= 24:
                assert not any(nums[1:])
        print("PASS", name, "zero cases at (21, cap 10) and (24, cap 11)")
    tasks = [(h, 10, i, m) for h, m in split.items() for i in range(m)]
    with ThreadPoolExecutor(args.workers) as pool:
        totals = list(pool.map(verify, tasks))
    print("h s n shards assignments calls")
    for h, m in split.items():
        subset = [x for x in totals if x[0] == h]
        count = sum(x[3] for x in subset)
        assert count > 0 and all(x[2] == count for x in subset) and len(subset) == m
        print(h, 10, 3 * h + 10, m, count, sum(x[4] for x in subset))
    print(
        "PASS",
        len(split),
        "pairs",
        len(tasks),
        "shards",
        sum(x[3] for x in totals),
        "assignments",
        sum(x[4] for x in totals),
        "calls",
    )
