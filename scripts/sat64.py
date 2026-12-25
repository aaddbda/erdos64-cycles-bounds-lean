"""Incremental C4/C8/C16 search with fixed maximum degree and incident triangles."""

from itertools import combinations
from pathlib import Path
import argparse, json, time, gzip
from concurrent.futures import ProcessPoolExecutor


def cases(n):
    for d in range(3, (n - 1) // 2 + 1):
        if d == 3 and n % 2:
            continue
        for a in range(d // 2 + 1):
            if 1 + 3 * d - 2 * a <= n:
                yield (n, d, a)


def label(t):
    return "%02d_%02d_%d" % t


def skeleton(t):
    n, d, a = t
    fixed = {}

    def put(i, j, v):
        fixed[tuple(sorted((i, j)))] = v

    for i in range(1, n):
        put(0, i, i <= d)
    pos = d + 1
    for i in range(1, d + 1):
        for j in range(i + 1, d + 1):
            put(i, j, i % 2 == 1 and i < 2 * a and i + 1 == j)
        count = 1 if i <= 2 * a else 2
        for j in range(d + 1, n):
            put(i, j, pos <= j < pos + count)
        pos += count
    assert pos == 1 + 3 * d - 2 * a <= n
    return fixed


def cnf(t):
    n, d, a = t
    fixed = skeleton(t)
    edges = list(combinations(range(n), 2))
    ids = {e: i + 1 for i, e in enumerate(edges)}

    def E(i, j):
        return ids[min(i, j), max(i, j)]

    clauses = []
    top = len(edges)

    def fresh():
        nonlocal top
        top += 1
        return top

    # Prefix flags for >=1, >=2, ... via forward implications on true input literals.
    # At-most uses the forward counter; at-least uses the same counter with reverse gates.
    for i in range(d + 1, n):
        xs = [E(i, j) for j in range(n) if j != i and (min(i, j), max(i, j)) not in fixed]
        offset = sum(b for pair, b in fixed.items() if i in pair)
        flags = []
        for p, x in enumerate(xs):
            prev = flags
            flags = [fresh() for j in range(min(p + 1, d + 1 - offset))]
            for j, f in enumerate(flags):
                if j < len(prev):
                    clauses.append([-prev[j], f])
                clauses.append(([-prev[j - 1]] if j else []) + [-x, f])
                base = [-f] + ([prev[j]] if j < len(prev) else [])
                clauses.append(base + [x])
                if j:
                    clauses.append(base + [prev[j - 1]])
        if 3 - offset > len(flags):
            clauses.append([])
        else:
            clauses.append([flags[2 - offset]])
        if len(flags) > d - offset:
            clauses.append([-flags[d - offset]])
        if d > 3:
            ids["h", i] = flags[3 - offset] if len(flags) > 3 - offset else None
    if d > 3:
        for i, j in combinations(range(d + 1, n), 2):
            x, y = ids["h", i], ids["h", j]
            if x and y:
                clauses.append([-x, -y, -E(i, j)])
    # Every transposition is dominated by the lex-maximum upper triangle.
    for i, j in combinations(range(n), 2):
        prev = None
        for k in range(n):
            if k in (i, j):
                continue
            l, r = E(i, k), E(j, k)
            clauses.append(([prev] if prev else []) + [l, -r])
            q = fresh()
            for x in [l, -r]:
                clauses.append([-q] + ([prev] if prev else []) + [x])
            prev = q
    # Simplify at the forced skeleton before passing clauses to the solver.
    known = {ids[e]: b for e, b in fixed.items()}

    def simplify(c):
        z = []
        for x in c:
            if abs(x) not in known:
                z.append(x)
            elif known[abs(x)] == (x > 0):
                return None
        return z

    simple = [c for row in clauses if (c := simplify(row)) is not None]
    for i, j, k, l in combinations(range(n), 4):
        for x, y, z in [(j, k, l), (j, l, k), (k, j, l)]:
            c = simplify([-E(i, x), -E(x, y), -E(y, z), -E(z, i)])
            if c is not None:
                simple.append(c)
    from enhance import strengthen

    hi = {i: ids.get(("h", i)) for i in range(d + 1, n)}
    top = strengthen(t, top, edges, known, simple, {i: v for i, v in hi.items() if v})
    return top, simple, edges, known


def blockers(n, edges, known, model, length, cap):
    g = [[] for _ in range(n)]
    for i, (x, y) in enumerate(edges, 1):
        if known.get(i, model[i - 1] > 0):
            g[x].append((y, i))
            g[y].append((x, i))
    nb = [dict(row) for row in g]
    found = []

    def rec(start, path, seen, cl):
        x = path[-1]
        if len(path) == length:
            if x > path[1] and start in nb[x]:
                found.append(cl + [nb[x][start]])
            return
        for y, i in g[x]:
            if y > start and not (seen >> y & 1):
                rec(start, path + [y], seen | 1 << y, cl + [i])
                if len(found) >= cap:
                    return

    for s in range(n):
        rec(s, [s], 1 << s, [])
        if len(found) >= cap:
            break
    return found


def filename(t, root):
    return Path(root) / (label(t) + ".json.gz")


def read(p):
    with gzip.open(p, "rt") as f:
        return json.load(f)


def save(p, obj):
    tmp = p.with_suffix(".part")
    tmp.write_bytes(
        gzip.compress(
            (json.dumps(obj, separators=(",", ":")) + "\n").encode(), compresslevel=3, mtime=0
        )
    )
    tmp.replace(p)


def run(params):
    from pysat.solvers import Cadical195

    t, root, budget = params
    n, d, a = t
    path = filename(t, root)
    top, cs, edges, known = cnf(t)
    res = read(path) if path.exists() else dict(case=t, rounds=0, seconds=0.0, cuts=[])
    if res.get("state") in ("UNSAT", "SAT"):
        return
    start = time.monotonic()
    s = Cadical195(bootstrap_with=cs)

    def add(cycle):
        s.add_clause([-i for i in cycle if i not in known])

    for c in res["cuts"]:
        add(c)
    start0 = res["seconds"]
    while True:
        status = s.solve()
        res["rounds"] += 1
        res["seconds"] = round(start0 + time.monotonic() - start, 3)
        if not status:
            res["state"] = "UNSAT"
            break
        m = s.get_model()
        cuts = blockers(n, edges, known, m, 8, 400)
        if not cuts:
            cuts = blockers(n, edges, known, m, 16, 100)
        if not cuts:
            res["state"] = "SAT"
            res["graph"] = [e for i, e in enumerate(edges, 1) if known.get(i, m[i - 1] > 0)]
            break
        for c in cuts:
            add(c)
        res["cuts"].extend(cuts)
        if res["seconds"] - start0 > budget:
            res["state"] = "PAUSED"
            break
        if res["rounds"] % 1000 == 0:
            save(path, res)
    res["stats_last_process"] = s.accum_stats()
    save(path, res)
    print(label(t), res["state"], res["rounds"], len(res["cuts"]), res["seconds"], flush=True)
    s.delete()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--orders", type=int, nargs="+", default=list(range(28, 32)))
    p.add_argument("--seconds", type=float, default=180)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--root", default="receipts/sat64")
    a = p.parse_args()
    Path(a.root).mkdir(parents=True, exist_ok=True)
    tasks = [t for n in a.orders for t in cases(n) if t[1] >= 5]
    tasks.sort(key=lambda t: (t[1], t[2], -t[0]))
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(run, [(t, a.root, a.seconds) for t in tasks]))


if __name__ == "__main__":
    main()
