# Whole-stream zero delimiters and pairable passages

Different scope from N215: concatenate all nine intact canonical trigram panels
into a circle, then divide only at000. Not a panelwise zero-cut alignment test.
The community worksheet has not been fetched and no claim about its actual
formula is made. This checks the supplied idea on the sole full1036 corpus.

Two EXPLICIT conventions, fixed before calculation:
1. Passage includes exactly one zero endpoint: length is cyclic zero distance d.
2. Zero is removed as delimiter: interior length is d-1.
For pairing trigrams, every passage must have even length. No padding, partial
panels, extra zeroes, hidden separators, splitting/reversing within a panel or
changing the trigram convention. Separately consider removing exactly full[0]
from EACH panel; all actual first symbols are nonzero, so all six zeroes remain.

Budget: exhaustive9! panel orders with original panel direction. Count feasible
orders and parity profiles; retain only the first compatible order as a witness,
never as a discovered reading order. Cyclic rotations are not replications.
Also check the canonical interleaved order and east-outward/west-outward and
east-outward/west-inward orders, selected here before the computation.

Falsifier: no order can give all-even passages under a convention. Positive
compatibility is not a decoding or statistical significance. All corpus/order
information is exposed; no key fitting or unseen evaluation.

Independent reasoning/check: each zero-bearing panel has head length z and tail
length L-z. Match each tail to the next head with any intervening zero-free
panels. The difference in odd-tail and odd-head counts bounds the parity
corrections needed. Verify that bound over all64 reversal choices of the six
zero-bearing panels; zero-free reversals retain lengths. This can prove an
impossibility even allowing panelwise reversal of canonical trigram LISTS, not
arbitrary physical glyph-reading reversals. Also use direct flattened streams
for retained witness/named orders and cyclic-rotation consistency.

Recovery/sanity: explicit two-panel cases with known even versus odd zero gaps.
Control: a fixed global bijection c->17*c mod83 fixes zero and preserves all
copies and positions. Identical full order-search budget; parity outcomes must
match. This is an invariance check, not a random null. Record hashes and exact
coordinates; full positions zero-based/header-inclusive/half-open. Any explicit
first-cell removal is named as conversion. Concise ledger entry afterward.
