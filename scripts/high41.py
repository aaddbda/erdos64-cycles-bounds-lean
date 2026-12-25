"""Replay or summarize the 41-vertex high-degree cases."""

import argparse, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from proof64 import cert
from sat64 import cases, label
from base64 import audit
from split41 import verify_part, verify_prior, T, src, dst

if not __debug__:
    raise RuntimeError("Use assertions")


def ordinary(t):
    size = audit(t)
    cert((t, str(src), False))
    return size


def summarize(ordinary_cases):
    expected = {
        label(t) + ext
        for t in ordinary_cases
        for ext in (".json.gz", ".drat.gz", ".audit.json")
    }
    assert {p.name for p in src.iterdir()} == expected | {"41_09_0.json.gz"}
    assert {p.name for p in dst.iterdir()} == {
        str(i) + ext for i in range(6) for ext in (".drat.gz", ".audit.json")
    }
    log = Path("receipts/replay41.log").read_text().splitlines()
    brief = []
    total = 0
    for t in ordinary_cases:
        saved = json.loads((src / (label(t) + ".audit.json")).read_text())
        assert saved["case"] == list(t) and saved["verdict"] == "VERIFIED"
        total += saved["proof_bytes"]
        brief.append((label(t), str(saved["proof_bytes"])))
    assert all(r.endswith(" VERIFIED") and len(r.split()) == 4 for r in log)
    assert sorted(tuple(r.split()[:2]) for r in log) == sorted(brief)
    small = Path("receipts/replay_split41.log").read_text().splitlines()
    parts = []
    for i in range(6):
        data = json.loads((dst / f"{i}.audit.json").read_text())
        assert data["case"] == list(T) and data["part"] == i and data["verdict"] == "VERIFIED"
        total += data["proof_bytes"]
        parts.append(f"41_09_0 {i} {data['proof_bytes']} VERIFIED")
    assert sorted(x for x in small if x.endswith(" VERIFIED")) == parts
    print("PASS 55 direct DRAT proofs and 6 split DRAT proofs,", total, "raw proof bytes")
    print("PASS 56 of 75 parameters at n=41. Remaining 19 have 4 <= d <= 8.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    gr = ap.add_mutually_exclusive_group()
    gr.add_argument("--summary", action="store_true")
    gr.add_argument("--split-only", action="store_true")
    a = ap.parse_args()
    full = [
        (41, d, j) for d in range(4, 41) for j in range(d // 2 + 1) if 1 + 3 * d - 2 * j <= 41
    ]
    assert full == list(cases(41)) and len(full) == 75
    direct = [t for t in full if t[1] >= 9 and t != T]
    assert len(direct) == 55 and T in full
    if not a.summary:
        verify_prior()
        with ProcessPoolExecutor(a.workers) as pool:
            sizes = list(pool.map(verify_part, range(6)))
            print("PASS six subcases", sum(sizes), "bytes", flush=True)
            if not a.split_only:
                counts = list(pool.map(ordinary, direct))
                print("PASS", len(counts), "base audits", sum(counts), "clauses")
    if not a.split_only:
        summarize(direct)
