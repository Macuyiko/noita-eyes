# Initial order changes and panel-wise reversals do not repair the bank obstruction

N627's common-reset fixed-insertion exclusion needs less than a common
complete initial deck: it already follows from common initial bank
memberships. Independent order changes within each bank cannot repair it.
This extension also excludes panel-wise complement of one common bank
partition, even with arbitrary within-bank orders. A per-panel reversal
of a common83-card deck at insertion depth41 is included in that excluded
case. Arbitrary panel-specific bank assignments remain unresolved.

The scope here is raw0 external, raw1 an initial center66, raw2 onward
emitted; fixed insertion depth, fixed input-slot identities, identity moves
permitted, and the three corrected trimmed long-window hypotheses of
N627. Adding the trimmed stutter does not change either conclusion.
No header-derived reversal mode, plaintext, alphabet cap or language is
assumed. A different interpretation of raw1 is outside this extension.

## Independent initial banks

Tokens are now labeled by (panel, initial reserve label). Their initial
bank colors are independent across panels, except where the explicit
equal-input hypotheses force equality. This removes the common-bank
assumption rather than pretending a new deck order suffices to remove it.

The three-window target relaxation has658 merged bank variables and
mod2 rank21 (637 free mod2 coordinates). Adding the stutter gives645
variables and rank27 (618 free mod2 coordinates). Neither has a parity
contradiction. These are dimensions of a necessary GF2 relaxation, not
counts of cipher keys or binary solutions of the integer equations. Shared
bank size/insertion depth, initial orders and first-access distances are
not enforced by this relaxation. No complete decoder, bank witness or
predictive result is claimed.

## Common banks with independent panel complement

For a smaller initialization rule, write
bank(panel,token)=base(token) XOR mode(panel). In mod2 arithmetic,
this is a linear expression in82 common token colors and9 panel-mode
bits. Tied-token equalities are included explicitly. Repeat-distance
equations use representatives only after including those equalities.
This relaxation allows arbitrary within-bank orders and does not need
to enforce the41/41 sizes required for literal reversal.

Both the three-window and four-window systems are inconsistent. Each
has a16-row certificate whose coefficient sum is all even and whose
right-hand side is odd. Thus even the relaxed complemented-bank model
cannot work under these hypotheses. A true fixed-insertion construction
in this framing would need initial bank changes beyond a common partition
or its complement, or at least one different input-word hypothesis.
This does not establish any particular repair or identify false plaintext
equalities.

## Validation and bindings

Eight fresh target-length physical plants use independent per-panel decks,
common depth and center66, with copied input ranks at the four corrected
alignments. Eight further fresh sources use common41/41 banks, independent
panel complement bits and arbitrary within-bank order. All true integer
bank equations replay; the narrower sources also satisfy the expanded
base/mode equations. Exact generated inputs, input rank streams and keys
are hash-bound in separate.json and mirror.json. No source key is used in
target inference.

separate_audit.py imports no producer/compiler. It reconstructs tokens by
literal center swaps, constructs same-bank components by graph traversal,
rebuilds every target integer equation, checks the separate-bank GF2 ranks
with dense elimination, independently expands base/mode rows using symmetric
differences, and verifies both16-row contradiction certificates. It does
not independently regenerate the synthetic geometry/deck traces.

All1036 cells from data/corpus.json retained; all data previously exposed.
Raw coordinates zero-based/header-inclusive/half-open, payload raw offset2.
No native solver, language fit or held-out prediction. Plans were fixed
separately before the independent-bank and complemented-bank target tests;
earlier receipts/results remain unchanged. Hashes:

- separate.json:
  `332f174873cd3687fec380356d9295833a8864520b218a09ede9117d53d2a01e`.
- mirror.json:
  `3e9416604aa582fe499368ed44caef0ad650ae5e87243631fbde83e1ba6e2087`.
- separate_audit.py:
  `d6378852da4bf061c13feae7a0e178378c2300e27319175b015fd5fd78587c0f`.
