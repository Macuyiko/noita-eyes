# N675: exact affine cycle/period tests exhaust without obstruction

All252 branches finish NO_OBSTRUCTION_EXHAUSTED, zero contradictions/caps/
unstarted cases. The AGL(2,9)-on81 plus separate2-position candidate remains
unresolved. No coordinate embedding, cipher witness, key or plaintext supplied.

Same four corrected trimmed input/read-head word hypotheses and common
conjugate relative-action assumption as N674. Raw zero-based/header-inclusive/
half-open windows use offsets1..L-1: E2[39:71]~E2[74:106],
E4[57:90]~E5[58:91], E4[68:102]~W4[71:105], E1[33:50]~W1[33:50].
All1036 corpus cells loaded, all target information already exposed. No
language, alphabet, new equal-input assumption, history fit or pristine split.
This is specifically F9^2, not arbitrary81-point geometry or AGL(4,3).

## Exact inventory and new period information

All affine transformations of F9^2 have24 distinct complete cycle types.
Producer enumerates6471 translation-conjugacy representatives of5760 invertible
matrices. Rank(I-A) distribution:5049 rank2,710 rank1,one rank0. Rank2 permits
only translation class0; rank1 permits0 and a nonzero quotient representative;
identity permits0/nonzero translation. Scalar matrices commute with A and identify
the nonzero rank1 quotient classes. Independent audit directly enumerates ALL
466560 matrix/translation elements and obtains the same24 types, without relying
on that representative reduction.

Exactly four nonidentity types have9 fixed grid points:9 fixed plus uniform
cycles of length2,3,4 or8 on the remaining72 points. The observed three-point
chain51->26->20 excludes length2. N674's84 surviving axis/exceptional cases
therefore split into252 order3/4/8 cases. In the order3 branch,20->51 is forced.
It is a conditional unobserved edge, not a newly observed ciphertext fact.
No new edge is forced for orders4/8. The84 changed order3 geometry closures
remain consistent; their8546 proof records replay independently. No case is
eliminated by period completion or line capacity.

## Stronger cycle-completion test

For each relative-map word, observed closed cycles consume equal-sized cycles
in a candidate full type. Open chain vertex lengths must pack into remaining
cycle capacities; unconstrained labels fill unused positions. This is an exact
permutation completion criterion for each type, stronger than group-order
divisibility. It still does not enforce a common coordinate chart for all words.

Fresh strict partial-map/inverse search uses corrected N674 maps, length limit8,
50000 state cap and5 seconds per case, with600 seconds for the actual batch.
Domains<5 are safely pruned only after all38 component signatures with<=4 known
edges are verified compatible with the inventory; composition cannot increase
domain size. State deduplication includes the last generator. There are34944
retained states across252 cases, at most212 in one case and maximum word depth7.
Every retained state is expanded before depth8; actual batch0.583 seconds. Hence
longer word depth alone cannot extend this literal partial-composition test.
Additional inferred entries or genuinely joint geometry would change its inputs.

## Validation and limits

11969 small partial-permutation/cycle-type completion checks agree with complete
permutation enumeration n3..5.24 tiny word cases agree with direct reduced-word
enumeration; the negative pair of involutions exposes a forbidden3-cycle product
at depth2. Eight previously exposed N674 affine fixtures survive at their true
axis/period, and all new edges agree with independently recovered affine maps.
These are soundness controls, not fresh cipher recovery or statistical nulls.

Audit imports no producer. It enumerates the full affine group, uses connected
components versus directed paths for partial-map signatures, capacity-histogram
packing versus list-bin packing, and full inverse arrays/pointwise word evaluation
versus sparse dictionaries. It independently re-enumerates every actual state,
checks all counters/statuses, and replays the new geometry certificates. PASS.
The result is a completed necessary test, not affine compatibility or exclusion.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Receipt:de32c0ddbfac827472aeb13876c0828bbd17f76cbe560547e55a963176a62e35
- Audit code:a9d67e8fcf660e07150080332bb5f7ba91c82523c1a8bfe637255e5085b516f7

Receipt pins corpus/frozen helpers, prior cases/controls/audit, plan/producer,
exact inventory, preflights, controls and target results. Reproduce:

```text
uv run --no-project python -B experiments/affine_stutter_orders/audit.py
```
