# N683: exact fixed-pair support and chain constraints

Under the conditional thirteen-card unordered-pair readout, the eight known
stutter-fixed pairs in the main68-symbol component collectively touch at
most ten cards. At least three cards are absent from all eight pairs. Each
of the three distinct chain pairs51->26->20 must contain the same positive
number of those absent cards: either one each or two each.

These are necessary chart constraints. They do not give the card identities,
a pair labeling, cipher mechanism, plaintext, language or key. Neither this
pair model nor the repeated-input/read-head hypotheses are established.

## Proof

Let F be the graph whose edges are the unordered card pairs that must each
remain unchanged under the stutter. Consider permutations keeping every
listed edge setwise. A vertex lying in two listed edges is fixed individually
as their intersection. Fixing it forces the other ends of its incident edges
to be fixed; this propagates throughout any component with at least three
vertices. In an isolated-edge component, only its two ends may swap. Cards
absent from all listed edges may permute freely among themselves.

The stabilizer is therefore exactly C2^t x S_z, where t is the number of
isolated-edge components and z the number of absent cards. If z<=2, every
element squares to identity. Its action on unordered pairs then also
squares to identity, contradicting the observed three distinct chain
symbols. Hence z>=3, or support(F)<=10.

The covered cards' residual action consists only of disjoint swaps. A pair
containing no absent card cannot have three distinct successive orbit
points. Therefore the chain pairs each contain an absent card. The absent
set is invariant under the stutter, so their number of absent endpoints
is constant along the chain. This rules out counts such as2,1,1.

The raw partial maps put the eight fixed labels
13,19,21,42,44,47,49,70 and the distinct chain51,26,20 in the same68-symbol
component. That component cannot intersect a five-symbol invariant auxiliary
class, so every one is necessarily a pair within this model. The support
and chain constraints consequently hold regardless of which auxiliary set
is chosen. Apply them also to additional observed fixed labels when those
labels are assigned pairs. There need not be exactly three absent cards,
nor need the stutter itself be a three-cycle.

## Verification and practical strength

Producer: exhaust all card graphs for n2..6 and all vertex permutations via
fixed-edge-mask subset accumulation. For every graph check stabilizer order
2^t*z! and noninvolution count2^t*(z!-I_z). All33866 graphs and16878 chain
checks pass. The independent auditor instead enumerates allowable perfect
matchings from per-card domains, checks each actual permutation and the
chain corollary, and independently counts involutions by chosen paired sets.
Explicit thirteen-card boundary examples retain a three-cycle on three
absent cards and reject a fixed-edge graph covering eleven cards. Audit PASS.

Exact search-volume counts, ignoring all other data:

| Fixed pair labels | Edge sets with support<=10 | All edge sets | Fraction allowed |
|---|---:|---:|---:|
| 8 | 17413103565 | 23446881315 | 74.27% |
| 9 | 99925122440 | 182364632450 | 54.79% |
| 10 | 462524076729 | 1258315963905 | 36.76% |

Producer uses inclusion-exclusion; auditor uses an exact-support recurrence,
also checked against all small graph histograms. These fractions count
uniform distinct edge subsets, not a justified ciphertext null distribution
or confidence in this mechanism. The support constraint alone is modest.

Post-evaluation N682 source diagnostics: the support bound rejects2 of16
saved failed charts, and the chain condition rejects7; their union rejects8.
The winning error16 chart has five absent cards but chain endpoint counts
2,1,1, so it cannot satisfy the stutter. The source truth has2,2,2 and survives.
This does not change N682's failed recovery gate, justify an actual fit, or
turn the failed run into a success. The diagnostics were not fed back into
that frozen search. A useful next inference step is constructing charts
whose complete stutter action is satisfied from the start.

All1036 previously inspected source symbols remain in data/corpus.json.
Coordinates are zero-based, header-inclusive, half-open with explicit window
offsets1..L-1. This is a model-conditional deduction, not a direct observation
about the actual plaintext. No untouched prediction or statistical test.
There is no recovered key. Exact corpus/code/source/chart/result hashes are
in result.json. The finite proof checks use standard-library Python only.

Commands:

```text
uv run --no-project python -B experiments/pair_fixed_stabilizer/run.py
uv run --no-project python -B experiments/pair_fixed_stabilizer/audit.py
```

Result receipt SHA-256:
`41bd0b1b87848391a6fa48245bb5b499a33c75c1158fc7f4f8e68521e88ee2b8`.
Auditor SHA-256:
`6de4965d6d6a7d17bfa6da926e953dee531b0bb77cc41bc4b47853c0a16a4266`.
