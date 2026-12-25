"""Independent verifier. A domain is a bit set of distance words at a vertex."""

if not __debug__:
    raise RuntimeError("Run Python without -O")
from itertools import product, combinations
from hashlib import sha256
import json, sys
from pathlib import Path


def arcs(n, b):
    for arc in [range(1, b), range(n - 1, b, -1)]:
        yield from combinations(arc, 2)


def check_regular(n):
    dist = lambda j: min(j % n, (-j) % n)
    for b in range(1, n):
        for x, y in arcs(n, b):
            assert dist(y) > dist(x) or dist(x - b) > dist(y - b)
    return max(map(dist, range(n)))


def solve():
    assert __debug__ and check_regular(7) == 3 and check_regular(8) == 4
    words = [
        (None,) + w for w in product(range(3), repeat=7) if set(w) == set(range(max(w) + 1))
    ]
    count = len(words)
    assert count == 1933
    full = (1 << count) - 1
    gt = {
        (x, y): sum(1 << i for i, w in enumerate(words) if w[x] > w[y])
        for x in range(1, 8)
        for y in range(1, 8)
        if x != y
    }
    masks = {}
    for b in range(1, 8):
        rows = []
        for w in words:
            z = full
            for x, y in arcs(8, b):
                if w[y] <= w[x]:
                    z &= gt[(x - b) % 8, (y - b) % 8]
            rows.append(z)
        masks[b] = rows
    # Simultaneous deletion on all pins. All pins have the same domain by rotation.
    history = []
    domain = full
    while True:
        history.append(
            dict(
                size=domain.bit_count(),
                sha256=sha256(domain.to_bytes(242, "little")).hexdigest(),
            )
        )
        new = sum(
            1 << i
            for i in range(count)
            if domain >> i & 1 and all(domain & masks[b][i] for b in masks)
        )
        if new == domain:
            break
        domain = new
    # Independent search with smallest domain first, and reflection at pin 0.
    nodes = [0] * 9

    def search(D):
        nodes[8 - len(D)] += 1
        if not D:
            raise ValueError("survivor")
        i = min(D, key=lambda j: (D[j].bit_count(), j))
        bits = D.pop(i)
        while bits:
            b = bits & -bits
            bits -= b
            u = b.bit_length() - 1
            if i == 0 and words[u][1:] > words[u][:0:-1]:
                continue
            nxt = {j: v & masks[(j - i) % 8][u] for j, v in D.items()}
            if all(nxt.values()):
                search(nxt)

    search(dict.fromkeys(range(8), full))
    assert nodes[-1] == 0
    compat = [sum(z.bit_count() for z in row) for row in masks.values()]
    cpp = Path("receipts/octagon.log").read_text().splitlines()
    assert cpp[0] == "domains 1933" and list(map(int, cpp[1].split()[1:])) == compat
    assert len(cpp) == 3 and cpp[2].split()[-1] == "0"
    return dict(
        words=count,
        compatibility=compat,
        simultaneous_domains=history,
        dfs_nodes=nodes,
        survivors=0,
        regular_controls=[3, 4],
    )


if __name__ == "__main__":
    result = solve()
    p = Path("receipts/octagon.json")
    if "--save" in sys.argv:
        p.write_text(json.dumps(result, indent=2) + "\n")
    assert result == json.loads(p.read_text())
    print(result)
