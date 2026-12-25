"""Recompile and replay the structural bounds for a minimal counterexample."""

import os, subprocess, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

if not __debug__:
    raise RuntimeError("Assertions required")


def replay(pair):
    h, s = pair
    output = subprocess.check_output([str(exe), str(h), str(s)], text=True)
    assert output == Path(f"receipts/completions/{h}_{s}.txt").read_text(), pair
    values = output.splitlines()
    assert values[0].startswith("DONE 0 ")
    _, _, bases, states, aux = values[0].split()
    assert int(bases) == int(values[1].split()[0]) and sum(map(int, values[1].split())) == int(
        states
    )
    return list(map(int, [h, s, 3 * h + s, aux, bases, states]))


tasks = [(h, s) for h in range(8, 16) for s in range(max(32 - 3 * h, 8 if h >= 11 else 1), 10)]
with tempfile.TemporaryDirectory() as td:
    exe = Path(td) / "check"
    for name, params, log in [
        ("deficit", [12, 6], "deficit6"),
        ("peel", [22, 8], "peel8"),
        ("completion", [], None),
    ]:
        subprocess.run(
            [
                os.getenv("CXX", "g++"),
                "-std=c++17",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                "-pthread",
                f"scripts/{name}.cpp",
                "-o",
                str(exe),
            ],
            check=True,
        )
        if log:
            out = subprocess.check_output([str(exe), *map(str, params)], text=True)
            assert out == Path(f"receipts/{log}.log").read_text()
            rows = [list(map(int, line.split())) for line in out.splitlines()]
            assert not any(rows[10][1:6])
            if name == "peel":
                assert not any(rows[15][1:8])
            print("PASS", name, params)
    with ThreadPoolExecutor(int(os.getenv("JOBS", "4"))) as pool:
        data = list(pool.map(replay, tasks))
    print("h s n retained auxiliary graphs / assignments / recursion calls")
    for item in data:
        print(*item)
    print(
        "PASS",
        len(tasks),
        "cases",
        sum(i[-2] for i in data),
        "assignments",
        sum(i[-1] for i in data),
        "calls",
    )
