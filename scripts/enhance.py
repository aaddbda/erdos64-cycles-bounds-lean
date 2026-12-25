"""Extra constraints derived from maximality of the upper triangular adjacency word."""

from itertools import combinations


def strengthen(t, top, edges, known, clauses, high, trace=None):
    n, d, a = t

    def E(i, j):
        i, j = sorted([i, j])
        return i * (2 * n - i - 1) // 2 + j - i

    def emit(row):
        c = []
        for x in row:
            if abs(x) not in known:
                c.append(x)
            elif known[abs(x)] == (x > 0):
                return
        clauses.append(c)

    if a == 0:
        for i, j, k in combinations(range(n), 3):
            tri = [-E(i, j), -E(j, k), -E(i, k)]
            if d == 3:
                emit(tri)
            if d == 4:
                for v in [i, j, k]:
                    if v in high:
                        emit(tri + [-high[v]])
    # Root stabilizer generators. Move matched pairs, exchange partners or swap singletons.
    sets = [list(range(2 * i + 1, 2 * i + 3)) for i in range(a)]
    singles = [[i] for i in range(2 * a + 1, d + 1)]
    moves = (
        [([l], [r]) for l, r in sets]
        + list(combinations(sets, 2))
        + list(combinations(singles, 2))
    )
    children = {i: [v for v in range(d + 1, n) if known[E(i, v)]] for i in range(1, d + 1)}
    for group, other in moves:
        for rev in range(2):
            p = list(range(n))
            for x, y in zip(group, other[::-1] if rev and len(group) == 2 else other):
                p[x], p[y] = y, x
                a1 = children[x]
                b1 = children[y]
                if rev and len(group) == 1:
                    b1 = b1[::-1]
                for u, v in zip(a1, b1):
                    p[u], p[v] = v, u
            if rev and len(group) == len(children[group[0]]) == 1:
                continue
            if trace is not None:
                trace.append(tuple(p))
            prev = []
            # Compare the first moved row. This is a prefix of the whole comparison.
            row = min(i for i in range(d + 1, n) if p[i] != i)
            # Compare ALL changed bits through the first moved row. Earlier
            # outside rows can change in columns moved by the permutation.
            for i, j in combinations(range(d + 1, n), 2):
                if i > row:
                    break
                l, r = E(i, j), E(p[i], p[j])
                if l == r:
                    continue
                emit(prev + [l, -r])
                top += 1
                emit([-top] + prev + [l])
                emit([-top] + prev + [-r])
                prev = [top]
    return top
