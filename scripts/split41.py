"""Reconstruct the six refutations at n=41, d=9, a=0.
Run at the cycles project root. See DEGREE41.md for both reductions.
"""

from pathlib import Path
import gzip, json, os, subprocess, tempfile
from itertools import combinations
from base64 import audit
from proof64 import checked_cnf, sha
from sat64 import cnf, read, filename

if not __debug__:
    raise RuntimeError("Enable assertions")

T = (41, 9, 0)
src = Path("receipts/degree41")
dst = Path("receipts/split41")


def reconstruct(part):
    assert part in range(6)
    top, rows, edges, fixed = cnf(T)
    assert len(edges) == 820

    def edge(x, y):
        assert x != y and min(x, y) >= 10
        i, j = sorted([x, y])
        return i * (81 - i) // 2 + j - i

    # In a lexicographically maximal copy the first child maximizes
    # (sibling bit, number of other pairs met). A C4 forbids hitting
    # both vertices of any other pair. We truncate the second entry at 2.
    sibling, rank = divmod(part, 3)
    for y, flag in [(11, sibling), (12, rank >= 1), (14, rank == 2)]:
        rows.append([edge(10, y) if flag else -edge(10, y)])
    X = range(10, 28)
    for x in X:
        mate = x + 1 if x % 2 == 0 else x - 1
        if not sibling:
            rows.append([-edge(x, mate)])
        if rank < 2:
            for others in combinations([v for v in X if v not in (x, mate)], rank + 1):
                clause = [-edge(x, mate)] if sibling else []
                rows.append(clause + [-edge(x, v) for v in others])

    # A marker at a node means that a two-edge path from w to this
    # pair exists through a member of the node. Only forward implications
    # are needed. Different subtrees have disjoint intermediate vertices.
    for w in range(10, 41):

        def mark(block, guard):
            nonlocal top
            if len(block) > 1:
                cut = len(block) // 2
                left = mark(block[:cut], guard)
                right = mark(block[cut:], guard)
            top += 9
            flags = list(range(top - 8, top + 1))
            if len(block) == 1:
                y = block[0]
                for x in X:
                    if x in (w, y):
                        continue
                    clause = [-edge(w, y), -edge(y, x), flags[x // 2 - 5]]
                    if guard:
                        clause.append(edge(w, x))
                    rows.append(clause)
            else:
                for j, z in enumerate(flags):
                    rows.append([-left[j], z])
                    rows.append([-right[j], z])
                    for k, v in enumerate(right):
                        if k != j:
                            rows.append([-left[j], -v])
            return flags

        # In the unguarded tree the intermediate vertices lie outside X.
        # In the other tree both endpoints must be non-neighbours of w.
        # In either case neither endpoint can be the opposite intermediate.
        mark([v for v in range(28, 41) if v != w], False)
        mark([v for v in range(10, 41) if v != w], True)
    # checked_cnf validates all these cycles as simple connected edge sets.
    for cut in read(filename(T, src))["cuts"]:
        rows.append([-v for v in cut if v not in fixed])
    text = "p cnf %d %d\n" % (top, len(rows))
    return (text + "".join(" ".join(map(str, row)) + " 0\n" for row in rows)).encode()


def verify_part(part):
    raw = reconstruct(part)
    meta = json.loads((dst / f"{part}.audit.json").read_text())
    drat = gzip.decompress((dst / f"{part}.drat.gz").read_bytes())
    assert meta == dict(
        part=part,
        case=list(T),
        cnf_sha256=sha(raw),
        proof_sha256=sha(drat),
        proof_bytes=len(drat),
        verdict="VERIFIED",
    )
    with tempfile.TemporaryDirectory() as tmp:
        f, p = Path(tmp) / "g.cnf", Path(tmp) / "p.drat"
        f.write_bytes(raw)
        p.write_bytes(drat)
        cp = subprocess.run(
            [os.getenv("DRAT_TRIM", "drat-trim"), str(f), str(p)], capture_output=True
        )
        assert cp.returncode == 0 and b"s VERIFIED" in cp.stdout, cp.stdout[-400:]
    print("41_09_0", part, len(drat), "VERIFIED", flush=True)
    return len(drat)


def verify_prior():
    size = audit(T)
    _, counts = checked_cnf(T, src)
    assert sum(counts.values()) == 127717
    print("PASS", size, "base clauses,", counts, "shared cuts", flush=True)
