"""Replay and independently check the coverage of the one-exception search."""

import argparse, os, subprocess, tempfile, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from itertools import combinations

if not __debug__:
    raise RuntimeError("Run with assertions")
p = argparse.ArgumentParser()
p.add_argument("--workers", type=int, default=4)
p.add_argument("--summary", action="store_true")
a = p.parse_args()
partitions = {n: 1 for n in range(4, 26)}
partitions.update({26: 16, 27: 48})
tasks = [(n, i, m) for n, m in partitions.items() for i in range(m)]
records = json.loads(Path("receipts/defect.json").read_text())
assert [tuple(row[:3]) for row in records] == tasks
assert all(len(row) == 5 and row[3] >= row[4] >= 0 for row in records)


def compile_code(flags):
    subprocess.run(
        [
            os.getenv("CXX", "g++"),
            "-std=c++17",
            "-O3",
            "-pthread",
            "-Wall",
            "-Wextra",
            "-Werror",
            *flags,
            "scripts/defect.cpp",
            "-o",
            str(exe),
        ],
        check=True,
    )


def replay(task):
    n, i, m = task
    line = subprocess.check_output([str(exe), *map(str, task)], text=True).split()
    v, nodes, leaves, seconds = line
    assert int(v) == n
    return [n, i, m, int(nodes), int(leaves)]


def control():
    # Allow 16-cycles to check that the program finds a connected example.
    r = subprocess.run([str(exe), "22"], capture_output=True, text=True)
    data = r.stdout.split()
    assert r.returncode == 2 and len(data) == 23 and data[-1] == "WITNESS"
    masks = [int(s, 16) for s in data[:-1]]
    assert all(0 <= m < 2**22 for m in masks)
    V = range(22)
    G = [{y for y in V if m >> y & 1} for m in masks]
    assert len(G[0]) == 2 and min(map(len, G[1:])) >= 3
    assert all(x not in G[x] and all(x in G[y] for y in G[x]) for x in V)
    seen = {0}
    for _ in V:
        seen |= set.union(*(G[x] for x in seen))
    assert len(seen) == 22

    def exists(k):
        for x in V:
            paths = [(x,)]
            for _ in range(k // 2):
                paths = [s + (w,) for s in paths for w in G[s[-1]] if w not in s]
            for y in range(x + 1, 22):
                centers = [set(s[1:-1]) for s in paths if s[-1] == y]
                if any(s.isdisjoint(t) for s, t in combinations(centers, 2)):
                    return True
        return False

    assert not exists(4) and not exists(8) and exists(16)
    print("PASS 22-vertex control without C4/C8 and with C16")


if not a.summary:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "check"
        compile_code(["-DDROP_C16"])
        control()
        compile_code([])
        with ThreadPoolExecutor(a.workers) as pool:
            assert list(pool.map(replay, tasks)) == records
print("order parts calls_including_repeated_prefixes terminals")
for n, m in partitions.items():
    part = [r for r in records if r[0] == n]
    assert len(part) == m
    print(n, m, sum(r[3] for r in part), sum(r[4] for r in part))
print("PASS", len(tasks), "tasks, all orders 4 through 27")
