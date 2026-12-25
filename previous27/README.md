# Power-of-two cycles through order 27

Wangchaohong Ke · East China University of Science and Technology, Shanghai, China  
[kewangchaohong@gmail.com](mailto:kewangchaohong@gmail.com) · [ORCID 0009-0005-2875-719X](https://orcid.org/0009-0005-2875-719X)

[Four-page note](paper/finite_checks.pdf) · [Per-order statistics](receipts/summary64.txt) · [Octagon certificate](receipts/octagon.json)

## Results and limits

* For [Erdős 64](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/64.lean), 277 refutations cover all nonempty finite simple graphs through order 27 with minimum degree at least three. Every such graph has a cycle of length 4, 8 or 16. A counterexample needs at least **28** vertices. The general conjecture remains open here. [Garcia](https://arxiv.org/abs/2609.04686) proves the order-23 cutoff for the first two lengths. Our 24-vertex positive control confirms the need for the third length. No priority claim is made.
* For [Erdős 982](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/982.lean), a convex octagon has a vertex with at least four distinct distances. This independently reproduces a [known case](https://erdosproblems.ai/wiki/problems/distance_problems/E0982). Fishburn's reported sum bound implies the result. [Lee](https://erdosproblems.ai/wiki/problems/distance_problems/E0982/claims/2026_11_02_lee) reports verification through order 13. We checked only order eight.
* The graph reductions are mathematical arguments. The proofs here use integer enumeration and SAT proof checking. There is no end-to-end Lean proof. The release is a local draft. The paper's `10.5281/zenodo.PENDING` is a placeholder.

## Replay

Use Linux or Ubuntu under WSL2 with Python 3.12, GNU C++17 and drat-trim (tested with Ubuntu package 0.0~git20240428.effa1dc-2build1). Use a standard Python interpreter with assertions enabled. The verifier needs neither an incremental SAT solver nor a GPU. Run commands at the repository root. Verify the original checksums before generating logs.

```bash
set -euo pipefail
sha256sum -c SHA256SUMS.txt
g++ -O3 -std=c++17 -pthread -Wall -Wextra -Werror scripts/octagon.cpp -o /tmp/octagon
/tmp/octagon | cmp - receipts/octagon.log
python3 -B scripts/octagon.py
python3 -B scripts/control64.py
python3 -B scripts/base64.py
python3 -B scripts/proof64.py --workers 3 | tee /tmp/replay64.log
python3 -B scripts/report64.py | cmp - receipts/summary64.txt
```

The replay ends with `complete 277 cases`. Use `--lo 24 --hi 25` for just the two target orders. Set `DRAT_TRIM` to an executable file if needed. Each case in `receipts/sat64` has three files. Its name encodes order, maximum degree and number of triangles at the distinguished vertex.

| Suffix | Contents |
|---|---|
| .json.gz | Incremental run statistics, ordered cuts with one-based edge IDs |
| .drat.gz | Binary DRAT proof for the final simplified formula |
| .audit.json | Raw CNF and proof digests, cycle counts, sizes, initial solve and check times |

The proof of coverage is in the paper. The separate base audit reconstructs the forced edges and permitted clause sets from closed indices, gate semantics and bipartitions of four vertices. It compares all 277 base formulas. The proof replay derives the DIMACS byte stream, checks each cut as a connected simple 2-regular graph, verifies DRAT with an external checker, and compares both raw hashes. The summary tool independently enumerates the parameter ranges and inspects the saved replay transcript. Search times sum across workers, and the secondary checker timings in `verified.log` can differ from those in the initial audit. The positive control uses pairs of disjoint half-paths and reads only the saved edge list.

## Regeneration and restart

The expensive discovery stage is optional. The two target orders completed locally. On Linux or an i9 host under WSL2 install CaDiCaL 2.1.2, drat-trim and the Python dependency below. Keep scratch data in a fresh directory, use a writable temporary filesystem and reduce the worker count if memory is limited. The tested host used up to six workers. The largest uncompressed proof is 163,532,949 bytes.

```bash
python3 -m pip install python-sat==1.9.dev27
python3 -B scripts/sat64.py --root scratch --orders {4..27} --workers 6 --seconds 1200
python3 -B scripts/proof64.py --root scratch --generate --workers 4
python3 -B scripts/proof64.py --root scratch --workers 4
```

Rerun the discovery command after an interruption or a PAUSED result. Cuts are saved atomically every 1,000 rounds and on pause. The time limit is per case per invocation and is checked between rounds. The solver's internal learnt clauses are rebuilt. Finish discovery before generating proofs. Finished proof pairs are skipped on generation. Use a new scratch directory after changing the encoding. Optional environment variable `CADICAL` selects the command-line solver. Fresh discoveries may use different valid cuts and timings.

## Octagon cross-checks

The Python program enumerates 1,933 weak orders, stores compatibility as integer masks, and eliminates unsupported domains simultaneously. It checks an additional search with a reflection constraint. C++ visits the full labelled space with forward checking. Both implementations use offsets modulo eight for rotations. No assignment survives, so no coordinate feasibility tests remain. Regular 7- and 8-gon distance orders give controls. No unimodality of the distances is assumed.

The continuous test uses CPU L-BFGS-B, 80 seeded starts in each of four spaces, and projection under rotations and reflection. The full parameterization fixes one vertex at 1, places a second vertex on the unit circle and gives six free planar vertices. It recenters and normalizes the RMS radius. For each pin it tries all 15 cuts of the sorted distances into three nonempty consecutive groups. The reported SSE sums within-group squared residuals. A separate soft penalty discourages oriented edge cross products below 0.02. Only candidates with strictly positive minimum cross product enter the best-of-run log. The residuals are diagnostics, with no certified positive lower bound. See `receipts/continuous.json` for the best coordinates and convergence counts.

```bash
python3 -m pip install numpy==2.5.5 scipy==1.18.1
OPENBLAS_NUM_THREADS=1 python3 -B scripts/continuous.py
tectonic -X compile paper/finite_checks.tex --keep-logs
```

The software is distributed under Apache-2.0. External verification tools are installed separately.
