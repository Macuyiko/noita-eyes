# N201: exact equal-row flow relaxation; modest profile strengthening

The interval formulation is exact for the stated finite-membership relaxation.
It is strictly stronger than N200's forced-positive row cap, but adds only three
sampled original-source edge rejections, all at depth72 supplied true edges.
No unknown key search or actual Eyes fit was run. No mechanism, key, plaintext,
language or general cipher exclusion is established.

## Conditional equivalence

For each open partial-permutation path, an optional binary diagonal occupies a
contiguous interval of time rows. Give that interval a forward arc with capacity1
and lower bound1 exactly when an observed positive forces it. Parallel identical
intervals can be aggregated: an integer flow between summed bounds disaggregates
into the forced diagonals plus that many optional binary diagonals.

Every closed-cycle residue contributes equally to all time rows. Let c count
its forced residues; optional closed residues may all be deleted without loss
for this UPPER-CAP-ONLY question. Add a return arc T->0 of capacity30-c.
Integer circulation then chooses interval diagonals with equal coverage k at
every time, for total row count c+k<=30. Conversely every finite membership
assignment respecting the partial G and a common row count<=30 gives such a
circulation after its optional closed residues are deleted.

This proves equivalence to finite assigned-edge membership/count feasibility,
NOT to existence of a single completing G on the remaining labels. Optional
diagonals may still give temporal columns that cannot be matched consistently
by the missing permutation edges. No exact-support-size lower bound is imposed.

## Exact small cases

71,008 cases exhaust reserve sizes1..3, three time rows, all partial injections,
all positive masks and caps0..m. A separate full binary-table oracle agrees on
every feasible/infeasible answer.110 cases pass the old positive-row bound but
fail common-row feasibility.

Example: path0->1, T3, positives M[0,0]=1 and M[2,1]=1. Its path diagonals
a0=a3=1 force row counts1,0,1, so the old cap1 test passes. Equal row count1
would force a1=0,a2=1, contradicting the final row a2+a3<=1. Cap2 is feasible.
The lower-bound flow returns a cut at cap1 and a witness at cap2.

## Reused source-bank profiles

N200's previously exposed four original sources, related global views and four
split-token-shuffle controls are reused with the SAME supplied u/partial true
edges/reveal orders. This is a paired constraint comparison, not fresh blind
recovery or repair of a failed gate. All144 base partial states are evaluated.
At each depth, up to32 candidate additions that passed N200 are selected by the
fixed transported reveal-order ranks. Untested candidates remain untested.

All3360 profile cases finish without safety interruption, about8.74 total
profile seconds. Certificates comprise3330 finite-membership witnesses, six
new infeasibility cuts and24 direct positive-row-cap rejections. The extra cuts
on ORIGINAL sources are:

| Source | Supplied edges | Added edge rejected beyond N200 |
|---|---:|---|
| 200001 | 72 | 64->6 |
| 200004 | 72 | 62->57, 62->76 |

Their three related global cases give the other three cuts. No sampled original
or global case gains a rejection before depth72. Every original/global base and
every sampled true-edge addition is feasible. Globals transport selection and
outcomes exactly; they are not independent replications. Source profiles and
nested depths are dependent. No p-value or universal early-pruning claim follows.

The24 direct row failures are reused control partial keys already refuted by
N200. This excludes only those supplied choices, not every G on shuffled data.
Controls preserve true-head split token counts/IVs, not motifs/all-head counts.

## Certificate verification

Independent checker imports no producer or flow solver. It builds equality
components on ALL finite cells, obtains their time spans and forced status,
then reconstructs interval bounds independently of the path formula. For every
feasible profile case it verifies integer bounds/conservation, disaggregates the
flow into binary equality components and reconstructs a positive-compatible
membership table with equal row counts<=30. For all six new rejections it
verifies a super-source cut capacity strictly below required demand. All direct
row witnesses and fixed sample scopes are checked. Deliberately damaged flow
and cut-capacity certificates are rejected.

The tiny oracle is independently regenerated using combinations of equal-sized
row masks, direct assigned-edge checks and subset enumeration. The N200 source
bank and its existing audit are fully hash-bound; its physical-source audit is
a prerequisite, not a new replay claimed here. Producer/checker both exit0.
Exact code/input/report/certificate hashes are in report.json and audit.json.

Sole full1036-cell data/corpus.json is unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
No actual conditional token profile is evaluated. Original prefix cuts remain
full[0:floor(2*n/3)),9IV+679body,348suffix excluded. Cipher coordinates are
zero-based/header-inclusive/half-open, body t=fullpos-1. Actual values were
previously exposed. No recovered key exists to claim or hash.

The finite flow constraint is a sound reusable check, but these sampled results
do not justify launching a blind permutation DFS. Consistency of the missing
edges with whole temporal columns remains a separate constraint; no full key
completion has been shown. Puzzle remains unsolved.

Commands: uv run --no-project python -X utf8 -B followed by
experiments/iv_interval_flow/run.py and check.py.
