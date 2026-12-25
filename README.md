# Power-of-two cycles through order 31 and restrictions at order 41

Wangchaohong Ke · East China University of Science and Technology, Shanghai, China  
[kewangchaohong@gmail.com](mailto:kewangchaohong@gmail.com) · [ORCID 0009-0005-2875-719X](https://orcid.org/0009-0005-2875-719X)

> **Lightweight Git Distribution**: This repository (`aaddbda/erdos64-cycles-bounds-lean`) contains all four manuscripts, `DEGREE41.md`, the Lean 4.36.0 proof module (`Sharp.lean`, `9/9` declarations), all C++17 & Python source code, and all summary/audit receipts (~3.3 MB). The **1.4 GB compressed raw DRAT proofs and degree-8 checkpoints** (956 files) are omitted from Git history to keep the repository fast and lightweight; full `drat-trim` replay requires the companion full archive. Zenodo Concept DOI: [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25626237.svg)](https://doi.org/10.5281/zenodo.25626237) (`10.5281/zenodo.25626237`).

## What the evidence covers

The [Erdős–Gyárfás problem](https://www.erdosproblems.com/64) is open in these notes. [Ducoffe and Dumitru, Theorem 5.1](https://arxiv.org/pdf/2609.28594) report verification through order 40. Their computation is external and has not been replayed here. No claim of priority is made.

1. [Order 28 to 31](paper/bounds.pdf) extends the [prior order-27 computation](../previous27/README.md). The resulting independent lower bound is 32. At orders 28 to 31, 140 refutations and 16 row searches cover all 156 parameters. See the [counts](receipts/summary.txt). The row enumerator checks a positive control at order 24 when its length-16 test is disabled.
2. [Structural bounds](paper/structure.pdf) concern a counterexample minimizing order and then size. If h vertices have degree at least four, then n ≥ 3h + 11, m ≤ 2n − 11. For h ≥ 21 the first bound improves to n ≥ 3h + 12. The extra computation at n = 41 excludes h = 10, so at least 32 vertices are cubic. The proof uses the independently covered orders through 31.
3. [The degree argument at order 41](DEGREE41.md) excludes all 56 parameter pairs with maximum degree at least nine. The remaining 19 are listed by degree there. This does not give a general lower bound of 42.
4. [One exceptional vertex](paper/defect.pdf) gives a lower bound of 55 for a connected counterexample with a cut vertex, and 56 for one with a bridge. It checks all orders up to 27 when one vertex is exempted from the degree condition and at least one vertex has degree at least three. See the [counts](receipts/defect.log) and the [full replay](receipts/defect_replay.log).

## Verification from this directory

Use GNU C++17 on 64-bit Linux with GNU 128-bit integer support, Python 3.12 with assertions enabled, Lean 4.36.0 and drat-trim. The tested Ubuntu package is `0.0~git20240428.effa1dc-2build1`. If necessary set `DRAT_TRIM` to the executable path. Use a writable temporary directory with several GB free. GNU C++ is required by the row and structural runs. A SAT solver is unnecessary for replay. The copied earlier package has its own instructions, including its 277 checks.

### Fast checks of the distributed files

```bash
set -euo pipefail
sha256sum -c SHA256SUMS.txt --quiet
python3 -B scripts/audit.py
python3 -B scripts/report64.py | cmp - receipts/summary.txt
python3 -B scripts/sharp.py --summary | cmp - receipts/sharp.log
python3 -B scripts/ten41.py --summary | cmp - receipts/ten41.log
python3 -B scripts/high41.py --summary | cmp - receipts/summary41.txt
python3 -B scripts/defect.py --summary | cmp - receipts/defect.log
```

Summary modes check saved evidence and coverage only. To reconstruct the formulas, check the actual proofs and re-run the searches, run the following commands. Use fewer workers on hosts with limited memory. The two row commands include one complete enumeration and a second enumeration of order 31 in disjoint parts. The latter counts terminal graphs once and revisits shared prefixes.

```bash
set -euo pipefail
python3 -B scripts/base64.py | cmp - receipts/base_audit.log
python3 -B scripts/hashes.py 140 | cmp - receipts/hashes.log
python3 -B scripts/proof64.py --workers 4
python3 -B scripts/check_rows.py --workers 4
python3 -B scripts/shards.py --workers 4
python3 -B scripts/structure.py | cmp - receipts/structure.log
python3 -B scripts/sharp.py --workers 4 | cmp - receipts/sharp.log
python3 -B scripts/ten41.py --workers 4 | cmp - receipts/ten41.log
python3 -B scripts/high41.py --workers 4
python3 -B scripts/defect.py --workers 4
```

The `scripts/base64.py` file is the clause checker. Use the commands from this directory so the local modules resolve. `proof64.py` defaults to orders 28 through 31, with d ≥ 5. For the six guarded proofs alone, use `python3 -B scripts/high41.py --split-only`. In `receipts/sat64` and `receipts/degree41`, the first three numbers give the order, maximum degree and triangle count at the canonical root. Raw proofs are compressed. Each audit lists the digests of the uncompressed formula and proof. Some discovery files contain cuts imported from earlier searches. All cuts are validated individually. The second index of the guard split is explained in [DEGREE41.md](DEGREE41.md).

## What Lean checks

Run the build after checking the distributed hashes. These commands use the existing Lean toolchain and the standard library. The final two commands compare the new axiom report and audit the saved source and logs.

```bash
set -euo pipefail
lake build
lake env lean verify_axioms.lean | cmp - receipts/lean_axioms.log
python3 -B scripts/audit.py
```

[Sharp.lean](Sharp.lean) proves the incidence identities, the integer implications of the deficiency and completion tests, the order-41 cubic-vertex implication, and the eight distinct vertices and eight edges in the guarded construction. Two further lemmas record the maximum-degree and cubic-subset refinements. The lemmas on cuts and bridges prove the numerical implications of the component bounds. There are nine audited declarations. The finite exclusions are hypotheses of the arithmetic lemmas. The graph reductions, C++ exhaustiveness, Boolean encodings and DRAT checker remain outside Lean. The earlier `order_gap` in the spectral package records the intermediate +10 result. The stronger conclusion is `Sharp.sharp_gap` here.

The original discovery used CaDiCaL and Python-SAT. Discovery logs measure solver work and are unnecessary to trust the outcome. Treat a paused search as an unfinished computation. Only completed exhaustive runs and checked refutations support the statements above. These are local research drafts, with no DOI assigned.


## Degree-eight checkpoints

The five files in `frontier8/` are unfinished searches at n = 41 and d = 8. Their last index is a, from 0 to 4. Their cuts are used only for further discovery. Check the base formula and every cut with the first command below. The remaining commands are optional and need Python-SAT. The medium-term search state is the cut list. The learned clauses of the solver are not saved. The stored times and round counters refer to the most recent discovery stage.

```bash
set -euo pipefail
python3 -B scripts/resume8.py | cmp - receipts/frontier8.log
python3 -m pip install python-sat==1.9.dev27
python3 -B scripts/resume8.py --resume 4 --seconds 300 --out scratch/degree8
```

Run from this directory. Choose a different number from 0 to 4 to select a different matching size. Repeating the same command continues from the scratch copy. The time check runs between calls to the solver. Any terminal result needs independent proof generation or graph verification. The extra clauses in `scripts/layer8.py` use the two guarded path tests in [the degree note](DEGREE41.md), grouping children by their actual parents. When one parent is matched, its partner can be inserted on the path through the root if it is different from the other parent. This gives a path of length five between the children, forbidding a complementary three-edge path outside the root neighbourhood. When both parents can use distinct partners, the path has length six, forbidding a complementary path of length two. These runs were stopped before any refutation was obtained.
