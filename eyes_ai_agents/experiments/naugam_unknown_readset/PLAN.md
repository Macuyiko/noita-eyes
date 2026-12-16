# N870: unknown static independent read positions, prospective gate

Model frozen before fitting, 2026-11-16. Emit deck[h], swap positions h and
h+D (mod p), rotate right S. Every row resets the same arbitrary permutation.
The fixed alphabet is an UNKNOWN subset R of positions, shared across rows,
with R disjoint from R+1. Fix delta=D+S=1 and D=1-S modulo p. For prime83,
position scaling normalizes every nonzero delta to1 without changing outputs.
This assumes UNIVERSAL prevention of doubles, not just their observed absence.
No plaintext equalities, language, crib, free per-panel keys, or nonce step.
All cells, including raw0, would be ordinary inputs. Translation of positions
is a gauge: first panel's first input=0; no other input/key slot is fixed.

Question: can an exact, calibrated encoder handle smaller nonextendable read
sets that the N864 maximum41 normalization and fixed-window scans miss?
N503 relaxed arbitrary sets only for AFFINE numeric roots, not arbitrary keys.
Ledger inventory finds no exact arbitrary-root/global-independent-mask gate.
This is a scope generalization, not a new cipher recipe or established alphabet.

Encoding: byte-copy N862 fixed-slot core, all p head choices on each edge;
global U[i], H[e,i]=>U[i], !U[i] or !U[i+1], redundant exact cardinality
sum(U)<=floor(p/2). Unobserved U are existential; enumerate ROOTS only,
not arbitrary completions of unused U. Complete emitted-card channels retained.

Preflight: independently exhaust anchored root permutations for p5 fixtures
and a p9 source with R={0,3,6}, D8/S2, seed870000; three36-cell words,
first inputs0/3/6, first24cells used (72), last12 reserved (36). No resampling.
This R is maximal independent of size3 and cannot extend to maximum4. Compare
COMPLETE projected SAT root sets against literal decoding and global used-head
independence. Also quantify whether any feasible root fits a maximum4 read set;
do not assume ciphertext distinguishes them merely because source R does.
Tiny p5 negative adjacent-double case, plus repeated-prefix and unused-U cases.
Validate all threshold Boolean masks through p9 and gate truth tables.
Total small validation guard180s; abort on discrepancy, never fit Eyes first.

Recovery gate if preflight passes: fresh fixed seed870100, p29/S2/D28,
R={0,3,6,9,12,15,18,21,23,25,27}, shuffled root, three116-cell words,
first inputs0/3/6; train87cells each (261), reserve29each (87).
No resampling. Verify all29 card labels and all11 heads occur in training,
no doubles, nonextendable R. Known key, inputs and every clause/state must
check BEFORE any native fitting. This is an exposed synthetic capability
control, not a distribution-matched null or blind historical prediction.
No target fit this experiment; load/hash the full1036 sole corpus only.

Native: pinned N825 image/binary,16Kissat4.0.2/Horde workers,16CPU32GiB,
120s native soft /180s outer guard. Tiny SAT/UNSAT fixtures10s/30s first.
One source, one run, no seed/settings sweep or unchanged longer retry.
Freeze FIRST model before comparison. Strict gate requires exact anchored
source root, all261 training heads and all87 reserve symbols. Used-mask
identity follows from full source head coverage; extra unused U not required
to match. Ambiguous different keys remain compatibility only, gate failed.
UNKNOWN is unresolved capability, never a cipher exclusion. If gate fails,
stop before83/actual. If passes, separately freeze a full83 recovery gate.

Reversibility: card labels unique, ciphertext identifies h in current deck;
known h undoes right rotation then swap. Unknown letter names remain unmapped.
Raw positions zero-based/header-inclusive/half-open; no target holdout or
statistical significance claim. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Record exact code/input/key/CNF/log hashes and append ledger after audit.
