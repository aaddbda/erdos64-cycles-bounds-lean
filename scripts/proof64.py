"""Generate or independently replay binary DRAT with drat-trim. Run at the project root."""

if not __debug__:
    raise RuntimeError("Run Python without -O")
from sat64 import cases, label, read, filename, cnf
import argparse, subprocess, time, os, json, gzip, hashlib, shutil, tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor


def sha(s):
    return hashlib.sha256(s).hexdigest()


def checked_cnf(t, root, keep16=True):
    n, d, a = t
    top, clauses, edges, known = cnf(t)
    data = read(filename(t, root))
    assert tuple(data["case"]) == t
    counts = {8: 0, 16: 0}
    for cycle in data["cuts"]:
        k = len(cycle)
        assert k in counts and k <= n and len(set(cycle)) == k
        adj = {}
        for eid in cycle:
            assert type(eid) == int and 1 <= eid <= len(edges) and known.get(eid, True)
            u, v = edges[eid - 1]
            adj.setdefault(u, set()).add(v)
            adj.setdefault(v, set()).add(u)
        assert len(adj) == k and all(len(b) == 2 for b in adj.values())
        seen = {u}
        for _ in range(k):
            seen |= set().union(*(adj[v] for v in seen))
        assert len(seen) == k
        counts[k] += 1
        if k == 8 or keep16:
            clauses.append([-i for i in cycle if i not in known])
    text = "p cnf %d %d\n" % (top, len(clauses)) + "".join(
        " ".join(map(str, c)) + " 0\n" for c in clauses
    )
    return text.encode(), counts


def cert(args):
    t, root, gen = args
    name = label(t)
    p = Path(root) / (name + ".drat.gz")
    info = Path(root) / (name + ".audit.json")
    if gen and info.exists() and p.exists():
        return
    raw, counts = checked_cnf(t, root)
    with tempfile.TemporaryDirectory(dir=os.getenv("TMPDIR")) as td:
        f = Path(td) / "graph.cnf"
        f.write_bytes(raw)
        proof = Path(td) / "proof.drat"
        if gen:
            start = time.monotonic()
            result = subprocess.run(
                [os.getenv("CADICAL", "cadical"), "-q", str(f), str(proof)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            elapsed = round(time.monotonic() - start, 3)
            assert result.returncode == 20, (name, result.stdout[-500:])
        else:
            with gzip.open(p, "rb") as src, proof.open("wb") as out:
                shutil.copyfileobj(src, out)
        start = time.monotonic()
        result = subprocess.run(
            [os.getenv("DRAT_TRIM", "drat-trim"), str(f), str(proof)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        elapsed2 = round(time.monotonic() - start, 3)
        assert result.returncode == 0 and b"s VERIFIED" in result.stdout, (
            name,
            result.stdout[-500:],
        )
        drat = proof.read_bytes()
        obj = dict(
            case=list(t),
            cnf_sha256=sha(raw),
            proof_sha256=sha(drat),
            proof_bytes=len(drat),
            C8=counts[8],
            C16=counts[16],
            verdict="VERIFIED",
        )
        if gen:
            p.write_bytes(gzip.compress(drat, compresslevel=5, mtime=0))
            info.write_text(
                json.dumps(dict(**obj, solver_sec=elapsed, check_sec=elapsed2), sort_keys=True)
                + "\n"
            )
        else:
            saved = json.loads(info.read_text())
            assert all(saved[x] == y for x, y in obj.items()), t
        print(name, len(drat), elapsed2, "VERIFIED", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--lo", type=int, default=28)
    ap.add_argument("--hi", type=int, default=31)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--root", default="receipts/sat64")
    a = ap.parse_args()
    tasks = [c for n in range(a.hi, a.lo - 1, -1) for c in cases(n) if c[1] >= 5]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        list(pool.map(cert, [(t, a.root, a.generate) for t in tasks]))
    print("complete", len(tasks), "cases")
