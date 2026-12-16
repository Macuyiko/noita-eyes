# A single two-swap epoch change cannot repair a hard-no-repeat wheel

**Exact conditional exclusion, not a recovered mechanism or general rotor
exclusion.** All 19,844 target cases have explicit independently summed
contradiction certificates. This explores a concrete small noncommuting
construction rather than introducing two arbitrary83-symbol rotor tables.

## Scope

Take one arbitrary83-label wheel C, nonzero constant step a, any fixed input
support S and arbitrary initial panel phases beta. At one common raw time
s in62..68, apply one fixed output-label permutation T. Before the switch:

    c[t] = C[(u[t] + beta_panel + a*t) mod83]

After the switch apply T to that output. T is a composition of at most two
transpositions, including overlapping ones. Known-key decoding is injective.
The plaintext alphabet size and language are unrestricted within the83 codes.

Two additional hypotheses are essential:

1. The support S alone guarantees no adjacent repeat for **all** allowed input
   pairs within an epoch. Hence S has no two values differing by a. Observed
   absence of repeats does not establish this guarantee for the true cipher.
2. H3 E4[68:102)~W4[71:105) and H5 W1[29:57)~E2[34:62) represent equal input
   words. Their observed isomorphs do not establish that interpretation.

The epoch-time range puts all of H5 before the change and all of H3 after it.
No E2 self-repeat, E4/E5 tie, stutter tie, crib or input alphabet cap is used.

## Three raw observations sharply reduce the construction choices

As in N155, the actual corpus contains equal-label pairs at lags +/-1 mod83:

| Panel | Positions | Label | Lag |
|---|---|---:|---:|
| E3 |20,102|47|82|
| W3 |13,97|48|84|
| W3 |24,108|11|84|

Every pair straddles every allowed s. If T fixes its label, equality of the
underlying wheel outputs forces two input codes differing by +/-a, contradicting
the support condition. Thus T must move **all three** labels11,47,48.

Identity and one transposition cannot do that. Two overlapping transpositions
give one of the two3-cycles on exactly these labels. Two disjoint transpositions
must pair these labels with one additional label:80 choices times3 pairings,
or240. These242 cases exhaust transposition distance<=2. A separate enumeration
of all permutations on the possible moved supports checks completeness.

## Exact chart contradictions

Undo T on both sides of H3. H3 and H5 must now be translations under a shared
bijective chart q into F83. Their displacements are nonzero because the observed
maps have no fixed labels. Scale q so H5's displacement is1, then enumerate all
82 possible nonzero H3 displacements. This permits arbitrary panel phases,
not just the observed index offsets3 and5 or common initial phase.

For every one of242*82=19,844 cases, graph-potential propagation gives either:

* a closed path whose required displacement is nonzero; or
* a path forcing the same q value on two distinct raw labels.

result.json stores each certificate as signed observed-map edges. check.py
independently sums their label coefficients and displacements. Every actual
case is excluded by a verified identity, without relying on solver status,
search timeout, random sampling or missing source recovery.

## Calibration and limits

Four known affine-chart map sources retain their true supplied T/displacement;
their necessary-relaxation survivor counts are13074,11180,11449,15198.
Four independent-permutation map controls have zero survivors. Each uses the
same19,844-case budget. These map sources validate the necessary screen only:
they are not full ciphertext recovery fixtures or matched statistical nulls.
No probability estimate, significance claim or source-to-Noita inference follows.
Surviving separate-component potentials would not establish an injective full
chart; no target case reaches that unresolved stage.

The independent checker verifies127,695 rejection certificates and50,901
surviving necessary systems across all nine cases using weighted union-find,
the three raw repeat pairs, all input hashes, exact candidate coverage and
the four supplied charts. All checks pass.

Within this particular one-change wheel family, retaining both passage hypotheses
and the hard support guarantee requires a perturbation of transposition distance
at least3. That lower bound is **not** evidence that such a cipher exists.
Text-dependent avoidance, homophonic output choices, other switch times,
input-dependent stepping, different wheel charts or false passage hypotheses
are outside this exclusion. The known N783 rotor fingerprints are not rescued
or rewritten by this separate test.

All1036 previously exposed target cells loaded from data/corpus.json; all
coordinates zero-based/header-inclusive/half-open. No untouched holdout,
plaintext, language, key fit or native solver. Plan/input/code/result/checker
hashes are in result.json and audit.json. Commands: `uv.exe run --no-project
python -B experiments/two_swap_epoch/run.py` and corresponding `check.py`.
