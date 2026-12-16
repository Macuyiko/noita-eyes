# N63 — complete degree<=2 clock / arbitrary-wheel decision and key projections

## New recovery question, exact model and prior scope

N62leaves period83UNKNOWN; it does NOTexclude arbitrary polynomials. Replace
the free83-entry phase table with a SPECIFICglobal generator, not a new N61root
or extra Hall iteration:
    K[t]=(a*t*t+b*t+c)mod83,
    (q(raw_m[t])+K[t])mod83 in[0:30),
ONEunknown bijective q, shared reset/time, all first symbols ordinary. No
per-panel phase/header omission/noncontiguous support/source/letter assumptions.
Time-polynomial degree<=2is a HYPOTHESIS, not construction evidence. Higher
degrees/free period83tables remain outside any exclusion here. N27's linear
cap41result, N61's relaxation and N62's periodic UNKNOWNs stay unchanged.

Absorb cinto q, so c0without loss. Reflection q'=29-q,a'=-a,b'=-bpreserves
slot membership. Enumerate EACHnormalized coefficient pair exactly once:
    a0,b0..41; then a1..41,b0..82 (3445pairs total).
This covers ALL6889original (a,b)including constant/linear clocks; the42linear
representatives are an explicit consistency check, not inherited as new work.
Only the NONzero-aquadratic part is new relative to N27. No coefficient,
alphabet cap, phase convention or solver rule changes after evaluation.

## Complete unknown-wheel recovery, not a relaxation

For fixed a/b, every observed occurrence (m,t)ofraw labelcimposes
    q(c) in {(-a*t*t-b*t+s)mod83 : s0..29}.
Intersect these unary domains over ALLtraining occurrences. Include ALL83q
variables, even if some raw labels absent. A perfect bipartite matching is now
NECESSARY AND SUFFICIENTfor compatibility of the WHOLEtraining mechanical
model at these coefficients, not merely N61's local projection.

Return EMPTY_DOMAINwith rawlabel and original source coordinates whose window
intersection is empty; choose first contradiction in panel orderE1,W1,...,t
ascending. Retain only strictly shrinking occurrences in that certificate.
Otherwise use immutable N61matching; on failure save literal Hall set/union.
On success save complete qand verify EVERYtraining cell. Call it a mechanical
compatibility witness, NOTthe historical key or meaningful plaintext.

Also recover EXACTsupported qpositions across ALLperfect matchings at each
surviving coefficient. Relative to one matching, direct edge labelx->owner(pos)
for every allowed positionpos; an edge belongs to some perfect matching iff
its endpoints lie in the same strongly connected component (alternating cycle).
Producer SCCversus independent mutual-reachability audit; tiny complete matching
oracles must verify every supported edge. A pointwise union is NOTone joint key.
Do not splice qvalues from different compatible keys/coefficient candidates.

Freeze the prefix coefficient/key VERSIONSPACEbefore suffix diagnostics. Report
rank sets at348suffix cells derived from its exact supported edges, whether
all/some/no possible ranks fall in[0:30). These are set-valued structural
diagnostics, NOTplaintext letters or selection of a single recovered key.

Separately, for EACHprefix-surviving coefficient, intersect domains with the
FULL1036source and test exact perfect matching again. Record FULLcompatibility/
support projections or full-source certificates. This is a predeclared
retrospective extension test, NOTan untouched holdout or frozen-single-key
prediction. Do not use full-source fits to rewrite prefix diagnostics/scores.
No added coefficients, arbitrary key fill, language/letter fit in N63.

## Falsifier, finite budget, and complete proof accounting

Every dataset gets all3445coefficients, in frozen order, no native solver or
wall/conflict-limit assumption. At most3445prefix matching calls plus at most
3445full-extension calls; source window intersection can stop at its first
exact contradiction. Retain EVERYcoefficient classification and certificate/
complete matching/SCCsupport. Full extension ONLYprefix survivors, same rule
for positive/target/control. Exhaustive finite completion, not timeout, needed
for an all-clock exclusion. Unknown/interrupt must remain UNKNOWN, no exclusions.

