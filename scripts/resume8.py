"""Inspect the five order-41 degree-eight checkpoints, or continue in a scratch directory.

None of these checkpoints count as a proof. --resume writes only to --out.
"""

import time, argparse, os, sys
from pathlib import Path
from base64 import audit
from sat64 import read, filename, save, blockers
from proof64 import checked_cnf
from layer8 import build

if not __debug__:
    raise RuntimeError("Assertions required")
src = Path("frontier8")


def audit_data(a, root):
    t = 41, 8, a
    size = audit(t)
    _, counts = checked_cnf(t, root)
    data = read(filename(t, root))
    print(a, data["state"], size, counts[8], counts[16], flush=True)
    return data


def run(a, out, budget):
    from pysat.solvers import Cadical195

    t = (41, 8, a)
    assert out.resolve() != src.resolve()
    out.mkdir(parents=True, exist_ok=True)
    p = filename(t, out)
    root = out if p.exists() else src
    data = audit_data(a, root)
    if data["state"] != "PAUSED":
        raise ValueError("Review terminal result before continuing")
    _, clauses, edges, fixed = build(a, root)
    solver = Cadical195(bootstrap_with=clauses)
    start = time.monotonic()
    prior = data.get("seconds", 0)
    while True:
        status = solver.solve()
        data["seconds"] = round(prior + time.monotonic() - start, 3)
        data["rounds"] += 1
        if not status:
            data["state"] = "NEEDS_PROOF"
            break
        model = solver.get_model()
        cuts = blockers(41, edges, fixed, model, 8, 700)
        if not cuts:
            cuts = blockers(41, edges, fixed, model, 16, 400)
        if not cuts:
            cuts = blockers(41, edges, fixed, model, 32, 20)
        if not cuts:
            data["state"] = "NEEDS_GRAPH_CHECK"
            data["graph"] = [
                e for j, e in enumerate(edges, 1) if fixed.get(j, model[j - 1] > 0)
            ]
            break
        if len(cuts[0]) == 32:
            # Preserve compatibility with the C8/C16 cut audit. Save this
            # model for review instead of importing a length-32 clause.
            data["state"] = "NEEDS_32_SEARCH"
            data["graph"] = [
                e for j, e in enumerate(edges, 1) if fixed.get(j, model[j - 1] > 0)
            ]
            break
        for cut in cuts:
            solver.add_clause([-e for e in cut if e not in fixed])
        data["cuts"].extend(cuts)
        if time.monotonic() - start >= budget:
            break
        if data["rounds"] % 200 == 0:
            save(p, data)
    save(p, data)
    solver.delete()
    print(t, data["state"], data["rounds"], len(data["cuts"]), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--resume", type=int, choices=range(5))
    p.add_argument("--out", type=Path)
    p.add_argument("--seconds", type=float, default=300)
    args = p.parse_args()
    if args.resume is None:
        print("a state base_clauses C8 C16")
        for a in range(5):
            audit_data(a, src)
        print("Checked cycle clauses only. No completed case claimed.")
    else:
        if args.out is None or args.seconds <= 0:
            p.error("Specify --out and a positive time budget")
        run(args.resume, args.out, args.seconds)
