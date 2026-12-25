"""Find and check a witness after dropping C16. The verification uses only Python."""

import json, sys, itertools
from pathlib import Path

p = Path("receipts/control24.json")


def generate():
    from pysat.solvers import Cadical195
    from sat64 import cnf, filename, read, blockers

    for a in (0, 1):
        t = (24, 3, a)
        _, clauses, edges, known = cnf(t)
        with Cadical195(bootstrap_with=clauses) as s:
            for cycle in read(filename(t, "receipts/sat64"))["cuts"]:
                if len(cycle) == 8:
                    s.add_clause([-e for e in cycle if e not in known])
            while s.solve():
                m = s.get_model()
                cuts = blockers(24, edges, known, m, 8, 500)
                if not cuts:
                    return [e for i, e in enumerate(edges, 1) if known.get(i, m[i - 1] > 0)]
                for c in cuts:
                    s.add_clause([-e for e in c if e not in known])
    raise ValueError("positive control missing")


def verify(edges):
    nbr = [set() for _ in range(24)]
    for x, y in edges:
        assert 0 <= x < y < 24 and y not in nbr[x]
        nbr[x].add(y)
        nbr[y].add(x)
    assert all(len(s) == 3 for s in nbr)

    # Enumerate half paths between two vertices. Two disjoint interiors give a cycle.
    def cycle(half):
        for x in range(24):
            walks = [(x,)]
            for _ in range(half):
                walks = [w + (y,) for w in walks for y in nbr[w[-1]] if y not in w]
            for y in range(x + 1, 24):
                paths = [w[1:-1] for w in walks if w[-1] == y]
                for u, v in itertools.combinations(paths, 2):
                    if set(u).isdisjoint(v):
                        return (x,) + u + (y,) + v[::-1]

    assert not cycle(2) and not cycle(4)
    assert cycle(8)
    print("PASS order 24, cubic, no C4 or C8. One C16:", *cycle(8))


if __name__ == "__main__":
    if "--generate" in sys.argv:
        p.write_text(json.dumps(generate()) + "\n")
    verify(json.loads(p.read_text()))
