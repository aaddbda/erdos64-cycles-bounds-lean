"""Exploratory cross-check only. Minimize three-cluster SSE at eight pins."""

import numpy as np
from itertools import combinations
from scipy.optimize import minimize
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json

ii = np.arange(8)
others = (ii[:, None] + np.arange(1, 8)) % 8
mats = []
for a, b in combinations(range(1, 7), 2):
    P = np.eye(7)
    for i, j in [(0, a), (a, b), (b, 7)]:
        P[i:j, i:j] -= 1 / (j - i)
    mats.append(P)
projections = np.stack(mats)
base = np.exp(2j * np.pi * ii / 8)


def points(x, k):
    # Fix z_0=1 and arg(z_1) as one free angle. Six other vertices are free.
    z = np.r_[1.0, np.exp(1j * x[0]), x[1:7] + 1j * x[7:]]
    if k:
        z = sum(np.roll(z, -j) / base[j] for j in range(0, 8, 8 // k)) / k
        z = (z + z[-ii].conj()) / 2
    z -= z.mean()
    return z / max(1e-9, np.linalg.norm(z) / np.sqrt(8.0))


def metrics(z):
    vectors = z[others] - z[:, None]
    dist = np.abs(vectors)
    cross = (vectors[:, 0:1].conj() * vectors[:, 1:]).imag
    res = np.sort(dist) @ projections
    sse = (res**2).sum(axis=2).min(axis=0).sum()
    penalty = np.minimum(0, cross - 0.02) ** 2
    return float(sse), float(penalty.sum()), float(cross.min())


def task(item):
    k, seed = item
    rng = np.random.default_rng(seed)
    x = np.r_[np.pi / 4, base.real[2:], base.imag[2:]]
    x += rng.normal(size=13) * rng.uniform(0.01, 0.21)

    def obj(x):
        s, p, _ = metrics(points(x, k))
        return s + 1000 * p

    sol = minimize(obj, x, method="L-BFGS-B", options=dict(maxiter=400, ftol=1e-13))
    z = points(sol.x, k)
    s, p, c = metrics(z)
    return dict(
        seed=seed,
        sse=s,
        min_cross=c,
        converged=bool(sol.success),
        xy=np.column_stack([z.real, z.imag]).tolist(),
    )


if __name__ == "__main__":
    result = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for k in (4, 2, 1, 0):
            rows = list(pool.map(task, [(k, 982000 + i) for i in range(80)]))
            good = [r for r in rows if r["min_cross"] > 0]
            best = min(good, key=lambda r: r["sse"])
            key = "D" + str(k) if k else "general"
            result[key] = dict(
                starts=len(rows),
                strict=len(good),
                converged=sum(r["converged"] for r in rows),
                best=best,
            )
            print(key, len(good), best["sse"], best["min_cross"], flush=True)
    Path("receipts/continuous.json").write_text(json.dumps(result, indent=2) + "\n")
