"""Eight-cycle constraints using the first two distance layers at degree eight."""

from sat64 import cnf, read, filename
from itertools import combinations
from pathlib import Path


def build(a, root):
    t = (41, 8, a)
    top, rows, edges, fixed = cnf(t)

    def E(u, v):
        i, j = sorted((u, v))
        assert 9 <= i < j < 41
        return i * (81 - i) // 2 + j - i

    def flags():
        nonlocal top
        top += 8
        return list(range(top - 7, top + 1))

    end = 25 - 2 * a
    G = list(range(9, end))
    V = list(range(9, 41))
    owners = [p for p in range(8) for _ in range(1 if p < 2 * a else 2)]
    assert len(G) == len(owners)
    for w in V:

        def tree(block, guard):
            if len(block) == 1:
                v = block[0]
                F = flags()
                for x, i in zip(G, owners):
                    if x not in (v, w):
                        rows.append([-E(w, v), -E(v, x), F[i]] + ([E(w, x)] if guard else []))
                return F
            m = len(block) // 2
            L = tree(block[:m], guard)
            R = tree(block[m:], guard)
            F = flags()
            for i in range(8):
                rows.append([-L[i], F[i]])
                rows.append([-R[i], F[i]])
                for j in range(8):
                    if i != j:
                        rows.append([-L[i], -R[j]])
            return F

        tree([v for v in V if v != w and v >= end], False)
        tree([v for v in V if v != w], True)
    for x, z in combinations(G, 2):
        p, q = owners[x - 9], owners[z - 9]
        if p == q or p >= 2 * a or (p ^ 1) == q:
            continue
        # Path x--p--mate(p)--root--q--z of length five.
        for y in V:
            if y == x or y == z:
                continue
            if q < 2 * a:
                rows.append([-E(x, y), -E(y, z)])
            for w in V:
                if w != x and w != z and w != y:
                    rows.append([-E(x, y), -E(y, w), -E(w, z)])
    for cycle in read(filename(t, root))["cuts"]:
        rows.append([-e for e in cycle if e not in fixed])
    return top, rows, edges, fixed
