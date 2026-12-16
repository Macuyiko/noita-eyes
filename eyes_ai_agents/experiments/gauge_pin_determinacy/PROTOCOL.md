# N133: two-reference gauge-shift criterion versus actual linear determinacy

N132read the inert iso_relax.py source; no foreign execution or actual pin
extraction occurred. It selects raw coordinates whose canonical solutions shift
by7when a reference is pinned at0and7, then drops duplicate selected positions.
Independently test that LOGICAL criterion, not the unread GFSystem API or the
correctness of its16particular actual pins. No plaintext alignment is assumed.

MODEL: affine linear systems over GF83 with raw variable IDs0,1 and auxiliary83.
Main fixed system x-ref-u=1, gauge ref=0. All raw coordinates must be distinct
and extendible to a full83-position permutation; auxiliary u is unrestricted.
Use sorted-variable RREF, free variables zero, exactly matching the source's
stated canonical-solve assumption. Compare ref=0and7. Predicted falsifier: a
coordinate may shift with ref but still vary when u changes. A pair of valid
solutions with ref fixed and different x disproves determination. Complete both
raw assignments to83-position permutations without importing any cipher corpus.

BUDGET/ORACLES: exhaust all83^2assignments(x,u) atref0 in the fixed example.
Also192seeded gauge-invariant systems (96each GF3/GF5),3rawvariables+1auxiliary,
0..3linear rows, construct consistent right sides from a known assignment.
Brute allp^4assignments per small system, then select reference0; compare exact
forced-coordinate set with a nullspace criterion. Two-solve method may false-pin;
record counts, no retuning. Allinput/key/system hashes and complete oracle records.

CORRECTED CRITERION: after fixing the gauge, coordinate i is forced in the
LINEAR solution space iff every homogeneous nullspace basis vector has zero at i.
This is exact for that affine space. With additional AllDifferent constraints,
it is sound but potentially incomplete; do not call it complete injective-key
recovery. Distinct selected values alone cannot prove those coordinates forced.
No claimed actual cipher-family exclusion or historical key from a toy system.

CHECKS: independent exhaustive enumeration verifies fixed counterexample,
alternative complete permutation witnesses, all192oracle cases, and three damaged
certificates. Compare known affine spaces, including full-rank/zero-rank cases;
do not count related assignments as independent cryptanalytic replications.
No oldframework/foreign code import/exec. Source criterion modeled locally and
byte-bound to N132normalized text; actual external solver/source pins UNREPLAYED.

Soleactualdata/corpus.json staysfull1036SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
none of its values needed here. Coordinates are algebraic variable IDs, not Eye
positions; canonical Eye indices remainzero-based/header-inclusive/half-open.
No statistical controls, plaintext split, actual fit, new language/key/solution.
Ledger/verifyafter. This tests a proposed inference tool, not the solve objective's
completion or the general progressive family.
