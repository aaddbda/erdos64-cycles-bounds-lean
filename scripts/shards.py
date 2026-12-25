"""Replay order 31 in disjoint residue classes of the prefix counter."""

import subprocess, tempfile, argparse, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from check_rows import compile_cpp

if not __debug__:
    raise RuntimeError("Run with assertions")


def one(args):
    n, d, a, i = args
    out = subprocess.check_output([str(prog), *map(str, [n, d, a, 0, i, k])], text=True)
    row = list(map(int, out.split()[:-1]))
    assert row[:3] == [n, d, a] and len(row) == 5
    print(*args, *row[-2:], flush=True)
    return row


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--shards", type=int, default=12)
    p.add_argument("--record", action="store_true")
    a = p.parse_args()
    k = a.shards
    assert k > 0
    with tempfile.TemporaryDirectory() as td:
        prog = Path(td).resolve() / "rows"
        compile_cpp(prog)
        with ThreadPoolExecutor(a.workers) as pool:
            rows = list(pool.map(one, [(31, 4, j, i) for j in (2, 1, 0) for i in range(k)]))
    # Prefixes are visited in every run, but leaves lie strictly after the split.
    sums = [sum(z[-1] for z in rows if z[2] == j) for j in range(3)]
    if a.record:
        with open("receipts/shards.json", "x") as f:
            json.dump(rows, f, indent=1)
    else:
        assert rows == json.loads(Path("receipts/shards.json").read_text())
    print("leaf counts", sums)
    if Path("receipts/rows31.json").exists():
        assert sums == [x[-1] for x in json.loads(Path("receipts/rows31.json").read_text())]
        print("PASS matching order 31 leaf counts")
