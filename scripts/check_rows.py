"""Replay exhaustive row search and compare all deterministic case counts."""

import subprocess, os, tempfile, argparse, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from sat64 import cases
from control64 import verify

if not __debug__:
    raise RuntimeError("Run with assertions")


def compile_cpp(p, *flags):
    subprocess.run(
        [
            os.getenv("CXX", "g++"),
            "-std=c++17",
            "-pthread",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            *flags,
            "scripts/rows.cpp",
            "-o",
            str(p),
        ],
        check=True,
    )


def check(t):
    out = subprocess.check_output([str(prog), *map(str, t)], text=True).split()
    data = list(map(int, out[:-1]))
    assert len(data) == 5 and data[:3] == list(t) and data[3] > 0
    print(*data, "EXHAUSTED", flush=True)
    return data


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--workers", type=int, default=4)
    a.add_argument("--lo", type=int, default=28)
    a.add_argument("--hi", type=int, default=31)
    a.add_argument("--record", action="store_true")
    opt = a.parse_args()
    tasks = [t for n in range(opt.lo, opt.hi + 1) for t in cases(n) if t[1] <= 4]
    with tempfile.TemporaryDirectory() as td:
        prog = Path(td).resolve() / "search"
        compile_cpp(prog, "-DDROP_C16")
        cp = subprocess.run([str(prog), "24", "3", "1"], capture_output=True, text=True)
        parts = cp.stdout.split()
        assert cp.returncode == 2 and len(parts) == 25 and parts[-1] == "WITNESS", cp
        masks = [int(i, 16) for i in parts[:-1]]
        assert all(0 <= x < 1 << 24 and not x >> i & 1 for i, x in enumerate(masks))
        assert all(
            (x >> j & 1) == (y >> i & 1)
            for i, x in enumerate(masks)
            for j, y in enumerate(masks)
        )
        verify([(i, j) for i, x in enumerate(masks) for j in range(i + 1, 24) if (x >> j) & 1])
        compile_cpp(prog)
        with ThreadPoolExecutor(opt.workers) as pool:
            answers = sorted(pool.map(check, tasks[::-1]))
    for n in range(opt.lo, opt.hi + 1):
        f = Path("receipts") / f"rows{n}.json"
        rows = [x for x in answers if x[0] == n]
        if opt.record:
            with f.open("x") as out:
                json.dump(rows, out, indent=1)
        else:
            assert json.loads(f.read_text()) == rows
    print(
        "PASS",
        len(tasks),
        "cases",
        sum(x[3] for x in answers),
        "nodes",
        sum(x[4] for x in answers),
        "leaves",
    )
