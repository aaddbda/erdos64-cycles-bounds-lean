"""Independent triple enumeration and cross-check of both proof routes."""

from pathlib import Path
import json
from sat64 import cases, label, read, filename

if not __debug__:
    raise RuntimeError("Enable assertions")
r = Path("receipts")
p = r / "sat64"
tasks = [
    (n, d, a)
    for n in range(28, 32)
    for d in range(3, n)
    for a in range(d + 1)
    if 2 * a <= d and 1 + d + 2 * (d - a) <= n and (d != 3 or n % 2 == 0)
]
assert tasks == [t for n in range(28, 32) for t in cases(n)]
sat = [t for t in tasks if t[1] >= 5]
rows = [t for t in tasks if t[1] < 5]
expected = {label(t) + s for t in sat for s in [".audit.json", ".drat.gz", ".json.gz"]}
assert expected == {f.name for f in p.iterdir()}
data = []
for n in range(28, 32):
    data += json.loads((r / f"rows{n}.json").read_text())
assert [tuple(x[:3]) for x in data] == rows


def log(name):
    return (r / (name + ".log")).read_text().splitlines()


assert (
    sorted(
        [
            list(map(int, s.split()[:-1]))
            for s in log("replay_rows") + log("first31")
            if s.endswith(" EXHAUSTED")
        ]
    )
    == data
)
for name in ["replay_rows", "first31"]:
    assert log(name)[0].startswith("PASS order 24, cubic")
shards = json.loads((r / "shards.json").read_text())
assert [x[:3] for x in shards] == [[31, 4, j] for j in (2, 1, 0) for _ in range(12)]
assert [sum(x[4] for x in shards if x[2] == j) for j in range(3)] == [
    x[4] for x in data if x[0] == 31
]
assert sorted(
    [list(map(int, s.split())) for s in log("shards") if s.startswith("31 ")]
) == sorted([x[:3] + [i % 12] + x[3:] for i, x in enumerate(shards)])
solved = log("replay") + log("replay31")
assert sorted([s.split()[0] for s in solved if s.endswith(" VERIFIED")]) == sorted(
    map(label, sat)
)
print("n cases rows nodes leaves drat C8 C16 proof_bytes")
total = [0] * 8
for n in range(28, 32):
    part = [x for x in data if x[0] == n]
    st = [len(part), len(part), sum(x[3] for x in part), sum(x[4] for x in part), 0, 0, 0, 0]
    for t in sat:
        if t[0] != n:
            continue
        key = label(t)
        record = json.loads((p / (key + ".audit.json")).read_text())
        assert record["case"] == list(t) and record["verdict"] == "VERIFIED"
        res = read(filename(t, p))
        assert res["state"] == "UNSAT" and record["C8"] + record["C16"] == len(res["cuts"])
        assert any(s.startswith(key + " " + str(record["proof_bytes"]) + " ") for s in solved)
        st[0] += 1
        st[4] += 1
        for i, k in enumerate(["C8", "C16", "proof_bytes"]):
            st[5 + i] += record[k]
    total = [x + y for x, y in zip(total, st)]
    print(n, *st)
print("total", *total)
assert total[0] == len(tasks) == total[1] + total[4]
print("PASS all cases. Order 31 shard counts agree with the unpartitioned runs.")
