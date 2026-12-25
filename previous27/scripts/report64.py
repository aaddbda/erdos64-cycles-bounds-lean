"""Cross-check case coverage, saved data and replay transcript. No SAT library needed."""

if not __debug__:
    raise RuntimeError("Run Python without -O")
import json
from sat64 import cases, label, filename, read, Path

root = Path("receipts/sat64")
log = Path("receipts/verified.log").read_text().splitlines()
names = {row.split()[0] for row in log if row.endswith(" VERIFIED")}
# Independent ranges. Enumerate all possible sizes of the first neighbourhood.
tasks = [
    (n, d, a)
    for n in range(4, 28)
    for d in range(3, n)
    for a in range(d + 1)
    if 2 * a <= d and 1 + d + 2 * (d - a) <= n and (d != 3 or n % 2 == 0)
]
assert tasks == [t for n in range(4, 28) for t in cases(n)]
assert names == set(map(label, tasks)) and len(log) == len(tasks) + 1
assert log[-1] == f"complete {len(tasks)} cases"
print("n cases rounds C8 C16 DRAT_bytes gzip_bytes search_s solver_s check_s")
total = [0] * 9
for n in range(4, 28):
    s = [0] * 9
    for t in tasks:
        if t[0] != n:
            continue
        p = root / label(t)
        res = read(filename(t, root))
        info = json.loads(p.with_suffix(".audit.json").read_text())
        assert info["verdict"] == "VERIFIED" and res["state"] == "UNSAT"
        assert info["C8"] + info["C16"] == len(res["cuts"])
        if n <= 23:
            assert not info["C16"]
        row = [
            1,
            res["rounds"],
            info["C8"],
            info["C16"],
            info["proof_bytes"],
            p.with_suffix(".drat.gz").stat().st_size,
            res["seconds"],
            info["solver_sec"],
            info["check_sec"],
        ]
        s = [x + y for x, y in zip(s, row)]
    print(n, *[round(x, 3) for x in s])
    total = [x + y for x, y in zip(total, s)]
print("total", *[round(x, 3) for x in total])
