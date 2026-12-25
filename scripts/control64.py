import itertools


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
