# N1132: all three Cluster-2 relabelings change at the W4[67] junction

Retrospective descriptive analysis of exposed data (`data/corpus.json`,
SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`).
Zero-based, header-inclusive, half-open; positions are on the first-named panel.
No cipher, alphabet, language or plaintext equality is assumed or established.

Command: `uv run --no-project python -B experiments/w4_junction_step/run.py`
(output stored in `result.json`).

## Question

N1056 asked for the single-step change across the extra cell `W4[67]=21`, seen
from both W4/E5 (shift -1 to -2) and E4/W4 (+2 to +3). This pass also asks
whether the E4/E5 relation, which has no positional shift there, stays fixed.

## Observations

| Pair | Single bijection over the joint range? | Forced split location | Shared labels keeping their partner |
|---|---|---|---|
| E4/E5 (+1 throughout), E4[46:98) | **no** | end of piece 1 at E4[65..68] | 1 of 3–5 (E4 label 69 only) |
| W4/E5 (-1 then -2), W4[34:101) | no | W4[65..68] | 0 of 8–9 |
| E4/W4 (+2 then +3), E4[46:102) | no | exactly E4[46:65) + E4[68:102) | 0 of 3 |

- The E4/E5 conflict example: `E4[56]=79 -> E5[57]=19` but `E4[68]=79 -> E5[69]=9`.
- Both Cluster-2 triangles close exactly: before, E4->W4->E5 agrees with E4/E5 on
  16/16 shared labels; after, on 25/25.
- The "step relabeling" of W4 labels (before partner -> after partner) is
  obtained on 9 labels via E5 and 3 via E4; they share one label (75->17) and
  agree. That agreement follows from the two triangle closures and the one
  E4/E5 label (69) that keeps its partner, so it is **not** independent evidence.
- Correction of wording in N1056 Part B.3: `E4[49:90) ~ E5[50:91)` is not a
  single bijection (conflict above). E4/E5 keeps the same *offset*, not the same map.

## Reading (model-conditional, not established)

Consider the class where the state is a permutation updated on the right by an
input-dependent move, `S[t+1] = S[t] o U(x[t])`, and the output is read from `S[t]`
(this includes the ordinary emit-top deck). In that class two streams that receive
the same moves from some point on are related by one fixed output relabeling, even
if they differed earlier. Re-locking with a *new* map after a disagreement is
therefore expected. It does not discriminate between models in this class.

What the class does constrain: an extra move in W4 alone would change W4/E5 and
E4/W4 but leave E4/E5 unchanged. Since E4/E5 also changes, within this class
E4 and E5 must receive different moves inside roughly E4[65:68) / E5[66:69),
the same short stretch where W4 has one extra cell. That reads as a short
variable slot (all three messages differ locally, W4 one cell longer) between
long shared passages. Under other mechanisms this deduction need not hold.

This is one retrospective coincidence (forced break window about 4 of 52 cells),
not a significance claim, and it uses windows already selected in N1056.

## Prior coverage (added after a ledger search)

N1066 already derived the 9 W4-side arrows at this insertion (at least 17 moved
labels) and noted that two of the three E4[65:68)/W4[68:71) bridge pairs conflict.
N1069 localizes the insertion to raw 67, or 65..69 with one exception. N254
records the E4/E5 conflict between H2 and E4[68:98)~E5[69:99). New here is only
the framing: the E4/E5 split is forced into the same 4-cell window.

## Limitations / next

- Step relabeling support is tiny (9 + 3 labels); its structure cannot be
  characterized from this junction alone.
- Next: test the same "three relations break together, then re-lock" pattern at
  the other divergence/re-sync points (Cluster 1 copies, E4/W4/E5 opening exit)
  before building any model on it.
