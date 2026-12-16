# Corrected repeated-word hypotheses exclude common-reset fixed insertion

The simple rule "select a slot, emit its card, move that card to a fixed
insertion slot" cannot satisfy the three corrected long-window input-word
equalities under a common initial deck. This holds for arbitrary insertion
depth, arbitrary initial card order, no alphabet-size bound, and even when
selecting the insertion slot itself is allowed as an identity move.

This is a conditional mechanism exclusion, not a decryption or proof that
the observed isomorphs are repeated plaintext. Different initial decks,
state-dependent input choices/homophones, variable insertion slots and
other deck updates are outside this result.

## Exact scope and contradiction

The sole corpus is data/corpus.json, all1036 symbols. Assumed equal input
slots are offsets1..length-1 within these raw windows:

- H1: E2[39:71] and E2[74:106].
- H2: E4[57:90] and E5[58:91].
- H3: E4[68:102] and W4[71:105].

The first cell of each window is omitted from input equalities. No extra
overlapping E4/E5 alignment, Caboose or language constraint is used. Three
framings are tested separately: all raw cells emitted with unknown initial
center H; raw0 external and raw1 onward emitted with unknown H; raw0
external, raw1 records the initial center66, and raw2 onward emitted.
The first two enumerate all83 values of H; the third has one case.

For fixed H, observed cards determine static reserve-token ownership.
Each token belongs to one of two fixed banks around the insertion slot.
Equal input slots require equal bank colors. A repeated token's distance
from insertion is one plus the number of distinct intervening tokens of
the same bank. Equal slots therefore imply equal such counts. After
same-bank merges, these are necessary integer linear equations in binary
bank colors. In every one of167 cases, a sum of2..7 equations has all-even
coefficients but an odd right-hand side. No binary bank assignment can
satisfy it, regardless of k, card order or input-alphabet size.

## Which hypotheses suffice

Numbers below are cases with a checked parity obstruction, not numbers
of excluded complete keys. A missing obstruction is only consistency of
the parity relaxation, not a compatible encoder.

| Input-word assumptions | All raw emitted /83 | Raw0 external /83 | Raw1 initial center /1 |
|---|---:|---:|---:|
| H1 alone | 0 | 0 | 0 |
| H2 alone | 0 | 0 | 0 |
| H3 alone | 0 | 0 | 0 |
| H1 and H2 | 73 | 83 | 1 |
| H1 and H3 | 0 | 0 | 0 |
| H2 and H3 | 6 | 2 | 0 |
| H1, H2 and H3 | 83 | 83 | 1 |

Thus, when raw0 is external, H1 and H2 already exclude this common-reset
mechanism in both tested interpretations of raw1. For the all-ordinary
framing, the third hypothesis completes the exclusion. None of these
tests identifies which plaintext hypothesis would be false if this were
the actual mechanism.

## Reopening the historical scope

N89's parity certificates remain valid for their untrimmed hypotheses.
This experiment reopens fixed insertion under the later corrected input
coordinates. It does not reuse the old infeasibility as if it applied
automatically. The original new four-window test forbids the identity
move and checks167 cases:9 structural plus74 parity contradictions in
the all-ordinary framing,1 structural plus82 parity in the external
framing, and1 parity in the initial-center framing.

Only after recording that result, IDENTITY_PLAN.md widens the model to
allow the identity move. All167 cases then have parity contradictions.
ABLATION_PLAN.md removes the stutter hypothesis and recompiles everything;
all167 still have parity contradictions. This recompilation matters:
dropping equations mentioning the stutter would not remove its bank
merges. SUBSETS_PLAN.md then registers the six proper-subset tests above.
All earlier receipts are retained unchanged.

## Verification and bindings

The first control stage checks7776 physical four-card cases without
identity moves and24 fresh83-card sources with target panel lengths and
the exact corrected input ties. The identity extension checks all24576
four-card deck/depth/four-cell combinations, including doubles and initial
center emissions. Every true bank coloring satisfies all integer equations.
Control inputs, operation streams and keys were subsequently regenerated
and hash-bound in control_bindings.json; this did not change test outcomes.

audit.py imports no compiler or producer. It derives static tokens by
literal swaps in canonical physical slots, constructs bank components
by graph traversal, rebuilds every integer equation and verifies every
even-LHS/odd-RHS certificate. For retained subset relaxations it separately
checks GF2 consistency by dense elimination. All1503 center cases across
the original, widened, stutter-ablation and subset receipts pass. These
are overlapping tests on the same data, not independent replications.
No native solver, key fitting, language score or statistical significance
is involved.

All target data previously exposed; no predictive holdout. Coordinates
are zero-based/header-inclusive/half-open; each case explicitly records
the payload's raw offset. Input/kernel/plan/producer SHA256 values are
inside each receipt. Important bindings:

- Three-window identity-allowed receipt, ablation.json:
  `a4309b88bb5df822fd337d5122d042ff1faaed6b91030b6cfe653d090abd10ad`.
- Independent audit.py:
  `17cc775becb14ec3f9b5a311e86848d5aa7c0c7453bdfb7c10dce279af4a7018`.
- Control input/key bindings:
  `efdaa63c4b064c1e5435b69306e14c9febc0c2dfc84181af85f5ded0b7b14ea3`.

Further unknown-order fixed-insertion fitting under these same common-reset
and word assumptions is unwarranted. A revisit needs a materially different
reset/input interpretation or move rule; relaxing the alphabet cap alone
cannot repair this contradiction.
