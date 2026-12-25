"""Audit every base clause against independently constructed permitted templates.

We check inclusion: omitting permitted constraints only weakens a refutation target.
Names of auxiliary variables are determined by the documented prefix layout.
"""

if not __debug__:
    raise RuntimeError("Do not disable assertions")
from itertools import combinations
from sat64 import cnf, cases


def audit(t):
    n, d, a = t
    top, raw, edges, forced = cnf(t)

    def E(x, y):
        u, v = sorted((x, y))
        return u * (2 * n - u - 1) // 2 + v - u

    assert all(E(*p) == i for i, p in enumerate(edges, 1))
    tree = {E(0, v) for v in range(1, d + 1)}
    tree.update(E(2 * i - 1, 2 * i) for i in range(1, a + 1))
    for u in range(1, d + 1):
        first = d + 2 * u - 1 - min(u - 1, 2 * a)
        tree.add(E(u, first))
        if u > 2 * a:
            tree.add(E(u, first + 1))
    assert forced == {e: e in tree for e in range(1, E(d, n - 1) + 1)}
    allowed = set()

    def allow(*cl):
        live = []
        for x in cl:
            if isinstance(x, bool):
                if x:
                    return
            elif abs(x) <= E(d, n - 1):
                if (abs(x) in tree) == (x > 0):
                    return
            else:
                live.append(x)
        allowed.add(tuple(sorted(live)))

    def neg(x):
        return not x if isinstance(x, bool) else -x

    num = n * (n - 1) // 2
    high = {}
    outside = range(d + 1, n)
    for u in outside:
        h = int(u <= 3 * d - 2 * a)
        # Gate F[p,j] means at least j successes in the first p free bits.
        F = {}

        def gate(p, j):
            if j <= 0:
                return True
            if p < j:
                return False
            return F[p, j]

        others = [v for v in outside if v != u]
        for p, v in enumerate(others, 1):
            x = E(u, v)
            for j in range(1, min(p, d + 1 - h) + 1):
                num += 1
                F[p, j] = num
                same = gate(p - 1, j)
                lower = gate(p - 1, j - 1)
                allow(num, neg(same))
                allow(num, -x, neg(lower))
                allow(-num, x, same)
                allow(-num, lower, same)
        allow(gate(len(others), 3 - h))
        allow(neg(gate(len(others), d + 1 - h)))
        if d >= 4:
            high[u] = gate(len(others), 4 - h)
    for u, v in combinations(high, 2):
        allow(-E(u, v), neg(high[u]), neg(high[v]))
    for u, v in combinations(range(n), 2):
        win = False
        for w in sorted(set(range(n)) - {u, v}):
            num += 1
            # A loss needs an earlier win. A win flag needs an earlier or current win.
            allow(E(u, w), -E(v, w), win)
            allow(-num, E(u, w), win)
            allow(-num, -E(v, w), win)
            win = num
    assert num == top
    # A C4 is a K2,2. Pick the mate of the smallest vertex in the bipartition.
    for four in combinations(range(n), 4):
        for mate in four[1:]:
            left = {four[0], mate}
            allow(*[-E(x, y) for x in left for y in set(four) - left])
    actual = {tuple(sorted(c)) for c in raw}
    assert actual == allowed, (t, len(actual - allowed), len(allowed - actual))
    return len(raw)


if __name__ == "__main__":
    sizes = [audit(t) for n in range(4, 28) for t in cases(n)]
    print("PASS", len(sizes), "base formulas,", sum(sizes), "clauses before deduplication")