Implementation falsifier: any excluded supplied true key, tiny contradiction
with full q/coefficient oracle, wrong supported edge, invalid source/window/
Hall certificate or scope/count mismatch =>INVALID_TEST/no actual test.

## Pre-actual finite tests and recovery boundary

Seed(role,i)=first4SHA256bytes big-endian of N63|2026102963|role|i masked31bits.

1.64tiny n5fixtures, cap1+i%2except i0cap1. Normalized pairs a0,b0..2then
  a1/2,b0..4(13pairs), all120qexhaustively evaluated by DIRECTsource formula
  (99840q/coefficient combinations). i0rowsA=B=[0,1,2,3,4,0], which atcap1
  makes a nonzero quadratic's noninjective field image require a Hall failure;
  record actual coefficient outcomes, no forced global outcome.
  i1..31Random(seed('tiny',i)):2rows length7uniform0..4. i32..63same RNGfirst
  draw normalized coefficient uniformly, q=sample5,then2rows of7slots uniform
  0..cap-1, emitq^-1(slot-K[t]). Tiny doubles/coverage retained, no replacement.
  Compare feasibility, every accepted qand exact supported positions to ALL
  oracle keys per coefficient, not just a supplied witness.
2.Reuse all128N61tiny matching domain fixtures (124160full assignments) to
  compare SCCedge supports against the literal union of ALLperfect matchings.
  Verify original Hall negatives too. No imported optimizer in independent audit.
3.32fresh full1036cell numeric positives. Random(seed('positive',i)), coefficients
  i0=(0,0),i1=(0,1),i2=(0,41),i3=(1,0); i4..31draw uniformly from normalized
 3445pair list. THENdraw q=sample83. At each panel/position choose slot uniformly
  among0..29excluding the at-mostone slot that would repeat previous raw output;
  emitq^-1(slot-K[t]). No key/coverage retry or discarded cells. These are
  known numeric position texts, not meaningful source/language calibrations.
  Require true coefficient included on prefix and full source, true qpositions
  in ALLexact supports, literal1036cell replay and true suffix ranks inside
  frozen prefix rank sets. Record ambiguity/forced positions, not exact true key
  when data cannot identify it. This is exact compatibility/projection recovery,
  NOTblind language or full historical-key recovery.
4.16label conjugations of positive3transport q; coefficient and exact matching
  feasibility/support projections must transport accordingly. They are symmetry
  checks, not independently meaningful controls or extra key fits.
5.Negatives reject invalid original coordinates/window intersection, bad Hall
  union, invalid matching, false SCCsupport, omitted reflection partner/scope,
  source-prefix/full exposure confusion, key-splicing and compatibility-as-solution.

After ALLproof gates, test canonical full corpus and SAME16N44named-count/
context/equality-preserving controls, identical3445prefix+extension budgets.
Controls preserve panel/split histograms, all within-panel equality patterns,
no doubles and534N15pinned values. No resampling or positive inference from all
controls rejecting too. No extra language, source hunt or Internet request.

## Independent audit, coordinates and complete goal

Independent checker imports no new producer: direct (q(raw)+a*t*t+b*t)modn
oracle, original coordinate/window intersections, literal matching/Hall witnesses,
BFSmutual reachability instead of SCC, every prefix/full coefficient and exact
support, frozen rank-set diagnostics, original 1036cell positive generators,
source/q/coefficient/key/code/corpus/control/transcript hashes and scope guards.
Reused N61finite matching is immutable/hash-bound; no native proof trust needed
when every finite certificate/matching/support is checked. Separate same-agent
code, not independent human review. No complete83!enumeration claimed.

data/corpus.json sole FULL1036cell analysis corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Original coordinates zero-based/header-inclusive/half-open. Prefix688,
suffix348already historically exposed; separate full extension explicitly
retrospective, not a disguised refit counted as frozen prediction. Output
plaintext POSITIONSare not identified language/characters.

Preserve original writers/results/UNKNOWNs; store every coefficient outcome and
certificate ingzipJSON, exact input/key/source hashes. Append scoped ledger/
review ledger-only manifest/run python -B verify.py. Actual mechanism/key,
meaningful full nine-panel plaintext and independent distinguishing validation
remain the full objective. Do not close it for a finite family exclusion,
compatible mechanical key or projection theorem.
