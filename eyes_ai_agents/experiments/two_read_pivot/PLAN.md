# N735: direct physical two-read pivot recovery

Frozen before native fitting, 2026-11-13. Not a solution claim.

Model: thirteen cards in one common initial order (identity by card renaming).
Input selects two VARIABLE nonpivot positions 1<=i<j<=12, emits the uniquely
labelled unordered identity pair there, then updates
`state[0],state[i],state[j] = state[i],state[j],state[0]`.
Five additional static inputs emit their five distinct auxiliary labels and
leave the cards unchanged. Thus 78 pair outputs +5 auxiliaries, 66+5 inputs.
Unknown is one bijective output chart. No language/input-alphabet cap or crib.
This is the exact N635 prototype orientation; the common-read-position
N637/N638 exclusions do not cover two variable read positions.

All 1036 corpus cells, including first cells, are modelled. Equal INPUT words
are explicitly hypothetical: E2[40:71)~E2[75:106),
E4[58:90)~E5[59:91), E4[69:102)~W4[72:105),
E1[34:50)~W1[34:50). All four imposed, unlike N734's deletion policy.
State variables are card positions; the two selected positions directly give
the input. No geometry-only chart or independent free entry state accepted.

Question: can direct physical-history inference recover an unknown chart on
a known-compatible full-size example? Falsifier for compatibility is exact
INFEASIBLE under this complete scope, not UNKNOWN. Failed source recovery
stops the actual fit; a positive fit alone proves compatibility, not message.

Budget: exhaustive n4 chart oracles first (12 fixtures, 5040 charts each),
two full supplied-key clause/native feasibility checks, then source735000
unknown recovery, 180s CP-SAT native limit,16 workers, seed735. If it recovers,
source735001 then actual get identical 180s/configuration; otherwise stop.
No supplied-key hints in unknown fits, no parameter/seed retries.
Keep search-progress logs, search-start/presolve diagnostics, branches/conflicts.
Tiny fixtures use1worker for exact oracle comparisons.

Controls: fresh full-length examples of this recipe, all83 outputs, no within-
panel adjacent equalities, nine distinct first labels and common [66,5] next.
All four word identities imposed by unioning input coordinates. Condition
generation on those properties only, at most1000 deterministic seeds per
source. The whole isomorph pattern/stutter profile is NOT matched, so recovery
is calibration only, not evidence of comparable difficulty or significance.
Small negatives/random fixtures exhaust all charts and use the same solver
configuration as small positives. Native full UNKNOWN cannot exclude anything.

Evaluation: no untouched Eyes data; full corpus previously exposed. No language
prediction. Accepted keys need independent forward/decode/rewind of every cell
and exact word checks. Normalize card names through the common initial head;
auxiliary slot names sorted by eye label remove the irrelevant5! gauge.
Input/key/implementation hashes saved in result/preflight/source receipts.
Source truth is supplied only in separate feasibility checks; hidden from the
unknown fit. Recovery means any fully verified compatible physical key, not
necessarily the generating key or a historically identified key.
