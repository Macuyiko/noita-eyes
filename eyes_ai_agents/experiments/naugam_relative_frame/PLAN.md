# N916: exact dynamic label-frame transport after passive hits

Conditional physical model emit deck[h], swap h/h+D, RIGHT S. Actual body
heads<K; optional first input can use allnpositions. Let A=phi(B) pointwise
on card labels. B is a VIRTUAL reference allowed allnheads, not a physical
plaintext hypothesis. Same observed output c: x=phi^-1(c), qx=B[pos_B(x)+D],
qc=B[pos_B(c)+D]. Proposed exact rule, rightmost map applied first:

    phi_next = phi o tau(x,qx) o tau(c,qc).

Derived by expressing each position swap as a label swap; rotations commute
with label renaming. Verify formula against independently moved full decks.
Proposed consequences: current read heads equal iff phi fixes c; then frame
unchanged. Otherwise support can add at most qx/qc (two labels). Whether c is
fixed is unchanged across its own step. Frame parity preserved. After a nonce
relative to R(root), frame is tau(H,P); its first affected shared output gives
a4cycle if H/P/qx/qc all distinct, otherwise a2cycle (nonzeroD). These are
model deductions to check, not observations about unknown Eyes states.

N828 ALREADY proves fixed-CT injectivity/no merging and supplies short-word
state collisions. Do not re-enumerate its libraries or advertise that theorem
as new. N901/902 first-hit protection is retained. N903's counterexample to
an indefinitely physical reference MUST pass; never cap the reference head.
The new candidate contribution is explicit post-hit frame evolution/current
read-position resync, not merely different states can give identical CT.

Frozen finite validation budget, no solver/key fitting:
* n3/n4 ALL pair decks, all ciphertext labels,D0..n-1,S0..n-1.
* n5 referenceidentity/all120otherdecks/allc/allD/allS, plus ALL14400pairdecks
  atD2S1/allc. Formula/support/parity/current-head criterion/current-label
  fixedness checked eachcase. Identity-reference sweep uses label covariance;
  full-pair sweep checks independent frames.
* n5 ALL120roots/5nonceheads/D1..4/S0..4, both affectedlabels H/P. Verify
  nonce frame and first-hit cycle claim, including overlap degeneracies.
* all n4deckpairs/common output words length3 atD1S1 (110592steps), tracking
  dynamic frame from initial boards, not recomputing it as the prediction.
* full known sources899000 and N913uniform/biased, ALL1036sourcecells each,
  per-panel virtual R(root) reference/body frame; physical heads/source inputs
  and all states replayed. Source truths are controls, not supplied target keys.
  Count post-first-hit equal-current-head cells and illegal reference reads.
  Specifically reproduce preexposed899000W4 raw2passivehit/raw3inputresync.
* full N903n7two-nonce13body counterexample: actual heads legal, virtual final
  head4>=K3, formula still exact. Protect against the already disproved shortcut.

No data-driven selection/tuning or replacement controls. At most60seconds
between-check guard on producer loops; terminal partial budget failures stay
partial, not rerun unchanged. Deterministic stdlib code; small finite algebra
enumeration is not a single-worker full-scale SAT search. Full tiny outputs
summarized by exact case counts/rolling SHA256 receipts; save full known traces.
Independent checker uses stationary arrays/clock for physics, reconstructs
frames from paired post-decks, independently recomputes composition, and
checks complete finite case counts/receipts and all source traces.

Falsifier: one wrong formula/support/parity/cycle/criterion case, lost true
trajectory, incorrectly rejected reference-counterexample, or budget incomplete.
Separate conclusions: exact algebra vs any recovery/encoding benefit. No claim
of useful pruning, smaller encoding, plaintext, cipher identification or gate
success follows merely from this theorem. No actual fit/exclusion in N916.
All full1036actual data/corpus.json loaded/hashchecked only, raw0based/header-
inclusive/half-open, allpreexposed. Exact source/key/input/code/corpus hashes.
Append ledger after independent audit; run python -B verify.py.
