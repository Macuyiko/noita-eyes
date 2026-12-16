# N212: cycle-coordinate gauge canonicalization, no native fitting

Frozen before new validation. N211 joint model q/S at supplied canonical R.
Claim: cycle rotations and permutations of equal-length cycles commute with R
and can always put each cycle's smallest token index in its first slot, with
equal-length cycles ordered by their smallest token. This is a coordinate
gauge, not a new restriction on keys/ciphertext, and does NOTinfer cycle types.

For h commuting with R, q'=h*q and S'=h(S) preserve membership R^t(q(x))inS
for ALLtimes. Canonical h rotates each old cycle to its least-index assigned
token and sorts equal-length cycles by that minimum. Cannot rotate q without
also transporting S; arbitrary h not commuting with R is not allowed.

Falsifier: any q/S loses bijectivity, support cardinality, commutation, canonical
minimum ordering, or ANY membership cell. Before further native search validate
ALL integer partitions of m=1..5, ALLq permutations, ALLSsubsets, t0..2m:
exact finite28962cases, no seeds/selection/restarts/timeouts. Controls: complete
finite coverage, plus damaged noncommuting h and untransported support. Input
R/q/S and outputs recorded in rolling SHA256 receipt. Known supplied keys only,
NOTblind recovery. No source-key/current N211 result selects parameters.

Independent checker imports no producer/framework and canonicalizes by rotating
token words on cycles and sorting equal-length words, rather than explicit
old-to-new slot maps. Verify all cases/receipt and negative fixtures. Include
the all-times algebra proof; finite cases alone do not prove all sizes.

No native solver, actual/source/control fitting, language, crib or target score.
No actual corpus is substituted: pure model algebra only, data/corpus.json
unused/unchanged; all actual data previously exposed. Token/slot indices here
are zero-based model coordinates, NOTciphertext positions. N211jobs continue
unchanged. This does not rescue any earlier failed gate or establish a mechanism.
Record ledger after terminal N211registration; any native test of this new
symmetry breaking needs a separate frozen record/fresh calibration.
