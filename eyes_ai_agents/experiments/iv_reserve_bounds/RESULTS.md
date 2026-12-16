# N183: IV rotating-reserve reduction validated; two strides excluded

This does not recover a mechanism, key, language or plaintext for Noita. It
validates the conditional reduction and rules out strides 0 and 41 only in
the frozen common-reset, first-cell-IV-swap, non-top-selector model with a
shared support of at most 30 selectors. All 80 other strides remain UNKNOWN.
The earlier ordinary-first/cap26 exclusions are unchanged.

The full 1036-cell corpus is loaded. Only full[1:floor(2*n/3)) is used for
bounds: 679 cells, body t=fullpos-1, zero-based/header-inclusive/half-open.
348 suffix cells are not used in the bounds; full derived streams are hashed
for mechanics/lineage checking. All actual values were previously exposed.

## Conditional proof

Attach each initial non-top card x to a token named x. Its initial reserve
position is q(x), where q is bijective on the 82 non-u labels. The initial top
u has no token. The IV h swaps into top; if h differs from u, u inherits h's
token. This initial ownership is exactly the N174 conditional decoder's
ownership. Each emitted non-top card loses its token to the former top when
they swap. This ownership transfer depends only on the observed cards and u.
Rotation changes locations, not ownership. Induction gives the same token
stream x_u for any reserve order and any fixed stride a.

At body index t the token's reserve position is (q(x_u[t])+a*t) mod82.
Thus q cannot be discarded as a static letter-map gauge when a is nonzero.
This is a reduction to a support-placement question, not a solution to it.

Let L=82/gcd(a,82). A single active selector can meet at most L different
initial token positions over time. If V distinct tokens are observed, at
least ceil(V/L) selectors are necessary. Also, repeated occurrences of one
token at distinct a*t mod82 require that many selector residues, regardless
of its unknown q. The maximum of these is the reported necessary lower bound.
Passing it proves neither compatibility nor historical plausibility.

Every head has V=82 in the actual prefix. Stride 0 has L=1 and requires 82
selectors. Stride 41 has L=2 and requires at least 41. Both exceed the frozen
cap30. The remaining classes have bounds far below30:

| Stride class | Number of strides | Actual lower bounds across 83 heads | Result |
|---|---:|---:|---|
| gcd(a,82)=1 | 40 | 13..14 | UNKNOWN |
| gcd(a,82)=2 | 40 | 11..13 | UNKNOWN |
| a=41 | 1 | 41 | Excluded in this model |
| a=0 | 1 | 82 | Excluded in this model |

Unit coordinate scaling q'=v*q and S'=v*S carries a to v*a mod82. All40
units and all82 strides are checked; the classes above have representatives
1,2,41,0. Composite modulus82 does not permit merging the first two classes.

## Verification and limitations

All decks, IVs, strides and three-selector words for sizes2..5 are exhausted:
161668 cases/485004 emitted body cells. The independently written checker
uses literal card/token pairs and explicit destination rotation; it imports
neither the producer nor N174 codec. Its exhaustive digest matches. These
finite checks supplement the induction, rather than prove all deck sizes.

32 fresh supplied-key fixtures cover all four classes (eight each), using
the nine original panel lengths: 32864 body cells. All replay exactly and
their true-head bounds reject none. Deck/support hashes and full selected
ranks are retained. This is supplied-key mechanics calibration, not blind
key recovery or a search-capability gate.

The same bounds run for all83 heads and all82 strides on actual, all16 N182
joint controls, and one global relabeling: 18 datasets/122508 stride-head
branches. Controls preserve per-panel raw/base prefix and suffix counts,
headers, pinned contexts and conditional counts/pins for all83 heads (11952
conditional panel checks). They preserve the N182 generation scope; no new
claim of independent historical sampling is made. Every control has the same
two excluded classes. Global relabeling transports all bounds exactly. No
p-value, target-specific signal or language claim follows.

Three damaged token-digest/bound/conjugacy artifacts are rejected. All per-head
coverage sets, temporal witnesses, stride results, source/key/code hashes and
small-case digest are in report.json; audit.json binds its exact bytes. No
actual q search, SAT witness, prediction or family-wide exclusion was attempted.

Commands (both exit0):

```
uv run --no-project python -X utf8 -B experiments/iv_reserve_bounds/run.py
uv run --no-project python -X utf8 -B experiments/iv_reserve_bounds/check.py
```

The next discriminating question is joint placement of the remaining82 tokens
under stride1 or2, respecting q's bijection and support capacity. It needs its
own frozen budget and complete proof auditing; these weak bounds cannot stand
in for that search.
