# N689: reversible nine-card construction; affine packed chart excluded

The ordered-pair pivot construction is reversible and perfectly isomorphic
under card renaming. Its bounded affine-packed numeric chart family fails on
the actual Eyes: all 13,612 chart/orientation cases have explicit adjacent-pair
contradictions. Every certificate lies within E1, with first raw index 1..82.
This is not an exclusion of arbitrary nine-card charts or general XGAK.

## Construction and consequence

Nine cards occupy positions0..8, with position0 unread. A selector chooses an
ordered pair among positions1..8 (64 choices, including repeated positions).
Emit the two card identities; rotate the selected positions through the pivot.
There are two global orientations. Repeated selection of the same position
swaps that card with the pivot. Two additional inputs emit auxiliary symbols
without changing state, giving66 selectors and83 possible output symbols.
This alphabet size is a construction parameter, not an established plaintext
alphabet. All state changes are permutations. Given state and output, the
ordered card identities uniquely identify the selector.

After a normal output, one emitted card occupies the unread pivot. It cannot
occur in the next normal output. In particular, one fixed coordinate of the
ordered output pair must change on every adjacent normal pair. Independent
row and column identity orders do not alter this necessary condition.

`run.py` provides `encrypt`, `decrypt`, `step` and `reverse_step` for the physical
readout; the static numeric encoding is applied separately in the controls.
Perfect isomorphy follows because every selector performs a fixed positional
permutation: a card renaming between two initial decks continues to relate
both states and their ordered outputs at every step. This implication does
not assert that any observed Eyes isomorph represents equal input words.

## Frozen bounded test

Decode raw eye t to `(a*t+b)%83`, with all82 nonzero a and83 choices b.
Slots0..80 form a packed9x9 array; slots81/82 are auxiliary. Test both global
orientations, retaining independent row/column card-label orders. Adjacent
normal symbols must differ in the held row or column. Pairs touching an
auxiliary are skipped; no gaps are bridged.

The sole actual corpus remains the full1036-symbol data/corpus.json. We used
1018 adjacent pairs inside panel positions[1:L), explicitly omitting each first
symbol as a necessary-subset test. Coordinates remain raw zero-based,
header-inclusive and half-open; a certificate index p means interval[p:p+2).
The first symbol's role remains unknown. No plaintext policies or cribs enter.

Example: identity chart, held-column orientation, E1[14:16)=[32,14]. Their
packed slots have the same column5, contradicting the pivot consequence.
All other cases have their own checked certificate in result.json. Even with
an arbitrary bridge between row and column identity orders, this particular
same-coordinate contradiction remains unavoidable.

## Controls and verification

All16 pregenerated random full-size examples retain their true chart and
orientation under the identical exhaustive test:15 have2 surviving projected
charts and one has4. These are necessary-condition survivors, not recovered
full keys. Reversal of both coordinate orders gives an expected equivalent
encoding; raw chart uniqueness was never required. A negative containing
three distinct doubled symbols rejects all13,612 cases: two auxiliaries cannot
hide all three normal doubles.

Producer checks enumerate528 n4 transitions with decryption and inverse-state
replay,5808 two-step cases and12672 one-step state-renaming cases. The actual
scan plus controls takes0.501seconds. Independent audit imports no producer:
it replays all144 source panels through card-to-position states, verifies all
13,612 raw actual certificates, and recomputes all217,792 control decisions
using coordinate buckets and observed directed adjacency sets. Audit PASS.

All actual data were previously exposed; there is no blind prediction,
statistical significance, recovered plaintext or historical-author claim.
Affine numeric packing is a strong restriction. Failure here supplies no
reason to force a more elaborate encoding or launch an uncalibrated arbitrary
chart solver. A wider attempt needs a stronger identifying constraint.

Result SHA-256: `f211c57efa51cd10353fa440a99967b6a850f596ca9747611d21eb18a372653b`.
Auditor SHA-256: `7d2eb57bbaf059b8fb0c7ab5f3fc6fcd668137b4701b96f81fd35b0d2466b83f`.
Exact corpus, plan, producer and source hashes are recorded in result.json;
audit.json binds the result and independent auditor. Run commands:
`uv run --no-project python -B experiments/ordered_pivot/run.py`, then
`uv run --no-project python -B experiments/ordered_pivot/audit.py`.
