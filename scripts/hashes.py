"""Fast consistency pass over stored CNFs and proofs before DRAT replay."""

if not __debug__:
    raise RuntimeError("Use assertions")
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from proof64 import checked_cnf, sha
import json, gzip, hashlib, sys


def check(p):
    info = json.loads(p.read_text())
    t = tuple(info["case"])
    key = p.name.split(".")[0]
    data, counts = checked_cnf(t, p.parent)
    assert sha(data) == info["cnf_sha256"]
    assert counts[8] == info["C8"] and counts[16] == info["C16"]
    with gzip.open(p.parent / (key + ".drat.gz"), "rb") as src:
        assert hashlib.file_digest(src, "sha256").hexdigest() == info["proof_sha256"]
    return len(data)


if __name__ == "__main__":
    tasks = sorted(Path("receipts/sat64").glob("*.audit.json"))
    with ProcessPoolExecutor(3) as pool:
        sizes = list(pool.map(check, tasks))
    assert len(tasks) == int(sys.argv[1])
    print("PASS", len(tasks), "matched raw CNF and proof hashes,", sum(sizes), "DIMACS bytes")
