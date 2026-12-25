# The maximum degree at order 41

**Claim.** Suppose a counterexample to Erdős problem 64 exists and has minimum order 41. Among these graphs choose one with the fewest edges. Its maximum degree is at most eight. The proof uses only the exclusion of 4-, 8- and 16-cycles. It does not decide the problem at order 41.

## Parameter coverage

Use the [root and labelling argument](paper/bounds.pdf) from Sections 1 and 3. In brief, an edge joining two vertices of degree at least four could be deleted. A vertex of maximum degree d therefore has d cubic neighbours. The absence of a 4-cycle makes their induced graph a matching with a edges, and stops two neighbours from sharing an outside child. The lexicographically largest upper triangle puts the maximum-degree vertex first, with the matched pairs followed by the remaining neighbours. Their children occupy successive blocks. We obtain 1 + 3d − 2a ≤ 41 and 0 ≤ 2a ≤ d. A cubic graph on 41 vertices is impossible by parity.

| Maximum degree d | Range of a | Pairs covered by this file |
|---|---|---:|
| 4, 5, 6, 7, 8 | 0 to ⌊d/2⌋ | 0 of 19 |
| 9 | 0 to 4 | 5 of 5 |
| 10 to 13 | 0 to ⌊d/2⌋ | 26 of 26 |
| 14 to 20 | ⌈(3d−40)/2⌉ to ⌊d/2⌋ | 25 of 25 |

For 55 of the 56 covered pairs the ordinary formula and DRAT proof suffice. The separate clause audit reconstructs the degree flags, the root, the matching, the 4-cycle clauses, transpositions and the full prefix moved by each additional permutation. The cycle checker verifies each cut as a connected simple 2-regular graph of the specified order. Entries such as a null solver time record unavailable timing data in a recovered proof. Both raw hashes and the proof check are still required.

## Why six cases suffice for d = 9, a = 0

Use vertices 0 through 40. The root is 0, its neighbours are 1 through 9, and their pairs of children form the set X = {10,…,27} in consecutive pairs. The parent of x in X is ⌊x/2⌋ − 4. Every permutation of the nine pairs, along with their parents, and every flip inside a pair preserves the fixed initial rows. A child cannot be adjacent to both members of a different pair since the other parent would complete a 4-cycle.

For each child record whether it is adjacent to its sibling and how many different other pairs it meets. Among lexicographically maximal labellings, child 10 maximizes this tuple in lexicographic order. Indeed we can choose any child to occupy that position. Its first free bit records the sibling edge. Every other pair can be oriented and ordered so that the blocks 10 come before the blocks 00. The tail follows all these blocks. This proves the maximizing property and the ordering of the blocks in the first free row.

Split on the sibling bit s and the number b of other pairs met by child 10, truncated at two. The six parts use index 3s+b. The first three tested bits are those for 11, 12 and 14 in row 10. For s = 0 no pair has an internal edge. When b < 2 every child with sibling bit equal to s has at most b neighbours in other pairs. No bound is imposed on a child with a smaller sibling bit.

## Marking two-edge paths

For each w from 10 through 40 build two binary trees. A leaf y represents a potential middle vertex of a path w,y,x with x in X and all three vertices distinct. Internal nodes partition the leaf set into disjoint halves. A flag at a node records existence of such a path ending in the indicated child pair, with y in its subtree. Use each of the following conditions separately.

1. The middle vertex is outside X, so y ≥ 28.
2. The endpoint x is a non-neighbour of w. Middle vertices can be anywhere from 10 through 40 except w.

For each tree include forward implications from the two edges and any guard to the leaf flag, then from each flag to its parent. Forbid flags for distinct pairs in opposite subtrees of a node. To see that a graph avoiding 8-cycles can extend to these flags, assign each flag its exact existence value. A forbidden combination gives paths w,y,x and w,z,t. The two middle vertices differ. In the first tree neither can be an endpoint. In the second tree both middle vertices are neighbours of w, and both endpoints are non-neighbours. Thus x,y,w,z,t are distinct. The two parents i,j differ, and 0,i,x,y,w,z,t,j,0 is a simple 8-cycle. The Lean lemma `Sharp.guarded_cycle` proves this last distinctness and adjacency claim. Without either condition the two paths might overlap and the inference would fail. Only the guarded construction and the tree with intermediate vertices outside X are used by the proofs.

## Verification and remaining cases

The initial search for (41,9,0) was paused. Its file in `receipts/degree41` supplies 127,717 individually checked 8-cycles to all six parts. The state field describes that preliminary search. Each part has its own completed proof and hash record in `receipts/split41`. The rebuilt formulas matched the inputs to the proof generator byte for byte. All 61 proofs were checked with drat-trim, accounting for 1,236,771,676 uncompressed proof bytes. The graph reduction and the encoding argument above remain part of the proof.

* [Direct replay](receipts/replay41.log) covers 55 cases. [Six-part replay](receipts/replay_split41.log) covers the last parameter pair.
* [Verifier](scripts/high41.py) checks the complete set of 75 pairs and the 56 covered pairs. The [six-part generator](scripts/split41.py) reconstructs the guarded clauses. See [replay instructions](README.md).
* The [structural argument](paper/structure.pdf) also gives at least 32 cubic vertices. This restriction cuts across the degree cases. It does not eliminate an additional whole pair from the list of 19.

