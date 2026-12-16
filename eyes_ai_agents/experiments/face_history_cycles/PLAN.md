# N711: exact face-history cycle audit on frozen partitions

Frozen2026-11-13 before evaluation. Stop N708-710rank-only encoding tweaks.
For a fixed partition and all4relative C3 maps, their local parity equations
express each card orientation sign as one binary component variable or its
complement. Sorted triple faces are(0,1+s,2-s). Initial per-card face phases
alpha are free in F3. Every normal output rotates that card+1 after emission.
For aligned E2 outputs x at t, y at u, equal selected face offsets require:
alpha(card_y)-alpha(card_x) = face(y)-face(x)+count_before(x)-count_before(y)
mod3. Counts use body[1:t)normal selections. This is independent of rank;
rank equality is still separately necessary. Auxiliary outputs are identity.

Eliminate alpha via a spanning forest on the card equation graph. Cycle
residuals are affine F3 equations in binary orientation-component variables.
Solve exactly by meet-in-the-middle subset sums, <=27binary variables,
atmost2^13+2^14vectors; count all satisfying orientations, reconstruct one
phase witness. No continuous F3 relaxation of binary variables. Nonzero count
is compatibility for this frozen partition only, including orientation gauges;
not distinct plaintext keys. Zero rules out every orientation and initial
face phase for that fixed partition/equal-offset hypothesis.

Frozen cases: true source708000/708001 keys; source0 final fitted partitions
fromN709 andN710; actual frozenN706partition (already rank-rejected N707).
No refit or candidate selection by phase score. Prior data/candidates exposed,
not independent replications or blind prediction. All4C3 raw maps retained;
face history tests E2[40:71)~E2[75:106) only. Body[1:L), zero-based/header-
inclusive/half-open, actual1036soleunchanged data/corpus.json.

Calibration:32affine-graph fixtures at2..5cards,16planted compatible/16forced
inconsistent selfloops, brute all binary signs and all3^n initial phases.
Known true source signs must pass exact cycle equations; every positive result
must give actual face-offset equality at every aligned normal cell. Independent
auditor builds original equations directly and checks finite bit solution count
with a separate exhaustive component search (<=27bits; use Gaussian-linear
pruning rather than brute2^27 if needed), all tiny phase/brute oracles, raw
maps/C3/observed counts/hash binding. Budget30sec standardlibrary per producer
and auditor; no CP-SAT/nativeworker/model fits. Save exact inputs/code/key/
equations/result hashes and ledger. No cipher/key/plaintext conclusion.
