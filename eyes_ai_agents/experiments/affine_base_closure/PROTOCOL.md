# N207: proposed affine-cycle base closure by direct certificates

FROZEN BEFORE NEW TARGET GAP/REACHABILITY EVALUATION. This record is pending,
not a claimed exclusion. No native solver or plaintext/alignment assumption.

Model:83distinct cards/common reset C/arbitrary unknown initial order, fixed
base f, each ordinary body step applies f to positions, swaps0 with selector s,
then emits top. Globally at most30 selector positions. Test TWO framings:
(A) all first cells ordinary; (B) first cell h is a free IV card swapped to top
without applying f, then ordinary body steps. No other updates, multiple swaps,
per-panel base/initial deck, state-dependent selectors or larger support.
Question: can f be ANY conjugate of an affine permutation z->a*z+b over F83?
This is about the BASE on hidden positions, not raw glyph values/letter maps.

Candidate proof branches, each independently required:
1. Any involution f (all cycles<=2) preserves U=union of f-orbits of {0}union S
under every base/top-swap operator. |U|<=2*(30+1)=62. Ordinary outputs lie in
C[U]. IV outputs lie in C[U]union{all observed h}, at most62+9=71 labels.
Compare each framing's prefix raw alphabet to this bound. No key search.
2. Long output orbit r>=41: nearest-repeat gaps d<=r force distinct selectors
f^d(0), per N40. Compute ALL raw-prefix gaps for A and HEADER-OMITTED body-prefix
gaps for B. At least31 distinct eligible gaps<=41 would reject r41/82/83 for
that framing. Freeze first31 numeric gaps with earliest source-coordinate
witnesses. If a framing lacks31, its branch stays UNKNOWN; no switch to suffix.
3. Output fixed and non-involutive affine cycle type: reserve is one82cycle
or two41cycles. Construct exact conjugacy fixing slot0 to N183/N187 strides1/2.
For B, base-before-swap equals swap-then-base with selector transformed by
f^-1. Selector0 cannot occur in observed body when f fixes0, because the corpus
has no adjacent doubles; remove unused0 without increasing cap. N187's exact
IV/common-reset/non-top cap30 contradiction then applies. For A, absorb the
first base into common C'=f(C); first output is now an IV swap, and remaining
steps use the same transformed selector set. Verify this algebra mechanically.
No old failure is rescued; prior exact-proof scope/hashes must match.

Finite classification: ALL82*83=6806 bijections a1..82,b0..82. Check primality
and every permutation/cycle decomposition/output length directly. Expected
partition to VERIFY, not assume:84 involutive (identity plus83 reflections),
6642 long-output,80 output-fixed long-reserve. If any type escapes these
branches, retain it UNKNOWN; do not amend after evaluation. Extend to arbitrary
hidden coordinate conjugacy by cycle-type classification, not numeric glyphs.

Input sole full1036 data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Use ONLY original raw prefixes full[0:floor(2*n/3)),688cells; body prefixes
full[1:floor(2*n/3)),679cells.348suffix excluded/unused. All data previously
exposed; logical necessary certificates, not untouched forecast. Coordinates
zero-based/header-inclusive/half-open; each repeat witness uses previous/current
full positions and interval[previous:current+1).

Before target evaluation: validate U invariance on ALL involutions and selector
subsets at n2..6 by exact operator-position BFS; independent checker must use
different orbit/explicit operator representation. Include empty S as a bound
edge case, not an emitting encoder. Check ordinary and IV labels stay in C[U]
or C[U]union H on32fresh known-key fixtures207001..207032 at original lengths,
cycling through identity/reflection/output-long/fixed-output-long affine cases.
Use arbitrary C and a random hidden-position conjugacy fixing0. Draw S30
excluding f(0) to avoid adjacent repetitions; headers per framing explicit.
Retain all raw coverage, no resampling to mimic target. Known keys check
mechanics/bounds/conjugacy, NOT blind key recovery. Repeat-bound fixtures must
never reject their supplied key. Verify fixed-output ordinary->IV and reserve
coordinate conversion exactly, including header state and all emitted cells.

Matched controls: first2N182 joint controls plus N183 global, same old hashes,
prefix/gap/alphabet/cap budget and no refits. Invariance is not independent
statistical replication. Their old N187 jobs already have exact contradictions;
check the source bank/hash linkage before reusing those certificates. If using
any unproved native outcome, label it UNKNOWN, never an exclusion.

Independent checker reconstructs target source coordinates/gaps/U proof,
all6806 classifications/conjugators, known-key RNG/physical emitters and
fixed-output state equivalence. Verify N40/N183/N187 independent audit/report/
checker/input hashes and exact scope (no need to import their executable
frameworks). Audit must name each ordinary/IV branch and any unresolved
condition. Conclusions conditional on this complete mechanism only; no Noita
language/plaintext/key or general affine-cipher exclusion. Record ledger after
work; run python -B verify.py before any new baseline claim.
